from forest import *
import craft as C
from humanbase import body
from functools import lru_cache
import numpy as np
from numpy import sin as S,cos as K
twopi=pi*2
wind=[]
def ease(f):
    v=np.clip(f,0,1);return v*v*(3-2*v)
def v3(a,b,c):
    return np.stack(np.broadcast_arrays(a,b,c),-1)
def hair_mat(girl):
    n='Walnut waves' if girl else 'Ink brown'
    color='3A231F' if girl else '211716'
    m=mat(color,.44,name=n)
    nodes,link=C.nodes(m);out=next(a for a in nodes if a.type=='OUTPUT_MATERIAL')
    try:
        strand=nodes.new('ShaderNodeBsdfHairPrincipled')
        strand.parametrization='MELANIN'
        inputval(strand,'Melanin',.761 if girl else .891)
        inputval(strand,'Melanin Redness',.39 if girl else .22)
        inputval(strand,'Roughness',.341 if girl else .397)
        inputval(strand,'Radial Roughness',.456)
        inputval(strand,'Random Roughness',.315);inputval(strand,'Random Color',.199)
        inputval(strand,'Coat',.121)
        link(strand.outputs[0],out.inputs[0])
    except Exception as e: print('fiber',e)
    return m
def fibres(points,rad,coat,par,name='Hair'):
    pts=np.ascontiguousarray(points,dtype='f')
    n,q=pts.shape[:2]
    curve=B.data.hair_curves.new(name)
    curve.add_curves([q]*n)
    curve.attributes['position'].data.foreach_set('vector',pts.ravel())
    size=curve.attributes.new('radius','FLOAT','POINT')
    size.data.foreach_set('value',np.ascontiguousarray(np.broadcast_to(rad,(n,q)),dtype='f').ravel())
    curve.materials.append(coat)
    cr=mob(curve,zero,parent=par)
    return cr
def layer(nc,n,seed):
    r=np.random.default_rng(seed)
    def g(*a):
        lo,hi=(0,1) if len(a)==0 else a
        return np.repeat(r.uniform(lo,hi,(nc,1)).astype('f'),n,axis=0)
    def rand(*a):
        lo,hi=(0,1) if len(a)==0 else a
        return r.uniform(lo,hi,(nc*n,1)).astype('f')
    def gauss():
        return np.clip(r.normal(0,1,(nc*n,1)).astype('f'),-2.667,2.667)
    return g,rand,gauss
def skull(theta,b,offset=0,girl=False):
    # Sagittal section, wrapped from the occiput towards each temple.
    S1=S(b)
    x=(.081+offset)*S1*S(theta)
    y=-(.109+offset)*S1*K(theta)
    z=(.114+offset)*K(b)+.0065*S1-.005*K(theta)*S1
    if girl:y+=.005
    return v3(x,y,z)
def hairline(a,girl):
    return 2.355-.671*ease((np.abs(a)-.74)/.745)-.64*ease((np.abs(a)-1.51)/.772)+.048*S(7*a+.3)+.014*S(27*a)
