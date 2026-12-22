from stone import *
import tree as T
import bears as soft
import room as Q
import stone as S
import garden as G
import craft as C
from mathutils import Vector
import math
glowpots=[];frames=[];anim=[]
def balustrade(a,b,z,r=.8):
    a=V((*a,z));b=V((*b,z))
    for h,t,m in [(0,.124,walnut),(.093,.069,brass),(r,.104,trim),(r+.053,.054,gold)]:
        up=V((0,0,h));beam(a+up,b+up,t*.64,m,q=12)
    n=ceil((b-a).length/.243)
    for i in range(n+1):
        p=a.lerp(b,i/n)
        lathe(p,[(.067,.044),(.07,.111),(.037,.151),(.042,r*.27),(.061,r*.357),(.06,r*.403),(.027,r*.668),(.026,r*.8),(.052,r*.918),(.055,r)],trim,seg=13)
        ring(add(p,(0,0,r*.409)),.06,.009,brass,q=14,sides=5)
def chandelier(p,s=1):
    root=empty(p,scale=s,name='Venetian crystal')
    chain=metal('D09955',.23)
    beam((0,0,.273),(0,0,4.117),.021,chain,root)
    for j in range(7):
        ring((0,0,.489+.09*j),.052,.011,chain,root,(pi*.5,0,j*pi/2),q=11)
    lathe(zero,[(.012,-.336),(.112,-.239),(.183,-.184),(.199,-.132),(.092,-.041),(.064,.239),(.111,.346),(.079,.443),(.042,.521)],chain,root)
    for i in range(10):
        a=tau*i/10;v=V((sin(a),cos(a),0))
        line([v*d+V((0,0,z)) for d,z in [(.053,.081),(.219,.002),(.431,-.079),(.619,.024),(.61,.228)]],.018,chain,root)
        candlepos=v*.61+V((0,0,.216))
        lathe(candlepos,[(.016,-.025),(.101,.014),(.107,.047),(.049,.044),(.037,.071)],chain,root,seg=19)
        cyl(candlepos+V((0,0,.136)),.032,.182,ivory,.011,root,q=12)
        ball(candlepos+V((0,0,.275)),(.035,.035,.086),glow('FFD880',8.9),root,q=8)
        line([v*.077+V((0,0,.701)),v*.239+V((0,0,.321)),v*.431+V((0,0,.152)),v*.61+V((0,0,.212))],.011,gold,root)
        for k in range(9):
            b=a+k*tau/90;h=.19-.177*sn(pi*k/9)
            ball((.61*sin(b),.61*cos(b),h),.025,glass(),root,q=6)
        for d,z in [(.151,-.189),(.44,-.062),(.599,.12)]:
            p0=v*d+V((0,0,z))
            beam(p0,p0-V((0,0,.141)),.006,gold,root,q=6)
            lathe(p0-V((0,0,.141)),[(.006,-.113),(.043,-.063),(.025,.013),(.006,.068)],glass(),root,seg=7,smooth=False)
        for j in range(3):ball(v*.159+V((0,0,-.212-.061*j)),.036,glass(),root,q=6)
    lamp((0,0,.225),46*s*s,'FFAD58',.626*s,par=root)
    return root
def glass():return mat('F9CF8A',.126,.434,.45,'glaze')
def textured_floor():
    global maplefloor
    maplefloor=[mat(x,.281,.105,kind='wood') for x in ['5F3220','814128','6B3824','6A3928','71382A']]
    rng.seed(1297)
    for j in range(61):
        y=-8.23+j*.267
        x=-9
        while x<8.999:
            wid=min(R(2.351,5.61),9-x)
            box((x+wid/2,y,.156),(wid-.004,.264,.085),pick(maplefloor),.004,n=1)
            x+=wid
    for side in (-1,1):
        for j in range(2):
            box((side*(2.14+.088*j),-3.85,.201),(.021,7.36,.008),bronze,.002)
    rug=empty((0,-3.993,.201))
    rugm=mat('62101F',.83,kind='wool')
    box(zero,(2.984,7.851,.023),rugm,.008,rug)
    for side in [-1,1]:
        for i in range(3):
            box((side*(1.281+.047*i),0,.017),(.016,7.83,.012),Q.linen,.003,rug)
        for i in range(30):
            y=(i-14.5)*.251
            line([(side*(1.14+.093*cos(q*pi/2)),y+.109*sin(q*pi/2),.016) for q in range(4)],.008,linen,rug,False,loop=True,bev=1)
