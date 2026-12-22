"""Hand-bound keepsake album on a Christmas writing desk.

Arc length is integrated across each sheet. Its attachment remains on the
spine as signed curvature moves from heel to fore-edge. Material back faces
use a second, reversed UV set, so both faces stay readable throughout.
"""
from winter_sets import *
import snow_kitchen as K
from mathutils import Euler
L=2.455;D=2.455;N=72;H=21
TOTAL=1091
pages=P/'render/winter/pages'
def stock(k):
    m=mat('FEFFF6',.694,.004,.161,name='Photo emulsion %d'%k)
    n,link=nodes(m)
    base=shader(m)
    uv=n.new('ShaderNodeTexCoord');flip=n.new('ShaderNodeVectorMath');flip.operation='MULTIPLY_ADD'
    flip.inputs[1].default_value=(-1,1,1);flip.inputs[2].default_value=(1,0,0)
    link(uv.outputs['UV'],flip.inputs[0])
    mixnode=n.new('ShaderNodeMixRGB')
    face=n.new('ShaderNodeNewGeometry');link(face.outputs['Backfacing'],mixnode.inputs[0])
    for j in (0,1):
        a=k*2+j-1;a=max(0,min(a,7))
        tex=n.new('ShaderNodeTexImage');tex.image=B.data.images.load(str(pages/f'{a}.png'),check_existing=True)
        tex.extension='EXTEND';tex.interpolation='Linear'
        link(uv.outputs['UV'] if j==0 else flip.outputs[0],tex.inputs['Vector'])
        link(tex.outputs['Color'],mixnode.inputs[j+1])
    link(mixnode.outputs[0],base.inputs['Base Color'])
    link(mixnode.outputs[0],base.inputs['Emission Color'])
    return m
def leaf(k):
    u,v=np.meshgrid(np.linspace(0,1,N+1),np.linspace(0,1,H+1))
    v0=[(s*L,(w-.5)*D,.153) for s,w in zip(u.ravel(),v.ravel())]
    idx=np.arange(H*(N+1)).reshape(H,-1)[:,:N].ravel()
    f=np.stack([idx,idx+1,idx+N+2,idx+N+1],axis=1).tolist()
    me=mesh(v0,f,stock(k),smooth=True,uv=list(zip(u.ravel(),v.ravel())),name='Turning leaf %d'%k).data
    prior=-10
    def move(page):
        nonlocal prior
        p=clamp(page)
        if p==prior:return
        prior=p
        w=sm(p)
        s=u[:,:-1]+.5/N
        y=v[:,:-1]-.5
        a=w+.089*sin(w*pi)*y
        side=(1-a)*.0096*(4-k)+a*.0096*k
        q=np.cos(a*pi);wave=np.sin(a*pi)
        cusp=(.597+side*4.3)*np.exp(-s*18.5)-.052*(1-s)
        theta=a*pi+q*cusp+wave*(.978*np.cos(s*pi*.99+.451)+.218*np.sin((s-w)*pi*2.166))
        x=np.cumsum(np.cos(theta)*L/N,axis=1)
        z=np.cumsum(np.sin(theta)*L/N,axis=1)
        X=np.pad(x,((0,0),(1,0)))+.003*cos(w*pi)
        Z=.248+np.pad(z,((0,0),(1,0)))+(.0096*((1-w)*(4-k)+w*k))*.67
        Y=(v-.5)*D+u*u*math.sin(w*pi)*.024
        co=np.ascontiguousarray(np.stack((X,Y,Z),axis=2),dtype=np.float32)
        me.vertices.foreach_set('co',co.ravel());me.update()
    return move
def binding():
    spine=mat('701E25',.72,.05,.024,'velvet')
    boards=mat('0E3733',.594,.01,.036,'velvet')
    parchment=mat('E9D5A2',.836)
    antique=mat('B6833F',.26,.621,.038)
    root=empty(name='The bookbinder')
    cyl((0,0,.101),.135,D+.113,spine,.029,root,deg(90,0,0),q=40)
    for sgn in (-1,1):
        x=sgn*(L/2+.019)
        box((x,0,.06),(L+.131,D+.14,.108),boards,.034,root,n=5)
        box((x,0,.113),(L+.077,D+.1,.009),spine,.004,root)
        for k in range(13):
            c=[parchment,antique,linen][k%3]
            box((x-.013*sgn,R(-.005,.005),.119+k*.0091),(L-.007+R(-.006,.004),D+R(-.011,.012),.0092),c,.003,root)
        for side in (-1,1):
            box((sgn*(L+.056),side*(D*.5+.021),.104),(.11,.091,.029),gold,.009,root)
            box((sgn*(L+.029),side*(D*.5+.066),.064),(.166,.031,.091),gold,.009,root)
        for z in [.019,.068,.098]:
            line([(x-sgn*1.14,-D*.5-.073,z),(x+sgn*(L/2-.078),-D*.5-.073,z)],.006,antique,root)
    for y in [-1.231,-1.019,-.961,.943,1.018,1.227]: ring((0,y,.094),.132,.009,brass,root,front,q=28)
    pts=[(.704,-.982,.236),(.721,-1.22,.237),(.719,-1.31,.158),(.71,-1.368,.043),(.667,-1.454,.028),(.619,-1.616,.029)]
    ribbon(pts,.102,scarlet,root,(0,0,1),border=gold)
    return root
