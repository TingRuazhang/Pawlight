"""Mirror lake. Moving polar curtains, a rippled surface and lit buildings in one ray-traced set."""
from winter_sets import *
import snow_village as Vlg
from numpy import sin as ss,cos as cc
ribbons=[]
def visible_in_lake(obj):
    invisible(obj)
    obj.visible_glossy=True
    return obj

def aurora():
    matAur=B.data.materials.new('Polar light · translucent folds');matAur.use_nodes=True
    nd,wire=nodes(matAur);nd.clear()
    light=nd.new('ShaderNodeEmission')
    light.inputs['Strength'].default_value=1
    trans=nd.new('ShaderNodeBsdfTransparent')
    col=nd.new('ShaderNodeVertexColor');col.layer_name='glow'
    addsh=nd.new('ShaderNodeAddShader')
    out=nd.new('ShaderNodeOutputMaterial')
    wire(col.outputs[0],light.inputs[0]);wire(trans.outputs[0],addsh.inputs[0]);wire(light.outputs[0],addsh.inputs[1]);wire(addsh.outputs[0],out.inputs[0])
    matAur.cycles.emission_sampling='NONE'
    for k in range(3):
        x,u=np.meshgrid(np.linspace(-83,82,1691),np.linspace(0,1,39)**1.39)
        ob=visible_in_lake(grid(x,x*0+77,u*26,matAur,name='Aurora '+str(k)))
        ob.data.color_attributes.new(name='glow',type='FLOAT_COLOR',domain='POINT')
        ribbons.append((ob,x,u,k))
    def bend(phi):
        for ob,x,u,k in ribbons:
            me=ob.data
            s=x*.073+k*1.433
            y=76-7.9*k+4*ss(s*.83+phi)+1.4*cc(s*2.941-phi)+2.04*ss(s*3.1+phi)+(u-.5)*.81
            z0=18.41+4.543*ss(.085*x+1.332*k+.635*ss(phi)) + 2.162*ss(s*2.63+cc(phi)) + .499*cc(s*6.376-phi)
            z0+= k*1.581+float(k==1)*3.947
            pos=np.stack([x+.081*u*ss(s+phi)+u*(.21*x+.918),y,z0+u*(24.85+1.18*ss(s*2.21))],axis=2)
            v=s*33.61+.28*cc(2*phi+2.6*s)
            strand=.818+.113*ss(v*2)+.087*ss(v*3.88+cc(phi))+.122*cc(v*.723)+.147*ss(v*.31+1.71*cc(s+phi))
            mag=(.42+.58*(.5+.5*cc(.128*x+phi+2.321*k))**2.5)*strand*(1-np.exp(-u*41.42))*np.exp(-u*4.76)*(1-u)
            mag*=([.871,.347,.319][k])*(.78+.22*cc(.347*x+phi))
            top=np.clip(.321*k+1.91*u+.132*ss(s*2+phi),0,1)
            rgba=np.stack([(.038+.472*top**2)*mag,(1-0.914*top)*mag,(.55+.53*top)*mag,mag*0+1],axis=2)
            me.vertices.foreach_set('co',np.ascontiguousarray(pos,'f').ravel())
            me.color_attributes.get('glow').data.foreach_set('color',np.ascontiguousarray(rgba,'f').ravel())
            me.update()
    return bend

