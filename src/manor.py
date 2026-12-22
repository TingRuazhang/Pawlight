from stone import *
import stone as S
import forest as F
import craft as C
bellnodes=[];panels=[];hinges=[]
def wedge_roof(p,r,h,n=12,style=0,par=None):
    root=empty(p,par,scale=1,name='Lead spire')
    slope=[(1,0),(.991,.026),(.879,.088),(.832,.142),(.626,.384),(.292,.807),(.148,.914),(.072,.985),(.046,1)]
    if not style:slope=[(1,0),(.982,.033),(.858,.121),(.666,.357),(.334,.739),(.12,.95),(.039,1)]
    rot=(0,0,pi/n)
    lathe(zero,[(rr*r,zz*h) for rr,zz in slope],slate,root,rot,n,smooth=False)
    def prof(t):
        for (u,z),(v,g) in zip(slope,slope[1:]):
            if t<=g:return mix(u,v,(t-z)/(g-z))
        return .01
    for j in range(1,20):
        t=j/20;R0=prof(t)*r
        lathe((0,0,h*t),[(R0+.014,0),(R0,.032)],pick(slates),root,rot,n,smooth=False)
    for i in range(n):
        d=(i+.5)*tau/n;v=V((sin(d),-cos(d),0));tube=[]
        for rr,zz in slope:tube.append((rr*r+.008)*v+V((0,0,zz*h)))
        line(tube,.026,bronze if i%2 else leaded,root,False)
        if i%2==0:
            spts=[]
            for j in range(71):
                t=j*.982/70
                spts.append((prof(t)*r+.064)*v+V((0,0,h*t)))
            stringpts(spts,max(14,int(h*4.3)),.033,root,.01)
    # sloping frost on the north faces and a curled snowy hem
    a,t=np.meshgrid(np.linspace(0,tau,217),np.linspace(0,1,16))
    frac=np.clip((.148+.094*cs(a*3+1)+.07*cs(9*a)+.06*sn(a*17)+.029*cs(a*35)),.069,.442)
    z=t*frac;rho=np.interp(z,[b for a,b in slope],[a for a,b in slope])*r
    rho*=np.cos(pi/n)/np.cos((a+pi/n)%(tau/n)-pi/n)
    rho+=.034+.076*sn(pi*t)*(.84+.31*sn(a*19+t*7))
    grid(rho*sn(a),-rho*cs(a),z*h+.014+.031*cs(a*29),snow,root)
    for z,rr,t,m in [(0,1.013,.071,rail),(.058,1,.032,snowledge),(-.079,.994,.031,gold)]:
        lathe((0,0,z),[(r*rr-.013,-t),(r*rr,t)],m,root,rot,n,smooth=False)
    pts=[((r+.045)*sin((i+.5)*tau/n),-(r+.045)*cos((i+.5)*tau/n),-.073) for i in range(n+1)]
    stringpts(pts,int(r*31),.043,root,.01)
    ornament((0,0,h-.066),.938+r*.247,root)
    return root
