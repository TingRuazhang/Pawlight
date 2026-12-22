"""The winter parterre. A view across both wings and the two orangeries.
All exhibits, hedges, lamps and rooflines are built in world space. A
matching set of exposures supports an interactive lighting rehearsal.
"""
from winter_sets import *
import manor as M
import snow_village as town
from stone import *
import stone as S

Z=-1.291
GOLDEN=glow('FFD494',5.413)
bright=glow('FFE1A8',7.733)
ivory0=glow('FFF3D1',4.98)
teal=mat('1A6153',.49,.336,.042)
velvet=mat('9E1629',.49,.211,.041)
fir=mat('16392B',.849,0,.002,kind='clay')
grit=mat('65585B',.351,.121,.023,kind='glaze')
frost=mat('ACC1D6',.387,.121,.017,'snow')
navy=mat('15445C',.174,.45,.118,'glaze')
skyglass=mat('63A4B5',.107,.561,.053,'glaze')
silver=metal('D7D9D6',.25)
lights=Scatter([bright,GOLDEN,ivory0,glow('FFAC50',4.231)])
points=[]
def wire(track,n,r=.063,draw=True,starry=False):
    if draw:line(track,.014,bronzedark,smooth=False,bev=1)
    p0=np.array(track)
    tp=np.cumsum([0]+list(np.linalg.norm(np.diff(p0,axis=0),axis=1)))
    args=np.arange(n)*tp[-1]/n
    shape=np.stack([np.interp(args,tp,w) for w in p0.T],axis=-1)
    for i,(x,y,z) in enumerate(shape):
        v=float(r*R(.831,1.123))
        lights.dot((x,y,z),(v,v,v*1.14),0 if i%7==0 else rng.randrange(1,4))
        if starry and i%6==0:points.append((x,y,z))
def zone(p,r,z=Z+.47):
    return [(p[0]+r*cos(a),p[1]+r*sin(a),z) for a in np.linspace(0,tau,139)]
def garth(width,depth,n,style=0):
    # The upper colonnade is enclosed against winter weather. The lower
    # gallery has individually framed tall windows and cantilevered lamps.
    w=width;d=depth;h=7.74 if style==0 else 6.813
    stonewall((0,0,-1.543),w,h+1.543)
    pl((0,d*.5,(h-1.433)*.5),(w-.12,d-.016,h+1.433),grey,.057)
    for k in [Z+.373,.291,3.717,h-.231]:
        band((0,-.08,k),w,k=int(k>h-1))
    M.mansard(0,0,w,d,h,2.77 if not style else 2.273)
    step=w/n
    for j in range(n):
        x=-w*.5+(j+.5)*step
        window((x,-.116,.617),.757,1.687,pick([0,2,1,1]),detail=1)
        window((x,-.12,4.14),.714,1.471,pick([4,1,2]),detail=1)
        if j%2==0:
            M.dormer((x,-.096,h+.18),size=.782)
        if j%3==0:
            M.chimney((x,d*.55,h+2.51),.8)
        pillar((x-step/2,-.347,.227),3.512,.166)
        pillar((x-step/2,-.269,3.871),h-4.1,.138,flute=0)
        if j%2==0:lamp((x,-1.056,.3),35,'FFAF50',.65,(x,0,3.572))
        stringpts(swag((x-.5*step,-.551,3.657),(x+.5*step,-.551,3.657),.504),14,.066)
        lampion((x-step/2,-.75,2.031),.713)
    wrought(w,.842,level=3.78,x=0,y=-.568)
    pl((0,-.319,3.699),(w,.98,.18),snow,.043)
