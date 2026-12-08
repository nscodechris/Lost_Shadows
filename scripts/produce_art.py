#!/usr/bin/env python3
"""Offline production console: plan, explicitly paid generation, visual review, import, package.
Never calls the image API during ordinary gameplay or installation.
"""
import argparse, base64, csv, hashlib, html, io, json, os, re, shutil, subprocess, sys, tempfile, urllib.request, zipfile
from collections import Counter
from pathlib import Path
import math
import art_workers as workers

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'game/static/game'
STAGING=ROOT/'.art_production'
MATRIX=ROOT/'docs/battle-art-coverage.csv'
REGISTRY=ASSETS/'battle-art-registry.json'
MODEL='gpt-image-2.5-flare'
STYLE='High-end cinematic fantasy JRPG environment painting, realistic materials, rich blue and gold palette, detailed natural light, crisp native resolution. One uninterrupted landscape or object illustration. No UI, text, letters, panels, borders, inset pictures, watermarks or promotional layouts.'
CREATURES={'dragon':'red scaled winged dragon with horns and four legs','giant':'towering humanoid stone giant with a rune-carved hammer','lizard':'four-legged horned reptile with dark red spines, absolutely no wings','snake':'emerald legless serpent with visible coiled body, absolutely no legs or wings','spider':'eight-legged giant dark armored spider with amber eyes'}
EXTRA={
 'scene-inn.webp':'Wide inn reception, Michelle a welcoming woman behind the wooden counter, entrance to library on left, restaurant on right, warm firelight. No beds.',
 'scene-item-shop.webp':'Full wooden apothecary interior with Lisa behind counter, hardwood floor, framed paintings, tall bookshelf, shelves of potions. Show the environment, not a close portrait.',
 'scene-library.webp':'Grand inn library, handmade bookshelves, comfortable armchairs, chandelier, warm candlelight; exactly two women, one woman writing a journal at desk and one mysterious white-robed lady seated in another chair.',
 'scene-library-absent.webp':'Grand inn library, handmade bookshelves, comfortable armchairs, chandelier, warm candlelight; exactly one woman writing a journal at desk, the other armchair empty. No lady in white.',
 'scene-alley.webp':'Narrow misty cobbled alley: woman wearing green hat, woman facing wall, two upset women, small door, deeper mist. Wide environment composition.',
 'scene-dark-alley.webp':'Very dark narrow misty medieval alley, deep fog, no monsters or people.',
 'scene-basement.webp':'Underground stone basement below a closed hatch, two distinct tunnels lead into darkness, damp stone floor, sparse torchlight.',
 'scene-cave.webp':'Hidden mountain cavern chamber, strange centaur skeleton, iron rod tied with rope, two separate hardwood doors with carved tree and lion emblems, torches.',
 'scene-weapon-shop.webp':'Wide medieval weapons and armor shop, swords on racks, armor stands, wooden counter, silver-haired Ophelia small in environment. Not a portrait.',
 'treasure-chest.webp':'Single closed ornate blue and gold treasure chest in a bush of purple flowers, moonlit stone Crossing landscape behind it, chest fully visible and prominent.',
 'reward-chest-gil.webp':'Open ornate blue and gold chest in the same moonlit Crossing bushes, only gold coins inside, no potions, no text or numerals.',
 'reward-chest-empty.webp':'Open ornate blue and gold chest in the same moonlit Crossing bushes, completely empty interior clearly visible, no text.',
 'reward-chest-potion.webp':'Open ornate blue and gold chest in the same moonlit Crossing bushes, exactly two red potion bottles inside, no gold, no text.',
}
ITEMS={'antidote':'small green herbal antidote flask','ether':'glowing blue ether in ornate glass flask','phoenix-down':'single fiery red and gold phoenix feather','potion':'red healing potion in ornate round glass flask','silver-dust':'pile of shining silver powder in an open pouch','tent':'folded portable camping tent and rolled canvas','fire-gem':'ruby red crystal with internal flame','ice-gem':'icy blue crystalline sphere with frost','heal-gem':'emerald healing crystal with soft green aura','life-gem':'white golden crystal with warm luminous core','quake-gem':'earthy amber crystal with tiny fractured stone veins','storm-gem':'violet crystal with lightning inside','materia':'single luminous clear magic crystal','supplies':'small leather travel supplies satchel','armor':'heavy engraved silver plate armor','light-armor':'light leather armor torso','blade-storm':'elegant steel sword with blue magical edge','excalibur':'legendary gold hilt sword with engraved blade','sand-storm':'golden magical staff','wind-storm':'blue magical sword','ring':'silver ring with blue gemstone','serpent-ring':'golden serpent emblem ring','sword':'plain finely forged steel sword'}
EXTRA.update({f'item-{key}.webp':f'Single isolated inventory object: {desc}. Centered entire object on dark navy studio background, dramatic soft lighting.' for key,desc in ITEMS.items()})

