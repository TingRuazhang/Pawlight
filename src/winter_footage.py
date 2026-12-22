"""Loading a single camera exposure, adding snow, optical particles and props.
Proofs are allowed only for still review. They are never substituted into an export.
"""
import cv2 as cv
import json
from pathlib import Path
import numpy as np
from math import sin,cos,exp,pi,tau
from functools import lru_cache
from winter_score import W,WEB,P,Cut
from winter_gl import Sparks,smooth,sat
cv.setNumThreads(1)
def read(path,mode=cv.IMREAD_COLOR):
    if not path.is_file():raise FileNotFoundError(path)
    im=cv.imdecode(np.fromfile(path,dtype='uint8'),mode)
    if im is None:raise ValueError(path)
    return im
@lru_cache(maxsize=12)
def plate(name):return read(W/'plates'/(name+'.png'))
def clipfolder(name):
    """返回指定镜头原始 PNG 序列目录；相册镜头优先使用 60fps 双向光流提速版 album_fast。"""
    if name.startswith('gift') or name in ('arrival','fireworks','hearth'):return W/name
    if name=='album' and (W/'extra'/'album_fast').is_dir():return W/'extra'/'album_fast'
    return W/'extra'/name
def negative(cut,i):
    fidx=cut.frame(i)
    # opening 原始 3D 序列为 0000~0198.png，延长后的清晰双页全景停留段均基于第 198 帧原图做细腻光学呼吸微推
    if cut.name=='opening' and fidx>198:
        fidx=198
    return clipfolder(cut.name)/('%04d.png'%fidx)
def proof(cut,i):
    k=cut.name;t=cut.frame(i)
    p=W/'proof';g=W/'proof2'
    if k=='illumination':return W/'court/amber.png'
    if k in ('fair','flight','pavilion','skate','wheel'):return g/('gala_'+k+'.png')
    if k in ('bridge','engine','mail','station'):return p/f'rail_{k}.png'
    if k in ('lake','aurora'):return p/('mirrormere'+('_travel' if k=='aurora' else '')+'.png')
    loc={'orb':'orb3','album':'look2','signed':'letterproof','opening':'letterproof'}.get(k,'looks')
    if k in ('crown','hush','home','sleepy','timetable'):loc='inspect'
    choices=list((W/loc/k).glob('*.png'))
    if not choices:raise ValueError((k,loc))
    return min(choices,key=lambda p:abs(t-int(p.stem)))
def verify_media(film):
    failures=[]
    for cut in film:
        if cut.name=='bells':continue
        n=0
        for i in range(cut.n):
            src=negative(cut,i)
            if not src.is_file() or src.stat().st_size<10000:n+=1
        if n:failures.append((cut.name,n))
        if cut.name in ('engine','bridge','mail') and not (W/'extra'/f'{cut.name}.json').is_file():failures.append((cut.name,'stack'))
    if failures:raise FileNotFoundError(str(failures))
@lru_cache(maxsize=1)
def rig():
    data=json.loads((WEB/'chimes.js').read_text(encoding='utf-8-sig').split('=',1)[1].strip().rstrip(';'))
    rot=[read(W/'plates'/f'bell_arc/{j:02}.png',cv.IMREAD_UNCHANGED)[58:340].copy() for j in range(19)]
    return data,rot
def angles(i):
    # Successive impacts impart angular velocity. A damped pendulum keeps
    # swinging between the notes instead of snapping to its neutral pose.
    beat=60*60/132
    ans=[0.]*8
    for j,k in enumerate([2,4,5,7,5,4,2,1,0,2,3,4,7,6,5]):
        dt=(i-j*beat*.5)/60
        if dt<0:break
        ans[k]+=(-1 if k%2 else 1)*8.71*sin(dt*10.21)*exp(-1.57*dt)
    return ans
def carillon(i):
    ctl,rot=rig();y=ctl['origin'];h=282
    out=plate('belfry').copy()
    base=out[y:y+h].astype(np.float32)
    color=np.zeros_like(base)
    mask=np.zeros((h,1920,1),np.float32)
    for k,a in enumerate(angles(i)):
        m=np.clip(a+9,0,18);r=m-int(m)
        for frame,strength in [(int(m),1.-r),(min(18,int(m)+1),r)]:
            if strength<.001:continue
            l,b=ctl['cuts'][frame][k:k+2]
            part=rot[frame][:,l:b]
            alpha=part[:,:,3:].astype('float32')*(strength/255.)
            color[:,l:b]+=part[:,:,:3]*alpha
            mask[:,l:b]+=alpha
    out[y:y+h]=np.clip(color+base*(1.-mask)+.5,0,255).astype('uint8')
    return out
