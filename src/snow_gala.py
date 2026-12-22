"""The grand fête. An alpine Christmas market on the château's two terraces.
The viewing wheel hangs each cabin on a pivot, while the merry-go-round's
riders follow the phase of a cam under the deck. One period closes all poses.
"""
from winter_sets import *
import manor as M
import snow_village as town
from mathutils import Euler
woodgold=mat('BA742B',.348,.567,.039)
midnight=metal('143146',.34)
claret=mat('A7192C',.29,.34,.051,'lacquer')
moss=mat('0B4643',.31,.27,.03,'glaze')
eggnog=mat('F7E5AC',.4,.065,.09,'glaze')
opal=glow('FFD592',4.46)
spangle=glow('FFC674',5.79)
embers=glow('F5933D',2.92)
glasses=[glow('FFB64E',2.376),glow('FFCC72',3.24)]
front=deg(90,0,0)
def gondola(mat1):
    for k in (-1,1):
        for j in (-1,1):
            beam((k*.42,j*.38,-1.34),(k*.42,j*.38,-.371),.029,brass,q=7)
            beam((k*.42,j*.38,-.382),(k*.12,j*.21,0),.035,midnight,q=8)
        box((0,.395*k,-.922),(.773,.024,.559),pick(glasses),.011)
        box((.421*k,0,-.912),(.017,.7,.526),town.honey,.011)
        beam((0,.413*k,-1.282),(0,.414*k,-.568),.018,woodgold,q=7)
        star((0,k*.46,-1.46),.139,spangle,depth=.17)
    box((0,0,-1.419),(.923,.852,.417),mat1,.087)
    box((0,0,-1.288),(.987,.919,.077),gold,.028)
    box((0,0,-1.636),(.894,.812,.082),brass,.019)
    box((0,0,-.514),(1.116,1.008,.204),mat1,.098,n=4)
    box((0,0,-.604),(1.119,1.018,.075),gold,.027)
    box((0,0,-.413),(1.028,.938,.13),snow,.062)
    for k in range(5):ball(((k-2)*.225,-.539,-.586),.039,opal,q=8)
def ferris():
    root=empty((-13.7,5.63,.081),rot=deg(0,0,-8),name='Moonlit wheel')
    r=7.15;z=9.09
    cyl((0,0,.139),4.416,.294,midnight,.073,root,q=70)
    ring((0,0,.264),4.416,.042,opal,root,q=76)
    for sg in (-1,1):
        for i in (-1,1):
            p1=(i*3.04,sg*2.345,.201)
            p2=(0,sg*1.38,z)
            beam(p1,p2,.197,moss,root,.141)
            beam(add(p1,(i*.277,0,0)),p2,.05,gold,root)
            beam(add(p1,(0,sg*.161,0)),add(p2,(0,sg*.116,0)),.033,opal,root)
            box(p1,(.759,.683,.746),claret,.076,root)
            box(add(p1,(0,0,.373)),(.872,.783,.132),gold,.048,root)
        beam((-2.64,sg*2.1,1.541),(2.64,sg*2.1,1.541),.156,brass,root)
    beam((0,-1.762,z),(0,1.814,z),.327,brass,root)
    wheel=empty((0,0,z),root,name='Nominal period 32 s')
    def at(a,d=r,y=0):return V((sin(a)*d,y,cos(a)*d))
    chairs=[]
    cabins=[S.prefab('Cabin '+str(i),gondola,m) for i,m in enumerate([claret,moss])]
    pt=24
    for sgn in [-1,1]:
        for rr,tube,m in [(r,.105,brass),(r-.281,.049,opal),(r+.154,.048,gold),(r*.812,.077,claret),(r*.79,.025,spangle),(r*.325,.074,brass),(r*.333,.021,opal)]:
            ring((0,sgn*.744,0),rr,tube,m,wheel,front,q=136)
        for k in range(pt*5):
            a=tau*k/(pt*5)
            ball(at(a,r+.103,.831*sgn),.076 if k%5 else .122,spangle if k%5 else opal,wheel,q=8)
    for i in range(pt):
        a=tau*i/pt
        beam(at(a,r,-.932),at(a,r,.932),.06,brass,wheel,q=10)
        unit=S.instance(cabins[i%2],at(a),wheel)
        chairs.append((unit,a))
        for sg in (-1,1):
            b=a+tau/pt
            z0=sg*.744
            beam(at(a,.61,sg*.24),at(a,r,z0),.045,moss,wheel,q=8)
            beam(at(a,r-.27,z0),at(b,5.639,z0),.036,gold,wheel,q=8)
            beam(at(a,5.639,z0),at(b,r-.27,z0),.026,gold,wheel,q=8)
            if i%2==0:
                beam(at(a,.668,z0),at(a,5.762,z0),.036,opal,wheel,q=8)
                for k in (3.17,4.637):
                    line([at(a-.175,k+1.043,z0),at(a,k,z0),at(a+.175,k+1.043,z0)],.029,spangle,wheel,False)
            for k in range(6):
                ball(at(a,.892+k*.754,z0),.064,spangle,wheel,q=9)
    for sg in [-1,1]:
        cyl((0,sg*1.741,z),1.21,.268,claret,.054,root,front,q=60)
        ring((0,sg*1.9,z),1.082,.071,brass,root,front,q=72)
        star((0,sg*1.976,z),.943,opal,root)
        for k in range(32):ball(at(tau*k/32,1.198,sg*1.919)+V((0,0,z)),.063,spangle,root,q=8)
    lamp((0,-2.16,4.617),316,'FFAD5B',3,(0,0,4),root)
    def pose(t):
        theta=.25*tau*t
        wheel.rotation_euler.y=theta
        for cab,a in chairs:
            # Seats remain upright in world space with a tiny inertial swing.
            cab.rotation_euler.y=-theta+.016*sin(2*theta+2*a+.21)
    return pose
