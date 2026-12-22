from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from inside import *
import bears as soft
import gifts as G
from forest import *
cue=[]
def snowglass():
    m=mat('A7DCFF',.108,.384,.016,name='Handblown glass')
    nodes,L=C.nodes(m);s=shader(m);out=next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
    mixN=nodes.new('ShaderNodeMixShader')
    tr=nodes.new('ShaderNodeBsdfTransparent')
    hue=nodes.new('ShaderNodeFresnel');hue.inputs[0].default_value=1.293
    L(hue.outputs[0],mixN.inputs[0]);L(tr.outputs[0],mixN.inputs[1]);L(s.outputs[0],mixN.inputs[2])
    L(mixN.outputs[0],out.inputs[0])
    return m
def seaglass(o):
    # working snow globe with a moving yacht
    globe=empty((0,0,.478),o,name='An ocean in winter')
    lathe((0,0,-.483),[(.274,0),(.337,.023),(.341,.058),(.302,.088),(.289,.152),(.31,.18),(.312,.21)],Q.pinewood,globe,seg=59)
    for z,r in [(-.439,.339),(-.389,.299),(-.278,.311)]:ring((0,0,z),r,.013,gold,globe,q=52)
    for j in range(19):
        a=j*tau/19
        star((.299*sn(a),-.299*cs(a),-.346),.025,brass,globe,rot=(0,0,a),inner=.369,arms=4)
    ball(zero,.414,snowglass(),globe,q=42)
    # glints on the curved surface
    for s in [-1,1]:
        a=1.131*s
        pts=[(.412*sn(a)*cs(t),-.412*cs(a)*cs(t),.412*sn(t)) for t in np.linspace(.114,.851,11)]
        line(pts,.007,glow('FFEBC8',1.22),globe,rad=[.042,.174,.412,.803,1,.97,.959,.738,.47,.23,.033])
    lathe(zero,[(.286,-.284),(.349,-.207),(.378,-.146),(.375,-.122),(.271,-.103),(.139,-.125),(.02,-.123)],gloss('0D736F'),globe,seg=56)
    for j in range(17):
        t=tau*j/17
        line([(.286*sn(t+a),-.281*cs(t+a),-.106+.004*cs(27*a+j)) for a in np.linspace(0,R(.122,.293),8)],.0046,glow('C9F2EC',.607),globe,rad=[.1,.69,.97,1,.93,.87,.63,.1])
    boat=empty((0,-.036,-.104),globe)
    panel((0,0,0),[(-.185,.069),(-.144,.003),(.114,.003),(.197,.082)],.089,Q.vermilion,.009,boat)
    line([(-.189,-.049,.069),(-.037,-.051,.078),(.199,-.05,.081)],.0078,ivory,boat)
    beam((0,0,.064),(0,0,.389),.006,brass,boat)
    panel((0,0,0),[(-.011,.108),(-.011,.348),(-.151,.123)],.016,ivory,.004,boat)
    panel((0,0,0),[(.012,.108),(.014,.329),(.159,.113)],.014,glow('F4DA9D',.613),.003,boat)
    panel((0,0,0),[(.003,.386),(.117,.367),(.003,.352)],.008,scarlet,.002,boat)
    moon=ball((-.167,.147,.162),(.069,.046,.069),glow('FFE18E',2.24),globe)
    frost=empty(zero,globe)
    for i in range(76):
        p=V((R(-1,1),R(-1,1),R(-.27,1)))
        if p.length>1:p.normalize()
        p*=R(.256,.383)
        if p.y>-.196 or abs(p.x)>.136:ball(p,R(.002,.009),pick([ivory,lights[0],glow('A6E5FF',1.1)]),frost,q=6)
    def animate(t,v):
        frost.rotation_euler.z=t*.643
        boat.rotation_euler.y=.078*cos(t*4.85);boat.location.z=-.106+.008*sin(t*4.85)
        globe.rotation_euler.z=-.087+.089*sin(t*2.7)
    cue.append(animate)
