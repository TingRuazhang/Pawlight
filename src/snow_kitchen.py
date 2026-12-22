"""The patisserie. A cinnamon biscuit cottage and its edible decorations."""
from winter_sets import *
import lodge as L
from mathutils.geometry import interpolate_bezier

porch=gloss('B7312D')
beryl=gloss('195548')
mint=gloss('66BDA2')
sponge=mat("B35E28",.82,kind="felt")
icing=mat("FFF9EA",.45,kind='soft')
lemon=gloss("FFC04C")
coffee=mat('693120',.45,kind='glaze')
pale=mat("FFEBCD",.62,kind="clay")
blackberry=gloss("442840")
ginger=mat("BB6230",.7,kind="clay")

def biscuit(c):
    m=mat(c,.75,kind="clay",name="Molasses"+c)
    ns,Ln=nodes(m)
    nt=ns.new('ShaderNodeTexNoise')
    nt.inputs["Scale"].default_value=38
    nt.inputs["Detail"].default_value=4.8
    tc=ns.new('ShaderNodeTexCoord')
    Ln(tc.outputs['Object'],nt.inputs['Vector'])
    r=ns.new('ShaderNodeValToRGB')
    for el,k,d in zip(r.color_ramp.elements,[.24,.748],[.53,1.35]):
        el.position=k
        el.color=tuple(i*d for i in rgb(c)[:3])+(1,)
    Ln(nt.outputs['Fac'],r.inputs[0])
    Ln(r.outputs[0],shader(m).inputs['Base Color'])
    return m
dough=biscuit('C4783A')
toast=biscuit('A34C24')
crisp=biscuit('ECA059')
darkbake=biscuit('803618')
def twists(points,rad,par=None,color=None,turns=4):
    # Two equal helices winding around a central sugar core.
    coords=list(map(V,points))
    line(coords,rad*.827,icing,par,False,bev=4)
    d=np.cumsum([0]+[(v-u).length for u,v in zip(coords,coords[1:])])
    for k,m in enumerate([color or candy,icing]):
        pts=[]
        for i,p in enumerate(coords):
            a=pi*k+tau*turns*d[i]/d[-1]
            t=(coords[min(i+1,len(coords)-1)]-coords[max(0,i-1)]).normalized()
            u=t.cross(V((0,-1,0))).normalized()
            v=t.cross(u)
            pts.append(p+(.423*rad)*(u*cos(a)+v*sin(a)))
        line(pts,.643*rad,m,par,False,bev=3)

candy=gloss("DB1434")
def cane(p,s,par=None,rot=zero,col=None):
    rod=empty(p,par,rot,"Candy cane",s)
    pts=[(0,0,.774*i/140) for i in range(140)]
    for a in np.linspace(0,pi*1.14,64):
        pts.append((.142-.142*cos(a),0,.774+.142*sin(a)))
    twists(pts,.049,rod,col,7.5)
    ball(pts[-1],.047,icing,rod,q=12)
    return rod

def mint_disc(p,s,par=None,rot=zero,col=None):
    pivot=empty(p,par,rot,scale=s)
    cyl(zero,1,.397,icing,.115,pivot,frontal,48)
    ring((0,-.116,0),.91,.068,icing,pivot,frontal,q=40)
    for k in range(8):
        pts=[]
        for j in range(11):
            a=tau*k/8+.047*j
            r=j*.097
            pts.append((r*sin(a),-.2,r*cos(a)))
        line(pts,.101,col or candy,pivot,rad=[.131+.098*j for j in range(11)])
    ball((0,-.207,0),.134,col or candy,pivot,q=14)
    return pivot