def sha(data): return hashlib.sha256(data).hexdigest()
def read_rows():
    with MATRIX.open(newline='',encoding='utf-8') as f: return list(csv.DictReader(f))
def registry(): return json.loads(REGISTRY.read_text(encoding='utf-8'))
def key_for(row):return row['environment']+'/'+row['monster_group'].replace(' + ','-')
def refresh_ledger():
    path=ROOT/'docs/art-refresh-approved.json'
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}

def jobs():
    result={}
    for r in read_rows():
        key=key_for(r); species=key.split('/')[1].split('-')
        lineup='; '.join(f'position {i+1} from left: one {CREATURES[s]}' for i,s in enumerate(species))
        result[key]={'file':r['asset'],'slots':species,'ready':r['status']=='READY','active':r['existing_battle_trigger']=='True','size':'2048x1152','prompt':f'{STYLE} {r["art_direction"]}. Exactly {len(species)} fully opaque living monsters, arranged from left to right with separated silhouettes: {lineup}. Full creatures inside central safe area, no additional creatures, no heroes, physically standing in terrain with matching perspective, ground contact shadows and shared lighting. No compositing, stickers, transparency or cutout edges.'}
    ledger=refresh_ledger()
    for file,prompt in EXTRA.items():
        record=ledger.get(file,{})
        ready=(ASSETS/file).is_file() and record.get('sha256')==sha((ASSETS/file).read_bytes())
        result['asset/'+file]={'file':file,'slots':[],'ready':ready,'active':True,'size':'1024x1024' if file.startswith('item-') else '2048x1152','prompt':STYLE+' '+prompt}
    return result