def steed(fur,cloth):
    ball((-.014,0,.02),(.657,.264,.337),fur,q=27)
    ball((.362,0,.352),(.251,.221,.442),fur,rot=deg(0,27,0),q=23)
    ball((.251,.006,.492),(.188,.226,.381),brass,rot=deg(0,23,0),q=21)
    ball((.564,0,.637),(.266,.182,.182),fur,rot=deg(0,26,0),q=22)
    ball((.76,0,.527),(.161,.143,.143),fur,rot=deg(0,22,0))
    line([(-.447,0,.166),(-.755,0,.124),(-.884,0,-.065),(-1.145,.01,-.169),(-1.248,0,-.11)],.119,brass,rad=[.59,1,.85,.39,.051])
    for i in range(6):
        a=i*.067
        ball((.458-.58*a,.012,.757-a),(.124,.221,.073),gold,rot=deg(0,12,0),q=15)
    ball((-.051,0,.269),(.357,.302,.093),cloth,q=24)
    ball((-.049,0,.31),(.292,.256,.087),walnut,q=24)
    for s in (-1,1):
        ball((.611,.171*s,.691),.041,ebony,q=10)
        ball((.618,.208*s,.705),.011,ivory,q=7)
        ball((.823,.115*s,.564),.029,bronzedark,q=8)
        ball((.478,.104*s,.788),(.059,.057,.117),fur,rot=deg(-9*s,-22,0),q=12)
        ball((-.081,.255*s,.154),(.214,.051,.157),cloth,q=16)
        star((-.081,.309*s,.172),.097,gold)
        line([(.771,.131*s,.617),(.703,.155*s,.404),(.29,.352*s,.103),(.109,.277*s,.311)],.019,brass)
        for fwd in (-1,1):
            x0=.299*fwd-.064
            pts=[(x0,.15*s,.062),(x0+.055*fwd,.166*s,-.148),(x0+fwd*.206,.158*s,-.217),(.45*fwd+.092*s,.163*s,-.465+.081*s*fwd)]
            if fwd>0 and s==1:pts[2:]=[(.732,.162,-.193),(.762,.171,-.44)]
            if fwd<0 and s==-1:pts[2:]=[(-.713,-.154,-.307),(-.862,-.164,-.386)]
            line(pts,.089,fur,rad=[1.49,1.19,.834,.56])
            ball(pts[-1],(.082,.066,.089),gold,q=9)
