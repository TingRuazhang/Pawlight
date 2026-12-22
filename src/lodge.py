from forest import *
import forest as F
import craft as C
A=4.34
Z=4.65
X=5.47
H=8.24
slope=.565
roof=[]
leaves=[]
chimes=[]
def archpath(x,y,z,w,h,n=36):
    return [(x-w,y,z),(x-w,y,z+h)]+[(x-w*cos(t),y,z+h+w*sin(t)) for t in np.linspace(.001,pi-.001,n)]+[(x+w,y,z+h),(x+w,y,z)]
def loopwreath(p,r,par=None):
    root=empty(p,par,scale=r,name='Evergreen wreath')
    ring((0,0,0),.9,.082,bough[0],root,frontal,60)
    pts=[(.92*sin(a),-.02,.92*cos(a)) for a in np.linspace(0,tau,49)]
    garland(pts,.253,root,2.34,True,True,2)
    for i in range(13):
        a=tau*(i+.22)/13
        t=V((.92*cos(a),-.229,.92*sin(a)));r=R(.061,.108)
        ball(t,r,pick([ruby,ruby,ballgold]),root,q=13)
        for j in range(3):ball(t+V((R(-.12,.12),R(-.045,0),R(.049,.139))),.035,pick([ruby,ruby,ballgold]),root,q=8)
    return root
def window(s,par):
    x=2.77*s;z=2.385;w=1.84;h=2.23
    root=empty((x,-.158,z),par, name='Candlelit pane')
    box(zero,(w+.23,.123,h+.209),walnut,.036,root)
    for i in (-1,1):
        for j in range(3):
            gx=.418*i;cz=(1-j)*.675
            glass=gradient('B64817','FFCA70',1.72,mid=(.48,'FF9D37'))
            box((gx,-.078,cz),(.799,.042,.664),glass,.012,root)
            for k in (-1,1):
                line([(gx-.388,-.116,cz-.311*k),(gx+.388,-.116,cz+.311*k)],.012,bronzedark,root)
    for i in (-1,1):
        box((i*.944,-.137,0),(.183,.161,h+.067),green,.024,root)
        box((i*.85,-.173,0),(.031,.084,2.095),brass,.012,root)
        box((0,-.139,i*1.065),(1.803,.175,.133),green,.02,root)
        box((0,-.125,i*.337),(1.755,.128,.071),trim,.01,root)
        box((0,-.194,i*.337),(1.755,.017,.017),brass,.005,root)
        box((0,-.185,i*1.182),(2.263,.328,.134),trim,.026,root)
        box((0,-.19,i*1.23),(2.358,.344,.05),cedar,.014,root)
        box((0,-.201,i*1.117),(2.322,.35,.041),brass,.01,root)
    box((0,-.16,0),(.094,.164,2.037),green,.019,root)
    box((0,-.245,0),(.027,.02,2.026),brass,.008,root)
    # fine lace curtains, behind narrow leading
    for side in (-1,1):
        for k in range(7):
            r=R(.076,.124)
            ball((side*(-.959+.32*k),-.189,1.297),(R(.21,.36),R(.12,.225),r),snow,root,q=9)
    box((0,-.32,-1.23),(1.924,.34,.32),green,.036,root)
    for dx in [-.94,0,.94]:
        box((dx,-.519,-1.23),(.054,.044,.32),brass,.01,root)
    garland([(x,-.365,-1.014+sin(x*4)*.03) for x in np.linspace(-1.01,1.01,12)],.181,root,1.23,1,1,1)
    for i in range(16):
        t=R(-.841,.841)
        ball((t,-.36,-.9+R(-.051,.062)),(R(.071,.171),.113,R(.048,.108)),snow,root,q=9)
    for j in (-1,1):
        for i in range(2):
            x=.596*j+i*.148
            z=-.917+R(0,.134)
            cyl((x,-.241,z),.055,.33,ivory,.012,root,q=16)
            ball((x,-.24,z+.202),(.024,.024,.059),glow('FFE597',8),root,q=8)
    lamp((0,-.725,0),88,'FFA14A',1.01,par=root)
    lamp((0,-.38,-.51),24,'FFB45D',1.2,(0,-2,-1.15),root)
    return root