def wings():
    across=prefab('Grand east and west galleries',garth,14.61,8.143,6)
    angular=prefab('Glazed return gallery',garth,18.48,6.374,7,1)
    loggia=prefab('Twin end pavilions',garth,7.805,6.052,3)
    for s in (-1,1):
        a=-.293*s
        instance(across,(s*27.381,2.177,0),rot=(0,0,a))
        M.tower(34.15*s,.047,2.611,10.971,5.138,0)
        M.tower(38.45*s,3.498,1.323,11.397,5.711,1)
        # west/east colonnades run almost perpendicular to the main facade
        a=-1.274*s
        instance(angular,(31.45*s,-9.538,0),rot=(0,0,a))
        M.tower(29.04*s,-18.445,2.611,10.971,5.138,0)
        M.tower(32.78*s,-18.26,1.323,11.397,5.711,1)
        pl((s*31.795,-16.683,3.857),(4.13,4.854,10.017),grey,.042)
        M.mansard(s*31.795,-19.11,4.449,5.067,8.823,2.619)
        for q in (-1,1):
            window((31.441*s,-19.163,4.487+q*1.929),.701,1.767,1,detail=1)
        stringpts([(s*29.799,-19.617,8.713),(s*33.81,-19.617,8.713)],27,.069)
        instance(loggia,(35.841*s,-18.672,0))
        M.tower(38.971*s,-18.528,1.323,11.397,5.711,1)
        M.tower(24.07*s,2.973,1.323,11.397,5.711,1)
        M.dormer((s*31.357,-19.124,9.029),size=.74)
        for i in [31.619,36.373]:
            lamp((s*i,-22.078,.44),166,'FFAC4E',2.52,(s*i,-18.768,4.6))
        for j in range(5):
            G.ever((s*(32.815+j*1.234),-21.368+R(-.88,.18),Z),R(2.132,4.871),1,0,1.201,1)
        for j in (0,1):
            M.tower((11.68+6.265*j)*s,8.591,1.323,11.397,5.711,1)
def high_clock():
    # The belvedere over the library, seen beyond the main gable.
    x,y=0.,7.14
    pl((x,y,13.728),(6.16,6.44,7.794),grey,.057)
    for s in (-1,1):
        stonewall((x,y-s*3.13,10.48),6.241,7.47,rot=deg(0,0,90-90*s))
        stonewall((x+s*3.074,y,10.48),6.328,7.47,rot=deg(0,0,90*s))
        for k in (-1,1):
            arm=(2.686*s,y+2.661*k)
            cyl((*arm,14.995),.57,6.633,capstone,.051,q=12)
            M.wedge_roof((*arm,18.18),.91,2.69,8,1)
            stringpts([(arm[0],arm[1]-.59,12.112),(arm[0],arm[1]-.59,18.16)],27,.034)
    for z,b,t in [(13.072,.11,.041),(13.714,.123,.064),(17.827,.11,.177),(18.023,.23,.162)]:
        pl((x,y,z),(6.295+b,6.484+b,t),snow if z>17.61 else cream,.037)
        stringpts([(-3.17,y-3.417,z),(3.17,y-3.417,z)],39,.059)
    for xx in (-1.88,1.88):
        window((xx,3.795,13.695),.457,2.768,1)
        lamp((xx,3.19,14.321),42,'FFAD3D',.648,(xx,3.783,16.3))
    M.wedge_roof((x,y,18.18),4.114,4.443,8,1)
    star((x,y,24.299),.664,bright,inner=.294,arms=8)
    lamp((0,3.072,15.91),13,'FFBE73',2.61,(0,3.99,16.11))
    # Small enamel dial on a bronze escutcheon. The hands approach midnight.
    c=empty((0,3.687,16.06))
    cyl(zero,1.38,.152,brass,.048,c,frontal,80)
    cyl((0,-.116,0),1.173,.117,mat('FFDBA8',.59,0,1.016),.019,c,frontal,68)
    ring((0,-.193,0),1.206,.062,rail,c,frontal,q=66)
    for j in range(12):
        a=tau*j/12.
        bar((.853*sin(a),-.19,.853*cos(a)),(1.122*sin(a),-.19,1.122*cos(a)),.104,.099,rail,par=c)
    for a,l in [(-.546,1.06),(-.059,.78)]:bar((0,-.25,0),(l*sin(a),-.251,l*cos(a)),.141,.135,rail,par=c)
    ball((0,-.253,0),.081,bronze,c,q=9)