def biscuit_person(p,s,rot=zero,m=None,par=None):
    r=empty(p,par,rot,"Biscuit",s)
    shape=[(0,.747),(.177,.735),(.268,.673),(.441,.767),(.538,.742),(.567,.642),(.53,.537),(.272,.419),(.262,.288),(.389,.028),(.373,-.062),(.276,-.125),(.162,-.103),(.041,.107),(0,.121)]
    shape+= [(-x,z) for x,z in reversed(shape[1:-1])]
    panel(zero,shape,.136,dough,.045,r)
    cyl((0,0,.924),.303,.146,dough,.048,r,frontal,q=56)
    ring((0,-.074,.939),.242,.015,icing,r,frontal)
    for sign in (-1,1):
        ball((.097*sign,-.077,.978),(.032,.016,.034),coffee,r,q=12)
        ball((.145*sign,-.079,.911),(.047,.012,.021),gloss("E88272"),r,q=10)
        line([(.38*sign,-.076,.495),(.413*sign,-.076,.598),(.346*sign,-.076,.619),(.328*sign,-.076,.69)],.019,icing,r)
        line([(.111*sign,-.076,.015),(.181*sign,-.076,.079),(.244*sign,-.076,.046),(.341*sign,-.075,.111)],.018,icing,r)
    line([(-.086,-.086,.892),(0,-.089,.842),(.091,-.086,.892)],.0155,icing,r)
    bow((0,-.077,.678),.266,r,deg(0,7,0),m or candy,drop=.302)
    for i,cl in enumerate([m or beryl,ivory,m or beryl]):
        ball((0,-.078,.518-i*.116),(.052,.031,.053),cl,r,q=13)
    return r

def snowcookie(p,r,par=None,rot=zero):
    o=empty(p,par,rot,scale=r)
    star(zero,1,dough,o,inner=.604,depth=.224,edge=.105,arms=6)
    T.flake((0,-.121,0),.694,o,icing)
    return o

def cottage():
    # Green porcelain cake stand with a scalloped gilt rim.
    lathe(zero,[(.481,0),(.58,.011),(.58,.033),(.438,.067),(.288,.079),(.233,.108),(.211,.153),(.368,.181),(1.288,.199),(1.346,.219),(1.372,.246),(1.35,.27),(1.314,.273),(1.191,.244),(.062,.252)],beryl,seg=128)
    for r,z in [(.562,.033),(.221,.134),(1.364,.247),(1.326,.269)]:ring((0,0,z),r,.009,gold,q=128)
    for j in range(121):
        a=tau*j/121
        ball((1.328*cos(a),1.328*sin(a),.272),(.028,.028,.013),porcelain,q=9)
    cyl((0,0,.278),1.225,.059,dough,.03,q=112)
    cyl((0,0,.316),1.22,.04,icing,.018,q=112)
    # The walls are independent gingerbread panels with ginger-colored edge seams.
    gable=[(-.745,.328),(.745,.328),(.745,1.155),(0,1.858),(-.745,1.155)]
    for sgn in [-1,1]:
        panel((0,.584*sgn,0),gable,.095,dough,.028)
        box((.702*sgn,0,.739),(.099,1.092,.828),dough,.023)
        box((.4455*sgn,0,1.488),(1.24,1.55,.124),toast,.038,rot=deg(0,sgn*43.58,0))
        for t in np.linspace(-.71,.711,13):
            box((.445*sgn,t,1.514),(1.204,.113,.091),toast,.029,rot=deg(0,sgn*43.58,0))
        for k in range(3):
            a=.252+k*.149
            bar((sgn*.746,-.539,.584+k*.122),(sgn*.747,.535,.584+k*.122),.012,.025,sponge,.006)
        for y in [-.58,.58]:bar((sgn*.743,y,.34),(sgn*.743,y,1.15),.041,.051,crisp,.015)
    # Arched biscuit front door and small gilt knob.
    arch=[(x,z) for x,y,z in L.archpath(0,0,0,.174,.329,21)]
    panel((0,-.659,.34),arch,.068,darkbake,.021)
    for j in [-2,-1,0,1,2]:
        x=.062*j
        top=.32+sqrt(.167**2-x*x)
        box((x,-.697,.342+top/2),(.059,.021,top),toast,.009)
    ball((.099,-.736,.548),.021,ballgold)
    heart((0,-.724,.704),.048,candy)
    for t in range(2):
        box((0,-.774-.078*t,.361+.023*(1-t)),(.484+.083*t,.153,.045),crisp,.024)
    # Chimney of alternating bricks.
    for j in range(4):
        box((.455,.341,1.48+j*.107),(.235,.228,.102),dough if j%2 else toast,.017)
    box((.455,.341,1.884),(.298,.303,.088),crisp,.025)
    box((.455,.341,1.928),(.167,.162,.024),coffee,.009)
    for p,r in [((0,-.647,1.312),.148),((.447,-.646,.765),.139),((-.447,-.646,.765),.139),((.771,.241,.75),.127),((.771,-.241,.75),.127)]:
        piv=empty(p,rot=deg(0,0,90 if p[0]>.7 else 0))
        cyl(zero,r,.032,coffee,.011,piv,frontal,64)
        ring((0,-.019,0),r,.019,crisp,piv,frontal,q=60)
        for a in [0,pi/2]:
            off=V((r*sin(a),0,r*cos(a)))
            beam(-off+V((0,-.046,0)),off+V((0,-.046,0)),.011,crisp,piv)