def peaks():
    visible_in_lake(box((0,106,23),(308,.2,89),gradient('367FB9','02051E',.964,mid=(.612,'0C2354'))))
    sc=Scatter([glow("CCE5FF",1.94),glow('FFF0D0',3.65),glow('A6CFFF',2.52)])
    for i in range(2883):
        x=R(-84,84);z=R(5.5,59)
        sc.dot((x,98,z),.015+.053*R(0,1)**4,rng.randrange(3))
    visible_in_lake(sc.obj(smooth=True))
    for j in range(23):
        visible_in_lake(star((R(-70,70),97,R(9,53)),R(.054,.208),glow("BBDCFF",3.41),inner=.187,arms=4))
    # Snow draped ridge: faceted, with branching crags and pale snowcaps.
    for j in range(3):
        p=1.77*j
        x,t=np.meshgrid(np.linspace(-62,62,594),np.linspace(0,1,52))
        y=56.2-j*9.9+t*8+1.494*ss(x*.894+p+t*3.46)+.428*cc(x*2.134+1.93*t)
        h=10.72-1.727*j+3.243*ss(x*.228+p)+1.234*cc(x*.45+p)+.89*ss(x*1.05)+.33*ss(x*2.94+p)+.171*ss(x*5.168+p)
        h*=1-.393*np.exp(-((x-2)/11)**2)
        z=-1.38+t*h+ss(3.43*x+t*9.97+p)*.187
        m=mat(['526FB3','334D85','1A315C'][j],.782,0,.261,'snow')
        grid(x,y,z,m,name='Alpine range')
        v=np.clip(.788+.096*cc(x*1.831+p)+.051*ss(x*2.937+p)+.026*ss(x*8.637+p),.505,.982)
        t2=v+(1.-v)*t
        y2=56.2-j*9.9+t2*8+1.494*ss(x*.894+p+t2*3.46)+.428*cc(x*2.134+1.93*t2)
        z2=-1.331+t2*h+ss(3.43*x+t2*9.97+p)*.187
        grid(x,y2-.096,z2,mat(['96BBE1','749ACC','577DAF'][j],.76,0,.186,'snow'),name='Snow caps')
    for j in range(3):
        for k in range(48):
            x=-32+k*1.42+R(-.53,.61);y=33-j*3.513+R(-1.23,1.31)
            snowfir((x,y,.441),R(2.4,6.51)-.56*j,shape=k%4)
    for k in range(24):
        x=-26.34+2.232*k+R(-.36,.41)
        if abs(x-5.22)<2.06:continue
        y=22.452+R(-2.39,1.874)
        Vlg.house((x,y,.514),R(.647,.861),R(-11,18),k%6,True,int(k%4==0),k%2)
    for k in range(16):
        x=-22.367+k*2.95
        Vlg.house((x,R(16.24,18.75),.223),R(.819,1.066),R(-19,19),k%6,True,1,int(k%3==0))
    Vlg.church((4.422,21.28,.553),.894,-8)
    for j in range(11):
        x=-25+4.691*j
        fairy(swag((x,14.07,1.354),(x+4.691,14.07,1.354),.447),19,.044,drop=.038,sockets=False)
        lampion((x,14.07,.229),.842)
        beam((x,14.07,0),(x,14.07,1.471),.042,walnut,q=9)
        lamp((x,13.399,.596),15.1,'FFB870',.637)
    box((0,30,-.658),(86,33,1.677),snow,.091)
    for j in range(71):
        ball((R(-22,22),R(12.8,14.723),-.02),(R(.7,1.8),R(.6,1.7),R(.16,.444)),snow,q=16)
def water():
    m=mat("16374B",.065,.402,.021,'glaze')
    inputval(shader(m),'IOR',1.334)
    x,y=np.meshgrid(np.linspace(-24,24,687),np.linspace(-9,17,547))
    waves=grid(x,y,x*0,m,name='Ripples')
    def wind(phi):
        z=.006*ss(4.611*y+.654*ss(.934*x+phi)-2*phi+.51*x)+.004*ss(y*9.107+cc(x*2.17+phi)*.336+phi*2)+.002*cc(y*17.84-x*1.477+3*phi)+.001*ss(y*24+5.681*x+cc(2*x+phi))
        z+=.001*ss(y*36.7+ss(2*x+phi)+phi)
        waves.data.vertices.foreach_set('co',np.ascontiguousarray(np.stack([x,y,z],axis=2),'f').ravel());waves.data.update()
    return wind

def coves():
    for sg in (-1,1):
        for k in range(42):
            y=R(-11,17);x=sg*(R(6.76,9.447)+.26*y+.739*cos(.53*y))
            ball((x,y,-.211),(R(1.115,2.911),R(1.249,3.546),R(.651,1.191)),snow,q=24)
        for k in range(15):
            y=R(4.938,17);x=sg*(R(7.5,12.191)+.169*y)
            snowfir((x,y,.33),R(3.103,7.815),shape=k%3,detail=1)
        for k in range(4):
            G.ever((sg*(5.95+k*1.44)+(.56 if sg==1 else 0),-2.073+k*2.526,.22),[6.1,4.935,7.34,6.82][k],decor=1 if k!=1 else 2,detail=1,wide=1.1,seed=k%2)
    for x,y,z in [(5.106,.379,.413),(6.788,-.219,.383)]:
        ball((x,y,z-.476),(1.918,1.559,.505),snow,q=32)
    G.deer(1,5.325,-.373,.412,.914);G.deer(-1,4.009,.448,.419,.526)
    Vlg.house((-6.998,3.873,.391),1.724,21,0,True,2,1)
    G.lampstand((-4.929,2.241,.295),.752)
    for i in range(5):lampion((-4.513+.144*i,1.956+i*.6,.517),.424)
    for i in range(6):
        x=-4.178-.291*i
        ball((x,1.728+i*.378,-.21),(1.161,1.36,.682),snow,q=20)
    lamp((-3.25,.84,3.551),241,'FFC479',2.291,(-4.9,3.21,1.972))
    lamp((4.4,-3.02,3.637),121,'FFB77A',2.451,(5,0,.862))
