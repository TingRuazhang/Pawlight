"""The gala in the air. Model the motifs as matched beads in small volumes.
Output contains metres in local stage units. Optical projection is at runtime.
"""
from pathlib import Path
import math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from scipy.interpolate import CubicSpline
from winter_paper import P,web,dump
from math import sin,cos,tau,pi,sqrt
N=306
random=np.random.default_rng(20271225)
def path(nodes,hue=0,depth=0,soft=False,density=1):
    a=np.asarray(nodes,float)
    if a.shape[1]==2:a=np.column_stack([a,np.zeros(len(a))+depth])
    length=np.cumsum([0]+list(np.linalg.norm(np.diff(a,axis=0),axis=1)))
    sampling=np.linspace(0,length[-1],max(3,round(length[-1]*density)))
    if soft and len(a)>2:points=CubicSpline(length,a,bc_type='natural')(sampling)
    else:points=np.column_stack([np.interp(sampling,length,p) for p in a.T])
    return np.column_stack([points,np.full(len(sampling),hue)])
def resample(paths,n):
    # Farthest samples along the outlines. Each small decorative accent
    # retains an emitter and the angular spacing cannot collapse into a knot.
    p=np.concatenate(paths)
    pos=p[:,:3].copy();pos[:,2]*=.136
    idx=np.argmax(pos[:,0])
    out=[]
    dist=np.ones(len(p))*np.inf
    for _ in range(n):
        out.append(p[idx])
        d=pos-pos[idx];near=np.sum(d*d,axis=1)
        dist=np.minimum(dist,near)
        idx=np.argmax(dist)
    return np.array(out)
def star(x,y,r,z=0,hue=0,arms=5):
    angles=np.arange(arms*2+1)*pi/arms
    rad=np.where(np.arange(arms*2+1)%2==0,r,r*.44)
    return path(np.column_stack([x+rad*np.sin(angles),y-rad*np.cos(angles)]),hue,z)
def deer():
    # A leaping reindeer with tucked forelegs, antlers, nose and a red collar.
    def line(s,hue=0,z=0,rounding=True):return path(np.reshape(s,(-1,2)),hue,z,rounding)
    parts=[
      line([-85,1,-70,-13,-50,-15,-19,-12,6,-14,22,-23,41,-48,59,-51,67,-42,81,-42,88,-35,81,-29,58,-26,45,-8,34,11,28,18]),
      line([27,18,4,22,-16,20,-42,14,-53,18,-65,30,-86,36,-113,56,-121,53,-94,26,-76,20,-87,9,-85,1]),
      line([-82,-1,-104,-5,-109,-15,-88,-11,-82,-7]),
      line([-49,15,-52,30,-63,43,-71,62,-75,62,-74,43,-69,28],1,-8),
      line([16,21,29,30,53,18,74,16,79,21,83,18,75,7,56,7,32,12]),
      line([32,23,49,33,81,34,93,42,99,40,89,29,64,25,55,18],1,-9),
      line([33,-38,22,-52,35,-52,45,-46],0),
      line([49,-51,42,-62,21,-64,10,-72,9,-80],0,2),
      line([37,-62,28,-72,28,-80],0,1),line([51,-52,55,-63,46,-74,47,-83]),
      line([54,-65,68,-69,75,-82],0,4),
      line([22,-23,30,-16,46,-11],3),line([25,-29,37,-21,48,-17],3),
      line([19,-22,-4,-31,-22,-26,-35,-31],3,-8),
      line([22,-20,1,-21,-17,-19],3,-9),
      line([60,-44,61,-43],1,3),line([87,-38,90,-37,89,-34,86,-35],3,3),
      star(-101,-48,11,5,1,4),star(103,-2,9,3,0,4),
      star(10,55,14,2,1,4)]
    p=resample(parts,N);p[:,:2]*=1.026;p[:,1]+=10
    p[:,2]+=np.sin(.029*p[:,0])*3.8
    return p
