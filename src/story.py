from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from portrait import *
import tree as T
import numpy as np
from numpy import sin as S,cos as K
animate=[]
def tintworld(col,level):
    next(i for i in C.scene.world.node_tree.nodes if i.type=='BACKGROUND').inputs[0].default_value=rgb(col)
    next(i for i in C.scene.world.node_tree.nodes if i.type=='BACKGROUND').inputs[1].default_value=level
def translucent(c,ior=1.3,rough=.15,metal=.12):
    m=mat(c,rough,metal,.03,name='Transparency '+c)
    ns,l=nodes(m);s=shader(m);out=next(n for n in ns if n.type=='OUTPUT_MATERIAL')
    tr=ns.new('ShaderNodeBsdfTransparent')
    mixN=ns.new('ShaderNodeMixShader')
    reflect=ns.new('ShaderNodeFresnel');reflect.inputs[0].default_value=ior
    l(reflect.outputs[0],mixN.inputs[0]);l(tr.outputs[0],mixN.inputs[1]);l(s.outputs[0],mixN.inputs[2])
    l(mixN.outputs[0],out.inputs[0]);return m
def lowcloud(p,sz,cols,amb,seed=1):
    m=gradient(cols[0],cols[2],amb,mid=(.39,cols[1]))
    ns,l=nodes(m);sh=shader(m)
    base=next(q for q in ns if q.type=='VALTORGB')
    texture=ns.new('ShaderNodeTexNoise');texture.inputs['Scale'].default_value=6.16
    texture.inputs['Roughness'].default_value=.677;texture.inputs['Detail'].default_value=6.2
    coord=ns.new('ShaderNodeTexCoord');vec=ns.new('ShaderNodeVectorMath');vec.operation='MULTIPLY'
    vec.inputs[1].default_value=(2,1.9,8.75)
    l(coord.outputs['Generated'],vec.inputs[0]);l(vec.outputs[0],texture.inputs[0])
    ramp=ns.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.39;ramp.color_ramp.elements[1].position=.71
    ramp.color_ramp.elements[0].color=rgb('746E71');ramp.color_ramp.elements[1].color=rgb('FFE2CB')
    l(texture.outputs[0],ramp.inputs[0])
    mixN=ns.new('ShaderNodeMixRGB');mixN.blend_type='MULTIPLY'
    mixN.inputs[0].default_value=.682;l(base.outputs[0],mixN.inputs[1]);l(ramp.outputs[0],mixN.inputs[2]);l(mixN.outputs[0],sh.inputs['Emission Color'])
    return invisible(box(p,sz,m))