def snow():
    # Dripping royal icing begins along the roof ridge. Scallops follow the roof slopes.
    pipe=[(0,-.811,1.945),(0,0,1.952),(0,.781,1.945)]
    line(pipe,.048,icing)
    for sg in (-1,1):
        def point(d,y,h=0): return (sg*(.038+d)+sg*.015,y,1.961-.951*d+h)
        for j in range(5):
            for k in range(6):
                a=-.748+.249*k
                pts=[point(.015+j*.155+.05*sin(u*pi)+.041,a+.244*u,.003) for u in seqspace(13)]
                line(pts,.0153,icing)
                if (j+k)%2==0:
                    ball(point(.108+j*.155,a+.121,.023),.021,icing,q=10)
        for side in (-1,1):
            y=.771*side
            line([point(u*.829,y,-.031) for u in seqspace(9)],.041,icing)
            for i in range(14):
                d=i*.062
                p=point(d,y,-.023)
                ball(p,(.042,.044,.05),icing,q=14)
                if i%2==0:
                    h=R(.061,.144)
                    line([p,add(p,(0,.001,-.034)),add(p,(0,0,-h))],.025,icing,rad=[1.31,1,.51])
                    ball(add(p,(0,0,-h)),.013,icing,q=10)
        for j in range(20):
            y=-.731+.076*j
            drop=R(.025,.121)
            ball((sg*.885,y,1.108),(.056,.076,.057),icing,q=15)
            if j%2==0:ball((sg*.899,y,1.064-drop*.37),(.026,.036,drop*.72),icing,q=14)
        line([(sg*.772,-.614,.356),(sg*.768,-.619,.625),(sg*.768,-.619,1.163)],.022,icing)
        for i in range(13):
            z=.345+i*.066
            ball((sg*.75,-.642,z),.036,icing,q=10)
        line([(sg*(.359+.033*j),-.71,.573+.022*sin(j*1.63)) for j in range(8)],.011,icing)
        for j in range(9):ball((sg*(.208+.054*j),-.641,1.017+.024*cos(j*1.33)),.014,icing,q=9)
    for x,z,w in [(.447,.765,.15),(-.447,.765,.15),(0,1.312,.158)]:
        for i in range(23):
            a=tau*i/23
            ball((x+w*sin(a),-.678,z+w*cos(a)),.021,icing,q=10)
    line(L.archpath(0,-.719,.338,.182,.345,25),.027,icing)
    for j in range(21):ball((j*.066-.66,-.666,.354),.034,icing,q=10)
    for j in range(108):
        a=tau*j/108
        ball((1.193*cos(a),1.193*sin(a),.336),.034,icing,q=10)
    for i in range(4):
        for j in range(6):
            a=pi*i/2
            x=.125*cos(a)+.045*(j-2.5)*sin(a)
            y=.125*sin(a)+.045*(j-2.5)*cos(a)
            ball((.455+x,.341+y,1.928),(.031,.035,.041),icing,q=10)