def cap(parent,girl,coat,pr=1):
    a=np.linspace(-pi,pi,179,endpoint=False)[None,:]
    u=np.linspace(.0,1,71)[:,None]
    b=u*(hairline(a,girl)-(.24 if girl else .302))
    off=.005+(.009+.001*(not girl))*K(u*pi*.79)+.0023*S(19*a+.707*b)*S(b)
    xyz=skull(a,b,off,girl)
    grid(*np.moveaxis(xyz,-1,0),mat('291917' if girl else '1C1414',.49),parent,name='Under hair',wrap=True,rev=True)
    for k in range(2):
        n=34 if k==0 else 8
        g,r,d=layer(762 if k==0 else 333,max(2,int(pr*n)),2606+7*k+girl)
        t=np.linspace(0,1,15,dtype='f')[None,:]
        phase=g(0,tau)
        a=g(-pi,pi)+.052*d()
        line=hairline(a,girl)
        start=.012+g()**1.381*(line-.235)+d()*.029
        w=ease((start-.379)/2.13)
        ln=(.926-.637*w)*g(.72,1.32)*r(.879,1.123)
        end=np.minimum(start+ln,line+.118*d()+.023+k*.127)
        b=start+(end-start)*t
        # whorl and uneven layers
        a1=a+(.953*g(.459,1.149)*np.exp(-1.85*start)-.159*S(a)*K(start*1.117)+.122*S(2*a+.17)+.067*K(11*a)+g(-.156,.156))*t
        a1+=.213*(1-ease(start/.961))*S(t*pi)+.046*S(t*4.29+phase)+.062*k*d()*t+.008*d()*S(5*t)
        b+=.026*S(t*4.74+phase)+.012*t*d()
        delta=g(.009,.021)*(1-.5*w)
        off=(-.004+.014*ease(t/.22)+delta*S(t*pi*.929))*(.88+.113*d())*(1-.722*w)
        off+=.0046*g(-1,1)*t+.00116*d()*S(t*4.1+phase)
        off+=k*(.006*r(.41,2.09)*S(pi*t)+.0066*r(-1,1)*t)
        if girl:off*=.627
        xyz=skull(a1,b,off,girl)
        xyz[:,:,0]+=.019*np.exp(-4.3*b)*K(4*t)+.0065*S(t*4.76+.97*phase)*S(pi*t)
        xyz[:,:,1]-=.033*np.exp(-4.38*b)
        rad=(.000068 if k==0 else .000035)*r(.691,1.543)*(1-.919*t**3.61)
        fibres(xyz,rad,coat,parent,'Whorl' if k==0 else 'Flyaways')
def long_hair(head,coat,summer=False,pr=1):
    for k in range(4):
        # Half-up velvet tie, cascading underlayers, loose temple curls and fine windblown wisps.
        n=[53,59,20,6][k]
        g,r,d=layer([356,349,86,170][k],max(3,int(n*pr)),813+k)
        t=np.linspace(0,1,35,dtype='f')[None,:]
        spread=g(-1,1)
        if k==2:spread=np.sign(spread)*g(.864,1.16)
        phase=g(0,6.28);sv=g(0,6.28)
        a=spread*1.428+.035*d()
        start=g(.189,.75) if k==0 else g(.676,1.468)
        start+=.029*d()
        length=g(.392,.508)+.016*d()-.083*abs(spread)**3
        u=t*(length+.14)
        f=ease(u/.225)
        b=start+np.minimum(u/.226,1.)*(1.986-start)
        turn=ease((u-.008)/.18)
        flow=a*(1-.891*turn) if k==0 else a*(1-.277*turn)
        off=.004+.012*ease(u/.038)+.0046*d()+.0041*S(phase+u*24)
        if k==0:off+=.019*turn
        headpts=skull(flow,b,off,True)
        v=np.maximum(0,(u-.214))
        w=ease((u-.174)/.169)
        q=(.089+.016*g())*spread+.0043*d()
        if k==0:q=q*(.271+.548*w)
        ax=(.0078+.0087*S(phase+v*5))*S(u*29+sv)+.0128*K(u*32+phase)
        ax+=.0023*d()*S(u*38+phase)+.001*d()*K(u*65+sv)
        x=q+ax*(.41+.84*w)+.015*w+.0082*g(-1,1)
        y=(-.148 if k==0 else -.119)+.037*spread**2-.036*w+g(-.019,.016)+.004*d()+.015*S(u*29+phase)
        if k==0:y-=.017*w
        if k==2:
            x+=.023*spread+.022*S(v*29+phase)
            y+=.046+.036*K(phase)
        if k==3:
            x+=g(-.056,.073)*t+.016*d()*t
            y+=r(-.033,.013)
        x+=w*v*(.071 if not summer else .254)*r(.72,1.18)
        y+=.011*S(phase+u*61)*w
        z=.172-u+.006*K(sv+u*27)*w
        t2=ease((u-.136)/.125)
        p=headpts*(1-t2[...,None])+v3(x,y,z)*t2[...,None]
        p+=v3(.00046*d()*K(u*149+phase),.00056*d()*S(u*149+phase),.0006*d()*S(u*90+phase))
        radius=(.000073 if k!=3 else .000037)*r(.62,1.26)*(1-.974*t**4.49)
        ob=fibres(p,radius,coat,head,'Silk locks '+str(k))
        wind.append((ob,np.asarray(p,'f'),k,summer,phase))
    ribbon_velvet=mat('751128',.589,kind='velvet')
    # The ribbon is hand-tied around the upper section, with asymmetrical tails.
    pin=empty((-.001,-.164,-.043),head,deg(-4,-7,4))
    for i in [-1,1]:
        path=[(x*i,y,z) for x,y,z in [(0,0,0),(.026,.002,.013),(.048,.004,.018),(.057,-.007,.014),(.044,-.012,.011),(.019,-.01,.003),(.0,-.008,-.001)]]
        ribbon(path,.026,ribbon_velvet,pin,twists=[0,.18,.62,.92,.075,-.217,0],ww=[.58,.74,1.32,1.46,1.256,.676,.48])
        path=[(x*i,y,z) for x,y,z in [(0,0,.0),(.019,-.006,-.028),(.028,-.013,-.064),(.033,-.038,-.086),(.027,-.058,-.126),(.047,-.064,-.178 if i==1 else -.142)]]
        ribbon(path,.022,ribbon_velvet,pin,twists=[0,.08,.23,.61,.09,-.34])
    ball((0,-.011,0),(.014,.007,.012),ribbon_velvet,pin,deg(0,11),q=16)
