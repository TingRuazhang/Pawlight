"""The Starlight mail train. One distance drives the wheels, rods and motion on the viaduct."""
from winter_sets import *
import manor as M
import snow_village as town

enamel = mat("13453C",.255,.35,.046,"glaze")
bordeaux = mat("8E1426",.254,.41,.015,"glaze")
red = mat("B6262D",.257,.36,.065,"glaze")
black = mat("162435",.25,.592)
butter = mat("F7CE80",.286,.432,.056,"glaze")
moonwhite=mat('CEDDF0',.331,.21,.091)
rail=mat('434046',.342,.782)
fire=glow('FFE1A8',7.9)
wheels=[];rods=[];stack=None
deck=3.10
XY=deg(0,90,0)
def bazaar():
    expose("597FBF",.305,-.255)
    town.northern_sky((-5.7,54,18.38,2.24),dist=70,skyhigh=34,starcount=2112)
    for ob in C.collection.objects:
        if ob.type=='MESH' and ob.location.y==70:
            ob.scale.x*=4
            ob.data.materials[0]=gradient('3265A0','040B24',.91,mid=(.61,'0A2A59'))
    invisible(box((0,72,37),(532,.04,128),glow('040B24',.86)))
    for i in range(3):
        ridge(62-i*6.37,10.7-i*1.04,glow(["3D6090","20416D","153358"][i],.78),i*.677+.137)
    for i in range(84):
        x=R(-48,49);y=R(35,47);z=R(1.7,5.75)
        snowfir((x,y,z),R(3.41,7.99),shape=i%3,wide=1.062)
    # A lit chateau on the ridge, festooned lower town and winding icy creek.
    palace=S.prefab('Star palace',M.building)
    S.instance(palace,(12.6,29.4,6.651),rot=deg(0,0,-13.6),size=.595)
    for ob in palace.objects:
        if ob.type=='LIGHT':ob.data.energy*=.36
    for i in range(3):
        y=23.25-7.35*i;z=[5.816,3.456,1.237][i]
        x,y1=np.meshgrid(np.linspace(-57,57,213),np.linspace(y-4.1,y+13,101))
        zz=z+.071*np.sin(1.983*y1+.773*x)+.081*np.cos(.892*y1-.074*x)+.089*np.sin(.821*x)+.11*np.sin(.356*x)-.32*np.clip(y-y1,0,9)**1.39
        grid(x,y1,zz,snow)
        for k in range(21):
            xp=(k-9)*3.081+R(-.619,.619);yp=y+R(-.88,.901)
            if (i==0 and 1<xp<27) or (i==1 and -10<xp<-6.05): continue
            if (k+i)%4==2:
                snowfir((xp,yp,z-.36),R(3.4,6.873),shape=k%3,wide=1.21)
            else:
                town.house((xp,yp,z-.19),R(.81,1.11),R(-27,18),k%6,True,1 if (k+i)%3==0 else 0,k%2)
        for j in range(7):
            x=-21+j*6.39
            fairy(swag((x,y-1.715,z+1.68),(x+6.39,y-1.715,z+1.68),.539),22,.049,drop=.021,sockets=False)
    town.church((-8.8,16.75,3.31),1.103,-9)
    for k in range(9):
        x=-12.3+k*3.695
        snowfir((x,4.8,-3.27),R(3.011,6.714),shape=k%3)
    lake=mat("396494",.153,.527,.019,"glaze")
    n,L=nodes(lake);b=n.new('ShaderNodeBump');tex=n.new('ShaderNodeTexNoise');co=n.new('ShaderNodeTexCoord')
    tex.inputs['Scale'].default_value=1.98
    b.inputs['Strength'].default_value=.316;b.inputs['Distance'].default_value=.061
    L(co.outputs['Object'],tex.inputs['Vector']);L(tex.outputs[0],b.inputs['Height']);L(b.outputs[0],shader(lake).inputs['Normal'])
    box((0,0,-3.573),(98,58,.446),lake,.009)
    for side in (-1,1):
        for k in range(36):
            x=R(7.11,31)*side;y=R(-20,11)
            ball((x,y,-3.69),(R(1.79,4.4),R(1.68,4.01),R(.711,1.024)),snow,q=26)
    suns((-9,-3,14),'8DC0FF',.854,.282)
    lamp((-19,4,19),3780,"8BC0FF",11,(2,17,3))
    lamp((13.37,17.41,18.73),2468,"99C3FA",12,(12.8,27,6.87))
    lamp((9.1,18.9,9.467),1030,'FFAB65',8,(12,25,7.21))
    lamp((-3.9,-8.6,16.2),2430,"BAD6FF",12,(0,0,3))
    lamp((4,-6,9),954,"FFD69C",9,(1,0,4))
    lamp((2,3.3,9.84),1258,"FFC784",8,(0,0,4))

