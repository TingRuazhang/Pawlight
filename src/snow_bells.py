"""Eight individually cast and chased bells. A small angular atlas keeps their reflections alive."""
from winter_sets import *
import snow_village as town
import lodge as L

m1=mat("ECAC43",.226,.746,.019,"lacquer")
m2=mat("FFCF77",.284,.871,.021,"lacquer")
m3=mat("D9893F",.247,.78,.018,"lacquer")
champ=mat("ECBA69",.288,.811,.02,"lacquer")
patina=mat('29423F',.38,.713)
berry=mat("9E1023",.54,kind="velvet")
goldcord=mat("FFD782",.281,.69,.038)
crystal=mat("B5EEFA",.131,.62,.27,"glaze")
dark=wood("271719")
bells=[]
def xy(i):
    x=(i-3.5)*.732
    z=2.57-.24*sin(pi*i/7)
    return (x,-.011,z)
def size(i):return .323-.0087*i

def chandelier():
    line([xy(i) for i in range(8)],.021,bronze)
    for i in range(8):
        x,y,z=xy(i)
        for k in (-1,1):
            line([(x+.036*k,-.007,3.124),(x+.019*k,.003,z+.234),(x,0,z+.061)],.0128,brass)
        N=int((3.167-z)/.08)
        for j in range(N):
            ring((x,.001,3.17-(3.17-z)*j/N),.042,.011,gold,rot=deg(90,0,85*(j%2)),q=20,sc=(.812,1.254,1),sides=6)
        ring((x,.002,z+.029),.053,.014,bronze,rot=frontal,q=26)
        bow((x,-.052,z+.048),.341,rot=deg(-6,(-1)**i*5,0),m=berry if i%2==0 else Q.moss,drop=.657,border=goldcord)
        for s in (-1,1):
            for j in range(3):sprig((x,0,z+.046),(s*(.107+.043*j),-.021,.233-.055*j),seed=j,n=379)
            for k in range(3):ball((x+s*(.041+.026*k),-.101,z+.111+.016*sin(k*2.7)),.024,pick([ruby,ballgold]),q=9)
def carillon():
    for i in range(8):
        r=size(i)
        root=empty(xy(i),name="Bell "+str(i+1))
        pivot=empty((0,0,-1.998*r),root,scale=r,name="Bell mantle")
        # A continuous flared lip, sound bow, waist, shoulder and crown.
        color=[m2,m1,m3,champ,m2,m1,m3,champ][i]
        profile=[(.07,1.712),(.219,1.689),(.394,1.574),(.511,1.442),(.551,1.251),(.56,1.046),(.598,.821),(.658,.566),(.764,.322),(.876,.212),(.968,.142),(1.004,.07),(1.006,.033),(.984,.009),(.911,.011),(.871,.041),(.738,.208),(.623,.412),(.538,.679),(.491,.927),(.444,1.193),(.409,1.338),(.316,1.466),(.101,1.567)]
        lathe(zero,profile[::-1],color,pivot,seg=88)
        for z,r0,w,m in [(1.674,.241,.069,bronze),(1.405,.524,.033,goldcord),(1.328,.55,.017,patina),(1.272,.554,.012,goldcord),(.381,.731,.022,goldcord),(.318,.77,.011,patina),(.196,.911,.027,gold),(.063,.996,.029,goldcord)]:
            ring((0,0,z),r0,w,m,pivot,q=76)
        for k in range(37):
            a=tau*k/37
            ball((.806*sin(a),-.806*cos(a),.28),.026,goldcord,pivot,q=6)
        ring((0,0,1.817),.161,.049,brass,pivot,frontal,q=28)
        # Flush enamel cartouche with eight different gold reliefs.
        pin=empty((0,-.597,.843),pivot,deg(-10,0,0),name="Plique a jour")
        cyl(zero,.301,.056,patina,.019,pin,frontal,q=48)
        ring((0,-.021,0),.308,.017,goldcord,pin,frontal,q=48)
        ring((0,-.036,0),.266,.006,champ,pin,frontal,q=44)
        if i%4==0:T.flake((0,-.045,0),.217,pin,softgold)
        if i%4==1:star((0,-.041,0),.219,softgold,pin,arms=5,inner=.457)
        if i%4==2:heart((0,-.051,0),.174,softgold,pin)
        if i%4==3:
            for j in range(3):
                w=.212-.042*j
                panel((0,-.047-.013*j,-.133+j*.099),[(-w,0),(w,0),(0,w*1.164)],.021,softgold,.01,pin)
            star((0,-.083,.207),.043,goldcord,pin)
        for s in (-1,1):
            for k in range(3):
                a=s*(.748+.334*k)
                star((.61*sin(a),-.61*cos(a),.802+.071*cos(k*3)),.092,goldcord,pivot,rot=deg(-12,0,a*180/pi),inner=.426,arms=4)
        clapper=empty((0,0,-.611*r),root,name="Clapper",scale=r)
        cyl((0,0,-.713),.036,1.428,bronze,.013,clapper,q=24)
        ball((0,0,-1.401),.231,bronze,clapper,q=24)
        ring((0,0,-1.437),.228,.016,goldcord,clapper)
        star((0,-.223,-1.431),.071,goldcord,clapper)
        bells.append((root,clapper))