def _turret(rad,top,spike,kind):
    n=8 if kind!=0 else 10
    ang=2*pi/n;apo=rad*cos(pi/n);side=2*rad*sin(pi/n)
    k=1 if kind==1 else 0
    rot=(0,0,-pi/2+pi/n)
    lathe(zero,[(rad,-.99),(rad,top-.12)],grey,None,rot,n,smooth=False)
    for j in range(n):
        a=j*ang;ap=apo-.001
        pivot=empty((ap*sin(a),-ap*cos(a),0),rot=(0,0,a))
        if cos(a)>-.59:
            stonewall((0,.019,-.85),side,top+.849,pivot,size=.341)
            # lighted bays
            if kind==1:
                for i,(z,w,h) in enumerate([(1.01,.285,2.597),(5.635,.289,2.227),(9.154,.342,1.393)]):
                    window((0,-.116,z),w,h,pick([0,1,4,0,1]),pivot,0)
            elif kind==0:
                for i,(z,w,h) in enumerate([(.972,.518,2.433),(5.457,.522,2.216),(9.063,.416,.966)]):
                    window((0,-.115,z),w,h,pick([0,1,1,4,4,2]),pivot,0 if i==2 else 1)
            else:
                for i in range(2):window((0,-.111,1.038+i*3.59),.371,2.13,pick([1,4]),pivot,0)
            for x in [-side*.5+.026]:
                pl((x,-.029,top*.487),(.112,.197,top*.976),sandstone,.015,pivot)
                for z in np.arange(.4,top-.4,.661):pl((x,-.096,z),(.151,.169,.162),cream,.017,pivot)
                stringpts([(x,-.153,.361),(x,-.153,top-.46)],int(top*3.22),.034,pivot,.004)
            if kind!=2:
                for z in ([4.666,8.52] if k else [4.57,8.37]):
                    ps=swag((-side*.5,-.232,z+.023),(side*.5,-.232,z+.023),.187,12)
                    garland(ps,.102,pivot,.673,0,0);stringpts([v-V((0,.099,0)) for v in ps],10,.031,pivot)
            if kind==0 and cos(a)>.53:
                lamp((0,-.586,1.98),15,'FF9C41',.533,par=pivot)
                lamp((0,-.487,6.859),9,'FFAE50',.459,par=pivot)
    for base,radius in [(.096,.14),(.517,.089),(top-.23,.22),(4.618 if kind!=2 else 4.001,.126),(8.344,.133)]:
        if base>top:continue
        for delta,w,c,d in [(-.137,-.01,capstone,.07),(-.06,.051,sandstone,.06),(.038,.111,cream,.076),(.122,.097,snow,.022)]:
            v=rad+radius+w
            lathe((0,0,base+delta),[(v-.051,-d),(v,d)],c,rot=rot,seg=n,smooth=False)
    wedge_roof((0,0,top),rad+.374,spike,n,kind)
    if kind==0:
        for i in [-2,-1,0,1,2]:
            a=i*ang
            r=rad*.846
            dormer((r*sin(a),-r*cos(a),top+.47),None,.724,rot=(0,0,a))
def tower(x,y,r,h,spire,kind):
    pre=prefab('Tower '+str((r,h,spire,kind)),_turret,r,h,spire,kind)
    return instance(pre,(x,y,0))
def _dormer():
    pts=[(-.834,0),(-.834,1.384),(0,2.182),(.834,1.384),(.834,0)]
    panel((0,.714,0),pts,1.542,capstone,.019)
    window((0,-.132,.144),.459,.77,1,detail=0)
    for s in [-1,1]:
        bar((0,-.198,2.222),(s*1.04,-.198,1.263),.196,.204,blackslate,.027)
        bar((0,-.231,2.298),(s*1.02,-.231,1.341),.134,.221,snow,.047)
        stringpts([(s*.012,-.306,2.148),(s*.97,-.306,1.244)],7,.037)
    ornament((0,0,2.169),.548)
def dormer(p,par=None,size=1,rot=zero):
    return instance(prefab('Dormer',_dormer),p,par,rot,size)