def carousel():
    base=empty((10.46,2.55,.046),name='Winter pavilion',scale=1.09)
    lathe(zero,[(4.203,0),(4.20,.163),(4.03,.22),(4.061,.451),(3.973,.561)],moss,base,seg=112)
    for z,r in [(.09,4.2),(.218,4.062),(.432,4.07),(.562,3.98)]:
        ring((0,0,z),r,.041,brass if z!=.218 else opal,base,q=125)
    body=empty(zero,base)
    cyl((0,0,.585),3.923,.153,claret,.037,body,q=92)
    ring((0,0,.668),3.683,.045,gold,body,q=100)
    lathe(zero,[(1.253,.667),(1.33,.842),(.863,1.197),(.721,1.513),(.658,4.07),(.983,4.614),(1.616,4.816)],moss,body,seg=42)
    for i in range(10):
        line([(.729*sin(i*tau/10+u*2),.729*cos(i*tau/10+u*2),1.229+u*2.926) for u in seqspace(22)],.046,gold if i%2 else opal,body)
    horses=[S.prefab('Snow horse 1',steed,porcelain,claret),S.prefab('Snow horse 2',steed,eggnog,moss)]
    actors=[]
    for j in range(8):
        a=tau*j/8
        seat=empty((2.844*sin(a),-2.844*cos(a),0),body,(0,0,a))
        beam((0,0,.649),(0,0,4.911),.055,brass,seat)
        for z in [.804,.906,4.31,4.53]:ball((0,0,z),(.124,.124,.163),gold,seat,q=12)
        h=S.instance(horses[j%2],(0,0,2.056),seat,size=1.053)
        actors.append((h,a))
    for z,r,d,m in [(4.763,4.023,.238,moss),(5.07,4.182,.447,claret),(5.353,4.34,.193,moss)]:
        cyl((0,0,z),r,d,m,.068,body,q=94)
        ring((0,0,z+d*.43),r,.046,gold,body,q=115)
    for j in range(16):
        corner=empty(zero,body,(0,0,tau*j/16))
        panel((0,-4.144,4.905),[(-.819,.398),(-.824,-.238),(-.379,-.394),(0,-.515),(.379,-.394),(.824,-.238),(.819,.398)],.175,moss,.049,corner)
        line([(-.826,-4.235,4.691),(-.417,-4.254,4.593),(0,-4.271,4.44),(.417,-4.254,4.593),(.826,-4.235,4.691)],.046,gold,corner)
        star((0,-4.266,4.958),.272,opal,corner)
        for sg in (-1,1):
            ball((sg*.441,-4.257,4.986),.112,gold,corner,q=11)
            ball((sg*.677,-4.257,4.911),.069,opal,corner,q=9)
        v=[];f=[];e=[]
        for i in range(14):
            t=i/13;rr=4.322*(1-t)+.131*t;zz=5.427+2.123*(.53*t+.47*t*t)
            for k in range(10):
                a=(k/9-.5)*tau/16
                pos=(rr*sin(a),-rr*cos(a),zz+.14*sin(k*pi/9)*(1-t))
                v.append(pos)
                if k==0:e.append(pos)
                if i and k:
                    p=len(v)-1;f.append((p-11,p-10,p,p-1))
        mesh(v,f,eggnog if j%2 else claret,par=corner,smooth=True)
        line(e,.057,brass,corner)
        for k in range(10):ball(add(e[k],(0,0,.083)),.067,opal,corner,q=11)
        for k in range(6):
            a=(k/6-.5)*tau/16
            ball((4.332*sin(a),-4.332*cos(a),5.381),.083,spangle,corner,q=9)
    ball((0,0,7.618),.367,gold,base,q=22)
    star((0,0,8.35),.71,opal,base,inner=.46)
    for i in range(6):
        a=tau*i/6
        lamp((2.164*sin(a),2.164*cos(a),4.336),61,'FFCA77',.992,par=base)
    def pose(t):
        body.rotation_euler.z=t*pi+.364
        for h,a in actors:
            h.location.z=2.134+.324*sin(a*2+2*tau*t)
            h.rotation_euler.y=-.062+.069*cos(a*2+2*tau*t)
    return pose


