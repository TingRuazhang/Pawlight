from forest import *
import craft as C
import room as Q
import tree as T
import numpy as np
teddies=[];furmat={}
def fur_on_ellipsoid(p,d,par,pile,n,coat,seed=5,rot=zero):
    # physical curly fibres, with darker roots and a little variation along the nap
    rng2=np.random.default_rng(seed)
    norm=rng2.normal(0,1,(n,3)).astype(np.float32)
    norm/=np.linalg.norm(norm,axis=1)[:,None]+1.e-9
    scale=np.array(d,np.float32);surf=scale*norm
    normal=norm/scale;normal/=np.linalg.norm(normal,axis=1)[:,None]+1.e-9
    fuzz=rng2.normal(0,1,(n,3)).astype(np.float32)
    tangent=np.cross(normal,fuzz)
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]+1.e-9
    across=np.cross(normal,tangent)
    leng=pile*rng2.uniform(.54,1.22,n).astype(np.float32)[:,None]
    grain=np.cos(norm[:,1:2]*31+norm[:,2:]*14)*.23
    down=np.array([[.09,.04,-.33]],np.float32)
    base=surf-normal*pile*.08
    p1=base+(normal*.397+tangent*.198+across*.27+down*.41)*leng
    p2=base+(normal*.744+tangent*.473+across*(.024+grain)+down*.75)*leng
    p3=base+(normal*.81+tangent*.717-across*.232+down)*leng
    p4=base+(normal*.751+tangent*.844-across*.054+down*1.14)*leng
    curve=B.data.hair_curves.new('Plush fibres')
    curve.add_curves([5]*n)
    pts=np.stack([base,p1,p2,p3,p4],axis=1)
    curve.attributes['position'].data.foreach_set('vector',np.asarray(pts,np.float32).reshape(-1))
    thickness=curve.attributes.new('radius','FLOAT','POINT')
    radius=rng2.uniform(.035,.061,(n,1)).astype(np.float32)*pile*np.array([[1,.92,.75,.53,.129]],np.float32)
    thickness.data.foreach_set('value',radius.reshape(-1))
    curve.materials.append(coat)
    o=mob(curve,p,rot,par)
    return o
def plush(p,d,coat,par,n=6000,pile=.012,rot=zero):
    o=ball(p,d,mat(coat,.818,kind='wool'),par,rot,q=27)
    f=fur_on_ellipsoid(p,d,par,pile,n,mat(coat,.771,kind='velvet'),rng.randint(2,81000),rot)
    return o
def bearlove(par,detail=1,pose=0):
    root=empty(zero,par,name='Maple, a handmade teddy')
    honey='BC7542';darker='A55C32';creamF='F5C988';whiteF='FFE1AC'
    thread=mat('4D2418',.72,kind='wool');nose=mat('341512',.386,.022,0,'velvet')
    glossEye=mat('1C0D09',.11,.26,.004,'glaze')
    muffle=mat('AE0E1E',.796,0,.0,'knit');wine=mat('870F1D',.733,kind='wool');cotton=mat('FFE3B6',.745,kind='knit')
    satin=mat('EF5250',.7,kind='wool')
    size=1 if detail else .46
    plush((0,0,.25),(.22,.183,.246),honey,root,int(17814*size),.014)
    plush((0,-.134,.221),(.164,.065,.167),creamF,root,int(6411*size),.008)
    for s in [-1,1]:
        leg=empty((s*.19,-.126,.129),root,deg(-7,-12*s,8*s))
        plush((s*.006,0,.0),(.125,.169,.142),honey,leg,int(8982*size),.013)
        plush((s*.002,-.145,0),(.096,.034,.111),creamF,leg,int(2621*size),.006)
        ball((0,-.182,-.018),(.049,.009,.043),felt('A76547'),leg,q=16)
        for k in range(3):ball(((k-1)*.038,-.18,.047-abs(k-1)*.012),(.014,.007,.02),felt('AE7051'),leg,(0,.24*(k-1),0),q=12)
        for k in range(8):
            a=-.938+k*.263
            line([(.084*sn(a),-.169,-.096*cs(a)),(.084*sn(a+.108),-.169,-.096*cs(a+.108))],.0023,felt('A35A30'),leg)
        arm=empty((s*.159,-.008,.384),root,deg(0,0,0))
        v=V((s*.096,-.128,-.167))
        plush(v*.54,(.092,.087,.164),honey,arm,int(6213*size),.014,v.to_track_quat('Z','Y'))
        plush(v,(.093,.084,.087),honey,arm,int(4215*size),.012)
        ball(v+V((s*.007,-.074,.003)),(.054,.015,.057),felt('EFB97C'),arm)
        heart(v+V((s*.004,-.091,.001)),.032,felt('AD503A'),arm)
        if s==1:wave=arm
        else:other=arm
    # scarf is a stack of knitted loops in two shades of carmine
    for i in range(3):
        ring((0,-.009,.411+i*.039),.177,.047,wine if i==0 else muffle,root,deg(i*-3,(-1)**i*5,0),q=62,sc=(1,.945,1))
    for k in range(71):
        a=k*tau/71
        for direction in [-1,1]:
            pts=[]
            for j in range(8):
                t=j/7;phi=a+direction*.037*sin(t*pi*3);r=.218+.005*cs(t*3*pi)
                pts.append((r*sn(phi),-.011-r*.929*cs(phi),.384+.109*t-.017*sn(phi)))
            line(pts,.0041,muffle if k%4 else wine,root,res=2,bev=1)
    tail=empty((.091,-.186,.415),root,deg(-8,-18,0))
    box((0,-.024,-.114),(.103,.051,.229),muffle,.023,tail,n=6)
    for i in range(-4,5):
        line([(i*.01,-.051,.004),(i*.01,-.051,-.162),(i*.01+.004,-.048,-.208),(i*.012+.007,-.047,-.258+R(-.006,.019))],.0038,wine if i%2 else muffle,tail)
    for i in [-.151,-.178]:box((.002,-.054,i),(.098,.007,.011),cotton,.003,tail)
    ring((0,-.221,.393),.014,.004,gold,root,frontal,20)
    bell((0,-.231,.336),.034,root,deg(15,-9,0),ballgold)
    # a slightly tilted, broad, soft face
    neck=empty((0,-.006,.471),root)
    face=empty((0,-.015,.169),neck)
    for s in (-1,1):
        ear=empty((s*.196,.004,.161),face,deg(-4,-s*12,15*s))
        plush(zero,(.099,.075,.103),darker,ear,int(6700*size),.012)
        plush((0,-.053,0),(.068,.032,.066),creamF,ear,int(2604*size),.009)
        ball((0,-.079,0),(.043,.008,.043),felt('EAA679'),ear,q=14)
    plush(zero,(.269,.211,.216),honey,face,int(44881*size),.016)
    plush((0,-.178,-.046),(.136,.071,.097),whiteF,face,int(8477*size),.0085)
    # triangular velvet nose with a centre seam
    lathe((0,-.249,-.015),[(.006,-.03,0,0,.005),(.023,-.022,0,0,.016),(.042,-.001,0,0,.024),(.046,.014,0,0,.021),(.036,.024,0,0,.016),(.013,.029,0,0,.008)],nose,face,seg=31)
    ball((-.014,-.27,-.004),(.012,.002,.003),mat('8F5A44',.69),face,q=9)
    line([(0,-.248,-.036),(0,-.253,-.055),(0,-.251,-.075)],.0037,thread,face)
    eyes=[]
    for s in [-1,1]:
        # 更温暖上扬的微笑嘴角曲线 + 淡淡蜜桃绒毛腮红
        line([(0,-.252,-.076),(.022*s,-.249,-.087),(.044*s,-.243,-.079),(.064*s,-.237,-.058)],.0040,thread,face)
        ball((.138*s,-.188,-.036),(.034,.014,.022),felt('E88C78'),face,q=10)
        e=empty((.116*s,-.197,.02),face)
        ball(zero,(.026,.018,.028),glossEye,e,q=21)
        ball((-.007,-.016,.01),.0066,glow('FFF2D4',1.913),e,q=10)
        ball((.009,-.017,-.008),.003,glow('FFF1BF',.863),e,q=7)
        line([(.11*s,-.191,.078),(.134*s,-.179,.081),(.157*s,-.167,.073)],.0059,thread,face,rad=[.3,1,.28])
        eyes.append(e)
    for j in range(12):
        a=.205+j*.124
        line([(.0008,-.211*cs(k),.221*sn(k)) for k in [a,a+.066]],.0022,felt('824126'),face)
    teddies.append((root,neck,wave,other,eyes,pose,tail))
    return root