def mansard(x,y,w,d,z,h):
    root=empty((x,y,z),name='Mansard')
    w/=2
    pts=[(-w-.41,-.412,0),(w+.41,-.412,0),(w+.41,d+.398,0),(-w-.41,d+.398,0)]
    levels=[(0,0),(.12,.23),(.383,.508),(.696,.807),(1,1)]
    verts=[];f=[]
    for i,(u,v) in enumerate(levels):
        for xx,yy,zz in pts:
            verts.append((xx*(1-min(1.43/w,.35)*u),yy+(1 if yy<0 else -1)*1.95*u,h*v))
        if i:
            for j in range(4):f.append((i*4-4+j,i*4-4+(j+1)%4,i*4+(j+1)%4,i*4+j))
    f.append((16,17,18,19))
    mesh(verts,f,slate,par=root)
    for j in range(1,16):
        t=j/16
        u=float(np.interp(t,[v for u,v in levels],[u for u,v in levels]))
        xx=(w+.42)*(1-min(1.43/w,.35)*u)
        pl((0,-.434+1.95*u,h*t),(xx*2,.054,.041),pick(slates),.008,root)
    for j in range(round(2*w/.462)):
        a=-1+2*j/(round(2*w/.462)-1)
        line([(a*(w+.41)*(1-min(1.43/w,.35)*u),-.459+1.95*u,h*v) for u,v in levels],.018,leaded,root,False,bev=1)
    # drift on mansard and main crown
    a,v=np.meshgrid(np.linspace(-1,1,122),np.linspace(0,1,9))
    t=(.207+.078*sn(a*18)+.049*cs(a*24)+.045*sn(a*41)+.018*cs(a*76))*v
    u=np.interp(t,[v for u,v in levels],[u for u,v in levels])
    xx=a*(w+.411)*(1-min(1.43/w,.35)*u)
    grid(xx,-.418+1.95*u-.045-.069*sn(pi*v),h*t+.062+.043*sn(51*a),snow,root)
    pl((0,d*.5,h+.013),(w*2-2.103,d-2.88,.18),snow,.078,root)
    for z0,d0,m in [(.014,.117,slate),(.088,.094,snow)]:
        pl((0,-.443,z0),(2*w+.854,.237,d0),m,.033,root)
    stringpts([(-w,-.583,-.104),(w,-.583,-.104)],int(11.5*w),.05,root,.014)
    return root
def chimney(p,s=1):
    root=empty(p,scale=s)
    box((0,0,1.118),(1.051,.912,2.274),capstone,.04,root)
    for i in range(11):pl((0,-.453,i*.2+.091),(1.053,.066,.192),pick(masonry),.017,root)
    for i,(z,w,m) in enumerate([(1.81,1.147,sandstone),(2.138,1.266,cream),(2.216,1.315,snow)]):
        pl((0,0,z),(w,w-.12,.129),m,.029,root)
    for s0 in [-1,1]:
        lathe((s0*.261,0,2.267),[(.172,0),(.142,.38),(.187,.409),(.184,.48),(.123,.483),(.139,.15)],bronzedark,root,seg=20)
    return root
def wing(s):
    x=9.946*s;w=9.42;y=1.644
    stonewall((x,y,-.974),w,9.671)
    pl((x,y+4.951,3.876),(w-.04,9.534,9.685),grey,.052)
    for h in [.024,.488,4.417,8.61]:band((x,y-.084,h),w,k=int(h>8))
    mansard(x,y,w,9.71,8.873,3.044)
    for j in range(4):
        xc=(6.637+2.19*j)*s
        for k in range(2):
            window((xc,y-.104,.949+3.983*k),.691,2.111 if not k else 2.084,([0,4,1,2],[4,2,0,1])[k][j])
            if not k or j%2==0:lamp((xc,y-.634,2.172+3.842*k),16 if not k else 10,'FF9B3F',.597)
        dormer((xc,y-.038,9.152),size=.89)
        ornament((xc,y+1.535,11.976),.61)
        if j<3:
            pillar((xc+1.12*s,y-.12,.59),3.676,.16)
            pillar((xc+1.12*s,y-.12,4.578),3.86,.159,flute=0)
    chimney((s*10.444,y+2.36,11.247),.931)
    # full, deep balcony across both wings
    pl((x,y-.746,4.306),(w+.054,1.381,.238),sandstone,.022)
    pl((x,y-.762,4.442),(w+.131,1.414,.082),snow,.029)
    wrought(w,.842,level=4.486,x=x,y=y-1.42)
    for j in range(4):
        xc=(6.617+2.192*j)*s
        a=(xc-1.101,y-1.471,5.246);b=(xc+1.101,y-1.471,5.246)
        pre=prefab('Garland bay',_festoon)
        instance(pre,a)
    for i in range(5):
        row=(s*(5.529+i*2.184),y-1.273,.021)
        pillar(row,4.241,.204)
        lamp((row[0],row[1]-.432,.273),22,'FFB252',.29,(row[0],row[1],3.05))
        if i<4:
            xc=row[0]+s*1.092
            line([(xc+1.109*cos(v),y-1.221,3.091+1.022*sin(v)) for v in np.linspace(0,pi,26)],.125,sandstone)
            lampion((xc,y-1.216,3.135),.748,hanging=True)
            beam((xc,y-1.216,3.822),(xc,y-1.216,4.181),.017,brass)
    strands((x-w/2,y-.448,8.302),(x+w/2,y-.448,8.302),.318,4,sz=.041)
    # extensions beyond the two round corner towers
    ex=17.589*s;ey=4.25
    stonewall((ex,ey,-.924),6.36,8.92)
    pl((ex,ey+4.521,3.47),(6.301,8.926,8.81),grey,.027)
    stonewall((s*20.801,ey+4.49,-.93),9.111,8.979,rot=(0,0,pi*s/2))
    for mode in range(3):
        qx=s*(15.638+2*mode)
        for k in range(2):
            window((qx,ey-.118,.919+k*3.766),.583,1.973,pick([0,1,1,4]),detail=1)
            window((20.88*s,ey+1.832+mode*2.631,.919+k*3.766),.614,1.893,pick([0,1,2]),detail=0,rot=(0,0,s*pi/2))
        dormer((qx,ey,8.59),size=.793)
    for z in [.322,4.031,8.065]:band((ex,ey-.11,z),6.36,k=int(z>7))
    mansard(ex,ey,6.41,9.08,8.398,2.94)
    chimney((s*19.33,ey+2.69,10.673),.736)
    tower(s*20.363,ey+.231,1.173,8.574,3.466,2)
    tower(s*15.13,-.227,2.611,10.971,5.138,0)
    tower(s*5.092,-.54,1.323,11.397,5.711,1)
