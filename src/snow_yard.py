"""The west lawn. Two hand-packed snowballs, a knitted outfit, robin and a parcel sled."""
from winter_sets import *
import manor as M

fleece=mat("FFF2D6",.81,kind='wool')
hatred=mat('AB1026',.72,kind="knit")
hatblue=mat('175977',.73,kind="knit")
emerald=mat('196052',.68,kind="knit")
coal=gloss('271926')
ink=mat("241627",.39)
powder=mat("F5FAFF",.86,kind="snow",name="Frosted snowballs")
candy=gloss('D41627')
apricot=mat("F87819",.64,kind="clay")
def lump(p,r,seed):
    root=empty(p,name='Packed snow')
    rr=np.random.default_rng(seed)
    n=72
    a,b=np.meshgrid(np.linspace(0,tau,n,endpoint=False),np.linspace(-pi/2,pi/2,49))
    x=cs(a)*cs(b); y=sn(a)*cs(b); z=sn(b)
    factor=1+(.007*sn(8*x+7*y+2*z)+.005*sn(12*y-10*z)+.006*sn(6*z+4*x)+.002*sn(32*z-21*y+x))
    grid(x*r*factor,y*r*factor,z*r*factor*.987,powder,root,'Scoop',True)
    sc=Scatter([snow,mat('CDDFEE',.59),porcelain])
    for i in range(650):
        theta=rr.uniform(0,tau);lat=asin(rr.uniform(-1,1))
        v=V((cos(theta)*cos(lat),sin(theta)*cos(lat),sin(lat)*.987))
        sc.dot(v*(r*rr.uniform(.989,1.006)),r*rr.uniform(.005,.014),int(rr.choice([0,0,1,2])))
    sc.obj(root,True,'Snow crystals')
    return root

def robin(p,s):
    root=empty(p,rot=deg(0,0,42),name="Robin",scale=s)
    chest=mat('DE5826',.8,kind='felt');coat=mat("705045",.68,kind='felt')
    for sign in (-1,1):
        beam((sign*.025,0,.001),(sign*.026,0,.065),.004,bronzedark,root)
        for dx in [-.015,0,.015]:
            line([(sign*.025,0,.018),(sign*.025+dx,-.02,.016),(sign*.025+dx,-.025,-.006)],.003,bronze,root)
    ball((0,0,.086),(.071,.088,.071),coat,root,deg(-17,0,0))
    ball((0,-.031,.076),(.065,.067,.057),fleece,root)
    ball((0,-.046,.137),.063,coat,root)
    ball((0,-.072,.106),(.056,.041,.063),chest,root)
    for sign in (-1,1):
        ball((.046*sign,-.084,.15),.011,coal,root)
        ball((.048*sign,-.094,.154),.003,porcelain,root)
        ball((.063*sign,.022,.097),(.017,.086,.036),bark("523324"),root,deg(10,6*sign,-5*sign))
        ball((.019*sign,.101,.117),(.023,.112,.011),wood("443334"),root,deg(15,0,-6*sign))
    beam((0,-.094,.133),(0,-.151,.123),.016,bronzedark,root,.002)
    return root