def viaduct():
    pitch=6.01
    r=2.491
    for k in range(-4,5):
        cx=pitch*k
        par=empty((cx,0,0))
        v=[(pitch*.5,2.488),(-pitch*.5,2.488),(-pitch*.5,-.211)]
        v += [(r*cos(pi-i*pi/50),-.211+r*sin(pi-i*pi/50)) for i in range(51)]
        v += [(pitch*.5,-.211)]
        panel(zero,v,2.103,S.masonry[3],.008,par)
        S.keystone(r,-1.082,-.211,par,23,.294)
        box((-pitch*.5,0,-1.03),(pitch-2*r,2.163,6.646),S.masonry[5],.04,par)
        for i in range(12):
            z=-3.48+i*.441
            box((-pitch*.5,0,z),(1.207,2.28,.431),pick(S.masonry),.017,par)
            if i%2:box((-pitch*.5,-1.129,z),(.791,.082,.362),S.masonry[6],.021,par)
        for z in [-2.633,-.29,1.647,2.259]:
            box((-pitch*.5,0,z),(1.36,2.374,.204),S.capstone,.023,par)
        for z,t,b,m in [(2.362,.159,2.27,S.capstone),(2.518,.19,2.501,S.sandstone),(2.616,.111,2.588,brass),(2.704,.104,2.531,S.shale),(2.783,.134,2.59,snow)]:
            box((0,0,z),(pitch+.002,b,t),m,.029,par)
        G1=swag((-pitch*.5,-1.312,2.563),(pitch*.5,-1.312,2.563),.579)
        garland(G1,.139,par,density=.615,balls=True,bulbs=True)
        fairy([p+V((0,-.116,-.094)) for p in G1],27,.044,par,drop=.011,sockets=False)
        bow((-pitch*.5,-1.481,2.439),.774,par,drop=1.02,border=gold)
        for side in [-1,1]:
            arc=[(r*cos(t*pi/50),-1.184,-.211+r*sin(t*pi/50)) for t in range(51)]
            if side==1:fairy(arc,40,.039,par,drop=.02,sockets=False)
            box((0,side*.504,2.963),(pitch,.092,.183),rail,.012,par)
            box((0,side*.504,3.064),(pitch,.122,.072),bronze,.013,par)
        for i in range(16):
            box((-pitch*.5+(i+.5)*pitch/16,0,2.869),(.159,1.627,.131),trim,.015,par)
        for j in range(5):
            beam((-pitch*.5+j*pitch/5,1.18,2.825),(-pitch*.5+j*pitch/5,1.18,3.464),.034,ebony,par,q=10)
        beam((-pitch*.5,1.18,3.434),(pitch*.5,1.18,3.434),.049,brass,par,q=10)
        lamp((-pitch*.5,-1.573,.738),19,"FFB45D",.591,par=par)
        lampion((-pitch*.5,-1.342,.468),.753,par,lit=True,hanging=True)
        lamp((0,-.951,-.367),71,'FFAF67',1.57,par=par)
        if abs(k)<=3:
            star((0,-1.275,1.589),.268,pick(lights),par,arms=8,inner=.285)
            beam((0,-1.275,2.188),(0,-1.275,1.792),.009,gold,par,q=6)
    for j in [-1,1]:
        for k in range(6):
            xp=j*(9.214+k*.988)-2.926
            G.ever((xp,R(-10.74,-4.68),-3.016),R(4.107,8.921),decor=int(k in (1,5)),detail=1,wide=1.071,seed=k%2)
    for k in range(14):
        x=R(-14,15);y=R(-18,-12.8)
        snowfir((x,y,-4.26),R(.69,2.536),shape=k%3,wide=1.21,detail=1)
    for x in [-8.52,5.86]:
        G.lampstand((x,-11.3,-2.962),1.22)
    fairy(swag((-8.52,-11.3,.615),(5.86,-11.3,.615),1.719),47,.068,drop=.124)