def rig_lights():
    expose("92ACDF",.385,.024)
    lamp((-3.736,-3.117,3.735),212,"FFCF92",2.69,(.712,0,1.63),rect=1.417)
    lamp((3.917,-2.712,2.25),143,"FFDFAC",1.451,(0,0,2.01),rect=3.186)
    lamp((0,-2.37,1.27),39,"FFBC79",2.412,(0,0,1.744),rect=.713)
    lamp((0,.794,3.409),317,"88CFFF",4.422,(0,-.13,1.241))
    lamp((-.766,-.459,3.393),64,"FF9F4A",4.194,(0,.02,1.93),rect=.424)
    for k in [-1,1]:
        lamp((k*2.71,-.418,1.179),13.1,'FF9B42',.292)
    suns((-9,-3,14),'82B8FD',.81,.257)
    camera((0,-6.814,2.071),(0,0,1.828),35.6,1.17,(0,0,2.045))
    B.context.view_layer.update()
    locs=[]
    for i in range(8):
        x,y,z=xy(i)
        locs.append([*px(xy(i)),*px((x,y,z-1.234*size(i)))])
    save_meta("bells",{"locs":locs})

def tower():
    # Open belfry, turned balusters and a velvet-lined sill.
    for sign in (-1,1):
        for i in range(4):
            x=sign*(3.174+.071*i)
            box((x,.184,1.838),(.221,.811,4.114),pick([trim,cedar,walnut]),.037)
        for z in [1.052,2.838,3.07]:
            box((3.184*sign,.122,z),(.672,1.119,.12),cedar,.026)
            box((3.184*sign,.122,z+.067),(.681,1.14,.043),brass,.012)
        for k in range(3):
            line([(3.178*sign,-.221,1.736+k*.088),(2.846*sign,-.212,2.46+k*.096),(2.327*sign,-.212,2.901+k*.095),(1.138*sign,-.212,3.338+k*.059)],.111 if k==1 else .043,walnut if k==1 else brass)
        lampion((sign*2.935,-.332,.794),.853)
        # Clockwork escapement, partly hidden at the edge.
        for j in range(2):
            c=empty((sign*(3.271-.169*j),-.336,2.771-.982*j),scale=.662-.203*j)
            for radius,wid,m in [(.784,.134,bronze),(.896,.031,gold),(.241,.041,gold)]:
                ring(zero,radius,wid,m,c,frontal,q=60)
            for k in range(24):
                a=tau*k/24
                box((.935*sin(a),0,.935*cos(a)),(.119,.136,.196),brass,.016,c,(0,a,0))
                if k%4==0:bar(zero,(.735*sin(a),0,.735*cos(a)),.106,.108,brass,.009,c)
            cyl(zero,.141,.129,metal(),.014,c,frontal)
        for j in range(4):
            p=(sign*(2.61-.139*j),-.217,.622)
            Q.candle(p,.226+.177*sin(2.4+j*4.29)**2,lit=j==1,r=.069)
    box((0,.08,3.269),(7.041,.582,.48),cedar,.021)
    for z,col in [(3.034,trim),(3.255,brass),(3.381,walnut)]:
        box((0,-.213,z),(7.112,.105,.068),col,.011)
    for i in (-1,0,1):
        ps=swag((-1.096+i*2.192,-.261,3.513),(1.096+i*2.192,-.261,3.513),.362)
        garland(ps,.151,density=1.32,detail=1)
        fairy([v+V((0,-.076,-.131)) for v in ps],21,.024,drop=.016)
        for j in range(8):
            p=ps[2*j+3]+V((0,-.083,-.119))
            h=R(.075,.261)
            beam(p,p-V((0,0,h)),.003,gold,q=7)
            if j%2==1:T.flake(p-V((0,0,h)),.082,m=softgold)
            else:star(p-V((0,0,h)),.079,pick(lights))
    for x in [-2.238,0,2.238]:
        bow((x,-.391,3.252),.366,border=gold)
    for i in range(19):S.baluster(((i-9)*.403,.446,-.1),.861)
    for z,h,m in [(.514,.26,walnut),(.658,.079,cedar),(.72,.043,brass),(.797,.113,Q.shade)]:
        box((0,.192,z),(8,.706,h),m,.022)
    box((0,.402,.876),(7.82,.281,.124),snow,.056)
    for j in range(25):
        ball(((j-12)*.279,.367,.889),(.235,.146,R(.042,.087)),snow,q=14)
    garland(swag((-3.267,-.316,.514),(3.267,-.316,.531),.217),.191,density=.892,detail=1)
    for sg in (-1,1):
        for i in range(9):
            p=(sg*(2.722-.131*i),-.579,.425+.081*cos(i*.724))
            sprig(p,(-sg*.371,-.139,R(-.184,.154)),seed=i%4,n=604)
            ball(p,.063,pick([ruby,ballgold]),q=14)
        lamp((sg*1.816,-.448,.826),8.65,'FF9B4A',.37)
    chandelier()

