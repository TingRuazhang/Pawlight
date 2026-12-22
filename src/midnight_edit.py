"""Zero-hour short. Start at 23:59:45, frame 900 is midnight.
Use --proof for composition or --frames 300 651 900 for final-size stills."""
from pathlib import Path
import math,sys,subprocess as sp,argparse,time
import numpy as np
from PIL import Image
from winter_score import P,W,WEB,D,write,FULL,TITLES,length,timeline
from winter_footage import Weather,fetch,plate,read,negative,verify_media
from winter_gl import Laboratory,Sparks
from winter_concert import Director
from winter_edit import encoder,verify,world,contact,PROOF

NAME='midnight';N=length(NAME);FILM=timeline(NAME);EVENT=900
assert N==2047 and sum(c.n for c in FILM[:3])==EVENT
class Orchestra(Sparks):
    def __init__(self):
        folder=W/'fx';folder.mkdir(exist_ok=True)
        dst=folder/'first_fireworks.bin'
        score=P/'src/midnight_score.cjs'
        if not dst.is_file() or dst.stat().st_mtime<max(score.stat().st_mtime,(WEB/'finale.js').stat().st_mtime):
            buf=dst.with_suffix('.next')
            sp.run(['node',score,str(N-EVENT),buf],check=True)
            buf.replace(dst)
        self.unpack(dst,N-EVENT)

class Midnight(Director):
    def __init__(self):
        self.lab=Laboratory(plate('clear'),NAME)
        self.weather=Weather(NAME)
        self.sparks=Orchestra()
        self.gardens={};self.roof={};self.points={}
    def picture(self,f,k,i,proof=False,clean=False):
        energy=self.weather.energy(FULL-N+f)
        if f<EVENT:
            substitute=k.name=='chimes' and not negative(k,i).exists()
            if substitute and proof:
                number=min([0,155,360,599],key=lambda j:abs(j-i))
                src=read(W/'clock_take_b/chimes'/f'{number:04d}.png')
            else:src=fetch(k,i)
            night,particles=self.weather.effect(k,i,f)
        else:
            night=0.;key=k.name.removeprefix('light_');n=f-EVENT
            self.setup(key)
            t=n/60;b=n*132/3600
            pulse=math.exp(-5.41*((b+.002)%1))
            # The first peal reaches the bay windows and the snow. The
            # colour changes sweep across real façades, not the view plane.
            e=11.6+b*1.234
            src=self.gardens[key].frame(t+38.674,e,pulse=pulse,flash=self.bounce(n))
            _,_,bits=self.sparks.frame(n)
            shells=self.sky(key,bits)
            # The small grains need a little more exposure than the
            # foreground bulbs. Keep the wide flash itself below white.
            if len(shells):
                grain=(shells[:,2]<13.)
                shells[grain,2]*=1.125
                shells[grain,3:6]*=1.187
                shells[~grain,3:6]*=1.032
            particles=[self.lamps(key,t+4.18),shells,self.weather.snow(t+12.417,183,.876,.71)]
        return self.lab.frame(src,k,i,f,night,particles,energy,not clean)

def compose(options):
    proof=options.proof;stills=options.frames
    if not proof and not stills:verify_media(FILM[:3])
    now=Midnight()
    title=TITLES[NAME];tmp=W/(title+'.working.mp4')
    times=set(stills or [])
    if proof:times.update([0,52,122,136,188,270,300,355,358,360,363,366,455,660,899,900,923,959,985,1034,
                           1080,1130,1192,1245,1352,1443,1499,1500,1536,1577,1620,1689,1690,1748,
                           1791,1821,1842,1912,1948,1977,2018,N-1])
    if not times:job=encoder(tmp,N,title)
    start=time.monotonic();cards=[]
    PROOF.mkdir(parents=True,exist_ok=True)
    try:
        for f,(j,k,i) in enumerate(world(FILM)):
            if times and f not in times:continue
            if (not i or f%240==0) and not times:print(f,'/',N,k.name,round(time.monotonic()-start,1),flush=True)
            rgb=now.picture(f,k,i,proof,options.clean)
            if times:
                im=Image.frombytes('RGB',(1920,1080),rgb)
                if proof:
                    key=k.name+(' *proof*' if k.name=='chimes' and not negative(k,i).is_file() else '')
                    cards.append((f,key,i,im.resize((516,290),Image.Resampling.LANCZOS)))
                else:im.save(PROOF/f'{"newyear" if options.clean else NAME}_{f:05d}.png',compress_level=2)
            else:job.stdin.write(rgb)
    finally:
        if not times:
            job.stdin.close();err=job.wait();assert not err,err
    if proof:contact(cards,NAME)
    if not times:
        verify(tmp,N);tmp.replace(D/(title+'.mp4'));write(NAME)
    print('Processed',len(times) or N,round(time.monotonic()-start,1),flush=True)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--proof',action='store_true')
    args.add_argument('--frames',type=int,nargs='+')
    args.add_argument('--clean',action='store_true')
    opt=args.parse_args()
    if opt.clean and not (opt.proof or opt.frames):args.error('The output film must include the audience invitation')
    compose(opt)