def dock():
    # Weathered, snow-tipped landing stage, a pair of lanterns, handmade gifts.
    par=empty((-1.21,-4.875,0),rot=deg(0,0,-12))
    for k in range(20):
        y=-3.44+k*.292
        box((0,y,.226),(R(2.247,2.327),.274,.171),pick(planks),.016,par)
        for sign in (-1,1):
            cyl((sign*.946,y,.316),.021,.016,bronzedark,.007,par,q=10)
            ball((sign*1.107,y,.296),(R(.144,.312),.231,R(.036,.117)),snow,par,q=16)
    for sign in [-1,1]:
        box((sign*.95,0,.114),(.215,4.68,.176),walnut,.021,par)
        for k in range(4):
            y=-3.291+1.761*k
            cyl((sign*1.136,y,.198),.134,1.324,trim,.026,par,q=24)
            for i in range(4):
                ring((sign*1.136,y,.649+i*.041),.135,.024,linen,par,q=20)
            ball((sign*1.136,y,.857),(.167,.162,.083),snow,par,q=18)
            if k<3:
                cord=swag((sign*1.136,y,.691),(sign*1.136,y+1.761,.691),.178)
                line(cord,.024,linen,par)
                fairy(cord,12,.028,par,drop=.047,sockets=False)
    lampion((.827,1.541,.338),.838,par,lit=True)
    lampion((.567,1.224,.335),.411,par,lit=True)
    lampion((-.835,1.24,.354),.691,par,lit=True)
    for i in range(2):
        Q.gift((-.646+i*.46,.354,.301),(.414,.423,.361-i*.061),[cran,enamel][i],gold,par,angle=11*(1-i*2))
    Q.gift((-.659,.341,.691),(.279,.219,.248),ivory,ruby,par,angle=-12)
    lamp((.096,1.316,1.058),14,'FFAB41',1.211,par=par)
    for sign in [-1,1]:
        for k in range(15):
            ball((sign*R(1.513,4.959),R(-8.191,-5.592),-.233),(R(.53,1.49),R(.741,1.821),R(.427,.862)),snow,q=22)
        for k in range(21):
            p=(sign*R(1.978,3.964),R(-6.191,-5.794),R(.238,.688))
            sprig(p,(-sign*R(.31,.741),R(-.342,.381),R(-.172,.59)),seed=k%4,n=813)
            if k%2:ball(add(p,(-sign*.182,-.034,.112)),R(.05,.088),pick([ruby,ballgold,fire]),q=12)
    G.ever((3.457,-5.743,.234),1.811,decor=2,seed=1)
    G.ever((-3.244,-5.393,.148),3.17,decor=1,seed=0)

enamel=mat('165648',.278,.296,.127)
fire=glow('FFE1A8',5.51)
def build():
    rng.seed(4318)
    expose("517CC4",.254,-.16)
    scene.cycles.transparent_max_bounces=11
    suns((-9,2,12),'749DEE',1.193,.298)
    lamp((3,11,11),1291,'9BE8FF',11,(0,18,3))
    lamp((-4,-1,12),1052,'84B4FA',14,(0,3,1))
    lamp((0,3,11),1103,'77FFEA',16,(0,4,.5))
    peaks();coves();dock()
    polar=aurora();wind=water()
    def pose(t,travel=False):
        a=tau*t
        polar(a);wind(a)
        u=sm(t) if travel else 0
        camera((-.33+1.56*u,-11.43+2.945*u,2.182+.857*u),(.18+.64*u,13.3,4.658+.623*u),25.98+2.54*u,3.141,(0,5.73,2.561))
    if variant in ('preview','poster'):
        pose(0)
        plate('mirrormere')
        if variant=='preview':
            pose(.75,True)
            plate('mirrormere_travel')
    else:
        count=480 if variant=='lake' else 315
        for i in range(count):
            if (directory/variant/(str(i).zfill(4)+'.png')).is_file(): continue
            pose(i/count,variant!='lake')
            plate(variant+'/'+str(i).zfill(4))