def deck():
    # Snow with very slight natural wind ribs; keep the ornamental ground flat.
    xs,ys=np.meshgrid(np.linspace(-113,113,619),np.linspace(-88,78,331))
    bumps=.019*cs(2.07*xs+1.474*ys)+.016*sn(1.923*ys-1.73*xs)+.024*sn(.838*xs+1.02*ys)
    z=Z-.101+bumps
    grid(xs,ys,z,snow)
    pl((0,-33.132,Z-.107),(5.73,54.348,.205),grit,.061)
    for s in [-1,1]:
        pl((2.898*s,-33.13,Z-.019),(.086,54.338,.093),cream,.026)
        for j in range(41):
            y=-6.619-j*1.282
            if abs(y+21.896)<7.391:continue
            u=3.285 if j>1 else 5.283
            x=s*u
            if j%2==1 or j==0:
                cyl((x,y,Z+.149),.171,.512,rail,.041,q=18)
                cyl((x,y,Z+.294),.17,.155,GOLDEN,.015,q=18)
                ball((x,y,Z+.422),(.207,.211,.098),snow,q=10)
                lamp((x,y,Z+.427),9,'FFAE45',.243)
            ball((s*(2.937+R(-.094,.42)),y,Z-.03),(.661,.991,R(.13,.291)),snow,q=9)
    # Radial stone edging surrounding the small ice rink.
    for radius,z,h,m in [(10.233,.024,.219,grit),(8.031,.137,.237,sandstone),(7.868,.233,.158,grey),
        (7.736,.371,.211,snow),(7.37,.465,.126,navy),(7.274,.493,.122,skyglass)]:
        cyl((0,-21.896,Z+z-.08),radius,h,m,.043,q=144)
    for r in [7.6,8.1,10.158]:
        wire(zone((0,-21.896),r,Z+(.423 if r<8 else .133)),216,.059,False)
    for s in (-1,1):
        for j in (-1,0,1):
            for i in (-1,1):
                a=j*.49+(i-1)*pi/2
                x=8.242*cos(a);y=-21.896+8.242*sin(a)
                if i==s:
                    lamp((x,y,Z+.563),28,'FF9B38',.624)
def winter_crown():
    # A gilded, twelve-pointed fountain of light rises from the ice.
    y=-21.896
    cyl((0,y,Z+.6),1.811,.486,cream,.111,q=96)
    for dz,r in [(.561,1.786),(.81,1.744),(.88,1.566)]:
        ring((0,y,Z+dz),r,.061,GOLDEN,q=96)
    for i in range(12):
        a=i*tau/12
        for sign in (-1,1):
            path=[]
            for u in np.linspace(0,1,43):
                d=.504+u*5.82
                b=a+sign*.369*u
                h=.494+2.633*(1-u*u)+1.15*sn(pi*u)
                path.append((d*sn(b),y+d*cs(b),Z+h))
            line(path,.029,brass,smooth=False,bev=1)
            wire(path,37,.057,False,True)
        path=[(4.743*sn(a+t*.413)*sin(t*pi),y+4.743*cs(a+t*.413)*sin(t*pi),Z+.451+.01*cos(t*pi)) for t in np.linspace(0,1,46)]
        wire(path,47,.046,False)
        if i%2==0:
            lamp((3.118*sn(a),y+3.118*cs(a),Z+1.373),92,'FFD569',.684)
    lathe((0,y,Z),[(.495,.681),(.367,1.02),(.139,2.823),(.41,2.974),(.378,3.524),(.176,4.071)],gold,seg=48)
    ball((0,y,Z+3.671),.351,ivory0,q=20)
    star((0,y,Z+4.722),1.157,bright,inner=.382,arms=8)
    ring((0,y,Z+4.73),1.292,.036,gold,rot=deg(90,0,0),q=73)
    points.append((0,y-.26,Z+4.722))
def embroidery():
    # The edges are modeled as real evergreen hedges. In plan they are
    # pairs of mirrored volutes with ribbon-like runs of lights above them.
    for side in (-1,1):
        for half in (-1,1):
            def curve(seq,rail0=False,r=.18):
                path=[(side*x,-21.896+half*y,Z+.283) for x,y in seq]
                line(path,r*1.58,fir,smooth=False,bev=2)
                line([(x,y,z+r*1.114) for x,y,z in path],r*1.021,snow,smooth=False,bev=2)
                ln=sum(math.dist(u,v) for u,v in zip(path[:-1],path[1:]))
                wire([(x,y,z+r*2.091) for x,y,z in path],round(ln*5.83),.071,False,rail0)
            curve([(5.42+6.634*sn(a),13.262+2.01*cs(a)) for a in np.linspace(0,pi/2,126)],True)
            curve([(16.656+(6.491-5.784*t)*cos(pi*(-.482+2.63*t)),6.153+(5.504-5.04*t)*sin(pi*(-.482+2.63*t))) for t in np.linspace(0,1,172)],True,.229)
            curve([(13.425+(3.867-3.521*t)*cos(pi*(.518+2.59*t)),4.158+(3.247-2.861*t)*sin(pi*(.518+2.59*t))) for t in np.linspace(0,1,137)],False,.142)
            curve([(7.011+(2.329-2.175*t)*cos(pi*(1.281+2.142*t)),10.96+(2.434-2*t)*sin(pi*(1.281+2.142*t))) for t in np.linspace(0,1,133)],False,.179)
            for x,y,h in [(16.811,6.126,2.73),(13.418,4.21,1.75),(6.986,10.72,1.86)]:
                xx=x*side;yy=-21.896+y*half
                cyl((xx,yy,Z+.044),.829,.213,sandstone,.058,q=22)
                G.ever((xx,yy,Z+.1),h,1,0,1.085,2)
            for j in range(22):
                x=side*R(22.676,24.078);y=-21.896+half*j*.685
                r=R(.352,.756)
                ball((x,y,Z+.149),(r,r,r+.147),fir,q=8)
                ball((x,y,Z+r*.893),(r*.958,r*.982,r*.604),snow,q=8)
            for j in range(7):
                x=side*(11.498+1.491*j);y=-21.896+half*12.964
                ball((x,y,Z+.267),(.932,.722,.592),fir,q=10)
                ball((x,y,Z+.661),(.951,.713,.362),snow,q=8)
            tracks=[(side*(10.674+1.142*j),-21.896+half*12.841,Z+.925+.087*cos(j*2.286)) for j in range(11)]
            wire(tracks,49,.071)


