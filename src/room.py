from forest import *
import tree as T
import lodge as L
import craft as C
flames=[];burn=[];wheels=[];wagons=[];filaments=[]
def mantlewood():
    global mulberry,moss,vermilion,coat,darkiron,chalk,wax,pinewood,shade,cloth1,cloth2,sugar,glassblue,parchment
    mulberry=mat('6A131F',.64,kind='velvet')
    moss=mat('113D31',.72,kind='velvet')
    vermilion=mat('A71623',.54,kind='velvet')
    shade=wood('1D3836');pinewood=wood('10322F')
    darkiron=metal('302724',.338);chalk=mat('FFDDB1',.58,kind='paper')
    wax=mat('FFDB9A',.63,0,.22,'clay')
    cloth1=mat('942731',.74,kind='knit');cloth2=mat('F7DDB4',.83,kind='knit')
    sugar=mat('FFEDD1',.58,kind='soft')
    parchment=mat('F4CA87',.73,kind='paper')
def candle(p,h,par=None,lit=False,r=.066):
    root=empty(p,par)
    cyl((0,0,.014),r*1.28,.028,bronze,.008,root,q=26)
    cyl((0,0,h*.5+.023),r,h,wax,.011,root,q=26)
    cyl((0,0,h+.023),r*.79,.008,softgold,.003,root,q=20)
    beam((0,0,h),(0,0,h+.053),.004,deep,root,q=6)
    o=lathe((0,0,h+.035),[(.006,0),(.021,.022),(.018,.051),(.009,.076,.006),(.001,.109,-.006)],glow('FFD177',9.4),root,seg=10)
    filaments.append((o,R(0,6.28)))
    if lit:lamp((0,0,h+.106),3.7,'FFAC4B',.113,par=root)
    return root
def bookcase(x,y,z,w,h,par=None,rows=3):
    root=empty((x,y,z),par)
    covers=[wood(c) for c in ('85222A','343138','144B48','AE6431','482022','293E32','6E3925','9D392D','475347','24252B')]
    for j in range(rows+1):
        up=h*j/rows
        box((0,0,up),(w,.373,.065),walnut,.019,root)
        box((0,-.183,up),(w,.046,.039),cedar,.009,root)
        box((0,-.206,up-.003),(w,.012,.008),gold,.004,root)
        if j==rows:break
        xx=-w*.5+.081
        while xx<w*.5-.16:
            width=R(.052,.123);height=h/rows*R(.627,.896)
            bx=xx+width/2
            book=empty((bx,R(-.039,.042),up+.034),root)
            box((0,0,height*.5),(width,.253,height),pick(covers),.012,book)
            for C1 in [.117,.821,.891]:
                box((0,-.127,height*C1),(width*.95,.007,.009),brass,.002,book)
            if R(0,1)<.45:
                box((0,-.128,height*.58),(width*.77,.009,height*.133),bronze,.003,book)
            xx+=width+.004
    for s in (-1,1):
        box((s*(w*.5-.023),0,h*.5),(.067,.37,h+.053),trim,.014,root)
    return root
def stocking(p,scale,par=None,sign=1,cl=None):
    root=empty(p,par,deg(0,sign*10,0),'Christmas stocking',scale)
    cl=cl or vermilion
    line([(0,0,0),(.058,-.017,.088),(.094,-.046,.058),(.083,-.056,-.014)],.014,cl,root)
    lathe(zero,[(.06,-.602,.02,0,.054),(.112,-.563,0,0,.082),(.141,-.494,0,0,.092),(.146,-.366,0,0,.096),(.169,-.15,0,0,.112),(.17,-.081,0,0,.112)],cl,root)
    ball((sign*.144,0,-.499),(.263,.099,.113),cl,root,deg(0,-sign*18,0))
    ball((sign*.302,0,-.438),(.112,.097,.097),cloth2,root,deg(0,-sign*18,0))
    box((0,0,-.081),(.407,.262,.183),cloth2,.071,root)
    for k in range(13):
        t=(k-6)*.026
        ball((t,-.124,-.089),(.014,.014,.078),cloth2,root,q=7)
    T.flake((.002,-.103,-.261),.09,root,ivory)
    return root
