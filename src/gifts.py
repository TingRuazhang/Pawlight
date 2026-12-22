from stone import *
import tree as T
import room as Q
import craft as C
import numpy as np
from mathutils import Vector as V
cars=[];boxes=[];catch=[];surprises=[];tails=[];hinges=[];stars=[]
rx=1.039;ry=1.746;yf=.191
def railpath(x,y=0,z=.0):
    # unit speed through the tangent and into the curve
    length=4*rx+tau*ry
    t=(x+rx)%length
    if t<rx*2:return (t-rx,yf+y,z),0
    t-=2*rx
    if t<pi*ry:
        a=t/ry;return (rx+(ry-y)*sin(a),yf+ry-(ry-y)*cos(a),z),a
    t-=pi*ry
    if t<rx*2:return (rx-t,yf+2*ry-y,z),pi
    t-=2*rx
    a=t/ry+pi
    return (-rx+(ry-y)*sin(a),yf+ry-(ry-y)*cos(a),z),a
def track():
    length=4*rx+tau*ry
    for i in [-1,1]:
        pts=[railpath(j*length/273,i*.157,.255)[0] for j in range(273)]
        line(pts,.017,brass,smooth=False,loop=True)
        line([V(p)-V((0,0,.011)) for p in pts],.025,bronzedark,smooth=False,loop=True)
    for i in range(112):
        p,a=railpath(i*length/112,0,.217)
        box(p,(.066,.432,.032),wood('502B24'),.006,rot=(0,0,a))
def coach(dist,engine=False):
    par=empty(name='Clockwork engine' if engine else 'Present carriage')
    wheels=[]
    w=.856 if engine else .715
    box((0,0,.436),(w,.449,.057),trim,.011,par)
    box((0,0,.461),(w+.033,.47,.043),brass,.012,par)
    box((0,0,.407),(w+.038,.355,.043),bronzedark,.008,par)
    beam((-.431,0,.381),(.412,0,.381),.025,rail,par,q=10)
    for k in ([-.279,-.094,.11,.286] if engine else [-.219,.219]):
        for s in (-1,1):
            ww=.105 if not engine else .092
            axle=empty((k,s*.175,.272+ww),par)
            wheels.append((axle,ww))
            for y,r,t,m in [(0,ww,.056,rail),(.029,ww*.828,.023,vermilion),(.048,ww*.266,.021,brass)]:
                cyl((0,y*s,0),r,t,m,.004,axle,frontal,24)
            for j in range(5):
                a=j*pi/5;pt=V((ww*.743*sin(a),0,ww*.743*cos(a)))
                beam(V((0,.042*s,0))-pt,V((0,.042*s,0))+pt,.007,brass,axle,q=7)
            ring((0,.046*s,0),ww*.784,.005,gold,axle,frontal,q=22,sides=5)
    if engine:locomotive(par)
    else:
        o=empty((0,0,.483),par,scale=.831,name='Gift')
        magicbox(o,len(boxes))
    cars.append((dist,par,wheels))
    return par
def locomotive(root):
    red=mat('8D0D1D',.227,.38,kind='glaze')
    pineM=mat('12322D',.234,.29,kind='glaze')
    cyl((.112,0,.641),.161,.584,pineM,.015,root,deg(0,90,0),32)
    for x in [-.119,.092,.271,.383]:
        ring((x,0,.641),.163,.015,gold,root,deg(0,90,0),q=30)
    for s in [-1,1]:
        beam((-.125,.173*s,.638),(.342,.173*s,.638),.012,brass,root,q=9)
        box((-.251,.164*s,.684),(.291,.047,.379),red,.022,root)
        box((-.257,.187*s,.772),(.167,.024,.151),brass,.011,root)
        box((-.257,.206*s,.775),(.127,.017,.117),glow('FFD76C',2.62),.008,root)
        box((-.257,.217*s,.773),(.013,.014,.119),brass,.003,root)
        star((-.243,.198*s,.582),.054,brass,root)
        beam((-.401,s*.193,.486),(-.401,s*.193,.892),.017,brass,root)
    box((-.271,0,.909),(.378,.497,.07),pineM,.026,root)
    box((-.271,0,.881),(.391,.493,.019),brass,.008,root)
    lathe((.239,0,.746),[(.103,0),(.09,.06),(.063,.093),(.063,.167),(.102,.26),(.104,.276),(.064,.279),(.061,.177)],rail,root,seg=26)
    ring((.239,0,1.021),.108,.011,brass,root,q=24)
    ball((-.014,0,.824),(.074,.073,.092),brass,root)
    cyl((.419,0,.662),.142,.038,red,.014,root,deg(0,90,0),q=32)
    cyl((.445,0,.666),.098,.041,brass,.006,root,deg(0,90,0),q=30)
    ball((.471,0,.665),(.032,.068,.068),glow('FFDB9F',5.631),root)
    lamp((.523,0,.66),1.242,'FFA741',.141,par=root)
    for s in range(-3,4):
        beam((.443,s*.034,.471),(.539,s*.038,.319),.012,brass,root,q=8)
    beam((.538,-.134,.314),(.538,.134,.314),.013,red,root,q=8)
