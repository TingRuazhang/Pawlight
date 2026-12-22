"""A three-act Christmas lighting performance, with two elevated galleries,
the walk through the arches and the final low camera on the main drive.
Uses the actual garden geometry mattes and orbital particle paths.
The composited shots are sampled at the 60 Hz frame clock, never retimed.
"""
import argparse,json,math,sys,subprocess as sp,time
from pathlib import Path
import numpy as np
from PIL import Image
import cv2 as cv
from winter_score import P,W,WEB,D,TITLES,FULL,FPS,length,timeline,write,beat
from winter_gl import Laboratory,Sparks,smooth
from winter_lights import Garden
from winter_footage import Weather,plate,read,fetch
from winter_edit import encoder,verify,world,contact,PROOF
N=length('lights')
SHOTS=timeline('lights')
HINT='lights'
TEMPO=132/3600
RIG={
    'court':('amber','blue','polar','rose'),
    'choir':('amber','polar','rose'),
    'avenue':('amber','rose'),
    'crown':('amber','polar','rose'),
    'colonnade':('amber','polar','rose')
}
def context(view):return W/('court' if view=='court' else 'parade/'+view)
def flight(i,view):
    b=i*TEMPO
    if view=='court':return [b,120,420,1.034]
    if view=='choir' and b<57.9:return [b,177,422,1.573]
    return [-1,0,0,0]
class Dancers(Sparks):
    def __init__(self):
        folder=W/'fx';folder.mkdir(exist_ok=True)
        guide=folder/'flight.json';data=folder/'flotilla.bin'
        coords=[flight(f,cut.name.removeprefix('light_')) for f,(_,cut,i) in enumerate(world(SHOTS))]
        guide.write_text(json.dumps(coords,separators=(',',':')),encoding='utf8')
        sp.run(['node',P/'src/drone_stream.cjs',guide,data],check=True)
        self.unpack(data,N)
class Director:
    def __init__(self):
        self.lab=Laboratory(plate('clear'),HINT)
        self.weather=Weather(HINT)
        self.sparks=Sparks(SHOTS[-1]);self.drone=Dancers();self.gardens={}
        self.roof={};self.points={}
    def setup(self,key):
        if key in self.gardens:return
        folder=context(key)
        for plate_name in (*RIG[key],'xyz'):
            f=folder/(plate_name+'.png')
            assert f.is_file() and f.stat().st_size>50000,plate_name
        self.gardens[key]=Garden(folder,self.lab.ctx,rig=RIG[key]);assert self.gardens[key].shape==(1080,1920,3)
        layer=read(folder/'xyz.png',cv.IMREAD_UNCHANGED)
        assert layer.shape[:2]==(1080,1920) and layer.dtype==np.uint16
        mask=np.uint8((layer[:,:,1]>64900)&(layer[:,:,0]>42597))*255
        self.roof[key]=cv.GaussianBlur(mask,(7,7),1.1)
        self.points[key]=np.asarray(json.loads((folder/'party.json').read_text(encoding='utf-8-sig'))['spark'])
    def sky(self,key,particles):
        if not len(particles):return particles
        x,y=np.int32(np.rint(particles[:,:2])).T
        visible=(x>=0)&(y>=0)&(x<1920)&(y<1080)
        x,y=x[visible],y[visible]
        intensity=self.roof[key][y,x]
        parts=particles[visible].copy()
        parts[:,3:6]*=intensity[:,None]/255.
        return parts[intensity>0]
    def lamps(self,key,t):
        a=self.points[key][::2]
        x,y=a[:,:2].T
        i=np.arange(len(a))
        amp=(.5+.5*np.sin(t*(3.46+.177*(i%7))+.67*a[:,4]+i*5.442))**19
        amp*=.76+.18*np.sin(t*5.779+.461*a[:,3])
        out=np.column_stack([x,y,5.64+amp*31.7,amp,amp*.819,amp*.462,2.+i*.0,1.11+i*.0]).astype('f4')
        return out[(amp>.02)&(x>0)&(x<1920)&(y>0)&(y<1080)]
    def bounce(self,i):
        # Integrated luminous areas of the actual shells on each side.
        # Four frames of vapour scatter broaden only the instantaneous peak.
        sumL=np.zeros((2,3))
        for lag,weight in enumerate([.42,.256,.163,.098,.063]):
            _,_,bits=self.sparks.frame(max(0,i-lag))
            a=bits[:,2:3]
            energy=bits[:,3:6]*np.minimum(189.,a)**1.729
            left=np.clip((1435.-bits[:,:1])/950.,0,1)
            for j,g in enumerate((left,1.-left)):
                sumL[j]+=weight*np.sum(energy*g,axis=0)
        return .189*(1.-np.exp(-sumL/76412.))
    def at(self,f,k,i,lettering=True):
        t=f/FPS;b=f*TEMPO
        pulse=math.exp(-5.41*((b+.002)%1))
        energy=self.weather.energy(FULL-N+f)
        if k.name=='arrival':
            plate0=fetch(k,i)
            night,particles=self.weather.effect(k,i,f)
        else:
            night=0.;key=k.name.removeprefix('light_')
            self.setup(key);director=self.gardens[key]
            cue=(b-4)*1.34 if b<12 else b
            cue=min(64.,max(0.,cue))
            flash=self.bounce(i) if k.kind=='festival' else None
            plate0=director.frame(t+11.312,cue,pulse=pulse,flash=flash)
            parts=self.lamps(key,t)
            _,_,strands=self.drone.frame(f)
            particles=[parts]
            if len(strands):
                pearls=self.sky(key,strands)
                pearls[:,3:6]*=1.56
                aura=pearls.copy();aura[:,2]*=4.05;aura[:,3:6]*=.175;aura[:,6]=0
                particles.extend([pearls,aura])
            if k.kind=='festival':
                _,_,shells=self.sparks.frame(i)
                particles.append(self.sky(key,shells))
            density=212 if key in ('colonnade','crown') else 315
            particles.append(self.weather.snow(t,density,1.066,.695 if len(strands) or k.kind=='festival' else .856))
        return self.lab.frame(plate0,k,i,f,night,particles,energy,lettering)