def clock(p,r,par=None):
    root=empty(p,par,scale=r,name='Clock')
    for radius,y,d,m in [(1.116,0,.2,walnut),(1.04,-.11,.07,brass),(.971,-.173,.078,pinewood),(.867,-.177,.092,ivory)]:
        cyl((0,y,0),radius,d,m,.027,root,frontal,60)
    for rv in [1.052,.923,.743]:ring((0,-.232,0),rv,.012,gold,root,frontal,64)
    for i in range(60):
        a=tau*i/60
        box((.798*sin(a),-.244,.798*cos(a)),(.032 if i%5==0 else .015,.03,.107 if i%5==0 else .046),walnut,.004,root,(0,a,0))
    for a,h,w in [(-.139,.692,.017),(-.517,.517,.028)]:
        end=V((sin(a),0,cos(a)))*h
        beam((0,-.284,0),end+V((0,-.284,0)),w,ebony,root,q=9)
    ball((0,-.32,0),.061,bronze,root)
    return root
def fire(p):
    # procedural small flame tongues with darker bases
    root=empty(p,name='Hearth')
    sc=Scatter([glow('FF6B14',3.8),glow('EA2A04',1.8),glow('FF9018',5.9),glow('500907',1.3)])
    for i in range(397):
        sc.dot((R(-.687,.687),R(-.22,.21),R(-.016,.063)),(R(.009,.073),R(.014,.089),R(.003,.051)),rng.randrange(4))
    sc.obj(root,True,'Embers')
    for j in range(9):
        x=R(-.35,.35);y=R(-.14,.11);z=.1+R(-.033,.172)
        d=V((R(.215,.337),R(-.267,.22),R(-.123,.12)))
        p0=V((x,y,z));r=R(.04,.087)
        beam(p0-d,p0+d,r,bark('351D15'),root,q=15)
        beam(p0+d,p0+d*1.025,r*.771,wood('976339'),root,q=17)
    m1=gradient('EB3007','F22B00',1.739,mid=(.37,'FFB129'))
    m2=gradient('FFD955','FF9F14',3.26,mid=(.27,'FFEC99'))
    for i in range(38):
        x=R(-.626,.626);y=R(-.16,.104)
        s=R(.266,.85)*(1-.32*abs(x));w=R(.029,.114)
        k=R(-.084,.099)
        prof=[(.002,0),(.69*w,s*.125,0,0,w*.51),(w,s*.32,k*.31,0,w*.58),(.483*w,s*.545,k*.65,0,w*.34),(.39*w,s*.741,-k*.23,0,w*.203),(.188*w,s*.863,-k*.44,0,w*.133),(.0001,s,k*.67)]
        obj=lathe((x,y,.078),prof,m1 if i%4 else m2,root,seg=12)
        flames.append((obj,R(0,6),R(1.41,3.54)))
    for i in (-1,0,1):
        l=lamp((.401*i,-.192,.468),19,'FF7621',.275,par=root)
        burn.append(l)
    return root