def sea():
    tintworld('FFBD9F',.586)
    lowcloud((0,48,3.8),(102,.11,21),['FFB146','FF9263','6B7198'],2.19)
    # A distant gilded disc, mountain ridges and sun glitter moving across the bay.
    sun=ball((6.182,45.936,3.129),(1.208,.113,1.208),glow('FFEBC2',7.9),q=56)
    invisible(sun);sun.visible_glossy=True
    for j in range(3):
        y=25+4.4*j
        x=np.linspace(-24,24,321)
        z=-.681+np.maximum(0,(np.abs(x-4.9)-3)*.194)*(1+.39*S(.49*x+j))+.116*S(x*1.57+j)+.091*K(x*3.47)+.035*K(x*11.74)
        z+=.763*j/3
        m=mat(['6C5665','A06963','DD8B66'][j],.88,0,.976)
        grid(np.tile(x,(2,1)),np.ones((2,321))*y,np.stack([z*0-3.1,z]),m,rev=True)
    ocean=mat('274559',.185,.368,.116,kind='glaze')
    ns,l=nodes(ocean);sh=shader(ocean)
    no=ns.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=12.1;no.inputs['Detail'].default_value=3.92
    tc=ns.new('ShaderNodeTexCoord');vec=ns.new('ShaderNodeVectorMath');vec.operation='MULTIPLY'
    vec.inputs[1].default_value=(.277,1.066,.432)
    l(tc.outputs['Object'],vec.inputs[0]);l(vec.outputs[0],no.inputs['Vector']);bn=ns.new('ShaderNodeBump')
    bn.inputs['Strength'].default_value=.217;bn.inputs['Distance'].default_value=.0048
    l(no.outputs[0],bn.inputs['Height']);l(bn.outputs[0],sh.inputs['Normal'])
    y=np.geomspace(1,63,375)[:,None].astype('f')-1.383
    x=np.linspace(-1,1,438,dtype='f')[None,:]*(1.9+y*.536)
    y=y+0*x
    v=grid(x,y,x*0-.289,ocean)
    def wave(t,x=x,y=y,v=v):
        h=.048*S(y*4+t*2+.88*K(x*1.7))+.043*S(y*7.4+x*.6+1.6*K(x*.89+t*.17)+t*2.9)
        h+=.0094*K(y*24+1.2*S(x*5.2+t*.9)+t*6.8)+.0041*K(y*32.1-7.7*t+x*8.14)+.0081*S(y*41.4+3.1*x-t*8)
        v.data.vertices.foreach_set('co',A.v3(x,y,h-.211).astype('f').ravel())
        v.data.update()
    animate.append(wave)
    suns((6,45,3.5),'FFBA79',4.28,.071)
    lamp((1.359,1.283,2.218),82,'FFB26B',.562,(.0,0,1.69))
    lamp((-2.8,-1.23,3.18),67,'EFF6FF',3.84,(0,0,1.45))
    # Foreground wild grasses, wind through the seed heads, wooden pier
    metalM=metal('8B6651',.47)
    for x in [-1.311,.78]:
        cyl((x,.594,.412),.079,1.594,wood('5C4133'),.014,q=23)
        for z in [1.01,1.108]:ring((x,.594,z),.081,.0087,metalM)
    for i in range(2):
        line([(-3,.58,.52+i*.49),(-1.311,.58,.515+i*.49),(-.739,.581,.427+i*.49),(.35,.579,.448+i*.49),(.78,.584,.521+i*.49),(2,.581,.419+i*.49)],.026,wood('6F5647'))
    for i in range(91):
        x=pick([R(-.88,-.559),R(.617,.894)])
        y=R(-.801,.566);z=R(.63,1.526)
        u=R(.047,.285)
        line([(x,y,.0),(x+.012,y*.991,z*.576),(x+.273*u,y,z*.896),(x+u,y+.03,z)],.0037,wood('847047'),rad=[1,.94,.56,.05])
        if i%2==0:
            ball((x+u*.88,y+.013,z-.014),(.009,.009,R(.051,.114)),mat('FDD789',.66,0,.12,kind='velvet'),rot=deg(0,R(52,82)),q=7)
    for i,(x,y,z,sz) in enumerate([(-4.3,12.61,3.32,.206),(-3.59,14.427,3.69,.251),(-3.142,16.852,3.074,.136)]):
        bird=empty((x,y,z),rot=deg(0,R(-17,11),R(-17,17)),scale=sz)
        wings=[]
        for j in [-1,1]:
            pin=empty(zero,bird)
            line([(0,0,0),(.347*j,.06,.24),(.64*j,.129,.312),(1*j,.09,.181)],.044,mat('312430',.77),pin,rad=[.94,1.27,.53,.019])
            wings.append(pin)
        def glide(t,par=bird,ps=wings,x=x,y=y,z=z,id=i):
            par.location=(x+.69*t,y,z+.087*sin(t*1.22+id))
            for j,h in enumerate(ps):h.rotation_euler.y=(-1)**j*.423*sin(t*4.68+id)
        animate.append(glide)
def blossoms(p,h,size,tone=0):
    root=empty(p,scale=h)
    c=Scatter([bark('3B2526'),bark('3C2A25')])
    palette=[mat(q,.731,0,.056) for q in (['D0994B','E87332','EAA93A','EBC971','FDD28E'] if tone else ['D99894','DEA19E','FFC7C1','FFDED2','FFECE0'])]
    flowers=Scatter(palette)
    def branch(a,b,r,level):
        d=(b-a);q=V((R(-.19,.19),R(-.09,.09),R(-.027,.023)))*d.length
        m=(a+b)*.5+q
        line([a,m,b],r,barkM,root,rad=[1,.72,.47],res=2,bev=1)
        if level>0:
            for i in range(3):
                w=V((R(-.75,.75)*size,R(-.56,.56),R(-.36,.63)))*d.length
                branch(b if i!=1 else m,b+d*.55+w,r*.579,level-1)
        else:
            for i in range(108):
                pt=b+V((R(-.158,.158),R(-.134,.134),R(-.085,.063)))
                span=R(.01,.025)
                if i%4==0:flowers.dot(pt,(span,span*.7,span*.6),rng.randint(0,4))
                else:flowers.leaf(pt,pt+V((R(-.019,.021),R(-.026,.018),R(-.014,.033))),V((span,R(-.014,.019),R(-.013,.018))),rng.randint(0,4))
    branch(V(zero),V((.097,.013,.591)),.042,3)
    flowers.obj(root,name='Ginkgo' if tone else 'Early cherry blossom')
