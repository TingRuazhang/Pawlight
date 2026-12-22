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
import hall as H
import tree as T
import room as Q
import gifts as G
def view(f):
    v=[
        ((0,-5.27,2.441),(0,2.431,2.319),29,.749),
        ((0,-7.594,3.526),(0,2.18,2.003),32,.6),
        ((-.571,-6.116,1.672),(.027,2.06,2.427),33,.517),
        ((-.27,-5.349,2.41),(0,1.628,2.469),32,.57),
        ((-1.153,-.924,3.188),(-.412,1.577,2.911),48,.741),
        ((-1.242,-2.712,1.595),(.084,.431,.853),49,.62),
        ((0,-2.141,1.347),(0,.148,.938),54,.548),
        ((2.111,-.619,1.39),(3.331,1.87,.992),56,.89),
        ((-.181,-1.364,4.618),(.011,2.544,4.162),68,.476),
        ((-1.912,-1.739,.427),(-.496,.471,.926),41,.628),
        ((0,-6.614,2.86),(0,2.385,2),25,.813),
        ((-3.32,-1.679,1.422),(-3.678,.914,1.121),45,.948),
        ((-2.948,-2.015,1.543),(-3.718,.951,.934),43,.794),
        ((0,-7.174,3.018),(0,2.312,2.161),32,.937)]
    p,a,ln,ap=v[f]
    camera(p,a,ln,ap)
    T.setphotos([1 if f>=2 else 0]*8)
    T.lightstar(0 if f<2 else 1);H.timepass(f*.491)
def main():
    a=args();job,frames,width,samples=a[:4];t=time.time()
    H.build()
    print('Set',len(B.data.objects),time.time()-t,flush=True)
    for f in seq(frames):
        view(f)
        out=P/(a[4] if len(a)>4 else 'tests')/(job+'_%04d.png'%f)
        if 'resume' in a and out.exists(): continue
        render(out,int(width),int(samples))
if __name__=='__main__':main()
