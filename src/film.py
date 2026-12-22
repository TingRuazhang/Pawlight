from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from craft import *
import craft as C
import forest as F
scene=setup('6A97D7',.36,.1)
F.allmats()
from forest import *
import lodge as L
import tree as T
import room as Q

def build():
    t=time.time()
    F.outside()
    print('ENV',len(B.data.objects),time.time()-t,flush=True)
    L.cabin();L.path()
    T.tree();Q.build()
    lamp((.2,.48,4.004),102,'FFD399',3,(0,2.4,1.3))
    lamp((-3.9,.51,3.8),94,'FF9D45',2.4,(0,2.4,1.7))
    lamp((3.9,3.11,4.1),121,'99CBFF',2.1,(0,2.55,1.8))
    print('Lodge',len(B.data.objects),time.time()-t,flush=True)
def pose(f):
    a=0
    if f<3:
        camera(((0,2.4,-3.3)[f],-25.7,(3.424,4.1,2.1)[f]),(0,0,3.84),45,.58,(0,-.55,3.5))
    if f==3:camera((1.39,-7.42,4.76),(0,-.51,5.998),44,.58,(0,-.825,5.25))
    if f==4:camera((-1.4,-7.61,1.71),(.067,-.079,2.861),38,.49,(0,-.459,2.3))
    if f in (5,6):
        a=.53 if f==5 else 1.0;camera((0,-25.75,3.45),(0,0,3.81),42,.54,(0,0,3.3))
    if f>6:
        a=1;camera((0,-9.17,2.855),(0,2.32,2.356),46,.57,(0,1.55,2.36))
    if f==8:camera((-.66,-2.628,2.488),(-.24,2.32,2.389),45,.58,(0,1.2,2.38))
    if f==9:camera((-1.153,-.924,3.188),(-.412,1.577,2.911),65,.71,(-.481,1.417,2.92))
    if f==10:camera((1.201,-1.5,4.13),(0,2.471,4),55,.5,(0,2.49,4.15))
    T.setphotos([0 if f!=8 else 1]*4)
    L.doors(a)
def main():
    a=args();job,frames,width,samples=a[:4]
    build()
    for f in seq(frames):
        pose(f)
        out=P/(a[4] if len(a)>4 else 'tests')/(job+'_%04d.png'%f)
        if 'resume' in a and out.exists(): continue
        render(out,int(width),int(samples))
if __name__=='__main__':main()