def halfdoor(s,par):
    w=1.184;base=.24;cap=2.745;z=cap-base
    # square blank and arched raised door
    def top(x):return cap+sqrt(max(0,w*w-x*x))
    pts=[(.008*s,base),(s*w,base)]+[(s*w*cos(v),cap+w*sin(v)) for v in np.linspace(0,pi/2-.006,29)]
    panel((0,-.23,0),pts,.165,green,.026,par)
    for j in range(8):
        x1=.016+j*.144;x2=x1+.139
        pts=[(x1*s,.298),(x2*s,.298),(x2*s,top(x2)-.018),(x1*s,top(x1)-.018)]
        panel((0,-.328,0),pts,.05,choose([navy,green,green]),.008,par)
    for x in [.093,1.061]:
        box((s*x,-.39,(base+cap)*.5),(.137,.111,z),green,.019,par)
        box((s*(x+.041),-.451,(base+cap)*.5),(.021,.017,z),brass,.006,par)
    for h in [.369,1.136,2.689]:
        box((s*.575,-.386,h),(1.139,.11,.144),green,.019,par)
        box((s*.575,-.446,h+.053),(1.047,.015,.024),brass,.006,par)
    for h1,h2 in [(.502,1.014),(1.251,2.562)]:
        for i in range(2):
            x0=.202+.048*i;x1=.957-.048*i;a=h1+.046*i;b=h2-.046*i
            line([(x*s,-.369,z) for x,z in [(x0,a),(x1,a),(x1,b),(x0,b)]],.027 if not i else .012,trim if not i else brass,par,smooth=False,loop=True)
        box((.578*s,-.359,(h1+h2)*.5),(.642,.036,h2-h1-.137),navy,.018,par)
    # transom
    r=1.055
    pts=[(s*.039,2.792)]+[(s*r*cos(v),2.745+r*sin(v)) for v in np.linspace(.048,pi/2-.04,28)]
    panel((0,-.371,0),pts,.047,gradient('FF8B29','FFD38F',1.86),.01,par)
    for i in range(4):
        t=i*pi/8
        beam((s*.044,-.414,2.775),(s*r*cos(t),-.414,2.765+r*sin(t)),.026,trim,par,q=10)
    for r1 in [.346,.974]:
        line([(s*r1*cos(t),-.427,2.751+r1*sin(t)) for t in np.linspace(.024,pi/2-.005,20)],.025,bronzedark,par)
    for r1,th,m,y in [(1.224,.101,walnut,-.365),(1.316,.055,cedar,-.341),(1.122,.027,brass,-.416)]:
        line([(s*r1,y,base),(s*r1,y,cap)]+[(s*r1*cos(t),y,cap+r1*sin(t)) for t in np.linspace(.024,pi/2-.006,31)],th,m,par,smooth=False,bev=3)
    # long engraved handle
    x=s*.221
    box((x,-.458,1.548),(.118,.035,.561),bronzedark,.017,par)
    for z in [1.759,1.32]:
        cyl((x,-.511,z),.068,.101,brass,.011,par,frontal,20)
        ball((x,-.59,z),.059,gold,par,q=12)
    beam((x,-.59,1.339),(x,-.59,1.741),.032,brass,par)
    for z in [2.468,.691]:
        box((s*1.019,-.482,z),(.46,.045,.099),bronzedark,.013,par)
        for h in [.856,1.074]:ball((h*s,-.508,z),.021,gold,par,q=8)
    # small stars on painted panels
    star((s*.57,-.432,2.148),.178,brass,par,inner=.33,arms=8)
    star((s*.57,-.466,2.148),.102,gold,par,inner=.4,arms=8)
    for j in [1,2]:ball((s*.57,-.431,2.148-j*.198),.026,gold,par,q=8)
    return par
def facade():
    for s in (-1,1):
        hinge=empty((A*s,-.29,0),name='Opening leaf')
        root=empty((-A*s,.29,0),hinge)
        leaves.append((s,hinge,root))
        x=s*A*.5
        box((x,.018,2.424),(A-.009,.236,4.432),walnut,.027,root)
        for j in range(17):
            z=.351+j*.259
            box((x,-.11,z),(A-.018,.116,.255),pick(planks),.018,root)
            for t in [1.449,3.994]:
                ball((t*s,-.173,z),.019,bronzedark,root,q=6)
        for dx in [4.191,1.476]:
            box((dx*s,-.191,2.415),(.192,.169,4.42),trim,.037,root)
            box(((dx-.059)*s,-.28,2.415),(.022,.02,4.311),cedar,.008,root)
        for j in range(2):
            box((s*2.841,-.202,.383+j*.123),(2.924,.21,.115),trim,.026,root)
        halfdoor(s,root);window(s,root)
        for q in range(3):
            ps=swag((s*(.026+q*1.42),-.356,4.402),(s*(1.448+q*1.42),-.356,4.402),.186)
            garland(ps,.144,root,1,True,True,1,s)
        a=1.462*s
        line([(a,-.304,2.88),(a,-.577,3.052),(a,-.749,2.997),(a,-.72,2.85)],.023,bronzedark,root)
        lampion((a,-.723,2.147),.743,root,True,True)
        for z in [.731,2.494,4.097]:
            cyl((s*(A-.047),-.266,z),.073,.284,brass,.013,root)
            for t in (-1,1):ring((s*(A-.047),-.266,z+.135*t),.07,.009,gold,root)
    for i in range(3):
        w=3.41+i*.233;z=.17-i*.185;y=-.4-i*.424
        box((0,y,z-.087),(w,.96,.175),trim,.042)
        box((0,y-.453,z-.025),(w,.095,.086),cedar,.015)
        for xx in [-1,1]:
            for j in range(7):ball((xx*(w*.5-R(.1,.41)),y-R(.155,.476),z+.003),(R(.114,.351),R(.12,.24),R(.021,.046)),snow,q=10)
        for j in range(18):
            r=R(.02,.049)
            ball((R(-w*.5,w*.5),y-R(.084,.451),z+.002),(r,r*.61,.007),snow,q=7)