def marshmallow(o):
    root=empty((-.014,0,.011),o,deg(0,0,-4),scale=1.114)
    M=gloss('10534F')
    lathe(zero,[(.167,0),(.197,.011),(.202,.063),(.265,.131),(.276,.257),(.274,.368),(.255,.405),(.241,.411),(.228,.389),(.223,.166),(.153,.049)],M,root,seg=56)
    ring((0,0,.4),.248,.012,brass,root,q=55)
    for z,r in [(.073,.219),(.106,.251)]:ring((0,0,z),r,.0048,gold,root)
    line([(.243,0,.322),(.379,0,.346),(.433,0,.266),(.387,0,.169),(.248,0,.136)],.033,M,root)
    cyl((0,0,.372),.231,.018,gloss('492017'),.004,root)
    T.flake((0,-.278,.246),.101,root,ivory)
    for a in np.linspace(-1.32,1.32,13):
        ball((.271*sin(a),-.271*cos(a),.156),.007,brass,root,q=8)
    for j in range(13):
        a=R(-2.87,2.994)
        cyl((sin(a)*.177,cos(a)*.177,.412),R(.026,.049),R(.04,.087),Q.sugar,.011,root,deg(R(-22,43),R(-31,32),R(-23,48)),14)
    cane=empty((-.167,.027,.378),root,deg(0,-11,0))
    mid=[(0,0,.0),(0,0,.143),(0,0,.239),(-.032,0,.311),(-.092,0,.304),(-.113,0,.249)]
    line(mid,.023,ivory,cane,res=8)
    for j in range(6):cyl((0,0,j*.042+.021),.0236,.019,scarlet,.003,cane,deg(0,-11,0),q=15)
    for j in [-1,1]:ring((-.059+j*.043,0,.289),.023,.008,scarlet,cane,deg(0,j*31,0),q=14)
    pet=empty((.031,-.052,.446),root)
    ball(zero,(.118,.113,.121),Q.sugar,pet,q=27)
    for s in [-1,1]:
        ball((s*.083,0,.087),.038,Q.sugar,pet)
        ball((s*.048,-.109,.007),(.009,.009,.013),gloss('2B100A'),pet,q=14)
        ball((s*.073,-.089,-.018),(.02,.012,.009),mat('FA9B86',.742),pet,q=9)
        ball((s*.093,-.061,-.074),(.044,.046,.046),Q.sugar,pet,q=12)
        line([(0,-.118,-.019),(s*.014,-.117,-.026),(.024*s,-.116,-.018)],.0026,'592617',pet)
    ball((0,-.118,-.009),(.012,.009,.007),gloss('562010'),pet)
    mini=heart((.09,-.012,.703),.051,scarlet,root,deg(-7,-12,1))
    def animate(t,v):
        a=prog(v,.644,.898)
        pet.location.z=.344+.134*a+.014*sin(t*5.7)
        pet.rotation_euler.y=.094+.148*sin(t*3.48)
        mini.scale=(max(.001,a),)*3;mini.location.z=.594+.162*a+.024*sin(t*3.85);mini.rotation_euler.z=.189*cos(t*4.67)
    cue.append(animate)