def _festoon():
    ps=swag((0,0,0),(2.212,0,0),.418)
    garland(ps,.144,density=1.19,balls=True,bulbs=False)
    stringpts([p-V((0,.147,0)) for p in ps],16,.039,drop=.021)
    bow((0,-.126,.012),.448,drop=1.18,border=gold)

def greatdoor():
    # opening is clear through to the great hall
    for s in (-1,1):
        stonewall((3.468*s,0,-1.084),3.891,6.57)
        vault=empty((s*1.521,-.814,0),name='Grand hinge')
        leaf=empty((-s*1.521,.727,-.115),vault,scale=1.222)
        L.halfdoor(s,leaf)
        hinges.append((s,vault))
        if s==1:
            box((.008,-.395,2.079),(.039,.042,3.686),green,.007,leaf)
            box((.009,-.42,2.079),(.008,.015,3.662),bronze,.003,leaf)
        for x in [2.208,3.951]:
            pillar((x*s,-.69,.184),5.009,.231)
            lamp((x*s,-1.279,.511),47,'FFA03D',.305,(x*s,-.728,4.466))
        window((3.102*s,-.18,.847),.613,2.669,4,detail=1)
        lamp((3.128*s,-.571,2.313),19,'FFAD48',.553)
    rad=1.514;h=3.242
    pts=[(-rad,5.483),(rad,5.483)]+[(rad*cos(a),h+rad*sin(a)) for a in np.linspace(0,pi,39)]
    panel((0,.086,0),pts,.47,sandstone,.013)
    keystone(rad+.022,-.411,h,None,21,.323)
    for r0,t,y,m in [(1.533,.09,-.553,bronzedark),(1.695,.056,-.471,cream),(1.887,.073,-.466,cream)]:
        vous((0,y,.163),r0,3.079,rad=t,m=m)
    pts=outline_path((0,-.624,.278),1.868,2.963,36)
    # close sampling on the upright portions
    pts=straight(pts[0],pts[1],17)[:-1]+pts[1:-1]+straight(pts[-2],pts[-1],18)[1:]
    garland(pts,.197,density=1.46,balls=True,bulbs=True,detail=2)
    for s in [-1,1]:
        a=2.255*s
        line([(a,-.817,3.617),(a,-1.383,3.791),(a,-1.478,3.653),(a,-1.431,3.456)],.028,brass)
        lampion((a,-1.456,2.391),1.128,hanging=True)
    for s in [-1,1]:
        a=empty((s*.215,-1.264,4.811),name='Chime')
        bell((s*.109,.129,-.382),.268,a,deg(18,-s*16,0),gold)
        line([(s*.037,-1.18,4.983),(s*.118,-1.223,4.893),(s*.213,-1.265,4.799)],.014,bronze)
        bellnodes.append((s,a))
    bow((0,-1.091,4.958),.594,rot=deg(0,0,0),drop=.52,border=gold)
    lamp((0,-1.824,4.56),12,'FFB35E',.435)
    lamp((0,-2.066,3.101),79,'FFAF67',1.814,(0,0,2.421))
