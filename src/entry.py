from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from inside import *
import manor as M
import timeline as TL
import bears as soft
K=1.5;origin=V((0,10.93,-.1175))
def stage(show_bear=False):
    H.build(show_bear=show_bear)
    objects=[o for o in C.collection.objects if not o.parent and o!=C.cam]
    scale=empty(origin,scale=K,name='Great hall')
    for o in objects:o.parent=scale
    # camera looks through the real entrance, not a cut-out
    M.greatgable();M.greatdoor();M.approach()
    for block in C.collection.objects:
        if not block.parent and (block.location-V((0,4.873,7.782))).length<.011:block.hide_render=True
    for o in objects:
        if o.type=='LIGHT':o.data.energy*=2.02
    box((0,0,-1.676),(172,141,.901),snow,.037)
    for s in (-1,1):
        box((s*5.68,4.176,2.38),(.654,8.539,5.366),Q.pinewood,.016)
        box((s*3.667,.427,2.52),(4.155,.298,4.981),Q.pinewood,.021)
        box((s*5.561,0,3.271),(1.097,1,7.611),S.sandstone,.013)
        for z in [.176,4.77]:box((s*5.582,0,z),(1.119,1.08,.123),S.capstone,.023)
    box((0,.365,5.53),(10.9,.61,.23),trim,.026)
    suns((-9,-3,14),'82B8FD',.991,.267)
    lamp((-19,-6,16),3175,'689DE1',11,(0,0,4))
    lamp((11,12,23),17216,'89BAFF',11,(0,0,5))
    lamp((0,-14,9),906,'FFCA99',12,(0,0,7))
def insidecamera(f):
    v=prog(f,184,287)
    z=2.19+.23*v+1.991*prog(f,239,287)
    y=-10.129+10.298*v
    p=(.113*sin(pi*v),y,z)
    a=(0,mix(-.378,14.398,prog(f,185,253)),2.553+.574*prog(f,192,261))
    lens=mix(39.1,32,prog(f,188,278))
    focus=(0,mix(-.646,13.418,prog(f,199,242)),2.61)
    return p,a,lens,mix(.686,1.324,prog(f,202,274)),focus,0
def doorpose(f):
    a=prog(f,184,234)
    M.turn(-.863*a,TL.chime(f))
    H.timepass(f/24)
    camera(*insidecamera(f))
    T.setphotos([prog(f,275,335)]*len(T.frames),f/24)
    # 随八个纪念相框翻正，圣诞树顶部的圣诞星缓缓点亮温暖星辉
    T.lightstar(.62*prog(f,282,335))
    v=prog(f,208,259)
    T.treeon(.038+.962*v)
    for ob,base in T.lamps:ob.data.energy*=2.02
    G.roll(-4.545+4.545*prog(f,207,328))
def execute():
    a=args();job,frames,width,samples=a[:4];t=time.time()
    stage('seated' in a);print('Entry set',len(B.data.objects),time.time()-t,flush=True)
    for f in seq(frames):
        doorpose(f)
        out=P/(a[4] if len(a)>4 else 'tests')/(job+'_%04d.png'%f)
        if 'resume' in a and out.exists(): continue
        render(out,int(width),int(samples))
if __name__=='__main__':execute()