def weststairs(s=1):
    n=23;tot=3.131
    # a quarter-ellipse with constant riser height
    def point(u,w):
        a=u*1.287
        return V((s*(3.974+.713*sn(a*2.35)-.54*u+w*cs(a*.54)),.46+5.838*u+w*sn(a*.54),.203+tot*u))
    fr=[]
    for i in range(n):
        a=i/n;b=(i+1)/n
        center=point((a+b)*.5,0)
        verts=[point(u,w) for u,w in [(a,-.62),(a,.62),(b,.62),(b,-.62)]]
        for j in range(4):verts[j].z=.205+b*tot
        vs=verts+[V((v.x,v.y,.123)) for v in verts]
        m=mesh(vs,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],trim)
        edge=point(a,-.609);u=point(a,.608)
        edge.z=u.z=verts[0].z
        beam(edge,u,.024,brass,q=9)
        for w in [-.566,.552]:
            p=point((a+b)*.5,w);p.z=.193+tot*b
            lathe(p,[(.067,0),(.066,.06),(.041,.114),(.029,.286),(.058,.339),(.047,.418),(.029,.481),(.041,.651),(.056,.711)],walnut,seg=13)
            ring((p.x,p.y,p.z+.335),.052,.01,brass,q=14,sides=5)
    for w in [-.566,.552]:
        p=point(.011,w)
        lathe(p,[(.16,0),(.137,.157),(.128,.187),(.093,.261),(.079,.771),(.122,.806),(.141,.894),(.106,.944)],trim,seg=21)
        ball(p+V((0,0,1.016)),.129,brass)
        line([point(u,w)+V((0,0,.763)) for u in seqspace(27)],.054,trim)
        line([point(u,w)+V((0,0,.704)) for u in seqspace(27)],.019,gold)
    for i in range(4):
        pts=[point((i+u)*.25,-.621)+V((0,-.066,.789-.228*4*u*(1-u))) for u in seqspace(18)]
        garland(pts,.089,None,.866,True,True)
def salon_arch(x,y,w,h,top,mode=0):
    root=empty((x,y,.231),name='Moonlit arched casement')
    h=h-.231
    for i,s in enumerate((-1,1)):
        box((w*s,0,top*.487),(.199,.31,top),walnut,.016,root)
        pillar((s*(w-.027),-.19,0),h+.084,.136,root,flute=1)
    r=w-.111
    pts=[(-w,top),(w,top)]+[(r*cos(a),h+r*sn(a)) for a in np.linspace(0,pi,42)]
    panel(zero,pts,.171,Q.pinewood,.011,root)
    for r1,t,d,m in [(r,.089,-.121,walnut),(r+.128,.07,-.113,trim),(r-.018,.024,-.191,brass)]:
        vous((0,d,0),r1,h,root,rad=t,m=m)
    for j in [-1,0,1]:
        box((r*j*.5,-.076,h*.5),(.041,.111,h),walnut,.005,root)
    for j in range(5):box((0,-.078,h*j/4),(r*2,.104,.041),trim,.009,root)
    for j in range(5):
        a=(j+1)*pi/6
        beam((0,-.073,h),(r*cos(a),-.073,h+r*sn(a)),.021,trim,root,q=9)
    line([(.43*r*cos(a),-.071,h+.43*r*sin(a)) for a in np.linspace(0,pi,24)],.021,trim,root)
    if mode:
        for s in [-1,1]:
            u,v=np.meshgrid(np.linspace(0,1,54),np.linspace(0,1,75))
            wd=.893-.537*np.exp(-((v-.347)/.206)**2)
            X=s*(w+.164-wd*(1-u));Y=-.15+.093*cs(u*27+v*1.83)-.131*sn(v*6.38)**2
            Z=v*(h+.787*w)+.029*cs(u*29)
            grid(X,Y,Z,Q.mulberry,root,'Cabernet velvet')
            line([(X[j,0],Y[j,0],Z[j,0]) for j in range(len(X))],.009,bronze,root)
            for k in range(3):
                ring((s*(w-.012),-.273,.346*(h+.787*w)+.017*k),.187,.013,brass,root,sc=(1,1.16,1))
            chord=swag((0,-.309,h+w*.917),(s*w,-.215,h+.374),.244,18)
            stringpts(chord,13,.028,root)
    return root
def mount():
    sky=gradient('5694BF','061534',.673,mid=(.49,'18457D'))
    invisible(box((0,16.36,5.32),(69,.15,18.384),sky))
    for j in range(2):
        for i in range(13):
            x=-10.64+i*1.788+R(-.568,.362);Y=12.618-j*2.45
            if abs(x)<1.9:continue
            G.ever((x,Y,R(-3.865,-1.483)),R(3.018,8.034),0,0,R(.671,1.137),2)
    for j in range(156):
        x=R(-11,11);y=R(8.7,14.31);z=R(-.162,8.972)
        m=pick([glow('DFE9FF',.769),glow('BFD7F9',1.57),glow('769EE2',1.781)])
        invisible(ball((x,y,z),R(.004,.016),m,q=6))
    for i in range(53):
        invisible(ball((R(-7,7),R(9.383,13.89),R(.702,2.911)),R(.012,.036),pick(lights),q=6))
    lamp((-3.9,8.76,3.546),238,'7CA9FF',3.3,(-2.759,2.28,1.665))
    lamp((2.972,8.92,4.092),232,'7ABDFF',3.3,(2.56,2,1.452))
