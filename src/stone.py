from forest import *
import forest as F
import craft as C
import lodge as L
from contextlib import contextmanager
presets={};halos=[];lightsOn=[]
def prefab(name,fn,*a):
    if name not in presets:
        old=C.collection;db=B.data.collections.new(name);C.collection=db
        try:fn(*a)
        finally:C.collection=old
        presets[name]=db
    return presets[name]
def instance(pref,p,par=None,rot=zero,size=1):
    o=empty(p,par,rot,pref.name,size);o.instance_type='COLLECTION';o.instance_collection=pref
    return o
def palette():
    global masonry,sandstone,capstone,cream,fascia,grey,slate,blackslate,slates,leaded,linen_gold,shale,lightset,snowledge,maple,darkglass,orange,rail,copperroof,slatepine,charted,palesnow
    masonry=[mat(c,.776,kind='clay') for c in ('7D716D','746B68','786F6B','8C817A','8E8175','716763','817670','796D6A','857869','80746C')]
    sandstone=mat('BCAA90',.686,kind='clay')
    capstone=mat('9C897A',.66,kind='clay')
    cream=mat('D6C7AB',.58,kind='clay')
    fascia=mat('5C514F',.64,kind='clay');grey=mat('554E4C',.74,kind='clay')
    slate=mat('243348',.396,.16,kind='clay');blackslate=mat('121B29',.42,.09)
    slates=[mat(c,.443,.16,kind='clay') for c in ('1D2D40','283749','283B49','1F3245','263646','273443')]
    leaded=metal('372E2B',.29);linen_gold=mat('CAA26B',.69,kind='velvet')
    shale=mat('404559',.496,kind='clay');snowledge=snow;maple=wood('542C20')
    darkglass=mat('2E3648',.211,.53,.083,'glaze')
    orange=glow('FFC46C',4.11)
    rail=mat('292628',.315,.67);copperroof=mat('43605B',.391,.47)
    slatepine=[mat(c,.69,0,.013) for c in ('102026','112729','142B2C','19372D','143231')]
    charted=mat('F7E5C7',.56,kind='paper')
    lightset=[mat(c,.3,.06,v,name='Estate fairy '+str(i)) for i,(c,v) in enumerate([('FFAB3F',4.9),('FFCC77',6.85),('FFE19A',7.9),('FFBA4D',6.2),('FFE4A9',8.4)])]
    palesnow=mat('BECFE3',.741,kind='snow')
def pl(p,d,m=0,b=.015,par=None,rot=zero):
    return box(p,d,m or capstone,min(min(d)*.41,b),par,rot,2)