def breeze(time):
    for ob,base,k,openair,phase in wind:
        p=base.copy()
        q=np.maximum(0,-p[:,:,2]-.028)
        ph=time*(2.71 if openair else 1.503)
        d=(.126 if openair else .051)*ease(q/.462)
        p[:,:,0]+=d*(.66*S(ph-q*3.5)+.154*S(ph*2.08-q*8-.43*phase))
        p[:,:,1]+=d*(.21*K(ph*.72-q*8+phase*.47))
        p[:,:,2]+=d*.13*S(ph-q*4.73)
        ob.data.attributes['position'].data.foreach_set('vector',p.ravel())
        ob.data.update_tag()
@lru_cache(None)
def skin(girl):
    col='F4C9AF' if girl else 'D89F83'
    m=mat(col,.473,name='Warm skin '+str(girl))
    n,l=nodes(m);s=shader(m)
    inputval(s,'Subsurface Weight',.108)
    inputval(s,'Subsurface Scale',.0028)
    inputval(s,'Subsurface Radius',(1,.51,.341))
    inputval(s,'Specular IOR Level',.278)
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=963
    coord=n.new('ShaderNodeTexCoord');l(coord.outputs['Object'],noise.inputs[0])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.168;bump.inputs['Distance'].default_value=.00026
    l(noise.outputs[0],bump.inputs['Height']);l(bump.outputs[0],s.inputs['Normal'])
    return m
def organic(verts,faces,used,m,par,level=2,name='Sculpt'):
    tr=faces[used[faces].all(axis=1)]
    idx,iv=np.unique(tr.reshape(-1),return_inverse=True)
    obj=arrmesh(verts[idx],iv.reshape(tr.shape),[m],par=par,smooth=True,name=name)
    mod=obj.modifiers.new('Refined form','SUBSURF');mod.levels=level;mod.render_levels=level
    return obj,idx
@lru_cache(None)
def cloth(col,style=0):
    m=mat(col,.682,name='Tailoring '+col+str(style))
    n,l=nodes(m);s=shader(m)
    inputval(s,'Sheen Weight',.303 if style else .184)
    inputval(s,'Sheen Tint',tuple(max(.181,x**.69) for x in rgb(col)[:3])+(1,))
    coord=n.new('ShaderNodeTexCoord')
    wave=n.new('ShaderNodeTexWave');wave.wave_type='BANDS';wave.bands_direction='DIAGONAL'
    wave.inputs['Scale'].default_value=139.7
    wave.inputs['Distortion'].default_value=.8
    l(coord.outputs['Object'],wave.inputs['Vector'])
    ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=524 if style else 689;ns.inputs['Detail'].default_value=3
    l(coord.outputs['Object'],ns.inputs[0])
    add=n.new('ShaderNodeMath');add.operation='MULTIPLY'
    l(ns.outputs[0],add.inputs[0]);l(wave.outputs[0],add.inputs[1])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.47;bump.inputs['Distance'].default_value=.00087 if style else .000395
    l(add.outputs[0],bump.inputs['Height']);l(bump.outputs[0],s.inputs['Normal'])
    ramp=n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=tuple(x*.553 for x in rgb(col)[:3])+(1,)
    ramp.color_ramp.elements[1].color=tuple(x*1.223 for x in rgb(col)[:3])+(1,)
    l(ns.outputs[0],ramp.inputs[0]);l(ramp.outputs[0],s.inputs[0])
    return m
