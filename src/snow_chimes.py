"""The last ten seconds of December. A real four-surface split-flap
mechanism, three nested shafts, flying snow and a continuous dolly.
The digits on the backs of the falling leaves are printed upside down.
First run python src/count_types.py, then Blender winter_sets.py -- chimes ...
"""
from winter_sets import *
import snow_carillon as A
from snow_carillon import gilt,indigo,mahogany,maroon,cham,old,front,C0,lettering

def hands():
    root=empty(C0,name='Clockwork')
    hands=[]
    for j in range(3):
        part=empty((0,-.556-j*.039,0),root,name=['hour','minute','second'][j])
        hands.append(part)
        if j==2:
            panel(zero,[(0,1.486),(.009,.896),(.015,-.296),(.009,-.476),(0,-.528),
                (-.009,-.476),(-.015,-.296),(-.009,.896)],.016,ruby,.003,part)
            ring((0,-.007,-.357),.052,.012,ruby,part,front)
            ball((0,-.011,1.367),(.012,.009,.092),maroon,part,q=12)
        else:
            width=[.051,.032][j];l=[.894,1.321][j];diamond=[.521,.844][j]
            points=[(0,-.28),(width,-.161),(width*.847,diamond*.506),
                    (2.03*width,diamond*.974),(width*.675,diamond*1.169),
                    (0,l),(-width*.675,diamond*1.169),(-2.03*width,diamond*.974),
                    (-width*.847,diamond*.506),(-width,-.161)]
            panel(zero,points,.027,old,.006,part)
            panel((0,-.009,0),[(a*.816,b*.971) for a,b in points],.016,gilt,.004,part)
            panel((0,-.018,0),[(0,diamond+.129),(.966*width,diamond),(0,diamond-.111),(-.966*width,diamond)],.009,indigo,.004,part)
            ball((0,-.027,diamond),width*.404,gold,part,q=10)
        cyl(zero,.096-j*.017,.038,brass,.009,part,front,q=48)
    cyl((0,-.672,0),.087,.041,gilt,.009,root,front,q=56)
    ring((0,-.697,0),.065,.009,bronze,root,front,q=56)
    ball((0,-.698,0),(.059,.035,.059),ruby,root,q=26)
    jewels=[]
    for i,pt in enumerate(A.markers):
        leaf=empty(pt,root)
        leaf.location-=C0
        ring((0,-.003,0),.059,.0085,A.bulb,leaf,front,q=40)
        ball((0,-.007,0),(.043,.007,.043),A.bulb,leaf,q=12)
        jewels.append(leaf)
    def animate(t):
        for p,m in zip(hands,[43200,3600,60]):
            p.rotation_euler.y=(t-10)*tau/m
        for i,k in enumerate(jewels):
            a=prog(t*1.2,i,i+.236)
            k.scale=(.001+.999*a,)*3
    return animate

def signal():
    origin=empty((2.02,.108,2.284),name='Mechanical calendar')
    root=empty(zero,origin)
    def offset(x,y,z):return (x,y,z-2.284)
    # Graduated plinth and spun brass uprights.
    for j,(width,level,h,m) in enumerate([(2.927,.109,.138,mahogany),(2.819,.196,.036,gilt),
        (2.737,.292,.169,indigo),(2.764,.39,.027,brass),(2.649,.449,.094,mahogany)]):
        box(offset(0,0,level),(width,.853-j*.012,h),m,.019,root,n=6)
    for sx in [-1,1]:
        lathe(offset(sx*.851,0,.481),[(.221,0),(.215,.045),(.154,.062),(.119,.141),(.188,.22),(.172,.262),(.207,.321)],gilt,root)
        cyl((sx*1.321,0,0),.128,3.126,gilt,.019,root,q=32)
        for z in [-1.355,-1.207,1.24,1.368]:
            cyl((sx*1.321,0,z),.164,.068,old if abs(z)>1.3 else gilt,.011,root,q=48)
        lathe((sx*1.321,0,1.524),[(.148,0),(.156,.049),(.082,.109),(.104,.209),(.047,.3),(.003,.396)],gilt,root)
    for wid,d,h,y,m,rad in [(2.709,.586,3.016,.031,mahogany,.108),
          (2.618,.277,2.919,-.19,gilt,.101),(2.536,.151,2.856,-.281,maroon,.069),
          (2.395,.092,2.663,-.338,brass,.035),(2.341,.091,2.606,-.379,deep,.035)]:
        box((0,y,0),(wid,d,h),m,rad,root,n=7)
    for sg in (-1,1):
        for k in range(13):
            z=-1.263+.211*k
            if k==6:continue
            ball((sg*1.243,-.385,z),.026,cham,root,q=10)
        for z in [-1.373,1.373]:
            star((sg*1.213,-.376,z),.069,A.bulb,root,inner=.294,arms=4)
        cyl((sg*1.189,-.451,0),.076,.248,gilt,.017,root,deg(0,90,0),q=40)
        ring((sg*1.205,-.451,0),.078,.009,old,root,deg(0,90,0))
    for j in range(13):
        for z in [-1.367,1.367]:ball(((j-6)*.163,-.375,z),.024,gilt,root,q=12)
    box(offset(0,-.451,.278),(1.149,.048,.161),gilt,.018,root,n=4)
    lettering('2 0 2 7',offset(0,-.478,.284),.162,indigo,root,space=1.392)
    garland(swag((-1.139,-.047,1.729),(1.141,-.046,1.728),.183),.181,root,density=1.034,detail=1)
    bow((0,-.199,1.725),.399,root,drop=.618,border=gilt)
    # Top and bottom halves of the ticket, divided by a horizontal axle.
    flaps=[None]
    for i in range(1,11):
        m=material_img(P/'render/winter/flaps'/f'{i:02d}.png',.378)
        inputval(shader(m),'Roughness',.529)
        inputval(shader(m),'Specular IOR Level',.202)
        flaps.append(m)
    hw=1.117;hh=1.246
    leaf=empty((0,-.461,0),origin,name='Hinged leaf')
    def half(anchor,side,p0,p1,v0,v1,back=False):
        verts=[(-hw,side,p0),(hw,side,p0),(hw,side,p1),(-hw,side,p1)]
        uv=[(0,v0),(1,v0),(1,v1),(0,v1)]
        return mesh(verts,[(3,2,1,0) if back else (0,1,2,3)],flaps[1],par=anchor,uv=uv)
    top=half(origin,-.461,.019,hh,.505,1)
    low=half(origin,-.461,-hh,-.019,0,.495)
    box((0,0,(hh+.019)/2),(hw*2+.008,.026,hh-.01),deep,.007,leaf)
    oldtop=half(leaf,-.0138,.019,hh,.505,1)
    newlow=half(leaf,+.0138,.019,hh,.495,0,True)
    # The leaf strikes the stop after a short accelerated swing, rebounds
    # once then settles. Its first and last two surfaces share the same ink.
    def flip(t):
        delta=t-round(t)
        prior=int(clamp(11-round(t),1,10));nxt=max(1,prior-1)
        if t<.51:prior=nxt=10
        if t>9.499:prior=nxt=1
        for obj,n in [(top,nxt),(low,prior),(oldtop,prior),(newlow,nxt)]:
            if obj.data.materials[0]!=flaps[n]:obj.data.materials[0]=flaps[n]
        r=clamp((delta+.156)/.228)
        f=r**1.75 if r<1. else 1.-.031*exp(-23.1*(delta-.072))*abs(sin((delta-.072)*43.7))
        leaf.rotation_euler.x=pi*f
        if prior==nxt:leaf.rotation_euler.x=0.
    return flip