class Cuboids(Scatter):
    def cub(self,p,d,k=0):
        x,y,z=p;w,l,h=[i/2 for i in d]
        self.push([(x+a*w,y+c*l,z+e*h) for e in(-1,1) for c in(-1,1) for a in(-1,1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],k)
def stonewall(p,w,h,par=None,rot=zero,size=.38):
    root=empty(p,par,rot,'Ashlar')
    box((0,.149,h*.5),(w,.329,h),grey,.008,root)
    walls=Cuboids(masonry)
    ri=round(h/size);hh=h/ri
    for i in range(ri):
        x=-w/2
        while x<w/2-.022:
            ww=min(w/2-x,R(size*1.72,size*3.09))
            if w/2-x-ww<size*.53:ww=w/2-x
            walls.cub((x+.5*ww,R(-.021,-.007),hh*(i+.5)),(ww-.013,.082,hh-.014),rng.randrange(len(masonry)));x+=ww
    o=walls.obj(root,False,'Cut limestone')
    mod=o.modifiers.new('Rough bevel','BEVEL');mod.segments=1;mod.width=.009
    return root
def band(p,w,par=None,k=0,icecap=True):
    pivot=empty(p,par,name='Cornice')
    for h,wi,he,m in ([(0,.207,.173,capstone),(.093,.27,.063,cream),(.17,.359,.088,sandstone),(-.11,.171,.044,cream)] if k==0 else [(-.221,.218,.088,capstone),(-.114,.254,.118,sandstone),(.004,.386,.092,cream),(.112,.412,.17,capstone),(.237,.528,.093,cream),(.3,.55,.061,slate)]):
        pl((0,-wi*.411,h),(w+wi*.35,wi,he),m,.014,pivot)
    if k:
        sc=Cuboids([cream]);n=int(w/.246)
        for i in range(n):sc.cub(((i-(n-1)*.5)*w/n,-.287,-.109),(.124,.127,.148))
        sc.obj(pivot)
    if icecap:pl((0,-.303 if k else -.196,.342 if k else .239),(w+.126,.419 if k else .296,.092),snowledge,.041,pivot)
    return pivot
def outline_path(p,w,h,n=25):
    x,y,z=p;return L.archpath(x,y,z,w,h,n)
def archm(p,w,h,d,m,par=None,b=.01,n=26):
    return panel(p,[(x,z) for x,y,z in outline_path(zero,w,h,n)],d,m,b,par)
def keystone(r,y,h,par,count=13,wd=.189):
    for i in range(count):
        a,b=i*pi/count+.005,(i+1)*pi/count-.005
        rad=r+wd+(wd*.44 if i==count//2 else 0)
        pts=[(rr*cos(t),rr*sin(t)) for rr,t in [(r,a),(rad,a),(rad,b),(r,b)]]
        panel((0,y-.025*(i==count//2),h),pts,.163,cream if i==count//2 else pick([sandstone,sandstone,capstone]),.009,par)
def vous(p,r,h,par=None,rad=.08,m=None):
    line(outline_path(p,r,h),rad,m or cream,par,smooth=False,bev=3)
def wrought(width,ht,par=None,level=0,x=0,y=0):
    root=empty((x,y,level),par,name='Wrought iron')
    for z,b,t,c in [(0,.072,.089,rail),(.136,.028,.032,bronzedark),(ht-.128,.024,.031,rail),(ht,.066,.081,bronze),(ht+.061,.067,.055,snow)]:
        pl((0,0,z),(width,b,t),c,.013,root)
    n=max(2,int(width/.362));step=width/n
    sc=Cuboids([rail,gold])
    for j in range(n+1):
        a=(j-n*.5)*step
        sc.cub((a,0,ht*.5),(.029,.033,ht))
        for z in [.171,ht-.167]:sc.cub((a,0,z),(.054,.065,.044),1)
        if j==n:continue
        middle=a+step/2
        for sign in [-1,1]:
            pts=[(middle+sign*dx*step,0,ht*z) for dx,z in [(.06,.172),(.332,.339),(.105,.505),(.323,.632),(.206,.788),(.114,.68)]]
            line(pts,.0135,rail,root,res=2,bev=1)
        ball((middle,0,ht*.507),.044,gold,root,q=6)
    sc.obj(root)
    return root
def stringpts(points,n,rad=.039,par=None,drop=.046,draw=True,twinkle=0):
    # instanced spheres, shared glass filaments
    if draw:line(points,.0097,leaded,par,False,bev=1)
    for i in range(n):
        u=(len(points)-1)*(i+.27)/n;j=int(u);v=u-j
        p=V(points[j]).lerp(V(points[j+1]),v)
        r=rad*R(.787,1.173)
        ball(p-V((0,0,drop)),(r,r,r*1.124),pick(lightset),par,q=5)
def strands(a,b,depth,num,par=None,sz=.04,n=12):
    for j in range(num):
        p0=V(a).lerp(V(b),j/num);p1=V(a).lerp(V(b),(j+1)/num)
        stringpts(swag(p0,p1,depth),n,sz,par)
def curtain(s,w,h,par):
    u,v=np.meshgrid(np.linspace(0,1,33),np.linspace(0,1,41))
    W=.565-.302*np.exp(-((v-.321)/.18)**2)+.052*sn(v*7.68)
    x=w*s*(.989-(1-u)*W);z=v*(h+w*.39)+.013*sn(u*23)
    y=-.037+.019*cs(17*u+v*1.13)
    grid(x,y,z,mat('974126',.69,.06,.24,'velvet'),par,'Gold drapery')
    line([(x[k,0],y[k,0],z[k,0]) for k in range(len(x))],.012,softgold,par,False,bev=1)
def _window(w,h,mode,detail):
    # period multi-light casement, recessed and layered
    archm((0,0,0),w+.08,h,.061,leaded)
    if mode==0:c1,c2,cm,st='AD3711','FF9A33','FFC469',2.2
    elif mode==1:c1,c2,cm,st='8D2D10','D97128','FFA339',1.72
    elif mode==2:c1,c2,cm,st='4F2C2B','582120','D38445',1.28
    elif mode==4:c1,c2,cm,st='49302A','D07D3A','FFB863',1.81
    else:c1,c2,cm,st='262537','121E3C','465272',.61
    pane=gradient(c1,c2,st,mid=(.631,cm))
    archm((0,-.046,.027),w-.044,h-.026,.023,pane,b=0)
    if detail and mode!=3:
        for i in [-1,1]:curtain(i,w,h,empty((0,-.064,0)))
        # carved silhouetted chandeliers behind the glass
        if mode in [0,4]:
            z=h*.764
            beam((0,-.082,z-.052),(0,-.082,h+w*.839),.013,bronzedark,q=8)
            for s in [-1,1]:
                line([(0,-.087,z),(.214*s,-.087,z-.022),(.309*s,-.087,z+.093)],.019,bronzedark)
                for j in range(3):
                    a=(.135+j*.086)*s
                    ball((a,-.095,z+.176-.048*(j%2)),(.048,.014,.083),glow('FFE1A8',5.87),q=6)
                    ball((a,-.096,z-.058*(j+1)),(.022,.016,.063),softgold,q=6)
    for x in [-w*.92,0,w*.92]:
        pl((x,-.136,h*.496),(.061,.094,h*1.02),leaded,.008)
    for x in [-w*.467,w*.467]:
        pl((x,-.133,h*.5),(.032,.086,h),leaded,.005)
    n=max(2,round(h/.596))
    for j in range(n+1):
        pl((0,-.14,h*j/n),(2*w,.082,.038 if j<n else .072),leaded,.009)
    for i in range(5):
        d=(i+1)*pi/6
        beam((0,-.139,h),(cos(d)*w,-.139,h+sin(d)*w),.018,leaded,q=8)
    for r in [.43,.86]:line([(cos(d)*w*r,-.14,h+sin(d)*w*r) for d in np.linspace(0,pi,21)],.024,leaded,smooth=False)
    for r,t,c,y in [(w+.068,.102,capstone,-.098),(w+.156,.048,cream,-.106),(w-.012,.037,bronzedark,-.185)]:
        vous((0,y,0),r,h,rad=t,m=c)
    if detail:
        keystone(w+.049,-.149,h,None,11,.157)
        for s in [-1,1]:
            for dx,wid,hg,pp in [(0,.245,.144,0),(.01,.287,.09,.133),(-.013,.248,.096,h),(.002,.304,.071,h+.083)]:
                pl(((w+.102+dx)*s,-.186,hg*.5+pp),(wid,.189,hg),cream,.009)
        for y,b in [(-.207,.051),(-.151,-.084)]:
            pl((0,y,b),(w*2+.563,.347,.122),sandstone,.017)
        pl((0,-.286,.124),(w*2+.52,.242,.067),snowledge,.028)
        if mode not in [3,4]:
            garland(swag((-w-.128,-.36,.091),(w+.128,-.36,.091),.158,13),.089,None,.71,True,False)
            stringpts(swag((-w-.135,-.452,.138),(w+.135,-.452,.138),.144,12),11,.026,None,.026)
            bow((0,-.503,-.011),.286,drop=.93,border=gold)
    else:
        pl((0,-.119,-.031),(w*2+.371,.236,.146),sandstone,.024)
        pl((0,-.149,.043),(w*2+.424,.263,.056),snowledge,.019)
def window(p,w,h,mode,par=None,detail=1,rot=zero):
    pre=prefab('Oriel %s %s %s %s'%(w,h,mode,detail),_window,w,h,mode,detail)
    return instance(pre,p,par,rot)
def baluster(p,h=.88,par=None):
    root=empty(p,par,scale=(1,1,h))
    lathe(zero,[(.114,0),(.121,.079),(.099,.112),(.064,.143),(.082,.216),(.126,.369),(.122,.443),(.062,.627),(.054,.708),(.08,.727),(.079,.807),(.109,.909),(.118,1)],sandstone,root,seg=13)
    return root
def pillar(p,h,r,par=None,flute=1):
    root=empty(p,par,name='Pilaster')
    for w,z,th,c in [(1.52,.109,.212,capstone),(1.38,.254,.087,cream),(1.219,h-.195,.121,sandstone),(1.48,h-.102,.092,cream),(1.565,h-.041,.076,capstone)]:
        pl((0,0,z),(2*w*r,2*w*r,th),c,.014,root)
    lathe(zero,[(r*1.23,.265),(r*1.23,.361),(r*1.12,.39),(r*1.05,.478),(r*.902,h-.594),(r*1.06,h-.549),(r*1.11,h-.476),(r*1.23,h-.343),(r*1.26,h-.223)],sandstone,root,seg=32)
    for z,w in [(.421,1.11),(.502,1.06),(h-.64,.96),(h-.508,1.075),(h-.329,1.235)]:
        ring((0,0,z),r*w,.026,cream if z!=h-.508 else brass,root,q=28)
    if flute:
        for i in range(16):
            a=tau*i/16
            beam((r*cos(a)*1.03,r*sin(a)*1.03,.576),(r*cos(a)*.895,r*sin(a)*.895,h-.687),.011,cream,root,q=7)
    return root
def ornament(p,h,par=None):
    root=empty(p,par,name='Finial',scale=h)
    lathe(zero,[(.145,0),(.117,.052),(.052,.109),(.041,.463),(.022,.563),(.004,1.084)],gold,root,seg=18)
    ball((0,0,.291),.102,ballgold,root,q=14)
    ball((0,0,.574),.038,gold,root,q=9)
    ball((0,0,1.097),.021,lightset[2],root,q=7)
    return root