def booth(c):
    # Sloping snowy canopy, scalloped valance, warm display shelves.
    box((0,.761,1.197),(2.737,.17,2.411),walnut,.04)
    box((0,0,.47),(2.785,1.646,.955),c,.064)
    box((0,-.041,.957),(2.882,1.794,.138),trim,.022)
    box((0,-.895,.933),(2.849,.032,.069),brass,.019)
    box((0,-.919,.56),(2.844,.055,.073),eggnog,.017)
    for i in [-1,1]:
        box((1.253*i,0,1.59),(.118,1.456,1.71),trim,.018)
        cyl((1.285*i,-.767,1.58),.085,1.41,brass,.008)
        box((0,.664,1.637+i*.299),(2.554,.073,.541),town.honey,.011)
        box((0,.418,1.602+i*.282),(2.715,.518,.074),walnut,.011)
        bow((1.304*i,-.977,2.123),.501,border=gold,drop=.87)
    for j in range(10):
        x=(j-4.5)*.303
        box((x,-.15,2.393),(.31,2.33,.142),c if j%2==0 else eggnog,.036,rot=deg(14,0,0))
        box((x,-1.23,2.028),(.306,.137,.232),c if j%2==0 else eggnog,.062)
        ball((x,-1.327,1.992),.044,opal,q=8)
        ball((x,-.105,2.505),(.193,1.169,.099),snow,rot=deg(14,0,0),q=12)
        for k in range(2):
            h=R(.13,.21)
            cyl((x*.787,.307,1.4+k*.55+h*.4),.08,h,pick([c,brass,scarlet,porcelain]),.014,q=9)
    for k in range(3): Q.gift((.753*(k-1),-.344,1.017),(.493,.437,.338+.123*(k%2)),[moss,claret,eggnog][k],gold)
    star((0,-1.253,2.263),.328,opal)
    lamp((0,-.712,1.828),17,'FFBE67',1.33,(0,0,1.11))
def street():
    vendors=[S.prefab('Cabane '+str(i),booth,m) for i,m in enumerate([moss,claret])]
    for side in (-1,1):
        for j in range(6):
            x=side*(4.633+j*3.202)
            if side<0 and j>=2:continue
            y=11.04+.274*j
            S.instance(vendors[j%2],(x,y,.042),rot=deg(0,0,-6*side),size=1.026)
        for k in range(4):
            x=side*(18.78-k*.11);y=-5.953+3.46*k
            S.instance(vendors[(k+1)%2],(x,y,.057),rot=deg(0,0,-77*side))
        for t in range(3):
            x=side*(5.32+t*6.084);y=-5.171+.39*t
            G.lampstand((x,y,.043),.872)
            if t and side<0:
                a=(x,y,3.396);b=(x-6.084*side,y-.39,3.396)
                fairy(swag(a,b,.701),24,.046,drop=.03)
            if side>0 and t:
                a=(x,y,.901);b=(x-6.084*side,y-.39,.901)
                fairy(swag(a,b,.393),24,.048,drop=.035)
            for k in range(4):
                ball((x+R(-.68,.74),y+R(-.27,.41),.03),(.761,.549,R(.169,.491)),snow,q=14)
    for y in (8.22,15.4):
        for k in range(6):
            x=(k-3)*6.81
            if (k in (0,1) and y==8.22):continue
            h=5.2 if y<10 else 4.7
            fairy(swag((x,y,h),(x+6.81,y,h),1.432),27,.069,drop=.062,sockets=False)
            beam((x,y,.03),(x,y,h+.18),.062,midnight)
            ball((x,y,h+.196),.159,brass,q=10)
        beam((20.43,y,.03),(20.43,y,h+.18),.062,midnight)
    for side in (-1,1):
        for k in range(9):
            x=side*(21.631+R(0,6.821));y=-5.2+k*3.732
            G.ever((x,y,-.021),R(3.876,9.174),1 if k%4==0 else 0,0,1.12,k%3)
        for k in range(9):
            x=side*(26+R(0,8.231));y=-7+k*4.22
            town.house((x,y,.014),1.43,R(-52,12)*side,k%5,True,k%2,k%2)
        for k in range(4):G.ever((side*(13.041+1.343*k),-12.117+.527*k,.034),R(4.01,8.7),2 if k%3==0 else 0,0,1.135,k%3)