def carousel(o):
    # A clockwork merry-go-round. Each mount rides its own eccentric cam.
    base=empty((0,0,.014),o,scale=.99)
    lake=mat('004B46',.227,.39,.036,'glaze')
    wine=mat('A4051F',.26,.28,.044,'lacquer')
    sand=mat('FFE3A0',.38,.14,.087,'glaze')
    filament=glow('FFD68A',3.31)
    lathe(zero,[(.239,0),(.356,.012),(.38,.041),(.353,.062),(.347,.128),(.38,.147),(.384,.166),(.351,.184)],lake,base,seg=86)
    for z,r,w in [(.031,.379,.012),(.054,.358,.0075),(.129,.358,.009),(.157,.382,.01),(.182,.355,.006)]:
        ring((0,0,z),r,w,gold,base,q=80)
    for j in range(24):
        a=tau*j/24
        star((.35*sin(a),-.35*cos(a),.092),.03,gold,base,(0,0,a),inner=.36,arms=4)
        ball((.35*sin(a+.131),-.35*cos(a+.131),.092),.0077,filament,base,q=6)
    rotor=empty(zero,base)
    cyl((0,0,.192),.347,.022,wine,.006,rotor,q=64)
    ring((0,0,.205),.309,.0044,gold,rotor,q=64)
    lathe(zero,[(.107,.197),(.113,.225),(.078,.254),(.046,.278),(.039,.541),(.069,.593),(.145,.625)],brass,rotor,seg=41)
    for i in range(4):
        line([(.043*sin(u*8+pi*i*.5),.043*cos(u*8+pi*i*.5),.283+u*.247) for u in np.linspace(0,1,18)],.0052,wine,rotor)
    riders=[]
    for j in range(5):
        phase=tau*j/5
        row=empty((.238*sin(phase),-.238*cos(phase),.0),rotor,(0,0,phase))
        beam((0,0,.204),(0,0,.624),.0089,gold,row,q=12)
        for z in [.216,.559,.592]:ball((0,0,z),(.014,.014,.026),gold,row,q=10)
        h=empty((0,0,.36),row)
        riders.append((h,phase))
        fur=porcelain if j%2==0 else mat('E6B677',.275,.12,.026,'glaze')
        # Carved horses, curved neck, bridle and gilt hooves
        ball((-.004,0,.01),(.096,.038,.045),fur,h,q=17)
        ball((.062,0,.059),(.036,.032,.069),fur,h,deg(0,25),q=15)
        ball((.098,0,.102),(.047,.025,.025),fur,h,deg(0,23),q=16)
        ball((.036,.0,.077),(.029,.033,.059),gold,h,deg(0,25),q=14)
        line([(-.073,0,.026),(-.116,0,.025),(-.14,0,-.013),(-.173,0,-.023)],.02,brass,h,rad=[.36,1,.732,.067])
        ball((-.02,0,.049),(.049,.041,.013),wine,h,q=16)
        for s in (-1,1):
            ball((.092,s*.023,.109),.0059,ebony,h,q=9)
            ball((.074,s*.014,.131),(.008,.009,.019),fur,h,deg(-17*s,-21),q=8)
            ball((-.019,.038*s,.026),(.029,.008,.024),wine,h,q=10)
            star((-.017,s*.048,.028),.013,gold,h,arms=4)
            line([(.111,.024*s,.112),(.101,.024*s,.074),(.048,.039*s,.029),(.009,.036*s,.045)],.0037,brass,h)
            for x1,x2,x3 in [(.045,.091+.014*s,.086+.034*s),(-.061,-.089-.018*s,-.104-.028*s)]:
                tip=(x3,s*.026,-.074 if s==-1 else -.053)
                line([(x1,s*.021,.008),(x2,s*.024,-.027),tip],.013,fur,h,rad=[1.21,.86,.54])
                ball(tip,(.012,.011,.011),gold,h,q=8)
    cyl((0,0,.627),.381,.046,lake,.012,rotor,q=72)
    cyl((0,0,.661),.397,.03,wine,.007,rotor,q=72)
    for z,r,w in [(.605,.379,.009),(.65,.397,.009),(.675,.39,.009)]:
        ring((0,0,z),r,w,brass,rotor,q=72)
    for j in range(12):
        mount=empty(zero,rotor,(0,0,j*tau/12))
        panel((0,-.382,.605),[(-.101,.035),(-.094,-.01),(-.052,-.026),(0,-.043),(.052,-.026),(.094,-.01),(.101,.035)],.031,lake,.007,mount)
        line([(-.104,-.394,.615),(-.064,-.401,.587),(0,-.403,.57),(.064,-.401,.587),(.104,-.394,.615)],.0061,gold,mount)
        star((0,-.409,.61),.027,filament,mount)
        for s in (-1,1):
            ball((s*.062,-.409,.616),.011,gold,mount,q=9)
        ball((.102,-.383,.588),.014,filament,mount,q=9)
        v=[];f=[];e=[]
        for i in range(10):
            t=i/9;rr=.396*(1-t)+.009*t;zz=.67+.145*(.61*t+.39*t**2)
            for k in range(8):
                a=(k/7-.5)*tau/12
                pos=(rr*sin(a),-rr*cos(a),zz+.009*sin(k*pi/7)*(1-t))
                v.append(pos)
                if k==0:e.append(pos)
                if i and k:
                    p=len(v)-1;f.append((p-9,p-8,p,p-1))
        mesh(v,f,sand if j%2 else wine,par=mount,smooth=True)
        line(e,.0058,gold,mount)
    ball((0,0,.806),.041,gold,base)
    star((0,0,.884),.069,softgold,base,inner=.49)
    def animate(t,v):
        rotor.rotation_euler.z=1.311*t-.648
        for horse,phase in riders:
            horse.location.z=.361+.043*sin(phase*2+5.25*t)
            horse.rotation_euler.y=-.062+.069*cos(phase*2+5.25*t)
    cue.append(animate)

