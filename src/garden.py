from stone import *
import stone as S
import craft as C
from mathutils import noise as ns
def strandbody(centers,radii,par,m,t=8,width=.011,dot=.024,sparse=False):
    # A light sculpture bent over hoops normal to an anatomical centerline
    q=[]
    rings=[]
    for i,c in enumerate(centers):
        a,b=V(centers[max(0,i-1)]),V(centers[min(len(centers)-1,i+1)])
        d=(b-a).normalized()
        u=V((d.z,0,-d.x));u.normalize()
        v=d.cross(u)
        r,h=radii[i] if isinstance(radii[i],tuple) else (radii[i],radii[i])
        ringpts=[V(c)+u*(r*cos(j*tau/t))+v*(h*sin(j*tau/t)) for j in range(t)]
        rings.append(ringpts)
        if i%2==0 and not sparse:line(ringpts,width*.719,m,par,False,loop=True,bev=1)
    for k in range(t):
        jj=[ringpts[k] for ringpts in rings]
        line(jj,width,m,par,True,res=3,bev=1)
        if k%2==0:
            length=sum((a-b).length for a,b in zip(jj,jj[1:]))
            stringpts(jj,max(2,int(length/.108)),dot,par,0,False)
def _buck(male):
    par=empty()
    metal1=mat('DEA240',.298,.71,.18);m=mat('FFBF4D',.26,.381,.531)
    ang=R(-.024,.024)
    T=1.285
    strandbody([(-1.07,0,1.311),(-.923,0,1.281),(-.647,0,1.263),(-.341,0,1.224),(.129,0,1.238),(.432,0,1.243),(.637,0,1.313),(.764,0,1.394)],
               [(.062,.04),(.271,.171),(.348,.245),(.296,.247),(.283,.211),(.341,.257),(.329,.241),(.163,.144)],par,metal1,12,.013,.024)
    strandbody([(.338,0,1.334),(.586,0,1.541),(.716,0,1.846),(.781,0,2.079),(.825,0,2.159)],[(.204,.181),(.245,.211),(.16,.131),(.124,.114),(.091,.088)],par,metal1,8,.014,.026)
    strandbody([(.69,0,2.113),(.802,0,2.193),(.948,0,2.209),(1.095,0,2.148),(1.232,0,2.107),(1.31,0,2.118)],[(.087,.077),(.166,.129),(.15,.128),(.094,.082),(.064,.061),(.039,.042)],par,metal1,8,.012,.023)
    ball((1.286,0,2.119),.065,mat('CC1329',.23,.501,.46,'glaze'),par)
    for s in [-1,1]:
        ball((.992,.104*s,2.244),.029,glow('FFECC2',6),par,q=10)
        line([(.782,.041*s,2.289),(.616,.145*s,2.417),(.51,.189*s,2.433),(.569,.194*s,2.351),(.752,.113*s,2.237)],.018,m,par)
        # shoulder, carpus, fetlock and hoof
        centers=[(.472+.043*s,.126*s,1.342),(.466+.064*s,.158*s,1.072),(.401+.108*s,.166*s,.693),(.417+.142*s,.18*s,.285),(.421+.153*s,.183*s,.152),(.491+.156*s,.183*s,.016)]
        strandbody(centers,[.092,.075,.054,.031,.042,.049],par,m,4,.012,.022,True)
        centers=[(-.671+.014*s,.123*s,1.353),(-.552+.066*s,.18*s,.997),(-.803+.118*s,.161*s,.656),(-.85+.189*s,.176*s,.369),(-.865+.214*s,.182*s,.183),(-.764+.217*s,.177*s,.014)]
        strandbody(centers,[.153,.11,.056,.031,.027,.059],par,m,4,.013,.019,True)
        if male:
            points=[(.866,.071*s,2.29),(.825,.174*s,2.528),(.637,.249*s,2.682),(.5,.31*s,2.889),(.362,.382*s,3.051)]
            line(points,.024,m,par,rad=[1,.94,.79,.64,.26])
            for i,(dx,dh) in enumerate([(.192,.31),(.133,.398),(.001,.268),(-.122,.179)]):
                p=V(points[i+1]);e=p+V((dx,s*.069,dh))
                line([p,p.lerp(e,.33)+V((.042,s*.024,0)),e],.021,m,par,rad=[1,.66,.132])
                ball(e,.029,pick(lightset),par,q=6)
    line([(-.907,0,1.385),(-1.134,0,1.521),(-1.189,0,1.616),(-1.014,0,1.549),(-.863,0,1.45)],.018,m,par)
    # red neck bow on a narrow ribbon
    ring((.667,0,1.714),.194,.036,scarlet,par,deg(0,19,0))
    bow((.69,-.189,1.694),.315,par,deg(0,-16,0),scarlet,1.17,border=gold)