def foundation():
    # Keep a generous sight line up the two flights of stairs to the front entrance.
    palace=S.prefab('New Year château',M.building)
    S.instance(palace,(0,28.6,6.483),size=1.254)
    for ob in palace.objects:
        if ob.type=='LIGHT':ob.data.energy*=1.563
    box((0,37.22,2.19),(114,33.16,4.608),S.grey,.068)
    box((0,37.382,4.606),(114,33.41,.331),snow,.105)
    for i in range(24):
        h=.1988*i
        box((0,14.18+.298*i,.024+h*.5),(7.887,.39,h+.085),S.sandstone,.027)
        box((0,14.109+.298*i,.069+h),(7.928,.426,.074),snow,.023)
    for side in (-1,1):
        for i in range(6):
            x=side*(5.927+i*3.474);y=20.58;z=3.583
            box((x,y,2.23),(3.477,.418,4.601),S.sandstone,.036)
            S.window((x,y-.234,.562),.91,1.911,i%4,detail=0)
            S.pillar((x-1.715*side,y-.326,.105),4.201,.171,flute=0)
            for zz in (4.38,4.58):box((x,y-.047,zz),(3.474,.631,.192),snow if zz>4.5 else S.capstone,.035)
            fairy(swag((x-1.74,y-.654,4.26),(x+1.74,y-.654,4.26),.537),16,.055,drop=.04)
            for j in range(4):S.baluster((x+(j-1.5)*.865,y-.14,4.71),.775)
            box((x,y-.142,5.485),(3.491,.331,.164),S.cream,.042)
            box((x,y-.149,5.613),(3.488,.393,.176),snow,.069)
            lampion((x-1.704*side,y-.093,5.738),1.133)
        for i in range(5):
            x=side*4.135;y=13.92+i*1.756;h=i*1.185
            box((x,y,h*.5+.673),(.518,.547,h+1.338),S.sandstone,.043)
            box((x,y,h+1.348),(.752,.711,.157),snow,.042)
            lampion((x,y,h+1.415),1.042)
            if i:
                a=(x,y,h+1.25);b=(x,y-1.756,h+.065)
                beam(a,b,.145,S.sandstone)
                beam(add(a,(0,0,.119)),add(b,(0,0,.119)),.121,snow)
        for i in range(8):
            x=side*(3.772+i*2.982)
            if i in (0,4,7):G.ever((x,23.716,4.72),R(4.13,7.752),1,0,1.12,i%3)
        for k in range(7):
            x=side*(25.461+R(-.39,.76))
            town.house((x+side*3.483*k,26.8,4.61),1.573,R(-19,18),k%6,True,k%2,(k+1)%2)
        for k in range(9):
            x=side*(26.191+k*3.482)
            snowfir((x,22.871,4.337),R(3.9,8.51),shape=k%3,wide=1.13)
        # A second row hides the exposed end faces of the raised terrace.
        for k in range(11):
            x=side*(24.255+k*2.628)
            snowfir((x,18.621+R(-1.551,.799),-.313),R(4.5,8.61),shape=k%3,wide=1.27)
            if k%2==0:
                xx=side*(23.972+k*2.628)
                town.house((xx,15.77,.041),1.457,side*R(-22,6),k%6,True,0,k%2)
    # Snow park and polished pond, inset with hanging light sculptures.
    # One snow field under and around the ice. The previous pair of slabs
    # differed in level by 48 mm and drew a hard shadow across both banks.
    box((0,4.629,-1.064),(150,96.862,2.162),snow,.022)
    lake=mat("39609D",.117,.491,.006,"glaze")
    nd,wire=nodes(lake);b=nd.new('ShaderNodeBump');tex=nd.new('ShaderNodeTexNoise');co=nd.new('ShaderNodeTexCoord')
    tex.inputs['Scale'].default_value=1.629;tex.inputs['Detail'].default_value=8.2
    b.inputs['Strength'].default_value=.168;b.inputs['Distance'].default_value=.021
    wire(co.outputs['Object'],tex.inputs['Vector']);wire(tex.outputs[0],b.inputs['Height']);wire(b.outputs[0],shader(lake).inputs['Normal'])
    cyl((0,-10.582,-.087),1,.269,lake,.04,q=144).scale=(14.81,5.96,1)
    for j in range(72):
        a=tau*j/72
        x=14.75*sin(a);y=-10.56+5.91*cos(a)
        ball((x,y,.017),(R(.67,1.712),R(.626,1.19),R(.137,.396)),snow,q=19)
        if j%3==0:lampion((x,y,.25),.632)
    G.deer(-1,-5.18,-15.86,.107,.941)
    G.deer(1,6.742,-15.139,.067,.76)
    for side in (-1,1):
        for j in range(4):G.ever((side*(9.538+R(0,1.633)),-17.671+j*.717,.006),R(2.619,5.329),1 if j%2 else 0,0,1.17,j%2)
    for i in range(11):
        x=(i-5)*1.733
        if abs(x)<1.9:continue
        fairy(swag((x-.866,-18.553,1.338),(x+.866,-18.553,1.338),.34),9,.049,drop=.011)
        for s in (-1,1):
            cyl((x+s*.866,-18.555,.647),.086,1.46,midnight,.021,q=12)
            ball((x+s*.866,-18.555,1.414),.147,brass,q=11)