def walls():
    # double-height central library with a mezzanine gallery
    for s in [-1,1]:
        pl((s*6.617,0,3.516),(.203,16.396,7.359),Q.pinewood,.016)
        salon_arch(s*2.661,7.155,1.646,3.981,7.211,1)
        pl((s*5.489,7.209,3.576),(2.391,.303,7.518),Q.pinewood,.016)
        pl((s*5.623,1.436,3.233),(1.766,12.181,.201),trim,.013)
        for j in range(5):
            y=-3.247+j*2.354
            pillar((s*4.932,y,.189),3.037,.182)
            pillar((s*4.932,y,3.249),3.429,.178)
            for h in [1.761,5.024]:
                lampion((s*4.667,y,h),.728,lit=True,hanging=True)
            if j<4:
                balustrade((s*4.834,y),(s*4.834,y+2.361),3.327,.761)
                garland(swag((s*4.769,y,3.982),(s*4.769,y+2.363,3.982),.406),.129,balls=True,bulbs=True)
        for k in range(2):
            y=1.621+k*2.821
            o=Q.bookcase(0,0,.205,2.763,2.774,rows=6)
            o.location=(s*6.312,y,.22);o.rotation_euler.z=-s*pi*.5
        for z in [3.15,3.393,6.873]:
            box((s*4.713,.093,z),(.075,15.197,.05),brass,.012)
    pl((0,7.163,3.626),(2.193,.298,7.394),Q.pinewood,.012)
    for x in [-.818,.818]:
        pl((x,6.969,3.714),(.125,.144,7.279),trim,.012)
        pl((x,6.881,3.691),(.021,.028,7.237),bronze,.007)
    for j in [0,2]:
        q=swag((-4.687+3.118*j,5.33,5.989),(-4.687+3.118*(j+1),5.33,5.989),.803,31)
        stringpts(q,24,.035)
    for i in range(8):
        x=-4.254+i*1.223
        p=swag((x,6.836,6.821),(x,6.836,5.19+R(-.848,.364)),.03,9)
        stringpts(p,11,.026,drop=.016)
    box((0,0,7.316),(14.738,16.338,.428),walnut,.041)
    for i in range(5):box((0,6.387-2.484*i,6.737),(13.031,.247,.537),trim,.061)
    for s in [-1,1]:
        chandelier((2.875*s,2.994,4.317),.753)
        chandelier((4.071*s,-1.777,5.585),.947)
        lamp((s*3.956,2.49,4.349),55,'FFA34B',1.904,(s*3.36,3.688,1.23))
    weststairs()
    for z in [3.966,4.039,4.118]:
        pl((-3.394,3.988,z),(1.961,.947,.071),trim if z!=4.039 else brass,.012,rot=deg(0,0,18))
    pl((4.175,6.442,3.257),(2.242,1.08,.187),trim,.021)
    balustrade((3.19,6.011),(4.759,6.011),3.37,.713)

def build(show_bear=False,carriages=5):
    import gifts as gifts
    rng.seed(32567);Q.mantlewood()
    textured_floor();mount();walls()
    Q.hearth();Q.rug();Q.presents()
    seat=Q.armchair();seat.location=(3.111,3.713,.194);seat.scale=(.782,)*3
    table=Q.table();table.location=(3.292,1.894,.195);table.scale=(.795,)*3
    T.tree()
    gifts.train(carriages);soft.nook(show_bear)
    # bounced sources. Cool night behind the warm Christmas tree
    lamp((0,-.561,4.676),106,'FFD8A8',2.93,(0,2.053,1.43))
    lamp((-3.9,.267,3.614),93,'FF9F5D',2.809,(0,2.64,1.739))
    lamp((3.864,3.065,4.141),99,'94BDFF',2.6,(0,2.55,2.38))
    lamp((.179,-1.741,1.558),31,'FFD297',2.1,(0,1.87,.792))
    lamp((2.989,.91,2.681),19,'FFDEAC',1.112,(3.2,2,.591))
    lamp((-3.9,1.171,1.766),9,'FFAE5B',1.923,(-2.817,3.39,.563))
def timepass(t):
    Q.flicker(t);soft.lifelike(t)