def falling_snow():
    # Physical particles outside the window. Their projected motion depends on
    # their distance from camera, so the slim frame and foreground occlude them.
    rng.seed(786471)
    snowdust=Scatter([glow('C7E4FF',1.991),glow('FFFCFE',1.184),glow('BFD7E8',.677)])
    items=[]
    for j in range(260):
        x=R(-7,7);y=R(2.313,4.52);z=R(-1,6.163)
        span=R(.0074,.028)
        snowdust.dot((x,y,z),span,j%3)
        items.append([x,y,z,R(.22,.621),R(.424,1.278),R(0,tau)])
    body=snowdust.obj(smooth=True)
    data=np.asarray(items)
    pts=np.empty(len(body.data.vertices)*3,dtype='float32')
    body.data.vertices.foreach_get('co',pts)
    pts=pts.reshape(len(items),-1,3)
    x,y,z,v,w,phase=data.T
    def move(t):
        new=pts.copy()
        new[:,:,2]+=(((z+1-v*t)%7.163)-(z+1))[:,None]
        new[:,:,0]+=(.097*np.sin(w*t+phase)+.118*t)[:,None]
        body.data.vertices.foreach_set('co',new.ravel());body.data.update()
    return move

def build():
    A.decor()
    play=hands();flip=signal();snowfall=falling_snow()
    L=lamp((1.908,-.704,4.757),46,'FFC379',1.632,(2.01,-.36,2.371),rect=.264)
    rim=lamp((-1.551,-.136,4.671),26,'FF7142',1.285,(-1.706,-.446,1.936),rect=.308)
    def animate(i):
        u=i/600
        # The clock always reads the same instant as the calendar.
        t=i/60
        play(t);flip(t);snowfall(t);Q.flicker(t)
        L.data.energy=31.5+14.34*u+6*max(0.,cos(t*tau))**18
        rim.data.energy=23.4+16.9*u
        a=.57*u+.43*sm(u)
        x=3.391-6.57*a
        y=-9.281-2.101*a-.491*sin(a*pi)
        z=3.287-1.465*a+.092*sin(u*tau)
        focus=(1.74-3.036*a,-.438,2.419)
        camera((x,y,z),(.126+.124*sin(a*pi)-.227*a,-.234,2.329-.095*a),40.28+2.436*a,1.209-.318*a,focus,roll=-.023+.038*a)
    frames=range(600)
    if variant=='test':frames=[0,56,59,61,64,205,340,515,599]
    elif variant=='views':frames=[0,155,360,599]
    elif variant=='timing':frames=[535,536,537,538,539,540,541,542,543,544,545,546,547]
    elif variant!='chimes':frames=[int(s) for s in variant.split(',')]
    for i in frames:
        dst=directory/'chimes'/f'{i:04d}.png'
        if dst.is_file() and dst.stat().st_size>10000:continue
        animate(i)
        plate(f'chimes/{i:04d}')