def town(autumn=False):
    tintworld('FFDFAC' if autumn else '658DAA',.486)
    lowcloud((0,28,2.53),(65,.09,18),['FFB372','FFDE91','EFF6FA'] if autumn else ['234269','22708D','33566F'],1.731 if autumn else .639)
    amber=glow('FFAC50',5.778)
    tint=[mat(q,.672,0,.074) for q in ('3B3E41','213644','45363B','342321')]
    for j in range(24):
        x=(j-11.5)*1.659;y=R(14,22);h=R(1.756,4.228)
        box((x,y,h*.5),(1.66,1.78,h),pick(tint))
        for i in range(3):
            for k in range(4):
                if rng.random()>.35:
                    box((x+.48*(i-1),y-.915,.56+k*.71),(.337,.023,.47),pick([amber,glow('F49C41',1.64),glow('FFEBAC',.76),glow('78ABC4',1.412)]))
    ground=mat('4B4A50',.182,.211,kind='glaze')
    ns,l=nodes(ground);sh=shader(ground)
    tc=ns.new('ShaderNodeTexCoord');no=ns.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=2.44
    l(tc.outputs['Object'],no.inputs[0]);bn=ns.new('ShaderNodeBump');bn.inputs['Strength'].default_value=.389;bn.inputs['Distance'].default_value=.019
    l(no.outputs[0],bn.inputs['Height']);l(bn.outputs[0],sh.inputs['Normal'])
    box((0,10,-.071),(37,31,.14),ground)
    for side in (-1,1):
        for j in range(6):
            x=side*(2.056+R(-.358,.311));y=j*3.441+1.24
            if j<4:blossoms((x,y,0),R(2.56,3.566),.816,int(autumn))
            for k in range(8):
                ball((x+R(-.142,.142),y+R(-.074,.096),1.37+.101*k),.023,pick(lights),q=7)
            if j%2==0:
                x1=x*.563
                beam((x1,y+.679,0),(x1,y+.679,2.264),.026,ebony)
                ball((x1,y+.679,2.214),.116,amber,q=13)
                lamp((x1,y+.679,2.076),81,'FF8C26',.397)
            if j<5:
                pts=swag((x,y,2.456),(x,y+3.43,2.531),.581,13)
                fairy(pts,18,.022,sockets=False)
    for i in range(68):
        pos=(R(-5.,5.),R(6,13),R(.59,3.07))
        ball(pos,R(.011,.041),pick([lights[0],amber,glow('FF6644',2.52),glow('5CBCDD',1.926)]),q=6)
    if autumn:
        suns((5,11,6),'FFC063',3.86,.129)
        lamp((.835,.837,1.985),49,'FFBC69',.794,(0,0,1.12))
        lamp((-.495,-1.13,1.572),14,'FFEFD7',1.742,(0,0,1.0))
    else:
        lamp((1.174,.755,2.349),69,'FFC783',.573,(0,0,1.47))
        lamp((-1.248,.409,2.066),43,'A0CDF8',.843,(0,0,1.473))
        lamp((.088,-1.791,2.659),16,'B3CFDC',1.459,(0,0,1.51))