def deer(s,x,y,z,sz=1):
    pre=prefab('Stag '+str(s),_buck,s<0)
    instance(pre,(x,y,z),rot=(0,0,-.339 if s<0 else pi+.232),size=sz)
    lamp((x,y,z+1.328*sz),34,'FF9D33',1.31)
def _whitepine(seed,detail):
    rand0=rng.getstate();rng.seed(783+seed)
    h=6
    beam((0,0,-.44),(0,0,h),.106,barkM,r2=.033,q=16)
    n=21
    body=[]
    for i in range(n):
        u=i/(n-1)
        z=.533+u*5.31;r=1.386*(1-u)**.862+.119
        count=round(13-8*u)
        for j in range(count):
            a=tau*(j+u*.823)/count+R(-.18,.18)+i*2.365
            vec=V((sin(a),-cos(a),0));side=V((cos(a),sin(a),0))
            p=V((0,0,z+R(-.081,.11)))
            L=r*R(.891,1.123);q=p+vec*L+V((0,0,-L*.116+.041))
            beam(p,q,.021,barkM,r2=.003,q=6)
            for k in range(3 if detail==0 else 6):
                t=k/(3 if detail==0 else 6)
                head=p.lerp(q,t)
                length=L*(1.09-t)*R(.68,1.02)
                v=(vec*.714+side*(.4 if k%2 else -.4))*length
                v.z=R(-.031,.15)*length+.103
                sprig(head,v,None,j%3,[194,391,760][detail],'bough',R(-.6,.6),1.462)
            if R(0,1)<.86:
                wind=R(-.109,.109)
                row=max(.067,L*.289)
                v,t=np.meshgrid(np.linspace(-1,1,7),np.linspace(.049,1,9))
                width=(sn(pi*(t-.024))**.61)*row*(1.21-.742*t)*R(.736,1.18)
                uu=t*L*1.065
                xx=(uu*vec.x+width*v*side.x);yy=uu*vec.y+width*v*side.y
                zz=p.z+t*(-L*.106+.076)+.058+width*(.62-.623*v*v)+.035*cs(17*t+7*v)
                grid(xx,yy,zz,snow,name='Frost')
        body.append((r*.522,z))
    lathe(zero,body,slatepine[2],seg=24)
    sprig((0,0,5.63),(0,0,.62),None,0,642,'bough')
    rng.setstate(rand0)
def ever(p,h,decor=0,detail=1,wide=1,seed=1):
    root=empty(p,rot=deg(0,0,R(-33,33)),scale=(h/6*wide,h/6*wide,h/6),name='Spruce')
    instance(prefab('White spruce '+str((seed,detail)),_whitepine,seed,detail),zero,root)
    if decor:
        for i in range(10):
            ps=[]
            for j in range(83):
                t=j/82;a=t*tau+i*.83
                z=.749+i*.492+.125*sin(5*a+.61*i)-t*.41
                r=1.41*(max(.002,1-(z-.525)/5.38))**.878+.125
                ps.append((r*sn(a),-r*cs(a),z))
            stringpts(ps,round((10-i)*4.12+9),.038,root,.007,True)
            if decor==2:
                for j in range(4):
                    p0=ps[16*j+9]
                    ball(p0,R(.074,.131),pick([ruby,ruby,ballgold,copper]),root,q=9)
                if i%3==0:lamp((0,-r*.892,z),7,'FF9126',.657,par=root)
        if decor==2:
            star((0,0,6.178),.317,glow('FFE2A3',5.462),root,inner=.421)
            ring((0,0,6.17),.391,.018,gold,root,frontal)
    return root
