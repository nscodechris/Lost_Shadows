#!/usr/bin/env python3
"""Create short cinematic films from approved still paintings with local FFmpeg.
No provider/API usage. Movies are silent so the game's music mixer remains in charge.
"""
import argparse, shutil, subprocess, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];ASSETS=ROOT/'game/static/game'
SHOTS={
'chapter-intro': [('cinematic-intro-world.webp','portal.webp'),('cinematic-intro-heroes.webp','scene-crossing.webp'),('cinematic-intro-portal.webp','portal.webp')],
'chapter-ending': [('cinematic-ending-heroes.webp','scene-crossing.webp'),('cinematic-ending-valley.webp','scene-castle-approach.webp','scene-forest.webp'),('cinematic-ending-castle.webp','scene-castle-approach.webp','scene-forest.webp')]
}
def source(names):return next((ASSETS/n for n in names if (ASSETS/n).is_file()),None)
def build(name,seconds,replace=False):
    target=ASSETS/(name+'.mp4')
    if target.exists() and not replace:raise SystemExit(f'{target.name} exists. Use --replace after reviewing.')
    if target.is_symlink():raise SystemExit('Unsafe target')
    shots=[source(a) for a in SHOTS[name]]
    if any(p is None for p in shots):raise SystemExit('Missing source painting.')
    with tempfile.TemporaryDirectory() as d:
        work=Path(d); clips=[]
        for i,path in enumerate(shots):
            clip=work/f'{i}.mp4';clips.append(clip)
            # Scale to a safe 16:9 canvas before gently panning/zooming, never distort.
            filters=f"scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,zoompan=z='min(zoom+0.0007,1.08)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={seconds*24}:s=1280x720:fps=24,fade=t=in:st=0:d=0.35,fade=t=out:st={seconds-.35}:d=0.35"
            subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-i',str(path),'-vf',filters,'-t',str(seconds),'-an','-c:v','libx264','-threads','2','-preset','fast','-crf','22','-pix_fmt','yuv420p',str(clip)],check=True)
        listing=work/'clips.txt';listing.write_text(''.join(f"file '{p.name}'\n" for p in clips))
        movie=work/'movie.mp4'
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','concat','-safe','1','-i',str(listing),'-c','copy','-movflags','+faststart',str(movie)],check=True)
        if target.exists():
            backup=ROOT/'.art_production/chapter-movie-backups';backup.mkdir(parents=True,exist_ok=True);shutil.copy2(target,backup/(target.stem+'-'+str(target.stat().st_mtime_ns)+'.mp4'))
        temp=target.with_suffix('.tmp.mp4');shutil.copy2(movie,temp);temp.replace(target)
        print(target.name, seconds*len(clips),'seconds',target.stat().st_size,'bytes')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--which',choices=['both',*SHOTS],default='both');p.add_argument('--seconds',type=int,default=5);p.add_argument('--replace',action='store_true');p.add_argument('--execute',action='store_true');a=p.parse_args()
    if not 2<=a.seconds<=10:p.error('seconds per shot must be 2–10')
    names=list(SHOTS) if a.which=='both' else [a.which]
    for name in names:
        print(name, [str(source(x)) for x in SHOTS[name]])
    if not a.execute:return
    if not shutil.which('ffmpeg'):raise SystemExit('Install ffmpeg')
    for name in names:build(name,a.seconds,a.replace)
if __name__=='__main__':main()