def crystal():
    lines=[]
    for i in range(6):
        a=tau*i/6
        def spoke(nodes,hue,z=0):
            return path([(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z) for x,y in nodes],hue)
        lines.append(spoke([(0,0),(0,86)],1))
        lines.append(spoke([(-14.35,25),(0,44),(14.35,25)],2,1))
        lines.append(spoke([(-14.35,44),(0,55),(14.35,44)],1))
        lines.append(spoke([(-15.27,65),(0,77),(15.27,65)],2))
        lines.append(spoke([(-9,69),(0,86),(9,69)],1))
        lines.append(spoke([(-14.3,25),(-12.2,7),(0,0),(12.2,7),(14.3,25)],0))
        lines.append(spoke([(-32.8,43),(-26.6,31),(-21.2,37),(-23.3,48),(-32.8,43)],1))
    return resample(lines,N)
def fir():
    parts=[star(0,-71,15.4,0,0)]
    # Tapered bands wind around a conical fir with a thin ellipsoid of red
    # and gold ornaments. The silhouettes remain legible as the tree turns.
    for j in range(3):
        q=np.linspace(0,tau,193)
        h=4.+j*29.84;r=33.3+13.41*j
        x=r*np.cos(q);z=r*np.sin(q)*.68
        y=h+5.33*np.sin(q)+2.*np.sin(q*7.)
        parts.append(path(np.column_stack([x,y,z]),4))
        for s in (-1,1):
            parts.append(path([(s*r,h,0),(s*(r*.54 if j else .04),h-48,0)],4))
    t=np.linspace(0,1,1015);ph=(t*4.137)*tau+.314;rr=10.14+t*52.7
    parts.append(path(np.column_stack([np.sin(ph)*rr,t*125.-53,np.cos(ph)*rr*.68]),0))
    p=resample(parts,N-22)
    bulbs=[]
    for j in range(22):
        t=(j+.21)/22;rr=12+t*51;a=j*2.39996323
        bulbs.append([sin(a)*rr,t*113.-46,cos(a)*rr*.74,[3,1,3,3,2][j%5]])
    return np.vstack((p,bulbs))
def dedication(text):
    font=ImageFont.truetype('C:/Windows/Fonts/simkai.ttf',450)
    sheets=[]
    for j,ch in enumerate(text):
        im=Image.new('L',(570,570),0)
        d=ImageDraw.Draw(im);d.text((285,272),ch,font=font,anchor='mm',fill=255)
        y,x=np.nonzero(np.asarray(im)[::3,::3]>108)
        x=x.astype(float);y=y.astype(float)
        f=min(130./np.ptp(x),133./np.ptp(y))
        x=(x-(x.max()+x.min())*.5)*f+(j-.5)*157;y=(y-(y.max()+y.min())*.5)*f
        z=3.1*np.sin(x*.063)+2.35*np.cos(y*.051)
        sheets.append(np.column_stack([x,y,z,(random.random(len(x))>.765).astype(int)]))
    return resample(sheets,N)
def required(a,b):
    # Euclidean assignment avoids crossings on the viewing axis.
    m=cdist(a[:,:3],b[:,:3],metric='sqeuclidean')
    rows,idx=linear_sum_assignment(m)
    return b[idx]
def build():
    data=[]
    for side in (-1,1):
        buck=deer();buck[:,0]*=-side
        ice=crystal();tree=fir()
        caption=dedication('平安' if side<0 else '喜乐')
        group=[buck]
        for k in (ice,tree,caption):
            group.append(required(group[-1],k))
        data.append([[*[list(row[:3].round(2))+[int(row[3])] for row in shape]] for shape in group])
        print('projection',side,len(buck),[(np.min(p[:,1]).round(1),np.max(p[:,1]).round(1)) for p in group],flush=True)
    dump(web/'starscore.js','ESTATE_FLOTILLA',data)
if __name__=='__main__':build()