def parasol():
    # The canopy is pitched towards her right, the pole gripped on the far side of the couple.
    top=empty((.079,.176,2.095),rot=deg(-9,6.8,-11))
    a=np.linspace(0,tau,217)[:,None]
    t=np.linspace(.0,1,62)[None,:]
    vinyl=translucent('A1BED0',1.31,.123,.438)
    def dome(a,t):
        r=.714*t*(1-.061*(1-K(8*a))*t)
        z=-.345*t**1.922-(.03*K(8*a)-.006)*t**1.6
        return A.v3(S(a)*r,-K(a)*r,z)
    xyz=dome(a,t)
    grid(*np.moveaxis(xyz,-1,0),vinyl,top,'Glass umbrella',rev=True)
    steel=metal('6D726E',.22);trim=metal('959386',.433)
    strip=mat('9E7C5E',.62,.26)
    for i in range(8):
        ang=tau*i/8
        pts=dome(ang,np.linspace(0,1,25))
        line(pts,.00229,steel,top,bev=1)
        p0=pts[13]
        beam((0,0,-.262),p0,.00235,steel,top,q=9)
        ball(p0,.0063,steel,top,q=9)
        beam(pts[-1],V(pts[-1])+(V(pts[-1])-V(pts[-2]))*.483,.0043,strip,top,q=11)
    line(xyz[:,-1],.00374,trim,top,smooth=False)
    beam((0,0,-.861),(0,0,.056),.0077,steel,top,q=14)
    cyl((0,0,-.26),.018,.139,ebony,.005,top,q=15)
    cyl((0,0,.035),.009,.068,ebony,.004,top,q=15)
    drops=Scatter([metal('CAD6DE',.219),mat('9AA7B3',.17,.23,.42),glow('FFD198',1.701)])
    for i in range(2932):
        ang=R(-pi,pi);d=R(.0,1.)**.41
        pt=V(dome(ang,d))+V((0,0,.00086))
        w=R(.00049,.00226)
        drops.dot(pt,(w,w,w*.761),0 if i%7 else 1)
        if i%9==0:drops.dot(pt+V((w*.69,0,.0004)),.43*w,2)
    drops.obj(top,smooth=True,name='Rain beads')
    def wind(t):
        top.rotation_euler.y=radians(7.1)+.028*sin(1.37*t)
        top.rotation_euler.x=radians(-9)+.013*sin(t*1.83)
        top.location.z=2.087+.007*sin(t*2.15+.673)
    animate.append(wind)
def precip(snowfall=True):
    # A true 3D shower, behind and around the umbrella, with individually phased droplets.
    r=np.random.default_rng(126174)
    n=1758 if snowfall else 3011
    x=r.uniform(-3.8,3.8,n)
    y=r.uniform(-2.356,6.39,n)
    z=r.uniform(0,5,n)
    vel=r.uniform(.27,.69,n) if snowfall else r.uniform(3.21,6.413,n)
    width=r.uniform(.0019,.0065,n) if snowfall else r.uniform(.00018,.00062,n)
    ph=r.uniform(0,6.28,n)
    levels=r.integers(0,4,n)
    cloud=Scatter([glow(q,w) for q,w in ([('A3BEDF',1.24),('F1F6FF',1.336),('95B4D3',.761),('E7C696',1.95)] if snowfall else [('8FB8C4',.318),('8DA5B9',.169),('1D4956',.681),('FFC990',1.085)])])
    for i in range(n):
        rad=width[i]
        if snowfall:cloud.dot(zero,(rad,rad*.81,rad*1.19),int(levels[i]))
        else:
            dz=.012*vel[i];dx=-dz*.11
            cloud.push([(-rad,0,0),(rad,0,0),(dx+rad*.421,0,dz),(dx-rad*.421,0,dz)],[(0,1,2,3)],int(levels[i]))
    ob=cloud.obj(name='Snowfall' if snowfall else 'Spring rain')
    ob.visible_shadow=False;ob.visible_glossy=False
    template=np.array(cloud.v,dtype='f').reshape(n,-1,3)
    def fall(t):
        xx=(x+3.8+.119*t+.096*S(2.064*t+ph))%7.6-3.8
        yy=y+.066*K(ph+1.489*t);zz=(z-t*vel)%5
        if not snowfall:
            xx=(x+t*vel*.121+3.8)%7.6-3.8
            zz=np.where(ph/tau<prog(t,1.726,4.412),-1.,zz)
        zz=np.where(((xx-.071)**2+(yy-.172)**2<.511)&(zz<2.1),-.8,zz)
        pos=template+A.v3(xx,yy,zz)[:,None,:]
        ob.data.vertices.foreach_set('co',pos.astype('f').ravel())
        ob.data.update()
    animate.append(fall)