def atomic(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(data);tmp=Path(f.name)
    try:os.replace(tmp,path)
    finally:tmp.unlink(missing_ok=True)

def candidate(j):return STAGING/'candidates'/j['file']
def check_image(data,job):
    from PIL import Image
    with Image.open(io.BytesIO(data)) as im:
        im.load()
        if im.format!='WEBP':raise ValueError('Expected WebP output')
        w,h=im.size
        expected=tuple(map(int,job['size'].split('x')))
        if (w,h)!=expected:raise ValueError(f'Native resolution {w}x{h} differs from requested {job["size"]}; not upscaling')
        if 'A' in im.getbands() and im.getchannel('A').getextrema()[0]!=255:raise ValueError('Transparent output rejected')
    return w,h

def api_image(job,model,quality,key):
    body=json.dumps({'model':model,'prompt':job['prompt'],'size':job['size'],'quality':quality,'n':1,'output_format':'webp','output_compression':92,'background':'opaque'}).encode()
    req=urllib.request.Request('https://api.openai.com/v1/images/generations',data=body,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'},method='POST')
    # No automatic retry: a timed-out paid generation may already have incurred cost.
    with urllib.request.urlopen(req,timeout=600) as response:
        payload=json.load(response); request_id=response.headers.get('x-request-id','')
    return base64.b64decode(payload['data'][0]['b64_json'],validate=True), {'request_id':request_id,'usage':payload.get('usage',{}),'model':model,'quality':quality}

def selected(args,alljobs):
    if args.key:
        if any(k not in alljobs for k in args.key):raise ValueError('Unknown job key; run plan first')
        return [(k,alljobs[k]) for k in dict.fromkeys(args.key)]
    if args.low_resolution_only:return [('asset/'+name,alljobs['asset/'+name]) for name in low_resolution_assets()]
    return [(k,j) for k,j in alljobs.items() if not j['ready'] and (not args.active_only or j['active']) and (args.include_refresh or not k.startswith('asset/'))]

def settings(args):
    # Defaults also preserve compatibility with the original offline test harness.
    for key,value in dict(workers=8,inspection_workers=None,budget_usd=30.,image_reserve=.10,inspection_reserve=.03,vision_model=workers.VISION_MODEL,no_inspect=False,retry_uncertain=False,adaptive=False,image_rpm=20.,inspection_rpm=30.).items():
        if not hasattr(args,key):setattr(args,key,value)
    if not 1<=args.workers<=32:raise ValueError('Workers must be between 1 and 32')
    if args.inspection_workers is not None and not 1<=args.inspection_workers<=16:raise ValueError('Inspection workers must be between 1 and 16')
    if args.retry_uncertain and not args.key:raise ValueError('--retry-uncertain requires explicit --key selections')
    for name in ('budget_usd','image_reserve','inspection_reserve','image_rpm','inspection_rpm'):
        value=getattr(args,name)
        if not math.isfinite(value) or value<=0:raise ValueError(name+' must be positive and finite')
    return args

def valid_candidate(k,j):
    p=candidate(j);m=p.with_suffix('.json')
    if not p.exists() and not m.exists():return False
    if not p.exists() or not m.exists():raise ValueError('Incomplete candidate '+k+'; preserve it and use explicit --key --replace if necessary')
    data=p.read_bytes();meta=json.loads(m.read_text())
    if meta.get('sha256')!=sha(data) or meta.get('key')!=k:raise ValueError('Candidate checksum mismatch: '+k)
    check_image(data,j);return True

def inspection(k,j):
    p=candidate(j);r=p.with_suffix('.inspection.json')
    if not r.exists() or not p.exists():return {}
    result=json.loads(r.read_text())
    return result if result.get('sha256')==sha(p.read_bytes()) and result.get('key')==k else {}

def priority(pair):
    k,j=pair
    # Active battle locations first, single and double encounters across regions before triples.
    region=k.split('/')[0]
    return (not j['active'],len(j['slots']),not region.startswith('crossing-'),k)

def execute_tasks(args,tasks,auto_inspect=False):
    key=os.environ.get('OPENAI_API_KEY')
    if not key:raise ValueError('Set OPENAI_API_KEY in this shell (never store in repository).')
    def work(kind,k,j):
        p=candidate(j)
        if kind=='generate':
            data,meta=api_image(j,args.model,args.quality,key)
            check_image(data,j)
            meta.update(key=k,sha256=sha(data),size=j['size'],prompt=j['prompt'])
            # Keep metadata and image paired; a partially written candidate requires explicit recovery.
            atomic(p.with_suffix('.json'),json.dumps(meta,indent=2).encode());atomic(p,data)
            return meta
        data=p.read_bytes();result,meta=workers.inspect_image(data,j,args.vision_model,key)
        if Counter(result['slots'])!=Counter(j['slots']) and result['verdict']=='PASS':
            result['verdict']='REVIEW';result['notes']+=' Species/count mismatch; check manually.'
        result.update(meta,key=k,sha256=sha(data))
        atomic(p.with_suffix('.inspection.json'),json.dumps(result,indent=2).encode())
        print(f'AI REVIEW {k}: {result["verdict"]}',flush=True)
        return meta
    def follow(kind,k,j):
        if auto_inspect and kind=='generate':return ('inspect',k,j)
    errors=workers.run(tasks,args,STAGING,atomic,work,follow,auto_inspect=auto_inspect)
    if errors:raise ValueError('Production paused after API or validation error. Completed candidates retained.')

def generate(args):
    args=settings(args)
    if args.replace and not args.key:raise ValueError('--replace requires explicit --key selections')
    alljobs=jobs(); todo=[]; blocked=workers.unresolved(STAGING)
    pairs=selected(args,alljobs)
    if not args.key:pairs=sorted(pairs,key=priority)
    for k,j in pairs:
        if j['ready'] and not args.replace:continue
        if not args.replace and valid_candidate(k,j):continue
        if ('generate',k) in blocked and not args.retry_uncertain:
            print('HELD uncertain request:',k);continue
        todo.append((k,j))
    todo=todo[:args.limit]
    print(f'{len(todo)} image requests planned; {args.model}, {args.quality}; {args.workers} image workers + {args.inspection_workers or 8} separate inspection workers; estimated budget ${args.budget_usd:.2f}.')
    print(f'Initial per-call reserves: ${args.image_reserve:.2f} image, ${args.inspection_reserve:.2f} inspection. AI review: {not args.no_inspect}.')
    if not args.execute:
        for k,j in todo:print(k,j['size'])
        print('DRY RUN — no API calls. Add --execute after checking cost.');return
    if not todo:return
    execute_tasks(args,[('generate',k,j) for k,j in todo],not args.no_inspect)
    print('Candidates saved, NOT registered. Run inspect for any outstanding AI reviews, then review.')

def inspect_candidates(args):
    args=settings(args);blocked=workers.unresolved(STAGING);todo=[]
    alljobs=jobs()
    if args.key and any(k not in alljobs for k in args.key):raise ValueError('Unknown job key; run plan first')
    for k,j in sorted(alljobs.items(),key=priority):
        if args.key and k not in args.key:continue
        if valid_candidate(k,j) and not inspection(k,j):
            if ('inspect',k) in blocked and not args.retry_uncertain:
                print('HELD uncertain inspection:',k);continue
            todo.append(('inspect',k,j))
    todo=todo[:args.limit];print(f'{len(todo)} candidate inspections planned; budget ${args.budget_usd:.2f}.')
    if not args.execute:
        for _,k,_ in todo:print(k)
        print('DRY RUN — no API calls.');return
    if todo:execute_tasks(args,todo)

def status():
    alljobs=jobs(); counts=Counter(); image_tokens=0; image_cost=0.;unknown=0
    for k,j in alljobs.items():
        if j['ready']:counts['registered']+=1
        if not valid_candidate(k,j):continue
        counts['candidates']+=1
        meta=json.loads(candidate(j).with_suffix('.json').read_text());usage=meta.get('usage',{})
        image_tokens+=usage.get('total_tokens',0)
        cost=workers.estimate(usage,meta.get('model'),'generate')
        if cost is None:unknown+=1
        else:image_cost+=cost
        result=inspection(k,j);counts[result.get('verdict','uninspected')]+=1
    recs=workers.attempts(STAGING)
    print(dict(counts));print(f'Current candidate generation: {image_tokens:,} reported tokens; ${image_cost:.4f} estimated; {unknown} unknown-cost candidates.')
    held=workers.unresolved(STAGING)
    print(f'v2.9.9 attempt ledger: {len(recs)} calls; {len(held)} held uncertain. Includes inspections and previous attempts; do not add candidate and ledger totals.')
    for kind,k in sorted(held):print('HELD',kind,k)
    for kind in ('generate','inspect'):
        rs=[r for r in recs if r['kind']==kind];known=[r['estimated_usd'] for r in rs if r.get('estimated_usd') is not None]
        print(f'{kind}: {len(rs)} attempts, ${sum(known):.4f} estimated, {len(rs)-len(known)} without measured cost.')

REVIEW_SCRIPT = r'''<script>
const cards=[...document.querySelectorAll('section[data-key]')];
const quote=s=>'"'+String(s).replaceAll('"','""')+'"';
for(const c of cards){c.querySelector('select').addEventListener('change',()=>{c.style.borderColor=c.querySelector('select').value==='APPROVE'?'#6c9e76':c.querySelector('select').value==='REJECT'?'#c16d64':'#9b8150';});}
document.getElementById('export').onclick=()=>{const lines=['key,sha256,decision,slots',...cards.map(c=>[c.dataset.key,c.dataset.sha,c.querySelector('.decision').value,c.querySelector('.slots').value].map(quote).join(','))];const url=URL.createObjectURL(new Blob([lines.join('\r\n')+'\r\n'],{type:'text/csv'}));const a=document.createElement('a');a.href=url;a.download='review.csv';a.click();URL.revokeObjectURL(url);};
</script>'''

def review():
    alljobs=jobs(); out=STAGING/'review.html'; approvals=STAGING/'review.csv'
    old={}
    if approvals.exists():
        with approvals.open(newline='',encoding='utf-8') as f:old={r['key']:r for r in csv.DictReader(f)}
    rows=[]; cards=[]
    for k,j in alljobs.items():
        p=candidate(j)
        if not p.exists():continue
        digest=sha(p.read_bytes()); prev=old.get(k,{})
        decision=prev.get('decision','') if prev.get('sha256')==digest else ''
        slots=prev.get('slots','') if prev.get('sha256')==digest else ' '.join(j['slots'])
        rows.append({'key':k,'sha256':digest,'decision':decision,'slots':slots})
        esc=html.escape; image=esc(p.relative_to(STAGING).as_posix(),quote=True)
        result=inspection(k,j); ai=esc((result.get('verdict','Not inspected')+': '+result.get('notes','')+' | Observed: '+', '.join(result.get('slots',[]))))
        cards.append(f'<section data-key="{esc(k,quote=True)}" data-sha="{digest}"><h2>{esc(k)}</h2><a href="{image}" target="_blank"><img loading="lazy" src="{image}" alt="{esc(k)}"></a><p><strong>AI review:</strong> {ai}</p><p>Expected: {esc(", ".join(j["slots"])) or "see object or scene prompt"}</p><p>{esc(j["prompt"])}</p><label>Actual left-to-right species <input class="slots" value="{esc(slots,quote=True)}"></label><p><label>Review <select class="decision">'+''.join(f'<option value="{v}"'+(' selected' if decision==v else '')+'>'+label+'</option>' for v,label in [('', 'Not reviewed'),('APPROVE','Approve'),('REJECT','Reject')])+'</select></label></p></section>')
    STAGING.mkdir(parents=True,exist_ok=True)
    with approvals.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=['key','sha256','decision','slots']);writer.writeheader();writer.writerows(rows)
    atomic(out,('<!doctype html><meta charset="utf-8"><title>Lost Shadows visual review</title><style>body{background:#101a29;color:#f5e5c4;font:16px system-ui;margin:24px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(450px,1fr));gap:20px}section{border:1px solid #9b8150;padding:16px}img{width:100%;height:auto}h2{font-size:18px}</style><h1>Artwork approval</h1><p>Open each image at full resolution. In review.csv set decision to APPROVE or REJECT; for battle images enter actual left-to-right species separated by spaces. AI verdict is advisory, never automatic approval. Approve only sharp, correct, opaque scenes with no UI or letters.</p><button id="export">Download review.csv</button><main>'+''.join(cards)+'</main>'+REVIEW_SCRIPT).encode())
    print(f'{len(rows)} candidates. {out}\nEdit {approvals} after reviewing.')

def import_approved(approval_file=None):
    alljobs=jobs(); current=registry(); ledger=refresh_ledger(); rows=read_rows(); bykey={key_for(r):r for r in rows}
    with Path(approval_file or STAGING/'review.csv').open(newline='',encoding='utf-8') as f: approvals=list(csv.DictReader(f))
    changes=[]; seen=set(); occupied={sha((ASSETS/e['file']).read_bytes()):k for k,e in current.items()}
    for r in approvals:
        if r['decision'].strip().upper()!='APPROVE':continue
        k=r['key'];j=alljobs[k];p=candidate(j);data=p.read_bytes();digest=sha(data)
        if k in seen:raise ValueError('Duplicate approval: '+k)
        seen.add(k)
        if r['sha256']!=digest:raise ValueError('Image changed since approval: '+k)
        check_image(data,j)
        slots=r['slots'].split()
        if Counter(slots)!=Counter(j['slots']):raise ValueError('Wrong monster lineup: '+k)
        if j['slots'] and digest in occupied and occupied[digest]!=k:raise ValueError('Reused battle image: '+k)
        meta=json.loads(p.with_suffix('.json').read_text())
        if meta['sha256']!=digest or meta['key']!=k:raise ValueError('Candidate metadata mismatch: '+k)
        if (ASSETS/j['file']).is_file() and sha((ASSETS/j['file']).read_bytes())==digest and ((j['slots'] and current.get(k,{}).get('slots')==slots) or (not j['slots'] and ledger.get(j['file'],{}).get('sha256')==digest)):continue
        if j['slots']:occupied[digest]=k
        changes.append((k,j,data,slots,meta))
    # Validate entire batch before touching runtime files. Keep originals outside source control.
    if not changes:print('No approved candidates.');return
    backup=STAGING/'backups'/__import__('datetime').datetime.now().strftime('%Y%m%d-%H%M%S-%f');backup.mkdir(parents=True)
    for p in [MATRIX,REGISTRY,ROOT/'docs/art-refresh-approved.json']+[ASSETS/j['file'] for _,j,_,_,_ in changes]:
        if p.exists():shutil.copy2(p,backup/p.name)
    for k,j,data,slots,meta in changes:
        atomic(ASSETS/j['file'],data)
        if slots:
            current[k]={'file':j['file'],'slots':slots,'source':meta.get('request_id') or 'locally reviewed candidate','provenance':'AI-generated full painting; manually approved','sha256':sha(data)}
            bykey[k]['status']='READY'
        else:ledger[j['file']]={'sha256':sha(data),'source':meta.get('request_id') or 'locally reviewed candidate'}
    atomic(ROOT/'docs/art-refresh-approved.json',(json.dumps(ledger,indent=2,sort_keys=True)+'\n').encode())
    atomic(REGISTRY,(json.dumps(current,indent=2,sort_keys=True)+'\n').encode())
    buf=io.StringIO();writer=csv.DictWriter(buf,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows);atomic(MATRIX,buf.getvalue().encode())
    subprocess.run([sys.executable,str(ROOT/'scripts/audit_battle_art.py')],check=True,cwd=ROOT)
    print(f'Imported {len(changes)} approved assets. Backup: {backup}. Restart Django to reload registry.')

def low_resolution_assets():
    from PIL import Image
    issues=[]
    for name in sorted(EXTRA):
        if not name.startswith(('scene-','item-')):continue
        path=ASSETS/name
        if not path.is_file():issues.append(name);continue
        with Image.open(path) as im:
            w,h=im.size
        if (name.startswith('scene-') and (w<1500 or h<840)) or (name.startswith('item-') and min(w,h)<256):issues.append(name)
    return issues

def package(output,baseline):
    # Only package known release files and approved registry files, never arbitrary workspace contents.
    subprocess.run([sys.executable,str(ROOT/'scripts/audit_battle_art.py'),'--require-complete'],check=True,cwd=ROOT)
    issues=low_resolution_assets()
    if issues:raise ValueError('Low-resolution assets must be refreshed before complete package: '+', '.join(issues))
    subprocess.run([sys.executable,'manage.py','check'],check=True,cwd=ROOT)
    subprocess.run([sys.executable,'manage.py','makemigrations','--check','--dry-run'],check=True,cwd=ROOT)
    subprocess.run([sys.executable,'manage.py','test','game','engine'],check=True,cwd=ROOT)
    subprocess.run([sys.executable,'scripts/test_art_workers.py'],check=True,cwd=ROOT)
    subprocess.run([sys.executable,'scripts/test_artwork_studio.py'],check=True,cwd=ROOT)
    manifest_name='scripts/release-v2.9.9-manifest.json'
    with zipfile.ZipFile(baseline) as z:
        base=json.loads(z.read(manifest_name))
        if z.testzip() is not None:raise ValueError('Baseline ZIP corrupt')
        for name,info in base['files'].items():
            if sha(z.read(name))!=info['sha256']:raise ValueError('Baseline hash mismatch: '+name)
    files=set(base['files'])|{manifest_name,'docs/art-refresh-approved.json'}|{'game/static/game/'+e['file'] for e in registry().values()}|{'game/static/game/'+name for name in refresh_ledger()}
    files.update({'scripts/artwork_studio.py','scripts/artwork_studio.html','scripts/test_artwork_studio.py','docs/ARTWORK_STUDIO.md'})
    if (ROOT/'engine/puzzles.py').is_file():
        files.update({'engine/puzzles.py','engine/presentation.py','engine/test_experience.py','game/test_experience.py','game/templates/game/puzzle_tools.html','game/static/game/presentation.js','docs/RELEASE-v3.0.0.md','scripts/test_presentation.js'})
        files={name for name in files if not name.startswith('private_assets/')}

    final_manifest='scripts/release-v3.0.0-manifest.json'; final_run='scripts/run-v3.0.0.sh'
    template=(ROOT/'scripts/run-v2.9.9.sh').read_text().replace('v2.9.9','v3.0.0').replace('python scripts/audit_battle_art.py\n','python scripts/audit_battle_art.py --require-complete\n')
    template=template.replace('python scripts/test_art_workers.py\n','python scripts/test_art_workers.py\npython scripts/test_artwork_studio.py\n')
    payloads={name:(ROOT/name).read_bytes() for name in sorted(files)}
    payloads[final_run]=template.encode()
    for name in ('game/templates/game/base.html','game/templates/game/play.html'):
        payloads[name]=payloads[name].replace(b'v2.9.9',b'v3.0.0').replace(b'?v=299',b'?v=300')
    manifest={'version':'v3.0.0','files':{},'remove':base.get('remove',{})}
    for name,data in payloads.items():
        info={'sha256':sha(data)}
        if name in base['files']:info['from_v2.9.9']=base['files'][name]['sha256']
        if (ROOT/name).is_file():info['from_approved_workspace']=sha((ROOT/name).read_bytes())
        manifest['files'][name]=info
    payloads[final_manifest]=json.dumps(manifest,indent=2,sort_keys=True).encode()
    output=Path(output).expanduser().resolve()
    if output.exists():raise ValueError('Output already exists; choose a fresh ZIP path')
    output.parent.mkdir(parents=True,exist_ok=True)
    tmp=output.with_suffix('.tmp')
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for name,data in payloads.items():z.writestr(name,data)
    with zipfile.ZipFile(tmp) as z:
        if z.testzip() is not None or any(sha(z.read(n))!=i['sha256'] for n,i in manifest['files'].items()):raise ValueError('Generated package failed verification')
    os.replace(tmp,output);print('Complete installable ZIP:',output)

def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('plan');p.add_argument('--all',action='store_true')
    p=sub.add_parser('generate');p.add_argument('--limit',type=int,required=True);p.add_argument('--execute',action='store_true');p.add_argument('--active-only',action='store_true');p.add_argument('--include-refresh',action='store_true');p.add_argument('--low-resolution-only',action='store_true');p.add_argument('--key',action='append');p.add_argument('--replace',action='store_true');p.add_argument('--model',default=MODEL);p.add_argument('--quality',choices=['low','medium','high','xhigh','max'],default='high')
    for command in ('generate','inspect'):
        q=sub.choices[command] if command=='generate' else sub.add_parser(command)
        if command=='inspect':
            q.add_argument('--limit',type=int,default=1000);q.add_argument('--execute',action='store_true');q.add_argument('--key',action='append');q.add_argument('--model',default=MODEL)
        q.add_argument('--workers',type=int,default=8,help='Image concurrency (1–32); inspection concurrency for inspect if not overridden');q.add_argument('--inspection-workers',type=int,default=None,help='Separate inspection concurrency (1–16); defaults to 8 in mixed generation');q.add_argument('--budget-usd',type=float,default=30);q.add_argument('--image-reserve',type=float,default=.10);q.add_argument('--inspection-reserve',type=float,default=.03);q.add_argument('--vision-model',default=workers.VISION_MODEL);q.add_argument('--retry-uncertain',action='store_true');q.add_argument('--no-inspect',action='store_true')
        q.add_argument('--adaptive',action='store_true',help='Paced submission and bounded retries of explicit temporary 429 responses');q.add_argument('--image-rpm',type=float,default=20.,help='Initial image submission cap per minute in adaptive mode');q.add_argument('--inspection-rpm',type=float,default=30.,help='Initial inspection submission cap per minute in adaptive mode')
    sub.add_parser('status');sub.add_parser('review');p=sub.add_parser('import-approved');p.add_argument('--approval-file');sub.add_parser('quality')
    p=sub.add_parser('package');p.add_argument('--output',required=True);p.add_argument('--baseline',required=True)
    args=parser.parse_args()
    if args.command=='plan':
        j=jobs();missing=[(k,v) for k,v in j.items() if not k.startswith('asset/') and not v['ready']]; print(f'{len(missing)} missing battle paintings; {len(EXTRA)} optional scene/item refresh jobs.')
        for k,v in (j.items() if args.all else missing[:10]): print(k,v['size'],v['prompt'])
    elif args.command in ('generate','inspect'):
        if not 1<=args.limit<=1000:parser.error('--limit must be 1–1000')
        with workers.workspace_lock(STAGING):
            (generate if args.command=='generate' else inspect_candidates)(args)
    elif args.command=='status':
        with workers.workspace_lock(STAGING):status()
    elif args.command=='review':
        with workers.workspace_lock(STAGING):review()
    elif args.command=='import-approved':
        with workers.workspace_lock(STAGING):import_approved(args.approval_file)
    elif args.command=='quality':
        issues=low_resolution_assets();print(f'{len(issues)} low-resolution assets:');print('\n'.join(issues))
    else:
        with workers.workspace_lock(STAGING):package(args.output,args.baseline)
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,OSError,subprocess.CalledProcessError) as e:raise SystemExit(f'Stopped: {e}')