def trimmings():
    for s in [-1,1]:
        eye=empty((s*.139,-.394,1.437),rot=deg(-9,0,s*14))
        ball(zero,(.044,.027,.049),coal,eye)
        ball((-.009,-.025,.014),.011,glow("FFF5DA",.72),eye,q=12)
        ball((.009,-.023,-.01),.003,ivory,eye,q=8)
        line([(s*.11,-.368,1.521),(s*.146,-.355,1.536),(s*.17,-.349,1.531)],.008,ink,rad=[.48,1,.26])
        cheek=empty((s*.239,-.345,1.328),rot=deg(0,0,s*33))
        ball(zero,(.058,.009,.023),mat('FAAA98',.76,kind='felt'),cheek,q=15)
        for j in [-1,0,1]:ball((.022*j,-.01,.003*sin(j*4)),.004,fleece,cheek,q=5)
        stem=[(.469*s,-.022,.70),(.683*s,-.045,.775),(.818*s,-.023,.91),(.91*s,-.012,.961),(.982*s,0,1.081)]
        line(stem,.026,bark("5A2F20"),rad=[1.44,1,.91,.76,.55])
        for i,k in enumerate([(-.018,.148),(.104,.045),(.219,.025)]):
            p=V(stem[2 if i==0 else 3]);end=p+V((s*k[0],.02,k[1]))
            line([p,p.lerp(end,.6)+V((.012*s,.02,0)),end],.015,barkM,rad=[1.26,.94,.46])
            if i==2:ball(p.lerp(end,.76)+V((0,0,.02)),(.06,.018,.018),snow)
        ball((s*.668,-.041,.786),(.03,.022,.024),trim,q=10)
        if s==1:
            line([(.94,.01,.995),(.985,-.012,.96),(1,-.01,.882)],.009,bronze)
            lampion((1,-.01,.536),.368)
            lamp((1,-.15,.686),3.3,'FFBA55',.125)
        else:robin((-1.02,.005,1.021),1.27)
    # A bent, ridged carrot, small lumps of coal following the sphere.
    root=empty((-.007,-.392,1.368),rot=deg(94,0,-37))
    lathe(zero,[(.054,0),(.066,.029),(.059,.081),(.046,.133),(.031,.192),(.008,.257,-.012),(.002,.267,-.015)],apricot,root,seg=48)
    for j in range(5):ring((0,0,.041+j*.035),.062-.0062*j,.0019,mat('EE7027',.76),root,deg(3,-5,0))
    for j in range(-4,5):
        x=j*.039; dz=-.111+.0035*j*j
        ball((x,-sqrt(.423**2-x*x-dz*dz),1.36+dz),.0125+.001*cos(j),ink,q=10)
    for i,z in enumerate([.775,.599,.418]):
        y=-sqrt(.589**2-(z-.495)**2)
        root=empty((.055+.012*sin(i*1.127),y-.003,z),rot=(-.48+.31*i,.12*i,.07))
        cyl(zero,.045,.02,wood("4A2624"),.008,root,frontal,36)
        ring((0,-.012,0),.033,.0035,brass,root,frontal,q=28)
        for s in (-1,1):
            line([(-.012,-.015,.009*s),(0,-.019,0),(.012,-.015,-.009*s)],.0032,linen,root)

def knitted_cap(basecolor):
    h=empty((0,0,1.615),rot=deg(-6,-8,3),name='Knit beanie')
    profile=[(.353,-.084),(.373,.004),(.364,.077),(.333,.147),(.276,.229),(.176,.286),(.028,.325),(.008,.333)]
    lathe(zero,profile,basecolor,h,seg=84)
    for i in range(78):
        a=tau*i/78
        line([((r+.002)*cos(a+.12*z),(r+.002)*sin(a+.12*z),z) for r,z in profile[1:-2]],.005,basecolor,h,rad=[1,1,1,.8,.55])
    for k in range(14):
        a=tau*k/14
        for j in range(-2,3):
            z=.135+.017*(2-abs(j))
            r=.34-(z-.135)*.65
            ball(((r+.009)*sin(a+.036*j),-(r+.009)*cos(a+.036*j),z),(.009,.009,.013),fleece,h,q=7)
    ring((0,0,-.018),.367,.044,fleece,h,q=96,sc=(1,1,1.64))
    for j in range(112):
        a=j*tau/112
        line([(.401*sin(a),-.401*cos(a),-.058),(.413*sin(a+.01),-.413*cos(a+.01),-.011),(.396*sin(a+.019),-.396*cos(a+.019),.038)],.009,fleece,h)
    ball((0,.005,.35),.105,fleece,h,q=28)
    for j in range(113):
        a=j*2.4;b=asin(2*(j+.5)/113-1)
        ball((.096*sin(a)*cos(b),.096*cos(a)*cos(b),.347+.095*sin(b)),R(.011,.026),fleece,h,q=7)
    T.flake((.07,-.355,.143),.051,h,ivory).rotation_euler=deg(-27,0,12)