def marble_roof(s):
    # wood fascia and overhanging slate
    length=X*sqrt(1+slope*slope);rot=deg(0,s*math.degrees(math.atan(slope)),0)
    for z,d,y,w,t,m in [(0,.299,2.308,7.23,0,trim),(.121,.122,2.23,7.451,.053,navy),(-.021,.336,-1.358,.234,.044,walnut),(.001,.119,-1.5,.089,.073,cedar),(-.125,.064,-1.516,.082,.08,brass)]:
        box((s*(X/2+t*.5),y,H-slope*(X/2+t*.5)+z),(length+t,w,d),m,.022,rot=rot)
    # heavy snow crust across the pitch, scalloped front band
    n=121
    u,zv=np.meshgrid(np.linspace(0,1,n),np.array([0,.045,.111,.221,.374,.563,.753,1,1.18,1.66,2.37,3.36,5,6,9,13,16,19,23,26,29,32,34,35]))
    sx=X*u
    lo=u[0]
    dr=.17+.051*cs(lo*26)+.054*sn(lo*37+1)+.018*cs(83*lo)
    for v in range(18):dr+=R(.023,.274)*np.exp(-((lo-R(-.01,1))/.019)**2)
    a=np.minimum(zv,1)*pi
    sy=-1.426-.315*sn(a)-.075*cs(1.84*sx)-.035*cs(14*sx)-.067*cs(6*sx)+np.maximum(zv-.93,0)*.221
    dz=.108+.243*(.5-.5*cs(a))+(.046*cs(7.7*sx+sy)+.032*cs(4.09*sx-4*sy)+.031*sn(21*sx+sy*7))-.84*dr*(.5+.5*cs(a))
    grid(s*(sx+.131*u),sy,H-slope*sx+dz,snow,name='Icing on the roof',rev=s<0)
    for j in range(34):
        x=R(.38,X-.048);y=-1.645+R(-.121,.018)
        z=H-x*slope-.013+R(-.04,.111)
        h=R(.061,.311)**.69
        if j%7==0:h*=1.32
        r=R(.018,.056)
        lathe((s*x,y,z),[(.002,-h),(.011,-h*.83),(r*.72,-h*.33),(r,-.048),(r*1.19,.049)],ice,seg=9)
    # bulbs cascading from the gable
    for i in range(4):
        x0=i*X/4;x1=(i+1)*X/4
        pts=swag((s*x0,-1.549,H-x0*slope-.164),(s*x1,-1.549,H-x1*slope-.164),.142,14)
        fairy(pts,8,.042,drop=.04)
        for j in range(4):
            q=pts[2+3*j];num=rng.randint(1,4)
            fairy([q,q-V((0,0,num*.095))],num,.024,sockets=False,drop=.01)
    for idx in range(11):
        y=-1.125+idx*.672
        box((s*4.888,y,H-4.9*slope-.318),(1.21,.155,.195),trim,.021,rot=rot)
        beam((s*4.478,y,4.856),(s*5.106,y,5.059),.069,walnut,q=12)