def pine_tree():
    cx=-1.24;cy=2.561
    cyl((cx,cy,.251),3.254,.486,moss,.061,q=78)
    for h in (.101,.418):ring((cx,cy,h),3.242,.046,spangle,q=96)
    G.ever((cx,cy,.49),10.616,2,1,1.11,4)
    for i in range(68):
        a=i*.711;z=1.345+i*.128
        r=2.927*(1-(z-.57)/10.88)**.849+.22
        x=cx+sin(a)*r;y=cy-cos(a)*r
        ball((x,y,z),R(.101,.221),pick([claret,ruby,ballgold,brass,eggnog]),q=16)
        if i%7==0:star((x+.232,y-.126,z-.132),.213,opal)
    for j in range(16):
        a=tau*j/16;r=2.712
        p=(cx+r*sin(a),cy-r*cos(a),.502)
        Q.gift(p,(.85,.702,R(.511,.941)),[claret,navy,eggnog,moss][j%4],brass if j%3 else ruby,angle=360*j/16)
    star((cx,cy,11.27),.961,opal,inner=.46)
    for a in range(10):
        k=tau*a/10
        p=(cx+.952*sin(k),cy,11.27+.952*cos(k))
        ball(p,.076,spangle,q=10)
    lamp((cx,cy-.46,11.065),99,'FFB453',.912)
    for i in range(5):
        a=i*tau/5
        lamp((cx+3*sin(a),cy-3*cos(a),4.74),82,'FFB166',1.559)