def envelope(o):
    vellum=mat('FFF2C9',.61,0,.051,'paper')
    linen=mat('EDD1A0',.691,.031,.041,'paper')
    flapM=mat('FFE7B7',.649,0,.027,'paper')
    strip=mat('16524A',.44,.22,.047,'glaze')
    wax=mat('AB081A',.28,.17,.059,'lacquer')
    red=mat('6A1119',.45,.138,.059,'paper')
    holder=empty((0,-.013,.018),o,deg(-7,-6,-3))
    # Inset folded stock and a separate hinged flap carrying the wax seal.
    box((0,.042,.291),(.867,.024,.529),linen,.011,holder)
    for s in (-1,1):
        panel((0,-.051,0),[(s*.434,.554),(s*.434,.026),(s*.017,.277)],.014,linen,.005,holder)
        line([(s*.432,-.061,.533),(s*.057,-.061,.287)],.005,gold,holder,smooth=False)
    panel((0,-.065,0),[(-.433,.028),(-.433,.053),(-.076,.318),(0,.337),(.076,.318),(.433,.053),(.433,.028)],.014,flapM,.005,holder)
    line([(-.427,-.076,.035),(-.044,-.076,.307),(.044,-.076,.307),(.427,-.076,.035)],.0046,gold,holder,smooth=False)
    for j in range(13):
        for s in [-1,1]:
            x=(.027+j*.027)*s
            ball((x,-.078,.054),.0042,brass,holder,q=6)
    star((0,-.08,.056),.022,gold,holder,inner=.285,arms=4)
    for s in [-1,1]:
        sp=empty((s*.286,-.084,.11),holder,deg(0,s*49))
        line([(0,0,-.052),(.008,0,.001),(0,0,.134)],.004,brass,sp)
        for k in range(6):
            ball(((-1)**k*.016,0,.025*k),(.011,.005,.033),strip if k%2 else softgold,sp,deg(0,(-1)**k*43),q=10)
        for j in [-1,1]:
            ball((.014*j,-.009,.008+.01*j),.018,wax,sp,q=12)
    hinge=empty((0,-.057,.554),holder)
    panel((0,-.02,0),[(-.434,.0),(-.434,-.018),(-.044,-.299),(0,-.309),(.044,-.299),(.434,-.018),(.434,0)],.015,vellum,.006,hinge)
    for y in [-.031,-.009]:
        line([(-.411,y,-.014),(0,y,-.295),(.411,y,-.014)],.005,gold,hinge,smooth=False)
    center=empty((0,-.045,-.257),hinge,deg(0,8))
    pts=[]
    for i in range(60):
        a=tau*i/60;r=.108+.004*sin(a*7)+.003*sin(a*5+2)+.003*sin(a*12)
        pts.append((r*sin(a),r*cos(a)))
    panel(zero,pts,.035,wax,.011,center)
    ring((0,-.018,0),.089,.009,wax,center,frontal,q=50)
    ring((0,-.021,0),.077,.0027,brass,center,frontal,q=48)
    T.flake((0,-.024,0),.061,center,softgold)
    # A small hand-lettered date rises with the first leaf.
    card=empty((0,0,.266),holder)
    box((0,0,-.031),(.779,.013,.496),vellum,.006,card)
    line([(-.375,-.009,-.268),(-.375,-.009,.205),(.375,-.009,.205),(.375,-.009,-.268)],.004,gold,card,False,loop=True)
    for s in [-1,1]:
        for i in range(3):star(((.234+.044*i)*s,-.012,.077+.043*sin(i*2.7)),.016 if i!=1 else .027,brass,card,inner=.336,arms=4)
        line([(.064*s,-.013,.154),(.165*s,-.013,.154),(.244*s,-.013,.145)],.0022,gold,card)
        line([(.025*s,-.013,-.012),(.136*s,-.013,-.017),(.216*s,-.013,-.012)],.0026,gold,card)
    star((0,-.015,.155),.031,softgold,card,arms=5)
    font=B.data.curves.new('To the year ahead','FONT');font.body='2027';font.align_x='CENTER';font.align_y='CENTER'
    fp=Path('C:/Windows/Fonts/GARAIT.TTF')
    if fp.is_file():font.font=B.data.fonts.load(str(fp))
    font.size=.174;font.space_character=1.09;font.extrude=.0009;font.materials.append(red)
    mob(font,(0,-.013,.074),frontal,card)
    def animate(t,v):
        lift=prog(t,2.724,3.873)
        fold=prog(t,1.992,2.763)
        hinge.rotation_euler.x=-3.295*fold
        hinge.location.y=-.057+.094*fold
        holder.rotation_euler.y=radians(-5)+.086*lift+.022*sin(t*2.037)
        card.location.z=.32+.261*lift
        holder.location.z=.054+.022*sin(t*3.)-.012*lift
    cue.append(animate)

