from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from craft import *
import craft as C, forest as F
scene=setup('6F829B',.296,.014)
F.allmats()
from forest import *
import people as A
def pair(season,pr=1):
    he=A.human(False,season,(-.156,.027,1.687),deg(0,6,-6),deg(5,2,-9),pr)
    she=A.human(True,season,(.111,-.098,1.568),deg(0,-12,6),deg(3,-2,7),pr)
    return he,she
def main():
    a=args()
    he,she=pair(int(a[4]),float(a[5]))
    box((0,3.8,1.3),(14,.1,9),gradient('281A26','897B78',.65))
    for i in range(90):ball((R(-1.6,1.6),R(1.7,3.5),R(.68,2.411)),R(.004,.023),pick(lights),q=8)
    lamp((.722,.644,2.219),53,'FFE3BD',.7,(0,0,1.48))
    lamp((-1.119,.129,2.25),29,'F6B082',.94,(0,0,1.57))
    lamp((.16,-1.34,2.443),19,'B8D5FA',1.79,(0,0,1.58))
    for f in seq(a[1]):
        if f==0:camera((-.066,-1.999,1.652),(0,.03,1.487),48,4.7,(0,-.116,1.588))
        if f==1:camera((.537,-.945,1.772),(.039,-.055,1.563),54,4.7,(.1,-.101,1.603))
        if f==2:camera((-.326,-.75,1.84),(-.132,-.087,1.678),57,4.6,(-.157,-.12,1.682))
        A.breeze(f*.28)
        render(P/'tests'/(a[0]+'_%04d.png'%f),int(a[2]),int(a[3]))
if __name__=='__main__':main()