def edge():
    for s in (-1,1):
        for j in range(10):
            # Paired arches over the two side promenades.
            x=25.134*s;y=-7.566-j*3.166
            for z0,r in [(3.005,2.073)]:
                path=[(x-r,y,Z)]+[(x-r*cs(a),y,Z+z0+r*sn(a)) for a in np.linspace(0,pi,47)]+[(x+r,y,Z)]
                line(path,.082,brass,smooth=False)
                wire(path,65,.063,False,True)
            if j%2==0:
                lampion((x,y,Z+4.317),1.14,hanging=True)
                lamp((x,y,Z+3.782),97,'FFAF50',.684)
        for k in (-1,1):
            wire([(s*25.134+k*1.251,-7.566-i*.419,Z+4.671) for i in range(69)],141,.062)
        for j in range(9):
            x=s*(25.134+(j%3-1)*.201);y=-7.57-(.5+j)*3.166
            for i in range(5):
                a=(i-2)*.49
                wire(swag((x+1.98*sn(a),y+1.579,Z+2.993+2.092*cs(a)),(x+1.98*sn(a),y-1.579,Z+2.993+2.092*cs(a)),.577),16,.052)
        for x,y,z in [(8.544,-6.308,7.95),(21.72,-5.271,7.091),(19.953,-7.642,4.217),
               (21.382,-35.933,9.37),(18.571,-37.4,6.435),(22.716,-37.733,4.957),
               (11.596,-41.559,8.122),(13.961,-42.73,5.46),(9.795,-43.47,3.98),
               (23.938,-43.11,9.641)]:
            G.ever((x*s,y,Z),z,2 if z>6 else 1,1 if z>6 else 0,1.108,2)
        for x,y in [(8.613,-9.484),(12.133,-21.911),(15.332,-21.872),(6.448,-34.482),(9.153,-37.679)]:
            G.deer(s,x*s,y,Z+.016,1.244)
        for x,y in [(5.427,-7.618),(4.631,-12.017),(5.07,-31.856),(4.217,-38.818),(4.812,-45.212)]:
            G.lampstand((s*x,y,Z),1.046)
        # Repeated, transom-lit avenue of frosted firs extending into depth.
        for j in range(104):
            x=s*R(28.3,53);y=R(-50,-22.774)
            G.ever((x,y,Z),R(3.127,9.865),0,0,R(.856,1.263),1+j%2)
        for j in range(86):
            x=R(-78,78);y=R(14.4,48.857)
            G.ever((x,y,Z),R(5.413,14.618),0,0,R(.856,1.263),1+j%2)
        for j in range(15):
            x=s*R(39.8,66);y=R(-19,13.43)
            G.ever((x,y,Z),R(5.16,15.433),0,0,1.08,1+j%2)
        for i in range(6):
            x=s*(8.314+i*2.15);y=-36.174+.073*cos(i)
            cyl((x,y,Z+.354),.104,1.034,rail,.044,q=14)
            ball((x,y,Z+.902),.212,gold,q=10)
            if i<5:
                wire(swag((x,y,Z+.964),(x+2.15*s,y,Z+.964),.538),13,.068)
    lights.obj(smooth=True,name='Forecourt lights')