def hearth():
    root=empty((-3.394,3.98,.199),rot=deg(0,0,18),name='Fireplace',scale=.804)
    stones=[mat(c,.75,kind='clay') for c in ['774B37','714334','6C392A','87553B','664436','734034']]
    box((0,.348,1.563),(2.47,.847,3.009),deep,.042,root)
    box((0,.304,3.356),(2.156,.767,3.11),trim,.029,root)
    for i in range(16):
        for j in range(5):
            x=(j-2)*.438
            box((x,-.093,2.067+i*.206),(.427,.151,.194),pick(stones),.016,root)
    for side in (-1,1):
        x=side*1.055
        box((x,-.133,.963),(.585,.655,1.904),walnut,.034,root)
        for j in range(8):
            box((x,-.198,.248+j*.207),(.546,.649,.197),pick(stones),.022,root)
        for t in range(3):box((x,-.552,.977+t*.117),(.264,.021,.063),pick(stones),.008,root)
    for i in range(5):
        h=.137+i*.024
        box((0,-.392,h),(2.93-i*.06,1.384-i*.146,.071),pick(stones),.019,root)
    box((0,.04,.953),(1.731,.103,1.58),mat('1A0D0B',.82),.068,root)
    for j in range(7):
        x=(j-3)*.249
        box((x,-.295,1.698+(.049 if j==3 else 0)),(.24,.543,.251),pick(stones),.022,root)
    # iron keeper
    line([(-.798,-.578,.236),(-.798,-.578,1.287),(-.671,-.578,1.508),(0,-.578,1.591),(.671,-.578,1.508),(.798,-.578,1.287),(.798,-.578,.236)],.042,darkiron,root)
    for j in range(9):
        x=(j-4)*.183
        cyl((x,-.672,.402),.019,.379,darkiron,.004,root,q=10)
        ball((x,-.672,.605),.032,brass,root,q=7)
    beam((-.804,-.672,.505),(.804,-.672,.505),.027,darkiron,root)
    f=fire((0,-.414,.288));f.parent=root
    for z,b,d,w,m in [(1.861,.108,.881,2.764,walnut),(1.933,.052,.928,2.82,bronze),(2.012,.128,1.097,2.98,trim),(2.098,.041,1.12,3,cedar)]:
        box((0,-.29,z),(w,d,b),m,.019,root)
    garland(swag((-1.42,-.869,2.1),(1.41,-.869,2.1),.177),.157,root,1.189,True,True,1)
    for i,x in enumerate([-.935,-.417,.57]):stocking((x,-.976,1.888+abs(x)*.088),.877,root,1,vermilion if i%2==0 else moss)
    for s in (-1,1):
        for j in range(3):candle(((.92+.19*j)*s,-.5+R(-.078,.054),2.13),R(.193,.453),root,j==0,.077)
        lamp((.892*s,-.477,2.759),5,'FF9627',.163,par=root)
    clock((-.012,-.264,3.158),.594,root)
    for i in range(2):
        x=1.19 if i==1 else -1.19
        box((x,-.142,3.677),(.157,.233,3.063),walnut,.021,root)
        box((x,-.264,3.668),(.026,.019,3.041),bronze,.008,root)
    lamp((0,-1.194,.978),57,'FF802E',1.1,(0,-3.3,.011),root)
    lamp((.02,-2.82,3.525),19,'FFBC67',1.226,(0,-.171,2.96),root)
    box((0,.199,5.803),(2.14,.688,3.23),trim,.033,root)
    return root
def backing():
    # fixed wall with carved panels
    for j in range(17):
        z=.351+j*.277
        box((0,5.896,z),(8.914,.114,.272),pick([walnut,trim,pinewood,walnut]),.018)
    box((0,5.763,2.922),(8.91,.094,3.787),pinewood,.022)
    for i in range(23):
        x=(i-11)*.372
        box((x,5.715,2.9),(.015,.021,3.461),bronzedark,.005)
    for x in [-4.3,-1.521,1.374,4.26]:
        box((x,5.601,2.78),(.203,.252,5.31),walnut,.033)
        box((x,5.453,2.68),(.082,.061,5.14),trim,.011)
    for h in [.303,1.113,1.194,4.789,5.473]:
        box((0,5.483,h),(8.759,.214,.096),trim,.012)
        box((0,5.367,h+.018),(8.762,.018,.02),bronze,.004)
    for i,y in enumerate([.842,3.252,5.372]):
        box((0,y,5.19),(9,.228,.3),walnut,.032)
        for s in [-1,1]:
            bar((4.38*s,y,3.966),(3.384*s,y,5.15),.19,.166,trim,.026)
            box((4.288*s,y,2.745),(.231,.233,5.23),walnut,.022)
            box((4.157*s,y,2.648),(.034,.256,5.0),trim,.013)
    # overhead swags
    for i in range(3):
        a=(-4.322+i*2.88,3.66,4.99);b=(-4.322+(i+1)*2.88,3.66,4.99)
        ps=swag(a,b,.505,22)
        fairy(ps,18,.039)
    for j in range(2):
        a=(-4.32+j*4.32,5.298,4.98);b=(-4.32+(j+1)*4.32,5.298,4.98)
        garland(swag(a,b,.403,26),.137,None,1,True,True,0)