def sweets(style):
    primary,secondary,third=[(candy,beryl,lemon),(gloss("CF6786"),gloss("7463C7"),gloss("E8A94A")),(gloss('53BBA0'),gloss('276F95'),candy)][style]
    cols=[primary,secondary,primary,third,secondary,primary]
    for i in range(10):
        y=-.687+.151*i
        ball((0,y,1.996),.063,cols[i%6],q=20)
    for sg in (-1,1):
        for j in range(4):
            for k in range(6):
                d=.109+j*.162
                y=-.63+.249*k
                if sg>0 and abs(y-.34)<.19 and abs(d-.455)<.14:continue
                if (k+j)%2==1 or j==0:
                    ball((sg*(d+.064),y,1.981-.951*d),.043,cols[(k+2*j)%6],q=15)
        for i in range(12):
            d=i*.0705
            ball((sg*(.05+d),-.814,1.939-.953*d),.029,primary if i%2 else secondary,q=13)
        for i in range(8):
            ball((sg*.917,-.679+.187*i,1.111),.046,cols[i%6],q=14)
        # candy cane columns
        twists([(sg*.701,-.665,.357+i*.007) for i in range(103)],.043,None,primary,5)
        for j in range(6):
            pos=(sg*(.236+.082*j),-.694,.389)
            ball(pos,(.042,.045,.055),cols[(j+2)%6],q=14)
        for j in range(3):ball((sg*(.093+j*.028),-1.08+.088*j,.356),.028,secondary if j==1 else primary,q=12)
        candycol=primary if sg<0 else secondary
        for i in range(4):ball((sg*.182,-.736,.376+i*.087),.024,candycol,q=12)
        # Little piped firs on the sides.
        for j in range(2):
            x=sg*(.922+.104*j);y=-.426+.358*j
            ht=.532 if j==0 else .387
            for i in range(5):
                r=.154*(1-.136*i)*(1-.18*j)
                z=.343+i*.18*ht
                lathe((x,y,z),[(r*.22,0),(r,.02),(.982*r,.044),(.411*r,ht*.238),(.211*r,ht*.262)],secondary if i%2==0 else mint,seg=22)
                for k in range(9):
                    a=tau*(k+.237*i)/9
                    ball((x+r*sin(a),y+r*cos(a),z+.039),.014,primary if k%2 else lemon,q=9)
                ring((x,y,z+.035),r,.01,icing,q=24)
            star((x,y,.336+ht),.053,lemon)
    mint_disc((0,-.833,1.787),.126,col=primary)
    for sign in (-1,1):mint_disc((sign*.649,-.805,1.26),.072,col=primary)
    # Piped wreath with glacé cherries.
    ring((0,-.71,1.31),.205,.039,secondary,rot=frontal)
    for i in range(22):
        a=tau*i/22
        ball((.202*sin(a),-.731,1.309+.202*cos(a)),(.032,.039,.065),secondary,rot=(0,a-.687,0),q=12)
        if i%2==1:ball((.201*sin(a),-.771,1.31+.201*cos(a)),.024,primary,q=13)
    bow((0,-.782,1.116),.223,rot=deg(0,0,0),m=primary,drop=.621,border=gold)
    for i in range(11):
        a=tau*i/11
        ball((.186*sin(a),-.749,.678+.186*cos(a)),.018,primary if i%2 else lemon,q=8)
    for sg in [-1,1]:cane((sg*.882,.276,.319),.65,rot=deg(-9,sg*22,0 if sg==1 else 180),col=primary)

def lights_on():
    for p,r in [((0,-.676,1.312),.129),((.447,-.676,.765),.126),((-.447,-.676,.765),.126),((.799,.241,.75),.116),((.799,-.241,.75),.116)]:
        piv=empty(p,rot=deg(0,0,90 if p[0]>.7 else 0))
        cyl(zero,r,.007,glow("FFBB4E",4.35),.003,piv,frontal,48)
        lamp((0,-.128,0),1.81,'FF993E',.145,par=piv)
    for sg in (-1,1):
        for j in range(12):
            d=.033+j*.071
            p=(sg*(.056+d),-.809,1.937-.952*d)
            ball(p,.021,glow('FFD34C',6),q=12)
            if j%4==0:lamp((p[0],-.878,p[2]),.47,"FFAD5A",.096)
    star((0,-.852,1.982),.122,glow("FFCF68",3.9))
    lamp((0,-.853,2.095),2.448,"FFC750",.134)
    biscuit_person((.609,-.848,.409),.408,deg(0,9,10),beryl)
    biscuit_person((-.553,-.87,.425),.463,deg(-4,-9,24),candy)