def hat(style):
    if style==0:knitted_cap(hatred)
    if style==1:
        root=empty((.015,0,1.593),rot=deg(-5,9,0))
        black=mat("183249",.71,kind="felt")
        cyl(zero,.477,.051,black,.019,root,q=90)
        ring((0,0,.004),.47,.0075,brass,root,q=96)
        lathe(zero,[(.303,.003),(.291,.095),(.304,.288),(.321,.389),(.32,.412),(.3,.421)],black,root,seg=92)
        cyl((0,0,.099),.305,.131,Q.vermilion,.009,root,q=80)
        for z in [.043,.157]:ring((0,0,z),.304,.005,gold,root,q=76)
        for j in range(5):
            sprig((-.21,-.218,.111),(-.19+.062*j,-.04,.022+.043*j),root,j%3,n=390)
        for x,z in [(-.207,.119),(-.242,.086),(-.184,.079)]:ball((x,-.241,z),.038,ruby,root)
        ball((.112,.083,.423),(.181,.133,.029),snow,root)
    if style==2:
        root=empty((0,0,1.57),rot=deg(-4,5,-12))
        caps=[(.373,-.016),(.378,.058),(.342,.126,.041),(.296,.219,.089),(.208,.302,.154),(.138,.356,.226),(.042,.393,.31)]
        lathe(zero,caps,hatblue,root,seg=84)
        line([(.201,0,.277),(.34,0,.29),(.472,-.011,.221),(.51,-.034,.097),(.526,-.049,.011)],.124,hatblue,root,rad=[.96,1,.72,.44,.2])
        ball((.53,-.043,.005),.096,fleece,root)
        ring((0,0,0),.381,.056,fleece,root,sc=(1,1,1.348))
        for i in range(9):
            a=.566*(i-4)
            T.flake((.351*sin(a)+.049,-.351*cos(a),.15),.041,root,ivory).rotation_euler=deg(-23,0,a*180/pi)

def scarf(style):
    m=[emerald,hatred,hatblue][style]
    pivot=empty((0,0,1.032),rot=deg(-5,2,-3))
    for i in range(3):
        ring((0,0,(i-1)*.056),.353-.014*i,.063,m,pivot,q=96,sc=(1,1.015,1.025))
    for i in range(126):
        a=tau*i/126
        pts=[]
        for j in range(7):
            z=-.076+j*.024;u=a+.013*(-1)**j;r=.402-.28*z+.004*sin(j*1.16)
            pts.append((r*sin(u),-r*cos(u)*1.023,z))
        line(pts,.0075,m,pivot)
    # Each scarf end drapes over the curvature of the torso.
    for k in (0,1):
        def path(t,dx=0):
            x=-.23-.108*t+.021*sin(t*5)+k*(.162-.026*t)+dx
            z=1.054-(.429+.131*k)*t+.038*dx
            y=-sqrt(max(.009,.612**2-x*x-(z-.495)**2))-.011-.036*k-.116*exp(-t*14)
            return (x,y,z)
        ribbon([path(j/19) for j in range(20)],.168,m,ww=[.94]*20,curv=.087)
        for j in range(-5,6):
            dx=j*.0134
            line([add(path(i/30,dx),(0,-.015,0)) for i in range(31)],.0033,m)
            x,y,z=path(1,dx)
            line([(x,y,z+.016),(x-.006,y-.012,z-.028),(x-.013+.007*sin(j),y-.016,z-.064+.009*cos(j*2.1))],.006,m)
        for t in [.826,.893]:
            line([add(path(t,u*.01),(0,-.019,0)) for u in range(-8,9)],.009,fleece)
    ball((-.173,-.355,1.03),(.126,.096,.117),m,rot=deg(0,17,0))
    ring((-.173,-.439,1.035),.06,.009,brass,rot=frontal)
    star((-.173,-.449,1.037),.048,softgold)