def desk():
    rng.seed(1705)
    expose('A0BFF9',.237,-.161)
    for k in range(-5,6):
        box((0,k*.46,-.066),(10.42,.457,.129),pick(planks),.016)
    for sign in (-1,1):
        for i in range(5):
            p=(sign*R(2.782,3.519),R(1.229,1.817),.08)
            sprig(p,(-sign*R(.12,.526),R(-.84,.517),R(.087,.201)),None,i%3,1412,roll=.341)
        for j in range(4):
            p=(R(2.626,3.333)*sign,R(-1.781,-1.362),.05)
            sprig(p,(R(-.633,.42),R(.221,.768),R(.053,.169)),None,j%3,1267,roll=-.657)
        for j in range(6):
            ball((R(2.726,3.046)*sign,R(1.24,1.629),.234),R(.048,.086),ruby,q=14)
        # Fine cable and individually lit warm bulbs at the page margins.
        coords=[]
        for k in range(43):
            a=k/42*3.611
            pos=(sign*(2.791+.154*sin(a*3.457)),(a-1.812),.066+.023*sin(a*17))
            coords.append(pos)
            if k%3==0:
                ball(add(pos,(0,0,.034)),.036,glow('FFD291',4.712),q=12)
                if k%9==0:lamp(add(pos,(0,0,.047)),.354,'FFA338',.074)
        line(coords,.009,brass)
    for k in range(3):
        h=[.451,.307,.236][k]
        x,y=[(-2.984,.849),(-2.72,.648),(-2.813,1.156)][k]
        Q.candle((x,y,.001),h,lit=True,r=.112).scale=(1.34,)*3
    K.cocoa((2.972,.741,.026),1.914,deg(0,0,-13))
    for k in range(3):K.snowcookie((2.803+.184*k,-.516+.058*k,.104+.066*k),.184,rot=deg(90,0,18+61*k))
    for q in range(5):
        a=R(0,tau)
        ball((R(2.721,3.21)*pick([-1,1]),R(-1.65,-1.371),.226),R(.089,.207),pick([ruby,ballgold]),q=24)
    for k in range(3):Q.gift((-2.987+.231*k,-1.448-.042*k,.012),(.38,.338,.317+.016*k),[moss1,ruby,green][k],gold,angle=31-23*k)
    # A nib and walnut fountain pen lying across the desk beyond the binding.
    pen=empty((-1.343,-1.543,.059),rot=deg(0,0,-7))
    beam((-.711,0,0),(.592,0,0),.051,ebony,pen,q=28)
    for x in (-.631,-.612,.39,.514):cyl((x,0,0),.054,.021,gold,.004,pen,deg(0,90,0),q=26)
    beam((.57,0,0),(.72,0,0),.044,gold,pen,.006)
    line([(-.674,0,.028),(-.594,0,.072),(-.267,0,.06)],.011,brass,pen)
    lamp((-2.311,.612,4.089),174,'FFD8AA',3.65,(-.97,0,.218))
    lamp((2.26,1.471,4.63),162,'FFF2DB',3.32,(1.714,0,.14))
    lamp((.354,-3.13,3.069),106,'FFF9ED',3.81,(0,-.038,.226))
    lamp((2.84,2.38,1.11),6.73,'FFAA53',.536)
    lamp((-2.866,-1.827,1.719),7.61,'FF8C36',.716)
moss1=mat('3B7168',.359,.166,.032)
front=deg(90,0,0)
def build():
    desk();base=binding();fixed=[leaf(k) for k in range(5)]
    def pose(i):
        # Three leaves, 1.18 seconds per turn, with a pause on each two-page spread.
        for k,q in enumerate(fixed):q(1 if k==0 else 0 if k==4 else (i-(k*273-36))/72)
        t=i/TOTAL;phi=t*tau;tm=i/60
        Q.flicker(tm)
        for j,(ob,a) in enumerate(Q.filaments):
            ob.scale.z=1+.101*sin(5.831*tm+a*1.74)
        x=-.091+.182*t
        y=-1.047+.329*sin(phi*.727)
        cam_z=6.887+.138*cos(phi)
        lens=38.36+.44*cos(phi+.723)
        camera((x,y,cam_z),(.021*sin(phi*.926),-.13,.281),lens,1.381,(0,0,.295))
        C.cam.rotation_euler=Euler((atan2(-y-.132,cam_z-.295),.009*sin(phi),.022*cos(phi*.791+.591)),'XYZ')
    ids=[0,237,251,259,272,283,294,309,393,660,936,1090] if variant=='preview' else range(TOTAL)
    for i in ids:
        path=directory/'album'/f'{i:04d}.png'
        if path.exists() and path.stat().st_size>10000:continue
        pose(i);plate('album/'+str(i).zfill(4))

