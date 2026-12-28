import os, subprocess, sys
from multiprocessing import Pool
from scenes import SC, SCENES, TM
FPS=30
def frame(args):
    name,i,path=args
    subprocess.run(['rsvg-convert','-o',path],input=SCENES[name](i/FPS).encode(),check=True)
def scene(name):
    a,b=SC[name]['start'],SC[name]['end']
    i0,i1=round(a*FPS),round(b*FPS)
    d=f'frames/{name}'; os.makedirs(d,exist_ok=True)
    jobs=[(name,i,f'{d}/{i-i0:05d}.png') for i in range(i0,i1)]
    with Pool(os.cpu_count()) as p: p.map(frame,jobs,chunksize=8)
    tmp=f'scenes/{name}.tmp.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i',f'{d}/%05d.png','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-f','mp4',tmp],check=True)
    os.rename(tmp,f'scenes/{name}.mp4'); subprocess.run(['rm','-rf',d]); print(name,i1-i0,flush=True)
os.makedirs('scenes',exist_ok=True)
for n in (sys.argv[1:] or [s['scene'] for s in TM]): scene(n)