def sleigh(p,ang,s):
    root=empty(p,rot=deg(0,0,ang),scale=s)
    paint=mat("99212F",.32,.19,kind="lacquer")
    for sg in (-1,1):
        a=sg*.185
        line([(-.55,a,.039),(-.317,a,.036),(.38,a,.036),(.609,a,.087),(.71,a,.216),(.626,a,.286),(.591,a,.22)],.029,bronze,root)
        line([(-.55,a-.013,.054),(.369,a-.013,.055),(.63,a-.013,.119),(.71,a-.013,.215)],.008,gold,root)
        beam((.466,a,.216),(.641,a,.26),.023,paint,root)
        for x in [-.39,.31]:
            bar((x,a,.051),(x+.048,a,.21),.056,.058,paint,.011,root)
    for i in range(-2,3):
        box((-.039,.102*i,.228),(1.037,.091,.045),wood("A14828"),.014,root)
        for j in [-1,1]:ball((.387*j,.102*i,.245),.012,brass,root,q=8)
    for x in [-.354,.318]:box((x,0,.201),(.109,.53,.051),paint,.011,root)
    for x,y,z,d,m,b,a in [(-.262,.043,.249,(.448,.38,.369),Q.moss,gold,-4),(.198,.067,.25,(.401,.314,.266),Q.vermilion,gold,2),(-.224,.037,.619,(.295,.28,.198),scarlet,ivory,9),(.122,-.056,.527,(.215,.214,.18),ivory,ruby,14)]:
        Q.gift((x,y,z),d,m,b,root,a,1)
    line([(.662,.183,.217),(.737,.09,.078),(.806,-.121,.017),(.781,-.354,.014),(.604,-.531,.021),(.677,-.194,.216)],.011,linen,root)
    for j in range(7):
        sprig((-.453,.051,.297),(-.338+.041*j,-.193+.036*j,.144+.03*j),root,j%4)
    bow((-.464,-.216,.408),.195,root,deg(0,14,0),scarlet,1,border=gold)

def snowfield():
    x,y=np.meshgrid(np.linspace(-4.4,4.4,281),np.linspace(-3.2,5.1,263))
    z=.008*sn(8.43*x+3*y)+.005*cs(13*y-9*x)+.003*sn(22*y+15*x)
    z+=.032*cs(3.41*x-1.6*y)*np.clip(abs(x)-.85,0,1.3)+np.clip(y-.66,0,1.72)*(.092+.053*cs(5*x+y*1.3))
    for j in range(10):
        xx=.81+.212*sn(j*1.01)+.105*j
        yy=-1.52+j*.363
        z-=.028*np.exp(-(((x-xx)+.27*(y-yy))/.069)**4-((y-yy)/.127)**4)
    grid(x,y,z,snow)
    box((0,13,-.242),(80,40,.34),snow)
    # A trail of low guide lights and evergreens leads back up to the front steps.
    for i in range(11):
        u=i/10
        y=2.9+15.93*u
        x=4.22-4.12*(1-u)**1.39+.473*sin(u*7.7)
        for side in (-1,1):
            xx=x+side*.866
            ball((xx,y,.06),(.226,.216,.135),snow,q=10)
            cyl((xx,y,.232),.046,.173,bronzedark,.008,q=12)
            cyl((xx,y,.287),.057,.069,glow("FFB545",3.9),.012,q=14)
            ball((xx,y,.35),(.079,.076,.044),snow,q=10)
            if i%2==0:lamp((xx,y,.303),4.3,"FFAB53",.13)
    for i in range(94):
        x=R(-6,6);y=R(1.6,4)
        ball((x,y,.019),(R(.17,.641),R(.203,.47),R(.081,.35)),snow,q=14)
    for s in (-1,1):
        for j in range(12):
            ball((s*R(1.88,2.52),R(-1.26,.62),.031),(R(.154,.307),R(.155,.44),R(.044,.144)),snow,q=16)