def sideboard():
    box((0,3.89,.209),(20,.614,10),walnut,.016)
    box((-4.441,1.316,1.38),(.136,5.036,4.11),Q.shade,.009)
    for i in range(17):
        box((-4.319,3.352-.267*i,1.362),(.081,.251,4.119),Q.shade,.018)
    Q.bookcase(-3.74,2.104,.346,1.408,2.546,rows=4)
    for i in range(4):
        x=-2.528-i*.267
        jar=empty((x,.662,.018))
        lathe(zero,[(.154,.019),(.148,.224),(.154,.271),(.114,.294),(.113,.394)],pick([beryl,porcelain,cran]),jar)
        cyl((0,0,.416),.127,.059,trim,.014,jar)
        star((.07,-.126,.21),.056,brass,jar,deg(0,0,24))
    for j in range(2):
        for i in range(19):
            box((-4.872+i*.514,2.359,.163+j*.19),(.498,.127,.188),cedar,.014)
    # Green cupboard doors and the warm glazed-tile backsplash.
    for j in range(6):
        x=(j-2.5)*1.38
        box((x,2.819,-.474),(1.376,.746,1.613),green,.032)
        box((x,2.429,-.442),(1.323,.066,1.494),Q.shade,.028)
        box((x,2.393,-.442),(1.183,.041,1.312),Q.pinewood,.011)
        for k in (-1,1):
            box((x+.497*k,2.354,-.177),(.046,.032,.312),brass,.012)
        for i in range(5):
            box((x,2.879,.603+i*.283),(1.378,.309,.279),mat('D6AF80',.46,kind='glaze'),.014)
        box((x,3.271,2.541),(1.38,.49,2.762),walnut,.019)
    box((0,2.712,.379),(9.428,1.038,.169),wood("99613E"),.031)
    box((0,2.17,.392),(9.453,.047,.048),gold,.007)
    for j in range(2):
        z=1.316+j*.687
        box((1.811,2.34,z),(4.746,.567,.082),cedar,.014)
        box((1.811,2.046,z+.028),(4.761,.031,.023),brass,.005)
        for i in range(8):
            x=i*.611-.303
            cl=pick([beryl,porcelain,cran,porch,copper])
            pivot=empty((x,2.237,z+.048),scale=R(.66,1.13))
            if i%3==0:
                for k in range(7):
                    cyl((0,0,.026+.054*k),.233,.051,porcelain,.018,pivot)
                    ring((0,0,.046+.054*k),.225,.005,brass,pivot)
            else:
                lathe(zero,[(.142,0),(.171,.014),(.17,.335),(.18,.356),(.124,.383),(.123,.403)],cl,pivot)
                for h in [.06,.323]:ring((0,0,h),.171,.008,gold,pivot)
                box((0,-.173,.184),(.144,.012,.124),pale,.014,pivot)
                heart((0,-.192,.183),.042,candy if i%2 else green,pivot)
                cyl((0,0,.433),.151,.066,trim,.012,pivot)
                ball((0,0,.49),.042,gold,pivot,q=14)
    # A snowy arch, velvet drapes and holiday garland.
    win=Q.nightwindow()
    win.location=(-1.651,2.014,.444)
    win.scale=(.926,.926,.797)
    garland(swag((-3.592,1.768,2.358),(-.052,1.768,2.427),.342),.096,density=1.13,detail=1)
    garland(swag((-.052,1.768,2.427),(3.955,1.768,2.41),.425),.125,density=1.13,detail=1)
    for s in (-1,1):fairy(swag((.006,1.743,2.423),(s*4.026,1.743,2.356),.542),32,.031,drop=.021)
    for x in [-3.34,-.03,3.33]:bow((x,1.628,2.331),.428,border=brass)
    # Kettle, pots and a small fir.
    for i in range(4):
        x=.548+i*.808
        r=R(.201,.321)
        o=empty((x,2.004,.468))
        lathe(zero,[(r*.53,0),(r,.035),(r,.238),(r*1.094,.33),(r,.341),(r*.875,.312),(r*.834,.164)],copper,o)
        for s in (-1,1):
            ring((s*(r+.034),0,.249),.078,.016,brass,o,frontal)
        cyl((0,0,.342),r*1.137,.041,bronze,.019,o)
        ball((0,0,.379),.051,ebony,o)
    import garden
    garden.ever((2.695,1.289,.125),2.15,2,1,1.182,1)
    for z in [1.667,2.554]:
        beam((3.761,2.131,z),(3.761,-1.92,z),.02,brass)
    for i in range(5):lamp((R(.53,2.617),1.852,R(.656,2.069)),6.1,"FFAC61",.296)

