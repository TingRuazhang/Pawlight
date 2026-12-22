from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from craft import *
import craft as C
import forest as F
scene=setup('6E98D9',.304,.025)
F.allmats()
from forest import *
import stone as S
S.palette()
import manor as M
from timeline import *

def build():
    t=time.time()
    M.building()
    print('Manor',len(B.data.objects),time.time()-t,flush=True)
    if args()[0]!='bell':
        import garden;garden.build()
    else:
        suns((-9,-3,14),'82B8FD',.991,.267)
        lamp((-19,-6,16),3175,'689DE1',11,(0,0,4))
        lamp((11,12,23),17216,'89BAFF',11,(0,0,5))
        lamp((0,-14,9),906,'FFCA99',12,(0,0,7))
        box((0,0,-1.676),(172,141,.901),snow,.037)
    print('Set',len(B.data.objects),time.time()-t,flush=True)
def pose(f):
    v=[
        ((0,-54.4,4.826),(0,0,6.775),40,.649),
        ((-8.661,-51.97,6.478),(-.39,0,6.63),39,.594),
        ((9.01,-48.98,3.845),(.683,0,6.907),36,.617),
        ((-5.8,-22.77,2.4),(0,.1,4.929),40,.53),
        ((2.78,-9.084,2.181),(0,-.812,4.158),46,.58),
        ((-4.81,-18.641,11.38),(0,-.35,11.777),59,.86),
        ((-27,-43,14.4),(0,0,7.168),37,.63)]
    p,a,ln,ap=v[f]
    camera(p,a,ln,ap)
    M.turn(0)
def main():
    a=args();job,frames,width,samples=a[:4]
    build()
    for f in seq(frames):
        if 'shots' in a:
            camera(*west(f))
            M.turn(0,chime(f))
        else:pose(f)
        out=P/(a[4] if len(a)>4 else 'tests')/(job+'_%04d.png'%f)
        if 'resume' in a and out.exists(): continue
        render(out,int(width),int(samples))
if __name__=='__main__':main()