def surprise(k):
    par=G.boxes[1][3]
    if k==0:soft.bearlove(par,detail=1,pose=1)
    if k==1:marshmallow(par)
    if k==2:seaglass(par)
    if k==3:carousel(par)
    if k==4:envelope(par)
    lamp((0,-1.936,1.803),5.41,'FFE8BA',.976,(0,0,1.01))
    lamp((-.829,.424,2.12),4.444,'FFF5EC',.498,(.022,.19,1.226))
def posit(f):
    t=f/24
    v=prog(f,-4,63)
    t1=prog(f,3,46)
    G.roll(0);T.treeon(.906);T.lightstar(.48);T.setphotos([0]*len(T.frames),0)
    G.gifts_open(1,v,t);soft.lifelike(t,v);Q.flicker(t)
    for fn in cue:fn(t,v)
    u=prog(f,0,83)
    camera((.113-.307*u,-2.899+.246*u,1.414+.032*u),(.003,.166,.768+.438*t1),49.8+.647*u,1.187,(0,-.073+.121*t1,.829+.511*t1))
def main():
    a=args();job,frames,width,samples=a[:4];index=int(a[4])
    H.build(carriages=3);surprise(index)
    for f in seq(frames):
        posit(f)
        out=P/(a[5] if len(a)>5 else 'tests')/(job+'_%04d.png'%f)
        if 'resume' in a and out.exists(): continue
        render(out,int(width),int(samples))
if __name__=='__main__':main()