def wheelset(root,x,r,driver=False):
    for sign in (-1,1):
        axle=empty((x,.504*sign,r),root)
        wheels.append((axle,r))
        for y,Rw,t,m in [(0,r,.106,black),(.057,r*.84,.034,bordeaux),(.074,r*.289,.063,brass)]:
            cyl((0,y*sign,0),Rw,t,m,.008,axle,frontal,36)
        for j in range(6):
            a=pi*j/6
            pt=V((r*.79*cos(a),0,r*.79*sin(a)))
            p=V((0,sign*.079,0))
            beam(p-pt,p+pt,.016,brass,axle,q=7)
        ring((0,sign*.079,0),r*.824,.014,gold,axle,frontal,q=40,sides=8)
        if driver:cyl((.17,sign*.108,0),.043,.089,butter,.004,axle,frontal,20)

def chassis(root,w,car=True):
    box((0,0,.664),(w,1.337,.135),black,.032,root)
    box((0,0,.741),(w+.04,1.383,.077),bordeaux,.023,root)
    box((0,0,.787),(w+.083,1.408,.036),brass,.012,root)
    beam((-w*.5-.27,0,.492),(w*.5+.27,0,.492),.076,ebony,root,q=10)
    if car:
        for i in [-1,1]:
            x=i*(w*.5-.668)
            box((x,0,.548),(.938,1.129,.198),rail,.032,root)
            for s in [-1,1]:wheelset(root,x+s*.289,.271)

def crest(root,p,r=1):
    g=empty(p,root,scale=r)
    ring(zero,.298,.06,enamel,g,frontal)
    for i in range(14):
        a=tau*i/14
        pt=(.301*cos(a),0,.301*sin(a))
        sprig(pt,(-.138*sin(a),-.014,.138*cos(a)),g,seed=i%3,n=197)
        ball(add(pt,(0,-.068,0)),.033,pick([ruby,ballgold,fire]),g,q=8)
    bow((0,-.1,.277),.268,g,border=gold,drop=.756)
    star((0,-.081,0),.188,fire,g,inner=.479)
def roof(root,w,h,color):
    for sg in (-1,1):
        box((0,sg*.359,h+.021),(w+.212,.81,.116),color,.054,root,deg(-sg*11,0,0))
        box((0,sg*.365,h+.11),(w+.15,.764,.101),snow,.047,root,deg(-sg*11,0,0))
        fairy([(-w*.5,sg*.751,h-.071),(0,sg*.751,h-.071),(w*.5,sg*.751,h-.071)],max(8,int(w*6)),.031,root,drop=.022,sockets=False)
