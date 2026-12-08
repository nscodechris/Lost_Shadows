#!/usr/bin/env python3
"""Offline review + explicitly paid generation of v3.1.2 adventure artwork."""
import argparse, base64, hashlib, html, io, json, os, re, sys, tempfile, time
from contextlib import ExitStack, contextmanager
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'game/static/game'
WORK=ROOT/'.art_production/adventure-v3.1.2'
MANIFEST=ROOT/'docs/artwork-v3.1.2.json'

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def atomic(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,name=tempfile.mkstemp(prefix='.tmp-',dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as f: f.write(data)
        os.replace(name,path)
    finally:
        if os.path.exists(name): os.unlink(name)
def write_json(path,value):
    atomic(path,(json.dumps(value,indent=2,ensure_ascii=False)+'\n').encode())
def load_jobs():
    jobs=json.loads(MANIFEST.read_text())
    for key,job in jobs.items():
        if not re.fullmatch(r'[a-z0-9_]+',key): raise ValueError('Unsafe job key')
        if not re.fullmatch(r'[a-z0-9-]+\.webp',job['filename']): raise ValueError('Unsafe filename')
        for ref in job['references']:
            if not re.fullmatch(r'[a-z0-9-]+\.webp',ref): raise ValueError('Unsafe reference')
    return jobs
def candidate(key): return WORK/'candidates'/f'{key}.webp'
def receipt(key): return WORK/'candidates'/f'{key}.json'
def valid(key,job):
    try:
        return json.loads(receipt(key).read_text())['sha256']==sha(candidate(key))
    except (OSError,ValueError,KeyError): return False
@contextmanager
def lock():
    # POSIX lock releases on exit/crash; distinct workspace from battle-art pipeline.
    import fcntl
    WORK.mkdir(parents=True,exist_ok=True)
    with (WORK/'.lock').open('a') as f:
        try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: raise SystemExit('Another adventure art process is running.')
        yield
def selection(jobs,args):
    wanted=set(args.keys or [])
    unknown=wanted-set(jobs)
    if unknown: raise SystemExit('Unknown keys: '+', '.join(sorted(unknown)))
    # dependencies must precede combined objects
    order=['brass_disc','banner_rubbing','cloth','note','rectangle_half','triangle_half','serpent_key','aligned_seal','knife','tree_key','lion_rod','town_lisa','alley_departed','map_castle']
    return [(k,jobs[k]) for k in order if k in jobs and (not wanted or k in wanted) and (args.group=='all' or jobs[k]['group']==args.group)]
def review(jobs):
    cards=[]
    for key,job in jobs.items():
        if not valid(key,job): continue
        cards.append(f'<article><img src="candidates/{key}.webp" alt=""><h2>{html.escape(job["label"])}</h2><code>{key}</code><p>{html.escape(job["filename"])}</p></article>')
    page='''<!doctype html><meta charset="utf-8"><title>Lost Shadows · Adventure art review</title>
<style>body{background:#101b28;color:#ead2a2;font:16px system-ui;margin:24px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:18px}article{padding:10px;border:1px solid #aa8d60;border-radius:8px}img{width:100%;height:220px;object-fit:contain}h2{font-size:18px}</style>
<h1>Adventure artwork review</h1><p>Inspect candidates before approving them. Check map geometry and character identity; verify the serpent fragments fit together. Open individual images for full resolution. Use the import CLI with explicit keys or --all-approved only after inspecting them.</p><main>'''+''.join(cards)+'</main>'
    atomic(WORK/'review.html',page.encode())
    print('Review:',WORK/'review.html')

def normalize_response(key, job, raw):
    from PIL import Image, ImageOps
    with Image.open(io.BytesIO(raw)) as im:
        im.load()
        im = ImageOps.exif_transpose(im)
        w,h = map(int, job['size'].split('x'))
        if abs(im.width/im.height-w/h) > .035 or min(im.size)<min(w,h)*.8:
            raise ValueError(f'Unexpected dimensions {im.width}x{im.height}; requested {w}x{h}. Raw response preserved.')
        rgba = im.convert('RGBA')
        if rgba.getchannel('A').getextrema()[0] < 255:
            if job['group'] != 'clues':
                raise ValueError('Scene has transparent pixels; raw response preserved for review.')
            bg = Image.new('RGBA', rgba.size, (16,27,40,255))
            im = Image.alpha_composite(bg,rgba)
        buf=io.BytesIO()
        im.convert('RGB').save(buf,'WEBP',quality=92,method=6)
    return buf.getvalue()

def generate(jobs,args):
    from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
    import threading
    plan=[(k,j) for k,j in selection(jobs,args) if not valid(k,j)]
    if args.limit is not None: plan=plan[:args.limit]
    for k,j in plan:
        print(f'{k:20} {j["size"]:12} {j["filename"]}')
    print(f'{len(plan)} planned job(s), at most one API request each. Existing valid candidates skipped.')
    if not args.execute:
        print('DRY RUN — no API calls. Add --execute to generate.')
        return
    if args.limit is None: raise SystemExit('Specify --limit to bound the number of paid requests.')
    if not plan:
        review(jobs)
        return
    from dotenv import load_dotenv
    from openai import OpenAI
    load_dotenv(ROOT/'.env',override=False)
    if not os.environ.get('OPENAI_API_KEY'): raise SystemExit('OPENAI_API_KEY not set in environment or .env')
    model=args.model or os.environ.get('OPENAI_IMAGE_MODEL') or 'gpt-image-2.5-sunburst'
    ledger=WORK/'attempts.jsonl'
    mutex=threading.Lock()
    pace=threading.Lock()
    next_start=0.0
    pending={}
    if ledger.exists():
        for line in ledger.read_text().splitlines():
            row=json.loads(line)
            k=row.get('key')
            if row.get('event')=='started':pending.setdefault(k,set()).add(row['attempt'])
            elif row.get('event')=='saved':pending.setdefault(k,set()).discard(row['attempt'])
            elif row.get('event')=='retry_authorized':pending.setdefault(k,set()).clear()
    def record(data):
        with mutex,ledger.open('a') as f:
            f.write(json.dumps(data,ensure_ascii=False)+'\n');f.flush();os.fsync(f.fileno())
    def rawpath(k): return WORK/'responses'/f'{k}.bin'
    def metapath(k): return WORK/'responses'/f'{k}.json'
    def save_candidate(k,j,raw,meta):
        try:
            result=normalize_response(k,j,raw)
        except ValueError as exc:
            # Only print our known, locally constructed diagnostics.
            message=str(exc)
            if not message.startswith(('Unexpected dimensions','Scene has transparent pixels')):
                message='Local image conversion raised ValueError; inspect preserved response.'
            print(f'{k}: {message}',file=sys.stderr,flush=True)
            return False
        except Exception as exc:
            print(f'{k}: local image conversion failed ({type(exc).__name__}); raw response preserved.',file=sys.stderr,flush=True)
            return False
        atomic(candidate(k),result)
        write_json(receipt(k),{**meta,'sha256':sha(candidate(k))})
        record({'event':'saved','key':k,'attempt':meta['attempt'],'sha256':sha(candidate(k))})
        print('Saved',k,flush=True)
        return True
    def run(k,j):
        nonlocal next_start
        # A successfully received response may be recoverable without another API request.
        if rawpath(k).exists() and metapath(k).exists():
            try:
                meta=json.loads(metapath(k).read_text())
                raw=rawpath(k).read_bytes()
                if meta['raw_sha256'] != hashlib.sha256(raw).hexdigest() or meta['key']!=k:
                    raise ValueError('Raw response checksum mismatch')
            except (OSError,ValueError,KeyError):
                print(f'{k}: stored response metadata invalid; inspect before retrying.',file=sys.stderr,flush=True)
                return False
            print('Recovering stored response without API call:',k,flush=True)
            return save_candidate(k,j,raw,meta)
        if pending.get(k) and not args.retry_uncertain:
            print(f'{k}: previous request may have been billed; skipped. Review ledger before --retry-uncertain.',file=sys.stderr,flush=True)
            return False
        references=[ASSETS/r for r in j['references']]
        references.extend(candidate(ref) for ref in j.get('candidate_references',[]))
        for ref in references:
            if not ref.is_file():
                print(f'{k}: missing source reference {ref.name}; no API call.',file=sys.stderr,flush=True)
                return False
        prompt=j['prompt']
        if j.get('candidate_references'):
            prompt+=' Additional references show related puzzle objects; maintain matching material, proportions and motif.'
        attempt=f'{time.time_ns()}'
        if pending.get(k):
            record({'key':k,'event':'retry_authorized','time':time.time()})
        phase='preparing reference upload'
        try:
            with ExitStack() as stack:
                images=[stack.enter_context(ref.open('rb')) for ref in references]
                client=stack.enter_context(OpenAI(max_retries=0,timeout=300))
                with pace:
                    now=time.monotonic()
                    if next_start>now:time.sleep(next_start-now)
                    next_start=time.monotonic()+60/args.image_rpm
                record({'event':'started','key':k,'attempt':attempt,'model':model,'size':j['size'],'quality':args.quality})
                print('Generating',k,flush=True)
                phase='API request / SDK response'
                response=client.images.edit(model=model,image=images,prompt=prompt,n=1,size=j['size'],quality=args.quality)
                phase='decoding API response'
                raw=base64.b64decode(response.data[0].b64_json,validate=True)
                phase='saving raw response'
                meta={'key':k,'attempt':attempt,'model':model,'quality':args.quality,'references':[r.name for r in references],'prompt':prompt,'request_id':getattr(response,'_request_id',None),'raw_sha256':hashlib.sha256(raw).hexdigest()}
                atomic(rawpath(k),raw)
                write_json(metapath(k),meta)
            phase='local image conversion'
            if save_candidate(k,j,raw,meta):
                return True
            record({'event':'failed','key':k,'attempt':attempt,'type':'ImageValidationError','phase':phase})
            return False
        except Exception as exc:
            # No credentials, full SDK errors or request bodies in logs.
            record({'event':'failed','key':k,'attempt':attempt,'type':type(exc).__name__,'status':getattr(exc,'status_code',None),'phase':phase})
            print(f'{k}: {type(exc).__name__} during {phase}; HTTP {getattr(exc,"status_code","n/a")}',file=sys.stderr,flush=True)
            return False
    remaining=dict(plan)
    failed=set()
    running={}
    try:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            while remaining or running:
                for k,j in list(remaining.items()):
                    deps=j.get('candidate_references',[])
                    if any(d in failed or (d not in remaining and d not in running.values() and not valid(d,jobs[d])) for d in deps):
                        print(f'{k}: blocked by missing/failed component artwork; no API call.',file=sys.stderr,flush=True)
                        failed.add(k)
                        del remaining[k]
                        continue
                    if len(running)>=args.workers:continue
                    if all(valid(d,jobs[d]) for d in deps):
                        future=pool.submit(run,k,j)
                        running[future]=k
                        del remaining[k]
                if running:
                    done,_=wait(running,return_when=FIRST_COMPLETED)
                    for f in done:
                        k=running.pop(f)
                        try:
                            if not f.result():failed.add(k)
                        except Exception as exc:
                            print(f'{k}: worker failed ({type(exc).__name__})',file=sys.stderr)
                            failed.add(k)
                elif remaining:
                    # No runnable job and no active worker: dependency cycle or missing input.
                    for k in remaining:print(f'{k}: unresolved dependency; no API call.',file=sys.stderr)
                    failed.update(remaining)
                    break
    finally:
        review(jobs)
    print(f'{sum(valid(k,j) for k,j in jobs.items())}/{len(jobs)} candidates ready.')
    if failed:
        print('Incomplete jobs: '+', '.join(sorted(failed)),file=sys.stderr)
        raise SystemExit(1)

def import_art(jobs,args):
    from PIL import Image
    if not args.keys and not args.all_approved: raise SystemExit('Specify reviewed --keys or --all-approved after inspecting every candidate.')
    chosen=selection(jobs,args)
    if args.all_approved: chosen=[(k,j) for k,j in chosen if valid(k,j)]
    if not chosen: raise SystemExit('No reviewed candidates selected.')
    for k,j in chosen:
        if not valid(k,j): raise SystemExit(f'Candidate missing or checksum mismatch: {k}')
        with Image.open(candidate(k)) as im:
            im.load()
            w,h=map(int,j['size'].split('x'))
            if im.format!='WEBP' or im.mode!='RGB' or abs(im.width/im.height-w/h)>.035: raise SystemExit(f'Invalid candidate {k}')
        dst=ASSETS/j['filename']
        if dst.is_symlink(): raise SystemExit('Unsafe destination: '+str(dst))
    backup=WORK/'backups'/str(time.time_ns())
    for k,j in chosen:
        dst=ASSETS/j['filename']
        if dst.exists() and sha(dst)==sha(candidate(k)):
            print('Already imported',k);continue
        if dst.exists(): atomic(backup/dst.name,dst.read_bytes())
        atomic(dst,candidate(k).read_bytes())
        print('Imported',dst.name)
    print('Approved art imported. Restart game and collectstatic; original world paintings remain intact.')
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['generate','review','status','import'])
    parser.add_argument('--group',choices=['all','clues','scenes'],default='all')
    parser.add_argument('--keys',nargs='+')
    parser.add_argument('--limit',type=int)
    parser.add_argument('--execute',action='store_true')
    parser.add_argument('--retry-uncertain',action='store_true')
    parser.add_argument('--all-approved',action='store_true')
    parser.add_argument('--quality',choices=['low','medium','high'],default='high')
    parser.add_argument('--model')
    parser.add_argument('--workers',type=int,default=1,help='Maximum concurrent image jobs (default 1)')
    parser.add_argument('--image-rpm',type=float,default=20,help='Maximum paced API request starts per minute (default 20)')
    args=parser.parse_args()
    if args.limit is not None and args.limit<1:parser.error('--limit must be positive')
    if not 1<=args.workers<=8:parser.error('--workers must be between 1 and 8')
    if not 0<args.image_rpm<=60:parser.error('--image-rpm must be greater than 0 and at most 60')
    jobs=load_jobs()
    with lock():
        if args.command=='generate':generate(jobs,args)
        elif args.command=='review':review(jobs)
        elif args.command=='import':import_art(jobs,args)
        else:
            for k,j in selection(jobs,args):
                print(k, 'candidate ready' if valid(k,j) else 'missing candidate', 'installed' if (ASSETS/j['filename']).exists() else 'not installed')
if __name__=='__main__':main()