def lampstand(p,s=1):
    root=empty(p,scale=s)
    lathe(zero,[(.369,0),(.365,.089),(.233,.117),(.246,.161),(.164,.35),(.163,.602),(.121,.725),(.083,.828),(.056,2.712),(.137,2.788),(.127,2.9),(.264,2.946),(.246,3.024)],rail,root,seg=22)
    for z,rad in [(.144,.24),(.604,.156),(.721,.125),(2.766,.132),(3,.224)]:ring((0,0,z),rad,.019,brass,root,q=18)
    for s0 in [-1,1]:
        line([(0,0,2.094),(.33*s0,0,2.296),(.593*s0,0,2.544),(.528*s0,0,2.717),(.397*s0,0,2.674),(.473*s0,0,2.581)],.029,rail,root)
        line([(.557*s0,0,2.604),(.688*s0,0,2.64),(.756*s0,0,2.681)],.039,bronzedark,root)
        lampion((s0*.68,0,2.682),.879,root,hanging=True)
    lampion((0,0,3.036),1.189,root,hanging=True)
    bow((0,-.126,2.047),.746,root,border=gold)
    lamp((0,0,2.835),93*s*s,'FFAD55',.67,par=root)
    ball((0,0,.021),(.52,.522,.116),snow,root,q=12)
    return root

def icewalk():
    n=364;m=108
    x,y=np.meshgrid(np.linspace(-57,57,n),np.linspace(-61,42,m))
    z=-1.396+.029*sn(3*x+y)+.018*cs(3.233*y-2.85*x)+.017*sn(4.713*y+6*x)
    z+=np.clip((abs(x)-5)*.084,0,.47)*np.clip((-y-4)*.249,0,1)*(.51+.509*cs(x*3+y*1.72))
    z+=np.clip((abs(x)-19)*.213,0,4)*(.613+.38*cs(.45*x+sn(.76*y)))
    grid(x,y,z,snow)
    # wet cobbled promenade with reflected fairy lights
    pave=[mat(c,.207+R(-.024,.049),.25,.006,'glaze') for c in ('515364','363D50','414252','53596D','4C5462','53586A','484B5B','3C4250')]
    sc=Cuboids(pave)
    for i in range(75):
        y=-5.66-i*.52
        w=2.152+max(0,3.713-(abs(y+5.66))*.811)
        j=0;x=-w
        while x<w-.05:
            dx=min(w-x, .439 if j==0 and i%2 else R(.926,1.067))
            if w-x-dx<.231:dx=w-x
            sc.cub((x+.5*dx,y,R(-1.32,-1.309)),(dx-.018,.508,.169),rng.randrange(8));x+=dx;j+=1
    o=sc.obj();mod=o.modifiers.new('Wet edge','BEVEL');mod.segments=2;mod.width=.016
    for s in [-1,1]:
        for j in range(69):
            y=-5.77-.54*j;w=2.158+max(0,3.713-(abs(y+5.66))*.811)
            ball((s*(w+.527),y,-1.421),(R(.757,1.034),R(.854,1.476),R(.277,.492)),snow,q=9)
            if j%5==1:
                x=s*(w+.546);z=-1.008
                cyl((x,y,z),.165,.348,rail,.037,q=18)
                cyl((x,y,z+.08),.176,.162,orange,.021,q=18)
                cyl((x,y,z+.197),.198,.099,bronzedark,.034,q=18)
                ball((x,y,z+.262),(.182,.182,.065),snow,q=9)
                lamp((x-.19*s,y,z+.157),12,'FF9F48',.238)
        for i in range(121):
            x=s*R(2.517,18.729);y=R(-29,-4.21)
            if abs(x)<6 and y>-8:continue
            ball((x,y,-1.336),(R(1.131,2.136),R(1.021,2.316),R(.096,.289)),snow,q=9)
    # countless frosted edges sparkle along the lane
    sc=Scatter([snow,ice,palesnow])
    for i in range(4872):
        y=R(-32,-5.7);w=2.158+max(0,3.713-(abs(y+5.66))*.811)
        x=pick([-1,1])*(w-rng.expovariate(2.063))
        r=R(.007,.062)
        sc.dot((x,y,-1.229),(r,r*.641,r*.22),rng.randrange(3))
    sc.obj(smooth=True)
def midnight():
    # distant layers
    g=gradient('234875','03081C',.763,mid=(.46,'0C2450'))
    invisible(box((0,72,29),(260,.36,73),g))
    sc=Scatter([glow('AECAEF',1.45),glow('FFF2CB',2.92),glow('A6BDF1',1.441)])
    for i in range(1976):
        x=R(-86,86);z=R(5.5,53)
        sc.dot((x,68,z),R(.008,.066),rng.randrange(3))
    invisible(sc.obj(smooth=True))
    for j in range(3):ridge(49-j*12,8.231-j*1.086,glow(['2E476C','1A3153','132643'][j],.579),1.96*j)
    # long distant stands of trees
    for row in range(3):
        far=27-row*5.96
        sc=Scatter([glow(c,.558) for c in [('213957','1A3253'),('10233E','0D1F36'),('0A192C','0C1828')][row]])
        for i in range(203):
            x=-57+i*.588;y=R(far-1,far+1);h=R(2.54,8.553)+1.5*sin(x*.872+row);z=1+.64*cos(x*.421+row)
            k=i%2
            for j in range(9):
                w=(1-j*.081)*h*R(.099,.182)
                sc.push([(x-w,y,z+(j-2)*.12*h),(x+w,y,z+(j-2)*.12*h),(x,y,z+(1.33+j)*.104*h)],[(0,1,2)],k)
        invisible(sc.obj())