def engine(loco):
    global stack
    chassis(loco,4.754,False)
    for x in (-1.991,-1.379):wheelset(loco,x,.28)
    for x in (-.58,.44,1.46):wheelset(loco,x,.469,True)
    for sg in (-1,1):
        rod=empty((.44,sg*.663,.469),loco);rods.append(rod)
        box(zero,(2.153,.063,.078),brass,.025,rod)
        for x in [-1.02,0,1.02]:cyl((x,0,0),.077,.094,bronze,.009,rod,frontal,26)
        line([(-2.075,sg*.539,.69),(-1.781,sg*.796,.902),(-1.201,sg*.796,.902),(-.887,sg*.607,.754),(.039,sg*.606,.757)],.048,gold,loco,smooth=False)
        box((.438,sg*.623,.923),(3.076,.251,.112),red,.033,loco)
    cyl((-.571,0,1.48),.609,3.26,enamel,.061,loco,XY,56)
    cyl((-1.849,0,1.479),.632,.674,black,.023,loco,XY,56)
    for x in (-2.182,-2.039,-1.531,-1.453,-.862,-.081,.706):
        ring((x,0,1.478),.618,.04,gold,loco,XY,q=56)
    for sg in (-1,1):
        beam((-1.99,sg*.646,1.426),(.917,sg*.646,1.426),.026,brass,loco,q=12)
        for x in (-1.76,-.88,-.039,.739):beam((x,sg*.637,1.417),(x,sg*.563,1.161),.023,gold,loco,q=10)
    # Working chimney, headlamp, bell, two steam domes.
    stack=empty((-1.729,0,2.979),loco)
    lathe((-1.729,0,1.994),[(.271,0),(.241,.094),(.177,.14),(.181,.397),(.363,.721),(.365,.84),(.286,.924),(.292,.99)],black,loco,seg=40)
    for r,z in [(.229,2.106),(.185,2.354),(.369,2.735),(.368,2.821),(.299,2.963)]:ring((-1.729,0,z),r,.023,brass,loco,q=36)
    for x,r in [(-.826,.236),(.46,.29)]:
        lathe((x,0,2.026),[(r*1.26,0),(r,.104),(r,.362),(r*.688,.458),(.032,.495)],red,loco)
        for z in [2.14,2.363]:ring((x,0,z),r,.026,gold,loco)
    bell((-.161,0,2.448),.196,loco)
    cage=empty((-2.225,0,1.486),loco,deg(0,0,-90))
    cyl(zero,.532,.11,bordeaux,.019,cage,frontal)
    crest(cage,(0,-.071,0),1.33)
    for z,col,r in [(2.119,black,.219),(2.125,brass,.182),(2.13,fire,.142)]:
        cyl((-2.127-.49*(.226-r)*5,0,z),r,.251,col,.012,loco,XY)
    lamp((-2.49,0,2.13),38,'FFDA8F',.326,par=loco)
    for u in range(-5,6):
        x=-2.914+.047*abs(u)
        bar((-2.241,u*.114,.691),(x,u*.134,.099),.052,.065,red,.01,loco)
    for sg in [-1,1]:bar((-2.914,0,.119),(-2.652,sg*.695,.119),.077,.078,brass,.012,loco)
    box((1.631,0,1.668),(1.444,1.203,1.538),red,.064,loco)
    for sg in (-1,1):
        for x in (1.312,1.922):
            box((x,.623*sg,1.867),(.531,.064,.795),brass,.043,loco)
            box((x,.661*sg,1.867),(.465,.041,.694),town.honey,.039,loco)
            box((x,.687*sg,2.019),(.489,.03,.044),trim,.009,loco)
        box((1.614,.622*sg,1.205),(1.14,.073,.437),enamel,.061,loco)
        box((1.621,.663*sg,1.205),(1.058,.039,.368),brass,.042,loco)
        box((1.621,.697*sg,1.205),(.989,.034,.291),enamel,.029,loco)
        text=B.data.curves.new('Engine 2027','FONT');text.body="2027";text.size=.281;text.align_x='CENTER';text.align_y='CENTER';text.extrude=.009
        text.materials.append(butter);mob(text,(1.631,.722*sg,1.201),frontal,loco)
    roof(loco,1.655,2.467,enamel)

def passenger(root,i):
    m=[enamel,bordeaux,green][i%3]
    chassis(root,3.97)
    box((0,0,1.489),(3.921,1.237,1.491),m,.067,root)
    for sg in [-1,1]:
        for j in range(-3,4):
            x=j*.53
            if j==0:
                crest(root,(0,.682*sg,1.614),.784)
                continue
            for y,w,h,c in [(.621,.491,.853,brass),(.65,.404,.747,pick([town.honey,town.goldglass,fire]))]:
                box((x,y*sg,1.678),(w,.048,h),c,.021,root)
            box((x,.695*sg,1.849),(.447,.045,.039),trim,.007,root)
            for u in [-1,1]:
                panel((x+u*.181,sg*.689,1.665),[(0,-.334),(-u*.057,-.334),(-u*.034,-.042),(-u*.118,.368),(0,.369)],.021,scarlet,.009,root)
        for z in [.891,1.194,2.129]:
            box((0,sg*.656,z),(3.942,.07,.031),brass,.011,root)
        for j in range(-5,6):
            star((j*.324,sg*.669,1.039),.091 if j%2==0 else .049,butter,root,arms=4,inner=.324)
        for j in [-1,1]:
            bow((j*1.651,sg*.714,1.201),.245,root,drop=.741,border=gold)
    roof(root,4.022,2.319,navy)
    for sign in [-1,1]:
        x=sign*1.929
        box((x,0,1.524),(.13,.796,1.322),trim,.033,root)
        box((x+sign*.084,0,1.719),(.047,.45,.639),town.honey,.022,root)
        for k in (-1,1):ball((x+sign*.099,k*.433,1.034),.062,glow("FF4B14",3.9),root,q=14)