def cocoa(p,s,rot=zero):
    m=Q.mug(p,s,beryl,rot=rot)
    cane((-.046,.038,.171),.249,m,deg(-6,-19,-174))
    for j in range(12):
        ball((R(-.08,.08),R(-.048,.055),.238),R(.006,.011),coffee,m,q=10)
    return m

def satsuma(p,s,rot=zero):
    o=empty(p,rot=rot,scale=s)
    rind=mat("EC6C17",.68,kind="clay")
    cyl(zero,1,.176,rind,.061,o,q=52)
    cyl((0,0,.084),.931,.026,ivory,.012,o,q=54)
    for j in range(10):
        pts=[(.13*cos(.63*j),.13*sin(.63*j))]
        for t in seqspace(7):
            a=tau*(j+.054+.892*t)/10
            pts.append((.864*cos(a),.864*sin(a)))
        panel((0,0,.103),pts,.032,mat("DA6A1F",.53,kind="clay"),.012,o,deg(90,0,0))

def rollingpin(p,s,rot):
    r=empty(p,rot=rot,scale=s)
    cyl(zero,.122,.928,wood("C58C4E"),.027,r,deg(0,90,0),q=64)
    for sg in (-1,1):
        profile=[(.032,.443),(.065,.491),(.049,.543),(.067,.706),(.022,.767)]
        lathe(zero,profile,cran,r,deg(0,sg*90,0))
        ring((.414*sg,0,0),.122,.008,brass,r,deg(0,90,0))