def below():
    town.northern_sky((9.582,41,9.943,1.927))
    for j in range(3):ridge(42-j*7.2,5.3-j*.613,glow(["6F89B3","385789","253E68"][j],.966),.917+j*1.5)
    box((0,16,-2.496),(80,40,.52),snow)
    for i in range(31):
        x=R(-18,18);y=R(5.765,17.4)
        snowfir((x,y,-2.16),R(1.69,4.93),shape=i%3,wide=1.084)
    for j in range(15):
        x=(j-7)*2.03;y=R(7.84,11.331)
        town.house((x,y,-2.17),R(.626,1.041),R(-23,23),j%6,True,0,j%2)
    for j in range(7):
        x=(j-3)*2.374
        town.house((x,4.371,-2.17),.872,R(-22,22),j%6,True,1,j%2)
    town.church((-.98,9.381,-2.1),.673,9)
    for i in range(3):
        x=-9.467+6.283*i
        fairy(swag((x,4,1.338),(x+6.283,4,1.336),.554),27,.039,drop=.026)
        lamp((x+3.1,3.533,.017),13,'FFB34F',.81)
    lamp((0,4,5),430,'94C1F9',7,(0,9,0))

def build():
    rig_lights()
    start=set(C.collection.objects)
    tower()
    below()
    decor=set(C.collection.objects)-start
    carillon()
    def angle(t):
        for i,(obj,clapper) in enumerate(bells):
            obj.rotation_euler.y=radians(t)
            clapper.rotation_euler.y=radians(-t*1.24)
    if variant in ("view","all"):
        plate("bells_full")
    if variant in ("room","all"):
        for o,c in bells:hide(o,True)
        plate("belfry")
        for o,c in bells:hide(o,False)
    if variant in ("atlas","test","all"):
        for ob in decor:
            if ob.type!='LIGHT':ob.visible_camera=False
        alpha()
        crop([0,256,1920,794])
        for k in range(-9,10) if variant!="test" else [0,-9,9]:
            angle(k)
            plate("bell_arc/"+str(k+9).zfill(2),n=min(N,20))