def through(t,arr):
    q=np.clip(t,0,.999999)*(len(arr)-1)
    i=q.astype(int);x=q-i
    p=np.asarray(arr)
    a=p[np.maximum(i-1,0)];b=p[i];c=p[i+1];d=p[np.minimum(i+2,len(arr)-1)]
    return b+.5*x*(c-a+x*(2*a-5*b+4*c-d+x*(3*(b-c)+d-a)))
def baste(path,r,color,par,skip=2):
    line(path,r,color,par,smooth=False)
    for i in range(0,len(path)-2,skip):
        p=V(path[i]);q=V(path[i+1]);v=V((0,-r*.95,0))
        beam(p+v,q+v,r*.244,'CABAA2',par,q=5)
def sleeve(points,radii,m,par,side=1,wide=1,seed=5):
    t=np.linspace(0,1,123)[:,None]
    xyz=np.array(points)
    cen=v3(*[through(t,b) for b in xyz.T])
    tangent=np.gradient(cen,axis=0);tangent/=np.linalg.norm(tangent,axis=-1,keepdims=True)
    sideaxis=np.cross(np.array([0,-1.,0.]),tangent);sideaxis/=np.maximum(1.e-6,np.linalg.norm(sideaxis,axis=-1,keepdims=True))
    ahead=np.cross(tangent,sideaxis)
    a=np.linspace(0,tau,108,endpoint=False)[None,:]
    radius=through(t,radii)
    q=K(a*3+5*t)*.028+.028*S(a*7-t*1.26+seed)+.021*S(a*11+seed+S(9*t))
    q+=.045*K(53*t+3.1*K(a*2.0+seed))*(.04+ease(t/.36))+.048*S(26*t-a*2.+seed)
    q+=.033*S(108*t+4.4*S(a+seed)+1.4*K(8*t))*ease((t-.3)/.3)
    r=radius*(1+q)
    pts=cen+r[...,None]*(K(a)[...,None]*sideaxis+S(a)[...,None]*ahead*wide)
    grid(*np.moveaxis(pts,-1,0),m,par,name='Set-in sleeves',wrap=True)
    return pts