def cabin():
    # fixed plinth, walls and gable
    box((0,2.814,-.082),(9.42,6.53,.511),trim,.081)
    for j in range(28):
        z=.172
        box((0,-.368+j*.249,z),(8.945,.244,.041),pick(planks),.008)
    for s in [-1,1]:
        for j in range(19):
            box((s*4.52,2.97,.341+.256*j),(.34,6.09,.249),pick(planks),.029)
        for y in [0,5.88]:
            box((s*4.51,y,2.455),(.362,.36,4.69),walnut,.044)
        for h in [.402,4.44]:
            box((s*4.514,-.146,h),(.426,.169,.219),cedar,.036)
        marble_roof(s)
    box((0,6.119,2.46),(9.39,.239,4.903),walnut,.023)
    for y in [.116,5.976]:
        panel((0,y,Z),[(-5.537,0),(5.537,0),(0,3.55)],.243,trim,.014)
    for j in range(13):
        z=Z+.133+j*.268
        box((0,-.077,z),(min(10.03,max(.342,(H-z)*2/slope)),.183,.264),pick(planks),.017)
    for s in [-1,1]:
        for j in range(3):
            x=s*(1.15+.93*j);h=(H-Z)-abs(x)*slope
            box((x,-.179,Z+h/2),(.155,.143,h),trim,.018)
        box((0,-.164,Z+.076),(10.1,.4,.156),walnut,.022)
        box((0,-.376,Z+.052),(10.1,.082,.057),brass,.012)
        for y in [-.194,-.92]:bar((0,y,8.01),(s*5.22,y,5.067),.17,.16,trim,.014)
    roundwindow((0,-.193,6.082),.756)
    loopwreath((0,-.436,6.079),1.118)
    fl=bow((0,-.743,6.96),.838,rot=deg(-6,-1,0),drop=.87,border=gold)
    # paired bronze bells, under the evergreen wreath
    for s in [-1,1]:
        anchor=empty((s*.094,-.735,5.32))
        bell((s*.211,0,-.471),.233,anchor,deg(20,-s*16,0),gold)
        chimes.append((s,anchor))
    bow((0,-.899,5.324),.5,rot=deg(2,0,0),drop=.76,border=softgold)
    lamp((0,-1.76,5.94),46,'FFB35A',1.136,(0,0,5.55))
    lamp((0,-.961,3.721),29,'FFA84E',.67)
    # stone chimney
    x=3.04;y=2.678
    box((x,y,6.81),(1.025,.851,2.341),walnut,.021)
    for i in range(12):
        for j in range(3):
            w=.368
            box((x+(j-1)*w,y-.446,6.16+i*.174),(w-.014,.086,.165),pick(brick),.014)
        for j in range(2):box((x-.52,y+(j-.5)*.443,6.16+i*.174),(.071,.436,.165),pick(brick),.011)
    for z,w,m in [(8.125,1.181,trim),(8.254,1.26,cedar),(8.354,1.313,snow)]:
        box((x,y,z),(w,w-.128,.146),m,.047)
    for i in range(11):ball((x+R(-.559,.56),y-.486,8.385),(R(.079,.184),.147,R(.057,.119)),snow,q=9)
    facade()
def path():
    for s in [-1,1]:
        for i in range(3):
            x=s*(1.893+.819*i);y=-4.563-.964*i;h=.861-i*.021
            cyl((x,y,-.294),.246,.4,barkM,.041,q=16)
            cyl((x,y,-.096),.269,.093,snow,.042,q=20)
            lampion((x,y,-.052),h)
            for j in range(12):
                a=tau*j/12;r=R(.286,.52)
                ball((x+r*cos(a),y+r*sin(a),R(-.289,-.226)),(R(.112,.271),.221,R(.074,.224)),snow,q=8)
        for i in range(6):
            x=s*(1.7+.21*i);y=-1.949-i*.851
            ball((x,y,-.253),(.36,.669,R(.116,.191)),snow,q=11)
        # small fence on the edges, visible in the foreground
        for j in range(6):
            x=s*(3.25+j*.68);y=-5.464+j*.25
            box((x,y,.17),(.124,.156,1.018),pick(planks),.016)
            box((x,y,.679),(.169,.192,.076),cedar,.018)
            ball((x,y,.731),(.11,.122,.061),snow,q=11)
        for z in [.038,.413]:bar((s*3.19,-5.464,z),(s*6.66,-4.164,z),.126,.08,trim,.012)
        pts=swag((s*3.25,-5.592,.644),(s*5.97,-4.562,.644),.373)
        garland(pts,.116,detail=1)
        for x,y,z in [(5.52,-.358,.261),(5.91,-.07,.316),(5.28,-.109,.174)]:
            ball((s*x,y,-.144),(.741,.637,z),snow,q=13)
def doors(t):
    for s,p,_ in leaves:p.rotation_euler.z=s*radians(128)*t
    for s,p in chimes:p.rotation_euler.y=s*.42*sin(16*t)*exp(-t*3)