def greatgable():
    # high stone gable over a triple arched window
    stonewall((0,.069,5.321),10.57,5.026)
    pl((0,4.873,7.782),(10.595,9.562,5.073),grey,.052)
    z=10.247;w=5.348;peak=14.912
    panel((0,4.651,z),[(-w,0),(w,0),(0,peak-z)],9.35,capstone,.027)
    for j in range(13):
        h=z+.17+j*.345
        ww=2*w*max(.001,1-(h-z)/(peak-z))
        if ww>.31:
            pl((0,-.063,h),(ww,.16,.339),pick(masonry),.012)
    for s in [-1,1]:
        for zz,th,y,m in [(.102,.351,4.021,slate),(.276,.113,-.291,cream),(-.143,.156,-.238,sandstone),(.377,.154,-.301,snow)]:
            p0=(0,y,peak+zz);p1=(s*5.566,y,z-.19+zz)
            box((s*2.783,y,(peak+z-.19)*.5+zz),(math.hypot(5.566,peak-z+.19),9.41 if y>1 else .371,th),m,.024,rot=(0,s*math.atan2(peak-z+.19,5.566),0))
        stringpts([(0,-.561,peak+.024),(5.493*s,-.561,z-.139)],38,.046)
        for j in range(21):
            t=(j+.423)/21;x=s*5.343*t
            top=mix(peak,z,t)-.177
            arc=R(.13,.41)
            stringpts([(x,-.531,top),(x,-.531,top-arc)],rng.randint(2,4),.026,drop=.027)
        for j in range(3):
            x=s*(2.335+.611*j);h=peak-(peak-z)*abs(x)/w-z
            pl((x,-.19,z+h*.5),(.122,.184,h),sandstone,.021)
        pillar((s*1.385,-.378,5.875),4.208,.166)
        pillar((s*3.661,-.392,5.875),4.208,.211)
        window((s*2.498,-.171,6.131),.773,2.279,1,detail=1)
        lamp((s*2.454,-1.018,7.29),34,'FF9C40',.721)
        lamp((s*3.511,-.957,5.818),48,'FFB55C',.423,(s*3.551,-.135,9.763))
        bow((s*3.601,-.578,9.963),.649,drop=1.45,border=gold)
    window((0,-.216,5.879),1.057,2.885,0,detail=1)
    lamp((0,-1.021,7.831),53,'FFB44F',.841)
    for z1 in [5.328,10.24]:band((0,-.078,z1),10.796,k=1)
    pl((0,-.903,5.332),(8.231,1.73,.266),sandstone,.044)
    pl((0,-.96,5.497),(8.31,1.676,.108),snow,.041)
    for i in range(-10,11):baluster((i*.371,-1.665,5.524),.776)
    pl((0,-1.656,6.291),(8.211,.29,.135),capstone,.023)
    pl((0,-1.656,6.379),(8.217,.304,.073),snow,.031)
    for j in range(4):
        x=-4+j*2
        ps=swag((x,-1.786,6.272),(x+2,-1.786,6.272),.373)
        garland(ps,.166,density=1.41,balls=True,bulbs=True,detail=1)
        bow((x,-1.911,6.29),.493,drop=1.14,border=brass)
    for i in [-2,-1,0,1,2]:
        pl((i*1.968,-1.669,5.929),(.286,.337,.829),sandstone,.012)
        ball((i*1.968,-1.688,6.471),.161,cream,q=15)
        ball((i*1.968,-1.701,6.558),(.169,.171,.086),snow,q=14)
    for i in range(5):lamp((i*1.883-3.758,-1.421,5.478),5,'FFA24F',.194)
    roundwindow((0,-.147,12.137),1.112)
    L.loopwreath((0,-.442,12.142),1.476)
    bow((0,-.886,13.395),.888,drop=.84,border=gold)
    lamp((0,-1.244,12.231),58,'FFB958',.88)
    lamp((0,-1.301,10.967),113,'FFBA5C',1.044,(0,0,12.39))
    ornament((0,-.182,peak+.18),1.473)
    star((0,-.188,peak+1.336),.281,glow('FFD476',3.3),inner=.337,arms=8)
    for s in [-1,1]:
        chimney((s*3.391,5.87,11.917),1.067)
        wedge_roof((s*3.792,4.1,12.277),1.072,2.706,8)
    # center pendant round dormer
    for i in range(4):
        p0=(-3.893+i*1.95,-.532,10.019);p1=(-3.893+(i+1)*1.95,-.532,10.019)
        garland(swag(p0,p1,.328),.122,density=.95,balls=True,bulbs=True)