def setting():
    rng.seed(220912)
    expose('669AE6',.311,-.317)
    C.cam.data.clip_end=2274
    town.northern_sky((54.319,91,39.14,3.518),dist=115,skyhigh=128,starcount=4894)
    for ob in C.collection.objects:
        if ob.type=='MESH' and ob.location.y==115:
            # One continuous gradient across even the oblique carousel
            # view. Keep the horizon at -10 m and every original colour
            # at the same altitude. The top swatch continues to 956 m.
            ob.scale.x*=18
            ob.scale.z*=7
            ob.location.z=473
            sky=gradient('386AAC','03081B',.9,mid=(.412,'091F4D'))
            stops=next(n.color_ramp.elements for n in sky.node_tree.nodes if n.type=='VALTORGB')
            stops[1].position=.412/7
            stops[2].position=1/7
            ob.data.materials[0]=sky
    stars=Scatter([glow('C3E7FF',2.24),glow('FFF2B5',3.31),glow('BFD7FF',1.836)])
    for k in range(4276):
        x=R(-169,169);y=R(99,114);z=R(10,78)
        stars.dot((x,y,z),R(.019,.112),k%3)
    side=np.random.default_rng(8152027)
    for k in range(1370):
        th=side.uniform(.987,1.51)*(1 if k%2 else -1)
        r=side.uniform(162,186)
        stars.dot((r*sin(th),r*cos(th),side.uniform(12,158)),side.uniform(.025,.146),k%3)
    invisible(stars.obj(smooth=True))
    for j in range(3):
        # Preserve the ridge spacing while carrying it beyond both edges of
        # the 21 mm travelling shot. Extend the foot below the valley so that
        # the sky cannot show through beneath the distant mountains.
        x,t=np.meshgrid(-113+np.arange(-260,1041)*(225/780),np.linspace(0,1,47))
        y=65.38-j*5.844+t*11+1.314*cs(.659*x+2.688*t+j)+.546*sn(1.46*x+3.1*t)
        h=20.82-2.441*j+5.171*sn(.151*x+1.36*j)+1.751*cs(.407*x+2.1*j)+1.228*sn(.963*x+j)+.284*cs(2.954*x+j)
        z=3.423+t*h+.612*cs(1.4*x+j+2.161*t)*sn(.794*x+3.41*t)
        m=mat(['3F5D99','234979','112743'][j],.811,0,.219,'snow')
        grid(np.vstack((x[0],x)),np.vstack((y[0]+1.72,y)),np.vstack((z[0]-49.1,z)),m,name='Alpine range')
        u=np.clip(.832+.084*cs(.958*x+j)+.042*cs(2.146*x+j)+.021*sn(7.633*x+j),.632,.981)
        t2=u+(1-u)*t
        y2=65.24-j*5.844+t2*11+1.314*cs(.659*x+2.688*t2+j)+.546*sn(1.46*x+3.1*t2)
        z2=3.487+t2*h+.612*cs(1.4*x+j+2.161*t2)*sn(.794*x+3.41*t2)
        grid(x,y2,z2,mat(['92B2DC','628DC0','47769F'][j],.81,0,.16,'snow'),name='Snow peaks')
    for i in range(105):
        x=R(-63,63);y=R(42,54);snowfir((x,y,3.286),R(5.3,14.71),shape=i%3,wide=1.33)
    foundation();street();pine_tree()
    suns((-9,-3,14),'8DC0FF',.83,.263)
    lamp((24,19,30),9623,'A7C6FF',14,(2,21,5))
    lamp((-19,12,25),8364,'8BB1EF',16,(0,19,8))
    lamp((.12,14.25,12.181),4318,'FFBC7D',13,(0,26,10))
    lamp((-17,-8,24),3351,'81B4F7',11,(0,8,2))
    lamp((16,-9,16),4163,'FFCF94',9,(2,.96,2))
    lamp((0,-13,22),2141,'A5C7FF',12,(0,-7,0))
    return ferris(),carousel()

def build():
    wheel,roundabout=setting()
    def move(cut,t):
        u=(.34*t+.66*sm(t))
        period=dict(fair=480,flight=352,wheel=160,pavilion=185,skate=214)[cut]
        wheel(t*period/480);roundabout(t*period/480)
        if cut=='flight':
            camera((-12.224+16.473*u,-30.28-10.918*u,10.741+8.456*u),(-1.351+.837*u,9.2+1.546*u,8.871+.28*u),20.818+3.184*u,2.29,(0,4.471,4))
        elif cut=='wheel':
            camera((-19.037+5.293*u,-10.217+.616*u,6.879+3.456*u),(-12.855+.872*u,5.416,8.538+1.151*u),20.519+3.146*u,1.491,(-13.77,5.281,9.191))
        elif cut=='pavilion':
            camera((6.194+4.086*u,-4.051+.068*u,2.218+.351*u),(10.191+.295*u,1.41,2.697+.087*u),21.25-2.418*u,.873,(10.342,-.626,2.324))
        elif cut=='skate':
            camera((-2.271+4.151*u,-17.766+2.151*u,1.439+1.114*u),(-.812+.527*u,7.461,5.861+.076*u),19.517+1.216*u,1.518,(-1.135,1.451,4.264))
        else:camera((-.44,-41.06,12.512),(0,9.376,8.89),24.177,2.26,(-.548,5.317,7.86))
    if variant in ('poster','proof','preview'):
        for cut,t in [('fair',0),('flight',.02),('flight',.98),('wheel',.41),('pavilion',.53),('skate',.196)]:
            move(cut,t);plate('gala_'+cut+('2' if t>.7 else ''))
            if variant=='poster':break
    else:
        count={'flight':352,'fair':480,'wheel':160,'skate':214,'pavilion':185}[variant]
        for i in range(count):
            if (directory/variant/(str(i).zfill(4)+'.png')).is_file():continue
            move(variant,i/count)
            plate(variant+'/'+str(i).zfill(4))