def nightwindow():
    root=empty((2.771,5.389,1.311),name='A view on the winter wood')
    w=1.245;h=2.19
    pts=L.archpath(0,0,0,w,h)
    panel((0,.145,0),[(x,z) for x,y,z in pts],.04,gradient('739AAD','05133B',.929,mid=(.59,'194886')),.004,root)
    # nested snowy tree silhouettes, stars and lights in deep focus
    for j in range(2):
        for i in range(13):
            x=R(-1.164,1.15);z=R(0,.248);H=R(.481,1.991) if j==0 else R(.358,.81)
            col=glow('143465' if j==0 else '101F3D',.67)
            pp=[]
            for t in range(5):
                a=(t-2)*.172;ww=min(1.243-abs(x),H*(1-.181*t)*.178)
                pp.extend([(-ww,(t*.164)*H),(-ww*.45,(t*.164+.206)*H)])
            pp+=[(0,H)]+[(-x,z) for x,z in reversed(pp)]
            panel((x,.081-j*.05,z),pp,.012,col,0,root)
    for j in range(133):
        x=R(-1.23,1.235);z=R(.15,h+sqrt(w*w-x*x)-.074)
        ball((x,-.005,z),R(.004,.016),pick([glow('88C0E7',1.44),glow('C8DAF3',.92),glow('5C95EA',1.522)]),root,q=5)
    for j in range(12):
        ball((R(-1.118,1.11),-.028,R(.18,.554)),.02,pick(lights),root,q=6)
    for scl,r,m,y in [(1.062,.081,walnut,-.098),(1,.072,cedar,-.113),(.963,.032,brass,-.133)]:
        line(L.archpath(0,y,0,w*scl,h),r,m,root,False)
    for i in [-1,0,1]:
        bar((i*.592,-.113,0),(i*.592,-.113,h),.063,.052,trim,.009,root)
    for t in [h/3,2*h/3,h]:
        box((0,-.101,t),(2.531,.087,.069),trim,.011,root)
    for j in range(5):
        a=(j+.8)*pi/5.6
        beam((0,-.096,h),(w*cos(a),-.096,h+w*sin(a)),.026,trim,root,q=10)
    for t in [.42,.918]:line([(t*cos(a),-.118,h+t*sin(a)) for a in np.linspace(0,pi,39)],.024,trim,root)
    box((0,-.219,0),(2.889,.642,.123),cedar,.032,root)
    box((0,-.344,-.119),(2.76,.309,.134),trim,.022,root)
    for s in (-1,1):
        # pleated velvet curtains
        u,t=np.meshgrid(np.linspace(0,1,70),np.linspace(0,1,91))
        width=.615-.42*np.exp(-((t-.35)/.201)**2)
        x=s*(1.458-width*(1-u));y=-.263+.076*cs(u*27+t*.91)+.029*cs(u*39+t*4)-.11*sn(t*4.11)**2
        z=-.253+t*3.746+.029*sn(u*29)
        shadecloth=grid(x,y,z,mulberry,root,'Curtains')
        line([(x[j,0],y[j,0],z[j,0]) for j in range(len(x))],.012,softgold,root)
        coord=(s*1.361,-.379,1.077)
        for i in range(3):ring(add(coord,(0,0,i*.022)),.139,.014,brass,root,sc=(1,1.18,1))
        ball((s*1.286,-.532,.953),.046,gold,root)
        lathe((s*1.286,-.532,.838),[(.051,-.091),(.049,-.067),(.012,.077)],bronze,root,seg=12)
        for j in range(3):candle((s*(.956-.148*j),-.362,.062),R(.182,.382),root,j==1)
    beam((-1.561,-.282,3.476),(1.561,-.282,3.476),.033,brass,root)
    lamp((.1,-.595,1.84),111,'629DEF',1.947,(-1,-3,1.074),root)
    return root