def beds():
    for s in [-1,1]:
        for k in range(2):
            x=s*(8.211+k*4.6)
            for i in range(7):
                sx=x+s*(i-3)*.612
                ball((sx,-.816,.066),(.623,.586,R(.571,.776)),mat('14362D',.86),q=9)
                ball((sx,-.866,.486),(.542,.533,.254),snow,q=9)
            for i in range(2):
                start=x-2.291+2.291*i
                ps=swag((start,-1.468,.694),(start+2.291,-1.468,.694),.346)
                stringpts(ps,17,.039)
        for j in range(2):ever((s*(7.192+5.217*j),-2.258,-1.275),R(3.449,4.264),1,0,1.045,1)
        ever((s*10.156,-3.246,-1.228),6.432,2,1,1.16,2)
        for x,y,z in [(17.22,-3.78,5.9),(18.922,-4.36,8.229),(21.613,-2.066,10.031),(22.371,-4.851,5.53),(16.96,-6.14,3.81)]:
            ever((s*x,y,-1.347),z,1 if x<18 else 0,1 if z>5 else 0,R(.91,1.21),1)
        for j in range(7):
            x=R(22.8,31);y=R(4,17.92);h=R(6,15)
            ever((s*x,y,-1.31),h,0,0,R(.824,1.19),2)
        # ornamental garden
        for x,y,z in [(9.793,-10.65,1.057),(8.244,-19.728,.933),(7.816,-29.41,1.01)]:
            lampstand((s*x,y,-1.188),z)
        for j in range(4):
            x=s*(10.749+j*.895);y=-9.371
            ever((x,y+R(-1.709,.919),-1.189),R(1.74,4.16),int(j==1),0,1.184,2)
        for i in range(9):
            x=s*(5.274+.761*i);y=-8.761+.328*cs(i*.61)
            ball((x,y,-1.139),(.916,.759,R(.387,.671)),snow,q=12)
        deer(s,s*6.133,-8.892,-.619,1.279 if s<0 else 1.129)
        # the snowy path meanders past the lamps
        for j in range(4):
            x0=s*(9.26-j*.816);x1=s*(9.26-(j+1)*.816);y0=-10.89-j*2.235;y1=y0-2.235
            for x,y in [(x0,y0),(x1,y1)]:
                cyl((x,y,-.572),.087,1.637,rail,.018,q=14)
                ball((x,y,.262),.163,brass,q=10)
                ball((x,y,.371),(.164,.164,.099),snow,q=10)
            ps=swag((x0,y0,.184),(x1,y1,.184),.363)
            garland(ps,.112,density=.793,balls=False,bulbs=False)
            stringpts([p+V((-s*.072,-.098,.023)) for p in ps],14,.034)
        for x,y,h in [(13.549,-17.07,6.176),(14.889,-17.29,7.372),(11.9,-18.48,3.54),(13.8,-22.3,6.45),(9.47,-22.9,3.51),(7.81,-25.1,2.77),(12,-32.276,8.7),(12.357,-29.28,7.886)]:
            ever((s*x,y,-1.229),h,int(h>5.99),1 if h>5.27 else 0,1.113,2)
        # broad-branched spruce trees at the edge of frame
        ever((s*14.501,-30.928,-1.35),12.492,1,1,1.048,1)
    # snow piled up against the footings
    for i in range(55):
        x=R(5.731,21.778)*pick([-1,1])
        ball((x,R(-3.388,-1.444),-1.088),(R(.581,1.42),R(.37,1.263),R(.258,.891)),snow,q=10)
def build():
    rng.seed(7001)
    midnight();icewalk();beds()
    suns((-9,-3,14),'82B8FD',.991,.267)
    lamp((-19,-6,16),3175,'689DE1',11,(0,0,4))
    lamp((11,12,23),17216,'89BAFF',11,(0,0,5))
    lamp((0,-14,9),906,'FFCA99',12,(0,0,7))