def dress(root,girl,season):
    # Coats are drafted in a local space with the origin at the centre of the skull.
    a=np.linspace(0,tau,260,endpoint=False)[None,:];t=np.linspace(0,1,196)[:,None]
    winter=season==3;summer=season==1
    m=cloth((['E2D6BF','F5EFE1','ECD3A7','DDCCA6'] if girl else ['AA8C69','172C3C','623B2A','182334'])[season],winter or girl)
    scale=.911 if girl else 1.09
    if winter:scale*=1.067
    # From hem to back collar
    xw=through(t,[.225,.205,.182,.183,.194,.205,.211,.201,.135,.07,.058])*scale
    yw=through(t,[.141,.119,.108,.107,.116,.127,.118,.098,.076,.065,.063])*(.98 if girl else 1.061)
    z=through(t,[-.887,-.79,-.652,-.55,-.422,-.328,-.258,-.207,-.181,-.168,-.151])
    y=through(t,[.014,.018,.024,.016,.005,-.004,-.012,-.014,-.006,-.003,.0])
    z=z-.024*S(a)**2*ease((t-.666)/.201)+.0023*K(a*5+9*t)
    b=.0021*K(a*11+.89*S(t*9.631))+.0024*S(a*7-.94*S(t*8))+.0015*K(a*21+1.93*S(5*t))
    b+=(.0023*S(48*t+.32*S(a*11)+a*2.0)+.0027*K(29*t+5.8*K(a*2+.8*t))+.0016*K(89*t+.92*K(a*12)+5.7*K(a*2)))*ease((t-.34)/.5)
    b+=.0031*K(a*18+1.162*K(t*8.21))*ease((.637-t)/.289)
    b+=.002*K(9*a+9*K(t*3))
    b*=1-ease((t-.743)/.169)
    x=(xw+b)*S(a);y=y-(yw+b)*K(a)
    pts=v3(x,y,z)
    grid(x,y,z,m,root,'Sculpted overcoat',True)
    # top stitching along the shoulder blades
    seam=mat('A78A63' if girl else '403532',.76)
    if not girl:
        path=[tuple(p) for p in pts[4:177,0]]
        baste(path,.0017,m,root)
        p0=np.array([pts[118-int(6*K(i*.0242)),i%260] for i in range(-53,54)])
        path=[(p[0]*1.003,p[1]-.0009,p[2]) for p in p0]
        baste(path,.00166,m,root)
    for side in (-1,1):
        akey=.18*scale
        offset=.038 if winter else 0
        elbow=.208*scale
        xs=[.156*scale,akey,elbow,elbow+.017,elbow+.033,elbow+.033,elbow+.042]
        ys=[-.013,-.012,-.004,.012,.026,.097,.19]
        zs=[-.211,-.251,-.302,-.452,-.556,-.659,-.749]
        if summer and girl:ys=[0,.006,.02,.018,.023,.072,.191]
        if side==-1 and girl:xs=[i*.886 for i in xs];ys=np.array(ys)+.034
        if side==1 and not girl:
            xs=[.155*scale,akey,.211*scale,.214*scale,.207*scale,.21*scale,.201*scale]
            ys=[.045,.047,.093,.149,.184,.284,.311]
            zs=[-.212,-.251,-.314,-.412,-.464,-.446,-.367]
        pts=sleeve([(side*x,y,z) for x,y,z in zip(xs,ys,zs)],np.array([.009,.044,.073,.066,.063,.055,.048])*scale,m,root,side,1.12,3*side)
    # standing collar and its turned edge
    a=np.linspace(0,tau,143,endpoint=False)[None,:]
    t=np.linspace(0,1,44)[:,None]
    r=.087+.002*K(3*a+.26)+.002*K(5*a+2*t)+.0007*S(7*a-4*t)
    if winter:
        r+=.024*S(1.48*t)+.021
        r+=.008*S(12*t+2*S(3*a)+.19)+.003*K(41*t+4*K(a))
    else:r+=.004*K(6.*t)+.018*(1-t)
    z=-.213+.082*t+.004*K(2*a+.41)+.001*S(a*6)
    if winter:z+=.046*t
    else:z-=.004
    clothM=cloth('9F2C2F' if girl else '596775',True) if winter else m
    x=(r+.056-.06*t)*S(a);y=-.021-(r*.927+.019*(1-t))*K(a)
    grid(x,y,z,clothM,root,'Rolled winter collar',True)
    for k in [1,-1]:
        pts=v3(x,y,z)[k]
        line(pts,.0041 if winter else .0021,clothM,root,False,loop=True)
    if winter:
        for i in range(184):
            a=i*tau/184
            q=int(143*i/184)
            line([tuple(p) for p in v3(x,y,z)[::2,q]],.00126,clothM,root,smooth=False,bev=1)
    return m
def human(girl,season,position,rotation=zero,turn=zero,pr=1):
    root=empty(position,rot=rotation,name='Her' if girl else 'Him')
    head=empty(zero,root,turn)
    pts,faces,bones,weights=body('female' if girl else 'male')
    pts=(pts-np.array([0,.041 if girl else .04,pts[:,2].max()]))*(1.106 if girl else 1.08)
    pts[:,2]+=.112
    mask=(pts[:,2]>-.177)&(abs(pts[:,0])<np.where(pts[:,2]<-.129,.065,.136))
    organic(pts,faces,mask,skin(girl),head,2,'Head, neck and ears')
    beam((0,-.008,-.193),(0,.004,-.088),.044 if girl else .049,skin(girl),head,r2=.035 if girl else .041,q=46)
    m=hair_mat(girl)
    cap(head,girl,m,pr)
    if girl:
        long_hair(head,m,season==1,pr)
        for side in (-1,1):
            ring((side*.082,.011,-.042),.012,.0013,brass,head,(1.05,0,.81*side),q=29)
            ball((side*.084,.008,-.056),.005,porcelain,head,q=12)
    dress(root,girl,season)
    return root,head