def roll(offset):
    for dist,o,wheels in cars:
        p,a=railpath(dist+offset)
        o.location=p;o.rotation_euler.z=a
        for w,r in wheels:w.rotation_euler.y=offset/r
def magicbox(par,idx):
    # The gift is a surprise until the wrapping is opened.
    satin=mat('881021',.42,.093,kind='velvet')
    foil=mat('E9B463',.259,.696,.03,'lacquer')
    center=empty(zero,par,name='Blind box '+str(idx))
    box((0,0,.025),(.784,.637,.049),satin,.016,center)
    for sign in (-1,1):
        for k in range(2):
            x=.369*sign if k else 0;y=0 if k else .296*sign
            w=.047 if k else .779;l=.607 if k else .047
            box((x,y,.271),(w,l,.517),satin,.018,center,n=4)
            box((x*1.029,y*1.041,.268),(.037 if k else .141,.142 if k else .037,.525),foil,.006,center)
            for z in [.064,.44]:
                box((x*1.012,y*1.034,z),(.042 if k else .781,.634 if k else .035,.009),brass,.004,center)
        for k in range(2):
            star((sign*(.181+k*.109),-.327,.196+k*.122),.036 if k==0 else .024,softgold,center,arms=4,inner=.272)
            for j in range(3):ball((sign*(.136+k*.114+j*.039),-.324,.269-k*.139),.006,foil,center,q=6)
    box((0,0,.072),(.684,.524,.105),Q.mulberry,.035,center)
    cyl((0,-.353,.246),.114,.029,brass,.009,center,frontal,48)
    cyl((0,-.371,.246),.094,.016,Q.pinewood,.006,center,frontal,48)
    star((0,-.388,.246),.071,gold,center,inner=.465)
    lid=empty((0,.343,.509),center,name='Lid')
    box((0,-.343,.028),(.831,.704,.113),satin,.027,lid,n=5)
    box((0,-.343,-.013),(.835,.712,.02),foil,.007,lid)
    box((0,-.343,-.043),(.733,.53,.024),Q.mulberry,.009,lid)
    box((0,-.343,.035),(.149,.727,.129),foil,.015,lid)
    box((0,-.343,.035),(.846,.137,.127),foil,.014,lid)
    knot=bow((0,-.386,.191),.414,lid,deg(-58,0,-12),m=foil,drop=.91,border=gold)
    for s in [-1,1]:
        ribbon([(0,-.385,.127),(.113*s,-.477,.121),(.203*s,-.546,.123),(.24*s,-.676,.105),(.242*s,-.716,.029),(.211*s,-.724,-.128),(.24*s,-.738,-.188)],.067,foil,lid,twists=[0,.14,.12,.17,.14,.11,.32])
    magic=empty((0,-.008,.141),center,name='Treasure inside the box',scale=.0001)
    shine=lamp((0,-.082,.551),.0,'FFB34B',.188,par=center)
    boxes.append((center,lid,knot,magic,shine))
def gifts_open(i,v,tm=0):
    c,l,k,m,sh=boxes[i]
    # the loop springs free, then the back hinge rotates out of the way
    a=prog(v,.11,.57);b=prog(v,.37,.802)
    l.rotation_euler.x=-1.944*a-.076*hump(v,.49,.661)
    k.scale=(.414*(1-.254*prog(v,.04,.32)),.414*(1+.386*hump(v,0,.33)),.414*(1-.821*prog(v,.067,.267)))
    k.rotation_euler.z=-.201+.453*prog(v,.053,.364)
    c.rotation_euler.z=.049*sin(76*v)*hump(v,.009,.265)
    # 礼物弹出到位后稳稳面向观众展示，去除原有的高频左右晃动与上下抖动
    m.location.z=.153+.348*b+.043*hump(v,.742,.897)
    m.scale=(max(.0001,b+.053*hump(v,.692,.876)),)*3
    m.rotation_euler.z=-.04+.71*(1-b)-.21*sin(pi*b)
    sh.data.energy=3.625*hump(v,.221,.691)+b*.327
def train(count=5):
    global vermilion
    vermilion=Q.vermilion
    track()
    assert count in (3,5)
    for i in range(-(count//2),count//2+1):coach(.798*i)
    coach(.798*(count//2)+.878,True)
    roll(0)