def gift(p,d,paper,belt,par=None,angle=0,style=0):
    root=empty(p,par,deg(0,0,angle),'Wrapped gift')
    w,l,h=d;s=min(w,l)
    box((0,0,h*.48),(w,l,h*.926),paper,.012,root)
    box((0,0,h*.899),(w+.021,l+.02,h*.204),paper,.016,root)
    for x,y,a,b in [(0,0,w+.03,.149*s),(0,0,.149*s,l+.032)]:
        box((x,y,h*.51),(a,b,h*1.013),belt,.009,root)
    if style:
        for j in [-1,1]:
            box((.372*w*j,0,h*.49),(.018,l+.027,h*.996),belt,.006,root)
    bow((0,0,h+.029),min(w,l)*.469,root,deg(-83,0,R(-28,29)),belt,.71)
    if s>.417:
        tag=empty((-.12*w,-.19*l,h+.015),root,deg(-89,0,17),scale=s*.4)
        box(zero,(.479,.026,.713),chalk,.02,tag)
        heart((0,-.025,0),.122,vermilion,tag)
    return root
def presents():
    paper1=mat('8C1522',.442,.034,kind='paper')
    paper2=mat('124036',.541,.039,kind='paper')
    paper3=mat('B8693C',.468,.012,kind='paper')
    paper4=mat('E9B172',.603,.078,kind='paper')
    ys=.205
    for i,(x,y,z,w,l,h,p,a,st) in enumerate([
        (-1.28,1.688,ys,.617,.536,.494,0,-12,1),(-1.32,1.687,.709,.436,.341,.254,2,7,0),
        (-.761,1.287,ys,.55,.584,.428,3,13,0),(-.384,1.022,ys,.472,.344,.351,1,1,0),
        (.065,1.116,ys,.348,.413,.493,0,10,1),(.695,1.338,ys,.628,.543,.382,1,-17,1),(.77,1.314,.594,.369,.38,.225,0,-4,0),
        (1.147,1.646,ys,.382,.362,.687,2,11,0),(1.41,1.87,ys,.427,.414,.416,0,8,1),
        (-1.751,2.273,ys,.384,.537,.446,1,-9,0),(1.578,2.409,ys,.441,.498,.479,1,-18,0)]):
        gift((x,y,z),(w,l,h),[paper1,paper2,paper3,paper4][p],[brass,scarlet,moss,vermilion][p],angle=a,style=st)
def rug():
    p=(0,2.424,.201);o=empty(p,scale=(1,.832,1))
    cyl(zero,2.661,.021,cloth1,.008,o,q=140)
    for i,(r,w,m) in enumerate([(2.63,.023,linen),(2.57,.013,cloth2),(2.518,.009,bronze),(2.391,.012,cloth2),(2.36,.017,moss),(2.33,.012,cloth2),(1.91,.013,linen)]):
        ring((0,0,.014),r,w,m,o,q=136,sides=7)
    for j in range(84):
        t=tau*j/84;d=V((sin(t),cos(t),0));v=V((-cos(t),sin(t),0))
        line([d*2.412+V((0,0,.016)),d*2.454+v*.061+V((0,0,.016)),d*2.505+V((0,0,.016)),d*2.454-v*.061+V((0,0,.016))],.012,cloth2,o,False,loop=True,bev=1)
    for i in range(0,280,2):
        a=tau*i/280
        beam((2.639*sin(a),2.639*cos(a),0),(2.725*sin(a+.001),2.725*cos(a+.001),0),.012,linen,o,q=5)