def winter():
    tintworld('4C76AD',.361)
    lowcloud((0,18,3),(44,.1,17),['1B3855','123559','01172B'],.676)
    box((0,8,-.091),(39,25,.141),snow)
    for s in (-1,1):
        for j in range(14):
            x=s*R(2.144,9);y=R(5.463,16);h=R(2.83,6.277)
            snowfir((x,y,-.066),h,shape=j%2,detail=0)
        for j in range(3):
            x=s*R(1.178,2.169);y=1.768+j*2.039;h=R(2.031,3.606)
            snowfir((x,y,-.018),h,shape=j%2,detail=1)
            pts=[]
            for k in range(157):
                u=k/156;rad=h*(1-u)*.244
                pts.append((x+rad*sin(35*u),y-rad*cos(35*u),h*u))
            fairy(pts,92,.016,sockets=False)
    # A spruce seen from the courtyard. The keepsake is suspended between two branches.
    for i in range(76):
        y=2.15+i*.029
        x=R(-2.774,2.81);z=R(.384,4.0)
        ball((x,y,z),R(.014,.028),pick(lights),q=8)
    for j in range(6):
        x=R(-.199,.204);y=1.944;h=2.541+j*.104
        pts=swag((-2.641,y,h+.171),(2.771,y,h-.074),R(.4,1.56),31)
        fairy(pts,29,.012,cord=False,sockets=False)
    for j in range(7):
        a=j*1.227
        p=V((.15+.109*cos(a),1.466,2.193+.105*sin(a)))
        sprig(p,V((cos(a)*.335,-.022,sin(a)*.16)),seed=j%3,n=710)
    starhold=empty((.111,.86,2.081))
    line([zero,(0,0,-.269)],.0019,brass,starhold)
    ring((0,0,-.281),.014,.0021,gold,starhold,frontal,20)
    lum=T.newstar((0,0,-.392),.109,starhold,glow('FFD279',2.289))
    lamp((0,-.087,-.39),2.047,'FFAE42',.081,par=starhold)
    def sway(t):
        starhold.rotation_euler.y=.058*sin(t*3.48)
        lum.rotation_euler.z=.548*sin(t*1.57)
    animate.append(sway)
    lamp((.968,1.348,2.361),66,'FF9B42',.551,(0,0,1.58))
    lamp((-1.364,.603,2.863),71,'87C1F9',1.023,(0,0,1.57))
    lamp((1.1,-1.272,2.007),13,'FFD9AB',1.34,(0,0,1.4))
    precip()
def prepare(k,pr=1):
    rng.seed(375793+k)
    if k==0:town();parasol();precip(False)
    if k==1:sea()
    if k==3:winter()
    (he,head),(she,neck)=pair(k,pr)
    def live(t):
        A.breeze(t)
        he.rotation_euler.x=.006*sin(2.11*t)
        head.rotation_euler.z=-.143-.064*prog(t,.94,3.739)
        head.rotation_euler.x=.084+.016*sin(t*2.21)
        she.rotation_euler.x=.007*sin(t*2.48+.801)
        neck.rotation_euler.y=-.027-.056*prog(t,.674,3.242)
        neck.rotation_euler.z=.126+.026*sin(1.34*t)
    animate.append(live)
def pose(k,f):
    t=f/24
    for op in animate:op(t)
    v=prog(f,-18,157)
    if k==0:
        camera((-.678+.826*v,-3.296+.784*v,1.299+.256*v),(.03,.092,1.503+.054*v),48.67+2.291*v,2.2,(0,-.06,1.731))
    elif k==1:
        camera((-.364+.729*v,-2.496+.428*v,1.792-.183*v),(.066-.13*v,.096,1.47+.041*v),53.45,3.251,(0,-.08,1.537))
    elif k==3:
        camera((.203-.421*v,-2.339-.372*v,1.431+.289*v),(.033,.043,1.578),50.296,2.47,(.026,-.036+.927*prog(f,65,123),1.6))
def main():
    a=args();job,frames,width,samples=a[:4];index=int(a[4])
    prepare(index,float(a[5]))
    print('set',index,len(B.data.objects),flush=True)
    for f in seq(frames):
        out=P/(a[6] if len(a)>6 else 'tests')/(job+'_%04d.png'%f)
        if 'resume' in a and out.exists(): continue
        pose(index,f);render(out,int(width),int(samples))
if __name__=='__main__':main()