def sky():
    C.cam.data.clip_end=560
    sky=gradient('42689B','050C24',.86,mid=(.376,'112E62'))
    if variant=='parade':
        # A low tilt upwards sees well above the proscenium of the main
        # camera. Continue the blue gradient past the top of the new lens.
        ramp=next(n for n in sky.node_tree.nodes if n.type=='VALTORGB').color_ramp
        ramp.elements[1].position=.376*119./283
        ramp.elements[2].position=119./283
        invisible(box((0,129,106),(1254,.44,283),sky))
    else:invisible(box((0,129,24),(738,.44,119),sky))
    scatter=Scatter([glow('AFD3FA',1.68),glow('FFF3D7',2.62),glow('E1ECFF',2.01)])
    for i in range(4253):
        scatter.dot((R(-160,160),123,R(1,63)),R(.023,.126),i%3)
    # Keep only stars resolved by the lens, let the projected light show
    # supply the smaller points. Tiny sub-pixel highlights confuse the
    # still-image denoiser when placed next to a smooth gradient sky.
    if variant not in ('cue','parade'):invisible(scatter.obj(smooth=True))
    for j in range(3):
        x,u=np.meshgrid(np.linspace(-154,154,744),np.linspace(0,1,29))
        y=82.694-j*12.483+u*5.23+1.286*cs(.382*x+1.422*u+j)
        h=14.75-2.713*j+3.11*sn(.179*x+1.294*j)+1.211*cs(.316*x+1.8*j)+.974*sn(.81*x-j)+.317*cs(2.954*x+j)+.189*sn(2.118*x)
        grid(x,y,-1.89+u*(h+1.757),mat(['354D7E','213C61','12315A'][j],.811,0,.33,'snow'),name='Alpine range')
        v=np.clip(.832+.071*cs(.858*x+j)+.052*cs(2.146*x+j)+.021*sn(7.633*x+j),.642,.958)
        q=v+(1-v)*u
        y2=82.694-j*12.483+q*5.23+1.286*cs(.382*x+1.422*q+j)
        grid(x,y2-.16,-1.812+q*(h+1.757),mat(['567CAF','345889','1C3F6C'][j],.793,0,.171,'snow'),name='Snow peaks')
def rig():
    expose('5183C6',.476,-.221)
    suns((-9,-3,14),'8EBEFF',1.088,.21)
    lamp((-19,-6,16),3096,'669BE7',11,(0,0,4))
    lamp((11,12,23),16843,'80B3FF',11,(0,0,5))
    lamp((0,-14,9),933,'FFC690',12,(0,0,7))
    for side in (-1,1):
        lamp((side*25,-15,12),1923,'FFC28B',13,(side*30,-9,4))
        lamp((side*12,-28,13),1786,'E6C28A',15,(side*15,-18,0))
        lamp((side*14,-39,8),1626,'FFD9A4',14,(side*14,-34,0))
        for x in [9.4,22,32]:
            lamp((x*side,-6,1),194,'FFAF61',3.3,(x*side,2,5))
def stage():
    rng.seed(77101);M.building();M.turn(0,0)
    rng.seed(17704);wings();high_clock();sky();deck();winter_crown();embroidery();edge();rig()
def lens(k):
    cams=[
        ((0,-96.331,21.972),(0,-10.318,5.614),31.766),
        ((-15.91,-84.642,26.247),(-1.61,-12.226,5.804),28.278),
        ((0,-83.118,29.223),(0,-10.494,4.732),27.853),
        ((0,-82.24,17.711),(0,-10.91,6.42),26.137),
        ((13.481,-65.94,15.397),(.346,-11.38,4.472),26.838)
    ]
    camera(*cams[k])
def build():
    stage()
    if variant=='cue':
        catalogue(0);return
    if variant in ('preview','angle'):
        for i in ([0,1,2,3] if variant=='preview' else [4]):
            lens(i);plate('palace_'+str(i))
    else:
        lens(0);plate('palace')


