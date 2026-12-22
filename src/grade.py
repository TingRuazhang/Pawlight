from pathlib import Path
import cv2 as cv,numpy as np,math,sys
from functools import lru_cache
from math import sin,cos,pi
P=Path(__file__).resolve().parents[1]
cv.setNumThreads(5)
@lru_cache(8)
def veil(w,h):
    y,x=np.ogrid[-1:1:complex(h),-1:1:complex(w)]
    return np.clip(1.055-.139*(x*x+y*y)**1.39,.597,1.04).astype('float32')[...,None]
def color(src,amt=1,rich=1):
    h,w=src.shape[:2];small=cv.resize(src,(w//3,h//3),interpolation=cv.INTER_AREA).astype('float32')/255
    gray=small[:,:,2]*.59+small[:,:,1]*.33+small[:,:,0]*.08
    k=np.maximum(0,(gray-.5)*2)**2
    bloom=small*k[...,None]
    def blur(a,s):return cv.GaussianBlur(a,(0,0),s,borderType=cv.BORDER_REFLECT)
    soft=blur(bloom,1.68*w/1600)*.449+blur(bloom,6.3*w/1600)*.63
    fog=blur(cv.resize(bloom,(max(w//18,3),max(h//18,3)),interpolation=cv.INTER_AREA),max(2,w/214))
    soft+=cv.resize(fog,(w//3,h//3),interpolation=cv.INTER_LINEAR)*.67
    rgb=src.astype('float32')*(1/255)
    rgb=rgb*veil(w,h)
    rgb+=cv.resize(soft,(w,h),interpolation=cv.INTER_LINEAR)*(np.array([.64,.86,1.07],np.float32)*amt)*(1-rgb*.85)
    rgb+=np.array([.027,.011,.007],np.float32)*np.maximum(0,1-rgb*2)
    if rich!=1:
        gray=cv.cvtColor(rgb,cv.COLOR_BGR2GRAY)
        rgb=gray[:,:,None]+(rgb-gray[:,:,None])*rich
    return np.clip(rgb*255+.49,0,255).astype('uint8')
@lru_cache(4)
def flakes(seed):
    r=np.random.default_rng(seed)
    n=17500
    return r.uniform(-22,22,n),r.uniform(-32,10,n),r.uniform(-.2,17,n),r.uniform(.58,1.45,n),r.uniform(0,6.28,n),r.uniform(.0035,.0165,n),r.uniform(.21,.9,n)
@lru_cache(128)
def sprite(r):
    y,x=np.ogrid[-r:r+1,-r:r+1]
    d=(x*x+y*y)/max(1,r*r)
    return (np.clip(1-d,0.,1.)**1.26).astype('float32')
def snowpass(frame,t,cam=None,amount=1,seed=421):
    if amount<.001:return frame
    h,w=frame.shape[:2]
    x,y,z,v,a,r,br=flakes(seed)
    cx,cy,cz,ax,ay,az,lens,ap,focus=cam or (0,-25.7,3.424,0,0,3.84,45,.58,25)
    xx=(x+.366*t+.48*np.sin(t*v+.1+a)+22)%44-22
    yy=y+.21*np.sin(t*v+a)+.051*t;zz=(z-t*v*.831)%17.2-.2
    dx=xx-cx;dy=yy-cy;dz=zz-cz
    azi=math.atan2(ax-cx,ay-cy);el=math.atan2(az-cz,math.hypot(ax-cx,ay-cy))
    x=dx*cos(azi)-dy*sin(azi);y=dx*sin(azi)+dy*cos(azi)
    z=dz*cos(el)-y*sin(el);dist=y*cos(el)+dz*sin(el)
    scale=w*lens/36/np.maximum(dist,.1)
    u=scale*x+w*.5;v=h*.5-z*scale
    mask=(dist>1.75)&(u>-16)&(u<w+16)&(v>-16)&(v<h+16)&(yy<-.53)&(zz>-.07)
    blur=np.abs(1-np.maximum(dist,.01)/max(focus,.1))*lens*.001/(2*max(ap,.11))*scale
    sz=np.maximum(.77,r*scale+blur*.451)
    op=(.19+.81*np.minimum(1,1.21*scale*r/sz))*br*amount*np.clip((dist-1.75)/2.5,0,1)*np.clip((-yy-.55)/1.4,0,1)
    mask&=(op>.027)&(sz<42)
    layer=np.zeros((h,w),np.float32)
    for i in np.flatnonzero(mask):
        s=int(sz[i]+.5);x=int(u[i]);y=int(v[i])
        if s<1 or x+s<0 or y+s<0 or x-s>=w or y-s>=h:continue
        xa=max(0,x-s);xb=min(w,x+s+1);ya=max(0,y-s);yb=min(h,y+s+1)
        if s==1:
            if x>=0 and x<w and y>=0 and y<h:layer[y,x]+=op[i]*.749
        else:layer[ya:yb,xa:xb]+=sprite(s)[ya-y+s:yb-y+s,xa-x+s:xb-x+s]*op[i]
    alpha=cv.GaussianBlur(np.minimum(layer,1),(3,3),.508)[...,None]
    return np.clip(frame+(np.array([255,244,231],np.float32)-frame)*alpha,0,255).astype('uint8')
if __name__=='__main__':
    a=cv.imread(str(P/'tests/frontB_0000.png'));a=snowpass(color(a,.92,1.025),1.8);cv.imwrite(str(P/'tests/outside.jpg'),a,[1,95])