def fetch(cut,idx,permit_proof=False):
    key=cut.name
    if key=='bells':return carillon(idx)
    path=negative(cut,idx)
    if permit_proof and not path.is_file():
        return cv.resize(read(proof(cut,idx)),(1920,1080),interpolation=cv.INTER_CUBIC)
    im=read(path)
    if key=='opening' and cut.frame(idx)>198:
        # 双页祝福信全景停留段：基于 1080p 超清原图做极微柔 2.2% 慢推进（不裁字、保持刀锋锐度）
        # 并给左右桌面蜡烛与星灯边缘叠加自然暖烛呼吸微动，既清晰耐读又保证 0 冻结帧
        hold_total=max(1,cut.frame(cut.n-1)-198)
        hold_i=cut.frame(idx)-198
        u=min(1.0,hold_i/hold_total)
        ease=0.5-0.5*cos(pi*u)
        scale=1.0+0.022*ease
        M=cv.getRotationMatrix2D((960.0,540.0),0.0,scale)
        im=cv.warpAffine(im,M,(1920,1080),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
        # 仅在画面左右两侧暖烛/星灯外框施加极轻暖光呼吸，完全不干扰中间双页信纸文字对比度
        t_sec=hold_i/60.0
        flicker=0.032*sin(2.0*pi*0.62*t_sec)+0.016*sin(2.0*pi*1.37*t_sec+1.1)
        x_norm=np.linspace(-1.0,1.0,1920,dtype=np.float32)
        edge_mask=np.clip((np.abs(x_norm)-0.76)/0.24,0.0,1.0)**1.6
        gain=1.0+flicker*edge_mask[None,:,None]*np.array([0.55,0.85,1.15],dtype=np.float32)
        im=np.clip(im.astype(np.float32)*gain,0,255).astype(np.uint8)
    if key=='aurora' and cut.kind=='depart' and idx<4:
        # Two independently sampled Cycles shots share the same starting
        # pose. Cross their grain over the first four moving exposures.
        # The water in both plates continues advancing on every frame.
        old=read(clipfolder('lake')/('%04d.png'%idx))
        w=idx*.25
        im=cv.addWeighted(old,1.-w,im,w,0)
    if key in ['roll0','roll1']:
        n=int(key[-1]);x,y=[(360,414),(634,18)][n]
        out=plate('yard'+str(n)).copy();h,w=im.shape[:2];out[y:y+h,x:x+w]=im
        im=out
    if im.shape!=(1080,1920,3):raise ValueError((key,path,im.shape))
    return im

class Weather:
    def __init__(self,which,preview=False):
        self.which=which;self.preview=preview;self.show=None
        rng=np.random.default_rng(864)
        self.flakes=rng.random((531,7))
        self.ash=rng.random((209,6))
        self.puffs=rng.random((162,6))
        self.hits=rng.random((344,6))
        self.stack={}
        a=np.load(P/'audio/rhythm.npz')
        self.pulse=np.clip(a['on']*.23+a['p'][1,:len(a['on'])]*.16,0,1.27)
        self.stops=a['T']
        self.cup=np.array([.96,.965,1])
    def energy(self,f):
        t=f/60
        return float(np.interp(t,self.stops,self.pulse))
    def snow(self,t,n,swirl=1.,strength=1.):
        # A wind field moving with depth. Nearer particles have a larger
        # circle of confusion and a larger velocity in screen space.
        if n<1:return []
        x,y,h,d,a,b,z=self.flakes[:n].T
        r=d**1.53
        speed=38.+r*134
        u=swirl*((2*b-1)*15+speed*.116)
        X=(x*2038+t*u+31*np.sin(h*tau+t*.55)+np.sin(z*12.+t*.67)*15*r)%2038-59
        Y=(y*1240+t*speed+13*np.sin(t*.62+z*tau))%1240-80
        size=1.408+5.23*r+np.maximum(0,(r-.82)*6)**2*22.2
        lum=(.31+.46*a)*(.86+.14*np.sin(t*2.7+h*tau))*strength
        lum*=np.clip(1.-(r-.817)*4.54,.192,1.)
        return np.column_stack((X,Y,size,lum,lum*.991,lum*.944,np.where(r>.89,4.,3.),1.124+.114*a)).astype('f4')
    def golden(self,t,n,amount=1.0,offset=False):
        x,y,h,z,s,d=self.ash[:n].T
        X=((x*2130+47*np.sin(t*.54+z*13)+15*t)%2054)-67
        Y=(y*1186-t*(4+16*s)+14*np.cos(t*.581+x*21))%1186-53
        v=(.25+.75*np.sin(t*.546+d*6)**4)*(.16+.27*z)*amount
        if offset:v*=np.clip((X-362)/128.,0,1)
        return np.column_stack((X,Y,2.+s**4*10.,v,v*.78,v*.422,s*0+0.0,1.+s*.05)).astype('f4')
    def steam(self,vent,time,scale=1,opacity=1,rail=False):
        # Sample the original moving chimney at the time each puff left it.
        noise=self.puffs[:94 if rail else 68]
        z=noise[:,0];h=noise[:,3];period=1.92 if rail else 2.162
        age=(noise[:,2]*period+time)%period
        u=age/period;phase=(time-age)*2.851+noise[:,1]*1.05
        base=np.asarray(vent)
        if base.ndim==2:
            index=np.clip(np.round((time-age)*60),0,len(base)-1).astype(int)
            X,Y=base[index,:2].T
            X=X+u*94
        else:X,Y=vent
        drift=(11+27*u)*np.sin(phase+u*4.86)+47*u*(h-.52)+8*np.cos(u*6+phase)
        X=X+scale*(drift+(z-.5)*24*(1.+u))
        Y=Y-scale*(u*(297 if rail else 154)+11*np.sin(u*2.57+phase))
        D=(39+u*(163 if rail else 76)+h*24)*scale
        v=(1-u)**1.39*(.48+.38*noise[:,5])*(.44+np.minimum(u*7,.56))*opacity*(.127 if rail else .066)
        return np.column_stack((X,Y,D,v*.986,v*.981,v,.0*v+5.,.955+.36*h)).astype('f4')
    def dust(self,x,y,t,n,kind=0):
        a,b,d,z,g,h=self.hits[:n].T
        u=t-a*.19
        life=sat(1-t/1.147)*np.clip(u*34,0,1)
        X=x+(2*b-1)*(64+d*257*u+157*u)
        Y=y-u*(184+449*z)+752*u**2
        br=(.42+.45*g)*life
        return np.column_stack((X,Y,3.8+9*g,br,br*.956,br*(.73 if kind else 1),br*0+3.,1.+.32*h)).astype('f4')
    def spin(self,t):
        out=[]
        # A single five-point star traced above the real 3-D aurora.
        path=[[950,45],[1001,140],[1115,155],[1030,229],[1052,330],[950,276],[852,330],[872,227],[792,155],[901,143]]
        for k,(x,y) in enumerate(path):
            q=t-.468-k*60/132
            a=smooth(0,.27,q)*(1.-smooth(7.84,9.17,t))
            if a<.001:continue
            size=1.+.217*sin(3.2*t+1.151*k)
            out.append((x,y,104*size,a*.425,a*.27,a*.124,0,1.))
            out.append((x,y,38*size,a*1.35,a*1.23,a*.94,2,1.23))
            out.append((x,y,9,a,a*.983,a*.814,1,1.))
            x1,y1=path[(k+1)%10]
            duration=smooth(.082,.478,q)
            for u in np.linspace(0,duration,max(1,int(48*duration))):
                out.append((x+(x1-x)*u,y+(y1-y)*u,4.14,.582*a,.456*a,.283*a,1,1.))
        for start,xu,yu,speed in [(1.26,1612,29,270),(5.31,848,21,-232),(6.328,1713,30,411),(6.84,1336,46,242),(7.13,697,17,173)]:
            age=t-start
            if age<0 or age>2.5:continue
            for j in range(76):
                u=age-j*.0061
                if u<0:break
                k=(1-j/76)
                A=k*k*smooth(0,.18,u)*(1.-smooth(.82,1.57,u))
                out.append((xu-speed*u,yu+119*u+8*u*u,6.83*k,.84*A,.89*A,A,1,1.03))
                if j==0:out.append((xu-speed*u,yu+119*u+8*u*u,41,1.02*A,1.1*A,1.24*A,0,1))
        return np.asarray(out,dtype='f4')
    def effect(self,cut,i,frame):
        t=frame/60.;s=i/60.;k=cut.name;local=cut.frame(i)/60
        parts=[];night=0.
        wintry=['engine','mail','bridge','flight','skate','wheel','pavilion','fair','illumination','roll0','roll1','cap','robin','aurora','lake','fireworks']
        if k in wintry:
            qty=378 if k in ('flight','bridge','fair','skate','illumination') else 108 if k in ('robin','aurora','lake','fireworks') else 226
            parts.append(self.snow(t,qty,1.,.51 if k in ('fireworks','aurora','lake') else .822))
        if k=='illumination':
            if k not in self.stack:
                self.stack[k]=np.asarray(json.loads((W/'court/party.json').read_text())['spark'])[::3,:2]
                self.stack['herd']=Sparks(Cut(k,258,0,'herd'))
                mask=read(W/'court/xyz.png',cv.IMREAD_UNCHANGED)
                self.stack['sky']=cv.GaussianBlur(np.uint8((mask[:,:,1]>64900)&(mask[:,:,0]>42597))*255,(7,7),1.1)
            pts=self.stack[k];j=np.arange(len(pts))
            intensity=(.5+.5*np.sin(91.176*j+(2.317+.152*(j%11))*t))**22
            intensity*=.62*smooth(.52,1.67,local)
            parts.append(np.column_stack((pts,8.31+intensity*31.7,intensity*1.22,intensity,intensity*.712,j*0+2.,j*0+1.17)).astype('f4'))
            _,_,strand=self.stack['herd'].frame(cut.frame(i))
            if len(strand):
                points=strand.copy()
                x,y=np.int32(np.rint(points[:,:2])).T
                points[:,3:6]*=(self.stack['sky'][np.clip(y,0,1079),np.clip(x,0,1919)]/255.*1.56)[:,None]
                g=points.copy();g[:,2]*=4.05;g[:,3:6]*=.175;g[:,6]=0
                parts.extend([points,g])
        if k in ('engine','mail','bridge'):
            if k not in self.stack:
                src=W/'extra'/(k+'.json')
                self.stack[k]=np.asarray(json.loads(src.read_text())) if src.exists() else ([[0,0]] if self.preview else None)
            if self.stack[k] is None:raise ValueError('Missing vent positions')
            if len(self.stack[k])>1:
                parts.append(self.steam(self.stack[k],local,dict(engine=1.4,bridge=.675,mail=.982)[k],.959,True))
        if k=='arrival':
            fall=1-smooth(8.7,10.44,local)
            parts.append(self.snow(t,417 if local<5.167 else 195,1.176,.794*fall))
            if fall<1:parts.append(self.golden(t,86,.78*(1.-fall)))
        if k in ('roll0','roll1'):
            if k=='roll0':parts.append(self.dust(692+193*s,884,s,101))
            elif s>.72:parts.append(self.dust(944,626,s-.72,82))
        if k in ['bells']:
            snow=self.snow(t,171,.862,.782)
            parts.append(snow[(snow[:,0]>146)&(snow[:,0]<1758)&(snow[:,1]>243)&(snow[:,1]<782)])
        if k=='fireworks':
            if self.show is None:self.show=Sparks(cut)
            night,age,stars=self.show.frame(i);parts.append(stars)
        if k=='lake':parts.append(self.spin(s))
        if k.startswith('gift') or k in ('hush','home','ribbon','fable','crown','lockets','sleepy','timetable'):
            grain=self.golden(t,69,.361,k=='sleepy')
            if k=='gift0':grain=grain[(grain[:,0]<502)|(grain[:,0]>1418)]
            parts.append(grain)
        if k=='bells':
            # A small, warm star glint travels across the bell row.  This is
            # rendered into the source frames, so it remains aligned with the
            # swinging bells after the edit is assembled.
            locs=((243.,388.),(448.,416.),(653.,438.),(858.,449.),
                  (1062.,449.),(1267.,438.),(1472.,416.),(1677.,388.))
            for j,(x,y) in enumerate(locs):
                pulse=(.5+.5*sin(2*pi*local/.72+j*.88))**6
                if pulse<.002:continue
                parts.extend([
                    np.array([[x,y,34.,1.02*pulse,.86*pulse,.48*pulse,0.,1.]],dtype='f4'),
                    np.array([[x,y,10.,1.18*pulse,1.02*pulse,.74*pulse,2.,1.18]],dtype='f4'),
                ])
        if k in ('icing','cocoa','windows'):
            if k not in self.stack:
                src=W/'extra'/('cup_'+k+'.json')
                if src.exists():self.stack[k]=np.asarray(json.loads(src.read_text()))
                elif not self.preview:raise ValueError('Missing cup projection '+k)
            if k in self.stack:
                x,y,top_x,top_y=self.stack[k][cut.frame(i)]
                if -180<x<2100 and 0<y<1360:
                    size=np.clip((y-top_y)/175.,.67,1.82)
                    vapour=self.steam((x,y),t,size,.792 if k=='cocoa' else .665)
                    vapour[:,0]+=(y-vapour[:,1])*(top_x-x)/max(1,y-top_y)
                    parts.append(vapour)
        return night,parts

