#!/usr/bin/env python3
"""Local-only review studio. No paid calls from the browser; explicit terminal regeneration."""
import argparse
import csv
import hashlib
import io
import json
import secrets
import shlex
import shutil
import sys
import time
import threading
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
import produce_art as art

FIELDS=['key','sha256','decision','slots']


def decisions():
    p=art.STAGING/'review.csv'
    if not p.exists():return {}
    with p.open(encoding='utf-8-sig',newline='') as f:
        return {r['key']:r for r in csv.DictReader(f)}


def write_decisions(rows):
    buf=io.StringIO(); w=csv.DictWriter(buf,fieldnames=FIELDS);w.writeheader()
    w.writerows({k:r.get(k,'') for k in FIELDS} for r in rows.values())
    art.atomic(art.STAGING/'review.csv',buf.getvalue().encode())


class Studio:
    def __init__(self):self.entries={};self.token=secrets.token_urlsafe(32);self.guard=threading.RLock()
    def refresh(self):
        with art.workers.workspace_lock(art.STAGING):
            previous=decisions();reg=art.registry();ledger=art.refresh_ledger();low=set(art.low_resolution_assets());held=art.workers.unresolved(art.STAGING)
            entries={}
            for k,j in art.jobs().items():
                p=art.candidate(j);digest='';error='';result={}
                if p.exists() or p.with_suffix('.json').exists():
                    try:
                        data=p.read_bytes();digest=art.sha(data);meta=json.loads(p.with_suffix('.json').read_text())
                        if meta.get('sha256')!=digest or meta.get('key')!=k:raise ValueError('Candidate checksum or key mismatch')
                        result=art.inspection(k,j)
                    except (ValueError,OSError) as exc:error=str(exc)
                prior=previous.get(k,{})
                observed=result.get('slots',[])
                suggested=observed if Counter(observed)==Counter(j['slots']) else j['slots']
                installed=reg.get(k,{}) if j['slots'] else ledger.get(j['file'],{})
                same=bool(digest and installed.get('sha256')==digest and j['ready'])
                entries[k]=dict(key=k,file=j['file'],region=k.split('/')[0],expected=j['slots'],observed=observed,slots=prior.get('slots','') if prior.get('sha256')==digest and digest else ' '.join(suggested),sha256=digest,decision=prior.get('decision','').upper() if prior.get('sha256')==digest and digest else '',verdict=result.get('verdict','UNINSPECTED'),notes=result.get('notes',''),prompt=j['prompt'],size=j['size'],active=j['active'],ready=j['ready'],imported=same,low=j['file'] in low,held=('generate',k) in held,error=error,has_original=(art.ASSETS/j['file']).is_file())
            self.entries=entries
        return self.snapshot()
    def snapshot(self):
        items=list(self.entries.values())
        return {'items':items,'counts':{'candidates':sum(bool(x['sha256']) for x in items),'battle_ready':sum(x['ready'] and x['region']!='asset' for x in items),'battle_total':sum(x['region']!='asset' for x in items),'low':sum(x['low'] for x in items),'held':sum(x['held'] for x in items),'approved':sum(x['decision']=='APPROVE' for x in items),'rejected':sum(x['decision']=='REJECT' for x in items),'pending_import':sum(x['decision']=='APPROVE' and not x['imported'] for x in items)}}
    def save(self, changes):
        if not isinstance(changes,list) or not changes or len(changes)>586:raise ValueError('Select one or more candidates.')
        with art.workers.workspace_lock(art.STAGING):
            rows=decisions();jobs=art.jobs();updates={}
            for c in changes:
                k=c['key'];j=jobs[k];e=self.entries[k];d=c['decision'];slots=c['slots'].split()
                if k in updates or d not in ('APPROVE','REJECT',''):raise ValueError('Invalid or duplicate decision')
                if not e['sha256'] or e['error'] or c['sha256']!=e['sha256']:raise ValueError('Refresh before reviewing changed candidate: '+k)
                p=art.candidate(j);data=p.read_bytes();digest=art.sha(data)
                if digest!=c['sha256']:raise ValueError('Image changed; refresh: '+k)
                if d=='APPROVE':
                    if Counter(slots)!=Counter(j['slots']):raise ValueError('Actual left-to-right species must match expected group: '+k)
                    meta=json.loads(p.with_suffix('.json').read_text())
                    if meta.get('key')!=k or meta.get('sha256')!=digest:raise ValueError('Invalid candidate metadata: '+k)
                    art.check_image(data,j)
                updates[k]=dict(key=k,sha256=digest,decision=d,slots=' '.join(slots))
            rows.update(updates);write_decisions(rows)
            for k,r in updates.items():self.entries[k].update(decision=r['decision'],slots=r['slots'])
        return self.snapshot()['counts']
    def import_assets(self):
        with art.workers.workspace_lock(art.STAGING):
            if not (art.STAGING/'review.csv').exists():raise ValueError('No saved review decisions.')
            # Keep the existing import validator and backup behavior; no implicit approval.
            art.import_approved()
        return self.refresh()
    def image(self,k,kind):
        e=self.entries[k];j={'file':e['file']};p=art.ASSETS/e['file'] if kind=='original' else art.candidate(j)
        if not p.is_file():raise FileNotFoundError(k)
        if kind!='thumb':return p.read_bytes(),'image/webp'
        cache=art.STAGING/'studio-thumbs'/(e['sha256']+'.webp')
        if not e['sha256']:raise FileNotFoundError(k)
        if not cache.exists():
            from PIL import Image
            data=p.read_bytes()
            if art.sha(data)!=e['sha256']:raise ValueError('Candidate changed; refresh.')
            with Image.open(io.BytesIO(data)) as im:
                im.thumbnail((480,270));buf=io.BytesIO();im.convert('RGB').save(buf,format='WEBP',quality=78)
            art.atomic(cache,buf.getvalue())
        return cache.read_bytes(),'image/webp'