def booth():
    # Keep baseline values once. Re-cue from the stored rig, so order never
    # changes a result, and a resumed output is indistinguishable.
    events=[]
    lamps=[]
    for lum in B.data.lights:
        if lum.type not in ('POINT','AREA'):continue
        color=tuple(lum.color)
        if color[0]<color[2]:continue
        lamps.append((lum,lum.energy,color))
    windows=[]
    for m in B.data.materials:
        if not m.node_tree:continue
        try:bs=shader(m)
        except StopIteration:continue
        energy=bs.inputs['Emission Strength'];val=energy.default_value
        color=bs.inputs['Emission Color']
        if val<.157:continue
        if color.is_linked:
            if val>1.:windows.append((energy,val))
            continue
        rgb0=tuple(color.default_value)
        if rgb0[0]<rgb0[2] or val<2.1:continue
        events.append((energy,val,color,rgb0))
    violet=['614FC6','8DBDF2','7050EF','9478FF']
    aurora=['278E86','1777D9','2EC0C1','4877C4']
    red=['FF7252','E53D32','C42223','FF712A']
    ruby=['FFF2C2','FFE291','FFBA59','FFF7D3']
    project=[]
    for s in (-1,1):
        for x,y,z,lum in [(2.86,-2.16,7.26,161),(8.123,-2.95,6.295,251),(12.187,-2.923,6.295,262),(16.183,-4.149,6.127,291),
            (24.296,-2.12,4.492,275),(29.689,-3.93,4.624,276),(28.543,-22.913,6.188,381),(34.446,-22.,5.391,305),
            (37.943,-22.531,6.124,265),(3.872,2.184,14.864,176),(6.331,-4.994,10.15,112)]:
            obj=lamp((x*s,y,z-.89),0,'FFA02F',3.014,(x*s,y+3.073,z+.137),name='Architectural key')
            project.append((obj.data,lum))
        for x,y,h,val in [(6.52,-21.4,1.26,125),(14.6,-21.4,7.58,611),(13.22,-31.49,5.67,613),(13.32,-14.5,4.68,481),(23.352,-29.22,5.796,706)]:
            obj=lamp((x*s,y,h),0,'FFA42E',4.09,(x*s,y,-1.294),name='Garden key')
            project.append((obj.data,val))
    def cue(state):
        base=state=='amber';start=state=='blue'
        expose('5183C6',.476 if base else .371,-.206 if base else -.33)
        for key,val in windows:key.default_value=val*(.278 if start else 1.33 if state in ['rose','polar'] else 1.189)
        for j,(key,val,src,c0) in enumerate(events):
            key.default_value=val*(.078 if start else 1.081)
            alt={'polar':['8DEAFF','A0CAFF','E9F9FF','4BDBEC'],'rose':ruby}.get(state)
            src.default_value=rgb(alt[j%4]) if alt else c0
        for j,(lum,w,c0) in enumerate(lamps):
            lum.energy=w*(.243 if start else 1.017 if base else .931)
            mix0={'polar':aurora,'rose':red}.get(state)
            lum.color=rgb(mix0[j%4])[:3] if mix0 and j%4 else c0
        for j,(lum,w) in enumerate(project):
            colors=violet if state=='polar' else red
            lum.energy=w*(.884 if state=='polar' else .74 if state=='rose' else .061 if base else .018)
            lum.color=rgb(colors[j%4] if state in ('polar','rose') else 'F78B28')[:3]
    return cue

def position_map():
    # Object-space light choreography needs a correspondence per fragment.
    # This unlit pass holds X in [-54,54], Y in [-59,41], Z in [-2,28].
    m=B.data.materials.new(name='Metric coordinates');m.use_nodes=True
    n,L=nodes(m)
    coord=n.new('ShaderNodeNewGeometry');vm=n.new('ShaderNodeVectorMath');vm.operation='MULTIPLY_ADD'
    L(coord.outputs['Position'],vm.inputs[0]);vm.inputs[1].default_value=(1/108,1/100,1/30)
    vm.inputs[2].default_value=(.5,.59,2/30)
    e=n.new('ShaderNodeEmission')
    L(vm.outputs[0],e.inputs[0]);L(e.outputs[0],next(node for node in n if node.type=='OUTPUT_MATERIAL').inputs[0])
    B.context.view_layer.material_override=m
    scene.view_settings.view_transform='Raw';scene.view_settings.look='None';scene.view_settings.exposure=0
    scene.cycles.use_denoising=False;scene.cycles.max_bounces=0;scene.render.filter_size=.041
    scene.render.image_settings.color_depth='16'
    plate('xyz',1)
def catalogue(index):
    lens(index)
    cue=booth()
    B.context.view_layer.update()
    props=[(0,0,12.137),(0,-21.896,3.55),(0,3.681,16.04)]
    for s in (-1,1):props.extend([(s*29.04,-18.445,7.6),(s*16.8,-28,1.24),(s*15.13,-.227,8.35)])
    def item(p):return [*px(p),*[round(float(t),3) for t in p]]
    save_meta('party',dict(nodes=[item(k) for k in props],spark=[item(k) for k in points]))
    for k in ('amber','blue','polar','rose'):
        if (directory/(k+'.png')).exists():continue
        cue(k);plate(k)
    position_map()