def approach():
    # splayed double stair in cut stone
    pl((0,-1.203,-.581),(9.21,2.491,1.493),grey,.037)
    for j in range(9):
        x=4.575+j*.213;z=.127-j*.161;y=-2.285-j*.39
        pl((0,y,z-.321),(2*x,.799,.582),capstone,.024)
        pl((0,y-.053,z-.036),(x*2+.116,.749,.089),sandstone,.012)
        pl((0,y-.067,z+.018),(x*2+.158,.714,.039),palesnow,.013)
        for s in [-1,1]:
            for i in range(3):
                ball((s*(x-R(0,.733)),y+R(-.183,.214),z+.069),(R(.16,.45),.249,.097),snow,q=10)
        if j<9:
            box((0,y-.234,z+.049),(3.061,.41,.026),mat('731622',.78,kind='velvet'),.004)
            box((0,y-.444,z-.029),(3.057,.029,.168),mat('731622',.76,kind='velvet'),.004)
            for s in [-1,1]:box((1.412*s,y-.234,z+.066),(.03,.397,.008),brass,.002)
    box((0,-1.167,.178),(3.063,2.531,.025),mat('731622',.76,kind='velvet'),.006)
    for s in [-1,1]:
        for j in [0,4,8]:
            x=s*(4.521+j*.213);z=.116-j*.161;y=-2.238-j*.39
            for z0,d,m in [(-.248,1.29,grey),(.321,1.067,capstone),(.519,1.166,sandstone),(.61,1.21,snow)]:
                pl((x,y,z+z0),(d*.653,d*.699,.923 if z0<0 else .122),m,.031)
            lampion((x,y,z+.666),1.224,lit=True)
        for k in range(2):
            a=V((s*(4.521+k*.852),-2.238-k*1.56,.116-.644*k));b=V((s*(4.521+(k+1)*.852),-2.238-(k+1)*1.56,.116-.644*(k+1)))
            for i in range(5):baluster(a.lerp(b,(i+1)/6),.536)
            for dz,t,m in [(.541,.111,sandstone),(.629,.078,snow)]:
                bar(a+V((0,0,dz)),b+V((0,0,dz)),.267,t,m,.024)
        for j in range(2):
            x=s*(8.66+j*4.85);y=-.518
            # raised snow-dusted beds
            pl((x,y,-.693),(5.067,1.628,.936),grey,.026)
            pl((x,y,-.174),(5.098,1.764,.188),sandstone,.027)
            pl((x,y,-.067),(5.019,1.701,.163),snow,.071)
def building():
    rng.seed(4311)
    for s in [-1,1]:wing(s)
    greatgable();greatdoor();approach()
def turn(a,ringing=0):
    for s,p in hinges:p.rotation_euler.z=s*math.radians(108)*a
    for s,p in bellnodes:p.rotation_euler.y=-s*.18*abs(ringing)+.35*ringing;p.rotation_euler.x=.122*ringing