def regenerate(args):
    """Only regenerate explicit, still-rejected candidates; archive prior artwork first."""
    args.retry_uncertain=False;art.settings(args)
    with art.workers.workspace_lock(art.STAGING):
        jobs=art.jobs();rows=decisions()
        def current_rejection(k):
            p=art.candidate(jobs[k]);r=rows.get(k,{})
            return r.get('decision')=='REJECT' and p.is_file() and art.sha(p.read_bytes())==r.get('sha256')
        keys=list(dict.fromkeys(args.key or [k for k in rows if k in jobs and current_rejection(k)]))
        if not keys:raise ValueError('No rejected artwork selected.')
        held=art.workers.unresolved(art.STAGING)
        for k in keys:
            j=jobs[k];r=rows.get(k,{});p=art.candidate(j)
            if r.get('decision')!='REJECT' or not p.exists() or art.sha(p.read_bytes())!=r.get('sha256'):raise ValueError('Not a current rejected candidate: '+k)
            if ('generate',k) in held or ('inspect',k) in held:raise ValueError('Uncertain request must be resolved separately: '+k)
        print(f'{len(keys)} rejected candidates selected. Estimated run allowance ${args.budget_usd:.2f}.')
        if not args.execute:
            print('\n'.join(keys));print('DRY RUN — no API calls or files changed.');return
        if not __import__('os').environ.get('OPENAI_API_KEY'):raise ValueError('Set OPENAI_API_KEY first.')
        dest=art.STAGING/'backups'/('studio-regenerate-'+str(time.time_ns()));dest.mkdir(parents=True)
        for k in keys:
            p=art.candidate(jobs[k])
            for f in (p,p.with_suffix('.json'),p.with_suffix('.inspection.json')):
                if f.exists():shutil.copy2(f,dest/f.name)
        shutil.copy2(art.STAGING/'review.csv',dest/'review.csv')
        print('Original candidates and decisions archived:',dest)
        args.key=keys;args.replace=True;args.limit=len(keys);args.model=art.MODEL;args.quality='high';args.adaptive=True;args.image_rpm=20.;args.no_inspect=False
        art.generate(args)


def handler(studio,port):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def send_data(self,data,typ='application/json',status=200):
            if not isinstance(data,bytes):data=json.dumps(data).encode()
            self.send_response(status);self.send_header('Content-Type',typ);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('X-Frame-Options','DENY');self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self'; frame-ancestors 'none'; base-uri 'none'");self.end_headers();self.wfile.write(data)
        def allowed(self):return self.headers.get('Host') in (f'127.0.0.1:{port}',f'localhost:{port}')
        def do_GET(self):
            try:
                if not self.allowed():return self.send_data({'error':'Invalid host'},status=403)
                u=urlsplit(self.path);q=parse_qs(u.query)
                if u.path=='/':return self.send_data(Path(__file__).with_name('artwork_studio.html').read_text().replace('__STUDIO_TOKEN__',studio.token).encode(),'text/html; charset=utf-8')
                if u.path=='/api/list':
                    with studio.guard:return self.send_data(studio.snapshot())
                if u.path in ('/image','/thumb','/original'):
                    data,typ=studio.image(q['key'][0],u.path[1:]);return self.send_data(data,typ)
                if u.path=='/export':
                    p=art.STAGING/'review.csv';return self.send_data(p.read_bytes() if p.exists() else ','.join(FIELDS).encode(),'text/csv; charset=utf-8')
                self.send_data({'error':'Not found'},status=404)
            except (ValueError,KeyError,OSError) as exc:self.send_data({'error':str(exc)},status=400)
        def do_POST(self):
            try:
                if not self.allowed() or self.headers.get('X-Studio-Token')!=studio.token or self.headers.get('Origin') not in (f'http://127.0.0.1:{port}',f'http://localhost:{port}'):
                    return self.send_data({'error':'Invalid origin or token'},status=403)
                n=int(self.headers.get('Content-Length','0'))
                if not 0<=n<=1000000:raise ValueError('Request too large')
                data=json.loads(self.rfile.read(n) or b'{}')
                with studio.guard:
                    if self.path=='/api/save':return self.send_data(studio.save(data['changes']))
                    if self.path=='/api/refresh':return self.send_data(studio.refresh())
                    if self.path=='/api/import':return self.send_data(studio.import_assets())
                self.send_data({'error':'Not found'},status=404)
            except Exception as exc:self.send_data({'error':str(exc)},status=400)
    return Handler


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command');s=sub.add_parser('serve');s.add_argument('--port',type=int,default=8010)
    r=sub.add_parser('regenerate');r.add_argument('--key',action='append');r.add_argument('--budget-usd',type=float,default=3);r.add_argument('--workers',type=int,default=8);r.add_argument('--inspection-workers',type=int,default=4);r.add_argument('--execute',action='store_true')
    args=p.parse_args()
    if args.command=='regenerate':regenerate(args);return
    port=getattr(args,'port',8010);studio=Studio();studio.refresh();server=ThreadingHTTPServer(('127.0.0.1',port),handler(studio,port))
    print(f'Artwork Studio: http://127.0.0.1:{port}/ — local only. Ctrl+C to stop.',flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()

if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,OSError) as exc:raise SystemExit('Stopped: '+str(exc))