def compose(opt):
    director=Director()
    title=TITLES[HINT]
    master=D/(title+'.mp4')
    temp=W/(title+'.working.mp4')
    cuts=list(world(SHOTS));assert len(cuts)==N
    proof=opt.proof or opt.frames
    if not proof:
        for key in RIG:director.setup(key)
        job=encoder(temp,N,title)
    chosen=set(opt.frames or [])
    if opt.proof:
        for f,(j,k,i) in enumerate(cuts):
            if i in (0,k.n//2,k.n-1):chosen.add(f)
        chosen.update([182,271,347,562,719,1012,1311,1498,1599,1714,1753,1818,1895,1978])
    PROOF.mkdir(exist_ok=True,parents=True)
    stills=[];start=time.monotonic()
    try:
        for f,(j,k,i) in enumerate(cuts):
            if proof and f not in chosen:continue
            if (not i or f%240==0) and not proof:print(f,'/',N,k.name,round(time.monotonic()-start,1),flush=True)
            pic=director.at(f,k,i,not opt.posters)
            if proof:
                im=Image.frombytes('RGB',(1920,1080),pic)
                if opt.proof:stills.append((f,k.name,i,im.resize((516,290),Image.Resampling.LANCZOS)))
                elif opt.posters:im.save(PROOF/f'poster_{f:05}.png',compress_level=2)
                else:im.save(PROOF/f'lights_{f:05}.png',compress_level=2)
            else:job.stdin.write(pic)
    finally:
        if not proof:job.stdin.close();err=job.wait();assert not err,err
    if opt.proof:contact(stills,HINT)
    if not proof:
        verify(temp,N)
        temp.replace(master);write(HINT)
    print('Concert complete',len(chosen) if proof else N,'frames',round(time.monotonic()-start,2),'seconds',flush=True)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--proof',action='store_true')
    args.add_argument('--frames',type=int,nargs='+')
    args.add_argument('--posters',action='store_true',help='export only the selected garden views, without captions')
    options=args.parse_args()
    if options.posters and (not options.frames or options.proof):args.error('use --posters with --frames')
    compose(options)