def armchair():
    root=empty((3.128,3.588,.204),None,deg(0,0,-24),'Reading nook')
    for s in [-1,1]:
        for y in [-.42,.416]:
            lathe((s*.519,y,0),[(.045,0),(.063,.032),(.037,.155),(.079,.194),(.057,.289),(.081,.332)],trim,root,seg=20)
        box((s*.614,-.038,.763),(.326,1.217,.671),moss,.151,root,n=6)
        cyl((s*.614,-.043,1.009),.187,1.168,moss,.089,root,frontal,32)
        ring((s*.614,-.629,1.013),.116,.012,linen,root,frontal)
        for i in range(9):ball((s*.616,-.644,.441+i*.049),.013,bronze,root,q=7)
    box((0,0,.362),(1.443,1.113,.236),trim,.044,root)
    box((0,0,.448),(1.434,1.096,.222),moss,.074,root)
    box((0,-.076,.639),(.977,1.128,.221),moss,.085,root,n=7)
    back=empty((0,.384,1.197),root,deg(-8,0,0))
    box((0,0,0),(1.423,.371,1.463),moss,.181,back,n=8)
    for j in range(4):
        for k in range(4):
            x=(k-1.5)*.274+.058*(j%2);z=(j-1.5)*.276
            ball((x,-.181,z),(.033,.014,.033),moss,back,q=9)
    for s in [-1,1]:
        box((s*.631,.257,1.412),(.22,.514,.898),moss,.106,root,deg(-7,-6*s,0),7)
        line([(s*.721,.071,1.149),(s*.738,.117,1.679),(s*.619,.186,1.833),(s*.37,.257,1.903),(0,.278,1.921)],.011,linen,root)
    pillow=empty((.035,-.163,1.039),root,deg(-24,-12,11))
    box(zero,(.633,.282,.627),cloth1,.133,pillow,n=9)
    for shift in (-.241,.241):
        line([(x,-.136,shift) for x in [-.217,-.082,.071,.228]],.012,cloth2,pillow)
    T.flake((0,-.152,0),.182,pillow,cloth2)
    return root
def mug(p,s,m,par=None,rot=zero):
    r=empty(p,par,rot,scale=s,name='Hot chocolate')
    lathe(zero,[(.087,0),(.121,.014),(.141,.074),(.145,.207),(.141,.228),(.133,.234),(.123,.232),(.119,.215),(.119,.087),(.084,.027)],m,r,seg=48)
    ring((0,0,.229),.131,.006,gold,r)
    ring((0,0,.036),.131,.004,gold,r)
    line([(.119,0,.187),(.198,0,.192),(.228,0,.154),(.214,0,.082),(.153,0,.054),(.125,0,.064)],.016,m,r)
    cyl((0,0,.203),.12,.011,gloss('52261A'),.002,r)
    for i in range(7):
        a=i*2.389
        cyl((sin(a)*.059,cos(a)*.059,.217),R(.014,.025),R(.026,.039),sugar,.007,r,deg(R(-22,43),R(-31,32),R(-23,48)),12)
    heart((0,-.145,.128),.055,ivory,r)
    return r
def table():
    r=empty((2.716,1.791,.202),name='Cocoa')
    lathe(zero,[(.339,0),(.392,.041),(.37,.074),(.244,.106),(.111,.16),(.072,.289),(.115,.357),(.066,.424),(.134,.563),(.35,.618)],trim,r,seg=40)
    cyl((0,0,.668),.553,.126,walnut,.036,r,q=56)
    cyl((0,0,.72),.535,.057,cedar,.026,r,q=56)
    ring((0,0,.677),.554,.011,bronze,r)
    for s in [-1,1]:
        cyl((.201*s,.052*s,.765),.182,.034,ivory,.011,r)
    mug((-.201,-.052,.784),1.061,gloss('982437'),r,deg(0,0,-187))
    mug((.201,.055,.784),1.05,gloss('174A42'),r,deg(0,0,21))
    for j in range(3):
        star((.064*(j-1),-.292,.773+j*.023),.104,mat('BB6836',.72,kind='clay'),r,deg(-89,0,R(-42,51)))
    return r

def flicker(t):
    for i,(o,seed,speed) in enumerate(flames):
        a=t*speed
        o.scale.z=.884+.192*sin(5.5*a+seed)+.108*cos(7.21*a+seed*3)
        o.rotation_euler.y=.122*sin(2.81*a+seed)+.137*cos(3.661*a)
        o.scale.x=.846+.228*sin(3.118*a+seed)
    for i,l in enumerate(burn):l.data.energy=17.2+3.46*sin(8.13*t+i*.437)+3.41*cos(16.491*t-1.42*i)
    for i,(o,a) in enumerate(filaments):
        o.scale.z=1+.101*sin(5.831*t+a*1.74)
        o.rotation_euler.y=.077*cos(7.523*t+a)+.051*sin(5.633*t+.71*a)