def kitchen():
    for i in range(-5,8):
        box((0,i*.352,-.071),(8.3,.35,.142),pick([wood(c) for c in ['844830','8A4F32','905639','854831']]),.004)
    for j in range(2):
        for k in range(7):
            x=-1.978+.049*k+.054*j
            box((x,-.73,.014),(.032,2.826,.018),Q.cloth2 if k%2==0 else Q.vermilion,.006,rot=deg(0,0,-12))
    sideboard()
    # Jar of meringues, a deep red crock, whisks, two candy canes.
    jar=empty((-1.818,.339,.004),rot=deg(0,0,21))
    lathe(zero,[(.181,0),(.196,.027),(.222,.386),(.241,.473),(.237,.495),(.215,.501),(.205,.479),(.189,.107)],porch,jar)
    for z,r in [(.05,.202),(.41,.231),(.493,.232)]:ring((0,0,z),r,.009,gold,jar)
    T.flake((0,-.221,.242),.102,jar,porcelain)
    for j in [-1,1]:
        cane((.052*j,-.038,.251),.842,jar,deg(-13,j*19,7*j if j==1 else 168))
    spoon=empty((-.026,.074,.061),jar,deg(8,3,-8))
    cyl((0,0,.492),.025,.97,cedar,.016,spoon)
    ball((0,0,.987),(.101,.032,.174),cedar,spoon)
    for j in range(4):
        p=(-2.651+j*.196,.197,.021)
        Q.candle(p,R(.2,.558),lit=j==2,r=.085)
    lampion((-2.267,.714,.013),1.24)
    rollingpin((-1.443,-1.278,.145),1.122,deg(0,0,-19))
    cocoa((1.68,.041,.018),2.343,deg(0,0,-7))
    o=empty((1.086,-1.201,.006))
    lathe(zero,[(.153,.006),(.196,.025),(.274,.069),(.318,.154),(.329,.199),(.311,.206),(.278,.127),(.174,.063),(.012,.06)],porch,o,seg=68)
    ring((0,0,.198),.321,.009,gold,o,q=68)
    for j in range(90):
        a=tau*j*.419;r=R(0,.271)
        z=R(.149,.253)-.068*r/.27
        ball((r*sin(a),r*cos(a),z),R(.029,.053),pick([lemon,mint,candy,candy,icing,beryl]),o,q=12)
    tray=empty((1.771,.927,.014),rot=deg(0,0,-13))
    box((0,0,.025),(1.314,.757,.043),bronzedark,.017,tray)
    for j in range(5):
        h=.036*j
        x,y=(-.33,.034) if j%2==0 else (.294,-.03)
        snowcookie((x,y,.052+h),.249,tray,deg(89,0,j*15))
    biscuit_person((-1.601,-.629,.061),.511,deg(88,-4,52),candy)
    snowcookie((-1.181,-.944,.074),.272,rot=deg(88,19,77))
    for i in range(3):
        satsuma((1.642+.091*i,-1.053+.131*i,.04+.025*i),.207,deg(i*9,8*i,14*i))
        mint_disc((-.374+.259*i,-1.573,.054),.127,rot=deg(82,-11,6*i))
    for j in range(3):
        o=empty((1.549,-.708,.044+j*.011),rot=deg(0,-2,-21+j*12))
        cyl(zero,.035,.444,wood("A44523"),.013,o,deg(0,90,0))
        for sg in (-1,1):ring((sg*.223,0,0),.025,.005,trim,o,deg(0,90,0),q=12)
    for i in range(13):
        x=R(-2.11,2.11);y=R(-1.826,-1.28)
        ball((x,y,.029),R(.021,.044),pick([lemon,candy,beryl]),q=11)
    # Dusting of flour on worktop and gingerbread crumbs.
    sc=Scatter([icing,porcelain,pale,toast,dough])
    for i in range(4800):
        x=R(-2.3,2.2);y=R(-2.12,1.11)
        if x*x+y*y<1.46:continue
        r=R(.0014,.0063)
        if i%37==0:r*=2.6
        sc.dot((x,y,.002),(r,r*.892,r*.572),pick([0,0,0,1,2,3,4]))
    sc.obj(smooth=True)
    for sg in [-1,1]:
        for i in range(16):
            p=(R(1.619,2.283)*sg,R(-1.9,-1.4),.088)
            sprig(p,(-sg*R(.12,.39),R(-.282,.137),R(-.038,.18)),seed=i%3,n=614)
            ball((p[0],p[1],.13),.04,ruby,q=10)
        for i in range(7):ball((R(1.559,2.111)*sg,R(-1.929,-1.64),R(.09,.158)),.021,pick(lights),q=9)


def rig():
    expose("9DB8E4",.225,-.16)
    lamp((-2.711,-1.726,3.98),226,"FFD3A2",2.342,(0,0,.718))
    lamp((3.113,-1.317,2.964),214,"FFCB96",2.525,(0,0,.921))
    lamp((.722,-2.61,1.66),27,"FFF4DC",1.24,(0,0,1.066))
    lamp((1.653,1.486,3.321),261,"FFB45B",2.63,(.06,-.061,.61))
    lamp((-1.667,1.415,2.31),189,"86ABF7",1.98,(0,0,.917))
    camera((2.266,-6.483,3.207),(0,0,.889),44.2,.711,(0,-.331,.96))
    B.context.view_layer.update()
def build():
    rig()
    if not variant.startswith("icon"):kitchen()
    cottage()
    frosted=group("Snowy icing",snow)
    topping=[group("Candies",sweets,i) for i in range(3)]
    glow_on=group("Lit windows and biscuit people",lights_on)
    def pose(n):
        hide(frosted,n==0)
        for k,r in enumerate(topping):hide(r, n<2 or k!=(n-2)%3)
        hide(glow_on,n<5)
    save_meta("kitchen",{
        'frost':px((.377,-.569,1.559)),'sweet':px((1.086,-1.201,.195)),
        'window':px((0,-.669,1.312)),'chimney':px((.455,.341,1.943)),
        'cocoa':px((1.68,.041,.557)), 'candle':px((-2.269,.197,.49))})
    if variant.startswith("icon"):
        alpha()
        crop([335,20,1585,1032])
        for i in range(3):
            pose(i+5)
            plate("ginger"+str(i))
    else:
        for i in (range(8) if variant=="all" else map(int,variant.split(','))):
            pose(i)
            plate('kitchen'+str(i))