def lifelike(t,v=1):
    # 彻底移除原本三轴循环正弦“摇头晃脑”、身体上下伸缩与围巾无风乱摆的机械动画，
    # 让毛绒小熊稳重自然地正面向观众微笑；仅在礼盒开盖（pose!=0）时保留一次轻柔可爱的举手挥手打招呼。
    for root,neck,wave,other,eyes,pose,tail in teddies:
        k=t*6.283
        neck.rotation_euler=(.088,math.radians(-2.5 if not pose else 4.0),0.0)
        wave.rotation_euler.y=(-1.88-.14*sin(k*.85))*prog(v,.58,.82) if pose else -.091
        other.rotation_euler.y=.141
        root.scale.z=1.0
        tail.rotation_euler.y=-.339
def nook(show_bear=False):
    # plaid blanket and an open picture book by the fire
    rug=empty((-3.591,1.053,.223),rot=deg(0,0,7),scale=.943)
    for k in range(2):
        box((0,0,.071+k*.096),(1.282,.836,.137),felt('792431'),.064,rug,n=6)
        for x in [-.566,-.459,.461,.569]:box((x,-.008,.068+k*.094),(.031,.847,.146),Q.cloth2,.013,rug)
        for y in [-.33,-.287,.297,.346]:box((0,y,.07+k*.094),(1.296,.023,.146),Q.moss,.009,rug)
    for i in range(23):
        x=(i-11)*.052
        line([(x,-.373,.218),(x,-.431,.194),(x+.017,-.456,.127),(x+.009,-.468,.067+R(-.02,.024))],.011,Q.cloth2,rug)
    # 让坐于左下角壁炉毯子上的小熊转向正面对准观众镜头微笑（叠加 rug 7° ≈ +28° 朝向摄影机）
    seat=empty((-.085,.036,.242),rug,deg(0,0,21),scale=1.327)
    if show_bear:bearlove(seat,detail=1,pose=0)
    # open book in the pool of lamplight
    book=empty((-.219,-.642,-.023),rug,deg(0,0,-24))
    for s in [-1,1]:
        page=empty((s*.143,0,.062),book,deg(0,s*7,0))
        box((0,0,-.026),(.296,.408,.022),Q.pinewood,.009,page)
        box((0,0,0),(.272,.393,.042),Q.chalk,.016,page)
        for i in range(6):
            w=R(.13,.21)
            box((-.103+w*.5,-.129+i*.025,.026),(w,.004,.002),bronzedark,.0006,page)
        star((0,.079,.03),.055,bronze,page,deg(-90,0,0),arms=7)
    lampion((-.736,.073,.018),.706,rug)
    lamp((0,-1.689,1.49),11,'FFB473',1.12,(0,0,.692),rug)
    return rug