def parcels(root):
    chassis(root,2.906)
    box((.013,0,1.007),(2.832,1.3,.442),bordeaux,.061,root)
    for z in [.931,1.207]:box((.011,0,z),(2.866,1.322,.051),brass,.012,root)
    for sg in (-1,1):
        for k in range(3):
            p=((k-1)*.84,sg*.321,1.218)
            c=[ivory,enamel,red,red,cran,ivory][k+(3 if sg==1 else 0)]
            Q.gift(p,(.749,.555,(.677,.794,.594)[k]),c,scarlet if c==ivory else gold,root,angle=R(-4,4))
        for k in range(8):star((k*.337-1.187,.676*sg,1.065),.087,softgold,root)
    Q.gift((.034,-.012,2.055),(.576,.516,.417),ivory,scarlet,root,angle=-8)
    Q.gift((-.788,.023,1.939),(.569,.521,.339),red,gold,root,angle=9)
def setup_train():
    par=empty((0,0,deck),name='Night train')
    engine(empty(zero,par))
    parcels(empty((4.181,0,0),par))
    for k in range(3):passenger(empty((7.981+k*4.302,0,0),par),k)
    return par
def move(train,x):
    train.location.x=x
    for ob,r in wheels:ob.rotation_euler.y=x/r
    for rod in rods:
        rod.location.x=.44+.17*cos(x/.469)
        rod.location.z=.469-.17*sin(x/.469)
def view(x,cut,t):
    if cut=='engine':
        camera((x-6.153+1.164*t,-7.626,.518*t+4.372),(x-.243+.711*t,0,4.537),43.72,1.22,(x,-.213,4.63))
    elif cut=='mail':
        camera((x+3.112,-4.996-.175*t,5.102+.388*t),(x+3.834+1.11*t,0,4.513),45.24,1.423,(x+4.2,-.37,4.66))
    elif cut=='bridge':
        camera((-9.225+6.682*t,-26.1+3.382*t,8.311-2.4*t),(-.67+1.162*t,0,5.08+.23*t),32.81,1.764,(.3,0,4.896))
    else:camera((-6.242,-25.94,7.387),(.412,1.45,5.065),34.1,2.219,(0,0,4.474))
def path(t,cut='station'):
    # The return is made only while every carriage, shadow and light is out of shot.
    if cut=='engine':return 8.6-15.15*t
    if cut=='mail':return 5.34-13.764*t
    if cut=='bridge':return 15.43-31.05*t
    time=t*12.
    if time<6.0:
        u=min(1,time/2.5)
        return -5.647-8.94*(2.5*(u**3-.5*u**4)+max(0,time-2.5))
    u=min(1,(12.-time)/2.5)
    return -5.647+8.94*(2.5*(u**3-.5*u**4)+max(0,12.-time-2.5))
def build():
    rng.seed(1188)
    bazaar();viaduct();train=setup_train()
    def pose(cut,t):
        x=path(t,cut)
        move(train,x);view(x,cut,t)
    if variant in ['poster','preview']:
        for cut,t in [('station',0),('engine',.435),('mail',.427),('bridge',.64)]:
            pose(cut,t);plate('rail_'+cut)
            if variant=='poster':break
    else:
        cut=variant
        count={'station':720,'engine':225,'mail':136,'bridge':345}[cut]
        if cut=='station':crop([0,362,1920,838])
        points=[]
        # Calibrate stack coordinates relative to the camera. The steam renderer uses these in time order.
        for i in range(count):
            pose(cut,i/count)
            B.context.view_layer.update()
            points.append(px(stack.matrix_world.translation))
            fp=directory/cut/(str(i).zfill(4)+'.png')
            if fp.is_file() and fp.stat().st_size>10000:continue
            plate(cut+'/'+str(i).zfill(4))
        save_meta(cut,points)
