#!/usr/bin/env python3
"""Generate candidate effects locally; no API use without --execute and --limit."""
import argparse, json, os, shutil, subprocess, tempfile, time, wave
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'.art_production/chapter-sfx-v4.2.0'
DEST=ROOT/'game/static/game/sfx'
JOBS=json.loads((ROOT/'docs/sfx-v4.2.0.json').read_text())
def valid(p):
    try:
        with wave.open(str(p),'rb') as f:return f.getnframes()>0 and f.getsampwidth()==2
    except (OSError, EOFError, wave.Error):return False
def convert(src,dst):
    temp=dst.with_suffix('.tmp.wav')
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(src),'-vn','-ac','1','-ar','44100','-c:a','pcm_s16le',str(temp)],check=True)
    if not valid(temp):raise RuntimeError('Invalid converted WAV')
    temp.replace(dst)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=['generate','status','import'])
    p.add_argument('--keys',nargs='+',choices=list(JOBS));p.add_argument('--limit',type=int)
    p.add_argument('--execute',action='store_true');p.add_argument('--all-approved',action='store_true')
    a=p.parse_args()
    if a.limit is not None and a.limit<1:p.error('--limit must be positive')
    keys=a.keys or list(JOBS)
    WORK.mkdir(parents=True,exist_ok=True)
    import fcntl
    with (WORK/'.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        run(a,keys)
def run(a,keys):
    if a.command=='status':
        for k in keys:print(k,'candidate ready' if valid(WORK/(k+'.wav')) else 'not ready','uncertain request' if (WORK/(k+'.pending')).exists() else '')
        return
    if a.command=='import':
        if not a.keys and not a.all_approved:raise SystemExit('Listen first, then specify --keys or --all-approved.')
        if a.all_approved and not a.keys:keys=[k for k in keys if valid(WORK/(k+'.wav'))]
        if not keys:raise SystemExit('No candidates selected.')
        for k in keys:
            if not valid(WORK/(k+'.wav')):raise SystemExit('Missing or invalid candidate '+k)
            if (DEST/(k+'.wav')).is_symlink():raise SystemExit('Unsafe destination')
        backup=WORK/'backups'/str(time.time_ns());backup.mkdir(parents=True)
        for k in keys:
            path=DEST/(k+'.wav')
            if path.exists():shutil.copy2(path,backup/path.name)
            temp=path.with_suffix('.tmp.wav');shutil.copy2(WORK/path.name,temp);temp.replace(path)
            print('Imported',path.name)
        return
    plan=[k for k in keys if not valid(WORK/(k+'.wav')) and not (WORK/(k+'.pending')).exists()]
    if a.limit is not None:plan=plan[:a.limit]
    for k in plan:print(k,JOBS[k]['seconds'],'s', 'loop' if JOBS[k]['loop'] else '')
    paid=[k for k in plan if not (WORK/(k+'.mp3')).exists()]
    print(f'{len(paid)} maximum new requests; {sum(JOBS[k]["seconds"] for k in paid):g} seconds requested.')
    for k in keys:
        if (WORK/(k+'.pending')).exists(): print(k,'UNCERTAIN: inspect provider usage and local response before manually clearing pending marker.')
    if not a.execute:return
    if a.limit is None:raise SystemExit('Use --limit to bound paid requests.')
    if not shutil.which('ffmpeg'):raise SystemExit('Install ffmpeg first.')
    from dotenv import load_dotenv
    import requests
    load_dotenv(ROOT/'.env',override=False)
    token=os.environ.get('ELEVENLABS_API_KEY')
    if paid and not token:raise SystemExit('Missing ELEVENLABS_API_KEY')
    for k in plan:
        mp3=WORK/(k+'.mp3');pending=WORK/(k+'.pending')
        if not mp3.exists():
            pending.write_text(str(time.time()))
            j=JOBS[k]
            try:
                response=requests.post('https://api.elevenlabs.io/v1/sound-generation',
                    params={'output_format':'mp3_44100_128'},headers={'xi-api-key':token},
                    json={'text':j['prompt'],'duration_seconds':j['seconds'],'loop':j['loop'],
                    'prompt_influence':.4,'model_id':'eleven_text_to_sound_v3'},timeout=(15,180))
                if response.status_code!=200:raise RuntimeError('HTTP '+str(response.status_code))
                if 'audio' not in response.headers.get('Content-Type','').lower() or len(response.content)<100:raise RuntimeError('Unexpected response')
                temp=mp3.with_suffix('.tmp');temp.write_bytes(response.content);temp.replace(mp3)
                pending.unlink()
            except Exception as e:
                print(k, type(e).__name__, 'request may have been billed; no retry.')
                continue
        try:convert(mp3,WORK/(k+'.wav'));print('Ready',k)
        except (OSError,subprocess.CalledProcessError,RuntimeError) as e:print(k,'conversion failed; raw MP3 preserved')
    print('Listen to WAV candidates in',WORK,'before import.')
if __name__=='__main__':main()