def environment():
    # The house sits across the winter lawn, full 3D geometry in shallow focus.
    palace=S.prefab('Winter manor',M.building)
    S.instance(palace,(4.17,21.8,.32),rot=deg(0,0,-10),size=.257)
    for o in palace.objects:
        if o.type=='LIGHT':o.data.energy*=.12
    sky=gradient("6194B6","051435",1.14,mid=(.37,"26508C"))
    invisible(box((0,48,5),(132,.3,25),sky))
    scatter=Scatter([glow('BFD8FF',3),glow('FFF3C7',6)])
    for i in range(450):
        scatter.dot((R(-24,24),40,R(1,10)),R(.004,.033),rng.randrange(2))
    invisible(scatter.obj(smooth=True))
    for j in range(34):
        x=R(-15,15);y=R(10,17)
        if abs(x-3)<6:continue
        snowfir((x,y,-.12),R(2.42,6.53),shape=j%3)
    for j,(x,y,h) in enumerate([(-2.87,1.99,3.349),(-2.465,3.68,2.862),(-3.849,4.513,4.252),(-1.748,4.681,2.019),(2.28,1.465,2.379),(3.094,1.81,3.705),(3.818,4.361,4.76)]):
        G.ever((x,y,.061),h,2 if j in [0,5] else 1,1 if j in [0,4] else 0,1.01,2)
    for i in range(9):snowfir((-6+i*.63,6.464,-.03),R(1.03,2.76),shape=i%2)
    G.deer(-1,-1.42,3.017,.201,.475)
    G.lampstand((1.815,1.123,.013),.512)
    # Snow capped fence with festoon lights.
    for j in range(-4,5):
        x=j*1.213; y=1.547+.25*cos(j*1.42)
        hp=.71+.038*cos(j)
        box((x,y,.341),(.095,.106,.782),green,.016)
        for z,r,h,m in [(hp,.085,.027,brass),(hp+.039,.066,.049,walnut),(hp+.081,.086,.041,gold)]:
            cyl((x,y,z),r,h,m,.011,q=12)
        ball((x,y,hp+.135),.079,brass)
        ball((x,y,hp+.194),(.085,.089,.045),snow,q=14)
        if j==-4:continue
        py=1.547+.25*cos((j-1)*1.42)
        for h in [.272,.523]:
            bar((x-1.214,py,h),(x,y,h),.037,.066,wood("4A302A"),.009)
            line([(x-1.215,py,h+.037),(x-.633,(y+py)*.5,h+.044),(x,y,h+.036)],.021,snow)
        ps=swag((x-1.21,py-.079,.748),(x,y-.079,hp+.02),.243)
        garland(ps,.064,density=.67,balls=True,bulbs=False)
        fairy([v+V((0,-.061,0)) for v in ps],17,.014,drop=.009,sockets=False)
    for k in [-1,1]:
        a=(k*3.211,.597,2.663)
        b=(k*.289,.942,2.758)
        ps=swag(a,b,.501)
        fairy(ps,24,.024,drop=.026)
        for i in range(10):
            p=ps[2*i]
            height=R(.061,.32)
            beam(p,p-V((0,0,height)),.002,brass,q=7)
            if i%2:star(p-V((0,0,height)),R(.022,.048),pick(lights))
            else:ball(p-V((0,0,height)),.029,pick([ruby,ballgold]))
    snowfield()
    sleigh((-1.564,-.133,.008),-21,.91)
    for p,s in [((1.485,-.321,.009),.696),((1.782,-.519,.055),.486),((-1.903,-.686,.054),.494)]:
        lampion(p,s)
    # A little red snow shovel resting against the rail.
    shovel=empty((1.331,.356,.015),rot=deg(-15,12,17))
    panel(zero,[(-.13,0),(.13,0),(.107,.236),(-.107,.236)],.027,candy,.016,shovel)
    for x in [-.062,0,.062]:bar((x,-.016,.03),(x*.78,-.016,.206),.011,.011,ruby,.004,shovel)
    cyl((0,0,.479),.021,.66,cedar,.009,shovel)
    for z in [.236,.772]:ring((0,0,z),.023,.008,brass,shovel)
    line([(-.056,0,.888),(.056,0,.888),(.056,0,.827),(0,0,.78),(-.056,0,.827)],.018,candy,shovel,loop=True)
    ball((-.019,-.051,.019),(.127,.12,.064),snow,shovel)
    for i in range(4):
        p=(R(1.26,1.791),R(-.68,-.569),.058)
        ball(p,.061 if i!=2 else .081,pick([ruby,ballgold]))
    for side in (-1,1):
        for i in range(29):
            p=(side*R(1.774,2.41),R(-1.71,-.952),R(-.057,.162))
            sprig(p,(-side*R(.12,.38),R(-.31,.27),R(-.03,.24)),None,i%4,n=712)
            if i%2:
                for j in range(3):ball(add(p,(-side*.087+R(-.023,.024),R(-.03,.026),.089+R(-.03,.026))),.023,ruby,q=10)
        for i in range(6):
            p=(side*R(1.592,2.161),R(-1.679,-1.414),R(.122,.196))
            ball(p,R(.014,.028),pick(lights),q=8)
    for i in range(18):ball((R(-2.06,2.11),R(.06,1.1),-.052),(R(.078,.278),R(.055,.242),R(.063,.13)),snow,q=12)
    for i in range(35):
        x=R(-.72,.72);y=R(-.584,-.262)
        ball((x,y,0),(R(.012,.065),R(.012,.074),R(.008,.025)),powder,q=8)

def rig():
    expose("6F9BD9",.325,.015)
    camera((.113,-5.84,1.789),(0,0,.998),42.4,.986,(0,-.238,1.16))
    suns((-9,-3,14),'78A5FA',.652,.266)
    lamp((-3.25,.78,5.77),399,"6C9FEB",4,(.5,0,.95))
    lamp((-2.52,-2.14,3.168),97,"FFCB89",2.55,(0,0,.78))
    lamp((3.725,.59,3.74),232,"FFB460",2.83,(0,0,1.08))
    lamp((.354,-3.11,1.953),19,"F6E7CB",2,(0,0,1.12))
    lamp((-.48,.764,1.733),27,"FFD8A3",.834,(0,0,.677))
    lamp((-1.46,-.667,.74),9.78,"FFAC59",.415)
    lamp((4,10,8),730,"AFCBFF",8,(4,21,3))
    B.context.view_layer.update()

def build():
    rig()
    if not variant.startswith("icon"):environment()
    body=lump((0,0,.495),.589,14)
    head=lump((0,0,1.36),.423,21)
    detail=group('Carrot and coal',trimmings)
    clothes=[group("Scarf and hat",lambda s:(scarf(s),hat(s)),s) for s in range(3)]
    def pose(stage,t=0):
        # Integrate the rolling angle against distance/radius. Slow to a stop on the packed track.
        u=1 if stage>0 else sm(t)
        r=.317+.272*u
        body.location=(-(1-u)*.707,-.429*(1-u),.495-(1-u)*.217)
        body.scale=(r/.589,)*3
        axis=V((-.429,.707,0)).normalized()
        body.rotation_euler=Quaternion(axis,.827/.272*log(r/.589)).to_euler()
        v=1 if stage>=2 else (sm(t) if stage==1 else 0)
        # The snowball lifts over the body before settling. Most horizontal travel
        # happens above the shoulder so the two surfaces never pass through one another.
        swing=prog(v,.25,.92)
        height=.188+1.172*v+2.041*v*(1-v)+.215*sin(pi*v)**2
        head.location=(.872*(1-swing),-.531*(1-swing),height)
        head.scale=(.516+.484*sm(2*v),)*3
        head.rotation_euler.y=1.39*(1-v)
        hide(detail,stage<3)
        for i,grp in enumerate(clothes):hide(grp,stage!=i+4)
    save_meta("yard",{"seed":px((-.707,-.429,.278)),"head":px((.872,-.531,.188)),"coal":px((0,-.43,1.349)),"belly":px((0,-.59,.563)),"cap":px((0,0,1.794))})
    if variant.startswith("icon"):
        alpha()
        crop([420,20,1500,1000])
        for i in range(3):
            pose(i+4)
            plate("mini"+str(i))
    elif variant.startswith("roll"):
        k=int(variant[-1])
        area=[[360,414,1300,1046],[634,18,1552,1028]][k]
        crop(area)
        count=[90,84][k]
        for j in range(count):
            if (directory/f"roll{k}/{j:04d}.png").exists():continue
            pose(k,j/(count-1))
            plate(f"roll{k}/{j:04d}")
    else:
        for i in (range(7) if variant=="all" else map(int,variant.split(','))):
            pose(i)
            plate("yard"+str(i))

