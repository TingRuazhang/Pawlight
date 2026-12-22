import bpy as B, math, sys, os, time, random as randommod, functools, json
from math import sin,cos,tan,pi,sqrt,exp,radians,atan2,asin,acos,log,ceil,floor
from mathutils import Vector as V, Euler, Quaternion, Matrix
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
rng=randommod.Random(130025)
R=rng.uniform
pick=rng.choice
tau=pi*2
zero=(0,0,0)
def clamp(v,a=0,b=1):return min(b,max(a,v))
def mix(a,b,x):return a+(b-a)*x
def sm(x):return clamp(x)**2*(3-2*clamp(x))
def prog(x,a,b):return sm((x-a)/(b-a))
def hump(x,a,b):return sin(pi*clamp((x-a)/(b-a)))**2
def interp(x,*keys):
    if x<=keys[0][0]:return keys[0][1]
    for (a,y),(b,z) in zip(keys,keys[1:]):
        if x<=b:return mix(y,z,prog(x,a,b))
    return keys[-1][1]
def deg(x=0,y=0,z=0):return tuple(map(radians,(x,y,z)))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def rgb(hex):
    if type(hex)!=str: return tuple(hex[:3])+(1,)
    h=hex.replace('#','')
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])+(1,)
def inputval(n,k,v):
    if k in n.inputs:n.inputs[k].default_value=v
def shader(m):return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def nodes(m):return m.node_tree.nodes,m.node_tree.links.new
mats={}
def mat(c,rough=.53,metal=0,emit=0,kind='',name='',emitcolor=None):
    if isinstance(c,B.types.Material):return c
    key=(c,rough,metal,emit,kind,name,emitcolor)
    if key in mats: return mats[key]
    m=B.data.materials.new(name or str(c)+kind);m.use_nodes=True;m.diffuse_color=rgb(c)
    n,link=nodes(m);s=shader(m)
    for k,v in [('Base Color',rgb(c)),('Roughness',rough),('Metallic',metal),('Emission Color',rgb(emitcolor or c)),('Emission Strength',emit)]:inputval(s,k,v)
    if kind in ('wool','soft','velvet','snow','felt','knit','wood','clay','paper','bark'):
        sc,st,dist={'wool':(71,.42,.009),'felt':(89,.38,.008),'knit':(68,.42,.01),'snow':(53,.31,.007),'wood':(4.5,.32,.01),'bark':(9,.41,.026),'soft':(85,.24,.006),'velvet':(90,.32,.007),'clay':(35,.22,.006),'paper':(102,.26,.003)}[kind]
        coord=n.new('ShaderNodeTexCoord');v=coord.outputs['Object']
        if kind in ('wood','bark'):
            mapping=n.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY'
            mapping.inputs[1].default_value=(.36,3.8,5.1) if kind=='wood' else (3.,3.,.46)
            link(v,mapping.inputs[0]);v=mapping.outputs[0]
        no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=sc;no.inputs['Detail'].default_value=2.2
        link(v,no.inputs['Vector']);bn=n.new('ShaderNodeBump');bn.inputs['Strength'].default_value=st;bn.inputs['Distance'].default_value=dist;link(no.outputs['Fac'],bn.inputs['Height']);link(bn.outputs[0],s.inputs['Normal'])
        if kind in ('wood','bark','felt','wool','knit','snow'):
            ramp=n.new('ShaderNodeValToRGB');fr=.46 if kind in ('wood','bark') else .72
            ramp.color_ramp.elements[0].position=.22;ramp.color_ramp.elements[1].position=.75
            ramp.color_ramp.elements[0].color=tuple(x*fr for x in rgb(c)[:3])+(1,)
            ramp.color_ramp.elements[1].color=tuple(x*1.14 for x in rgb(c)[:3])+(1,)
            link(no.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],s.inputs['Base Color'])
        if kind in ('soft','velvet','wool','felt','knit'):
            inputval(s,'Sheen Weight',.24 if kind!='velvet' else .43);inputval(s,'Sheen Roughness',.62);inputval(s,'Sheen Tint',tuple(max(.26,i**.45) for i in rgb(c)[:3])+(1,))
        if kind=='snow':inputval(s,'Specular IOR Level',.25)
    if kind in ('glaze','lacquer'):
        inputval(s,'Coat Weight',.4);inputval(s,'Coat Roughness',.15)
    if emit:
        try:m.cycles.emission_sampling='NONE'
        except:pass
    mats[key]=m;return m
def wool(c):return mat(c,.75,kind='wool')
def felt(c):return mat(c,.74,kind='felt')
def wood(c):return mat(c,.52,kind='wood')
def bark(c):return mat(c,.6,kind='bark')
def gloss(c):return mat(c,.28,kind='glaze')
def metal(c='E8AD55',r=.26):return mat(c,r,.82)
def glow(c,e=4):return mat(c,.28,.05,e)
def setlight(m,e):shader(m).inputs['Emission Strength'].default_value=e
def material_img(path,emit=.5):
    m=mat('ffffff',.43,0,emit,name='pic'+str(path));n,L=nodes(m);s=shader(m)
    t=n.new('ShaderNodeTexImage');t.image=B.data.images.load(str(path),check_existing=True)
    L(t.outputs['Color'],s.inputs['Base Color']);L(t.outputs['Color'],s.inputs['Emission Color']);return m
def gradient(c1,c2,power=1,axis='Z',mid=None):
    m=mat('000000',.8,emit=power,name=str((c1,c2,power,axis,mid)))
    n,L=nodes(m);s=shader(m);co=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');L(co.outputs['Generated'],sep.inputs[0]);ramp=n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=rgb(c1);ramp.color_ramp.elements[1].color=rgb(c2)
    if mid:ramp.color_ramp.elements.new(mid[0]).color=rgb(mid[1])
    L(sep.outputs[axis],ramp.inputs[0]);L(ramp.outputs[0],s.inputs['Emission Color']);inputval(s,'Specular IOR Level',0)
    return m
def mob(data,p,rot=zero,parent=None,name='',scale=None):
    o=B.data.objects.new(name or data and data.name or 'Pivot',data)
    collection.objects.link(o)
    if parent:o.parent=parent
    o.location=p
    o.rotation_euler=rot.to_euler() if isinstance(rot,Quaternion) else rot
    if scale is not None:o.scale=(scale,)*3 if isinstance(scale,(int,float)) else scale
    return o
def empty(p=zero,par=None,rot=zero,name='',scale=1):return mob(None,p,rot,par,name,scale)
def geo(v,f,m=None,smooth=False,name='Shape',uv=None):
    me=B.data.meshes.new(name);me.from_pydata(v,[],f)
    if m:me.materials.append(mat(m))
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool))
    if uv:
        t=me.uv_layers.new(name='Surface')
        for i,l in enumerate(me.loops):t.data[i].uv=uv[l.vertex_index]
    return me
def mesh(v,f,m,p=zero,par=None,rot=zero,smooth=False,name='Shape',uv=None,sc=None):
    return mob(geo(v,f,m,smooth,name,uv),p,rot,par,scale=sc)
def bevel(o,b,n=3):
    if b:
        mod=o.modifiers.new('Soft edges','BEVEL');mod.width=b;mod.segments=n;mod.limit_method='ANGLE';mod.angle_limit=.46
        mod.harden_normals=True
        mod=o.modifiers.new('Face normals','WEIGHTED_NORMAL');mod.keep_sharp=True
    return o
cache={}
def box(p,d,m,b=0,par=None,rot=zero,n=3,name='Block'):
    key=('box',tuple(d),mat(m),b,n)
    if key not in cache:
        x,y,z=[i/2 for i in d];v=[(a*x,c*y,e*z) for e in(-1,1) for c in(-1,1) for a in(-1,1)]
        f=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]
        cache[key]=geo(v,f,m,False,name)
    return bevel(mob(cache[key],p,rot,par),b,n)
def lathe(p,profile,m,par=None,rot=zero,seg=40,name='Turned',smooth=True,closed=False,sc=None):
    key=('l',tuple(tuple(q) for q in profile),seg,closed,mat(m),smooth)
    if key not in cache:
        v=[];f=[]
        for i,q in enumerate(profile):
            r,z=q[:2];xoff=q[2] if len(q)>2 else 0;yoff=q[3] if len(q)>3 else 0;yr=q[4] if len(q)>4 else r
            for j in range(seg):
                a=tau*j/seg;v.append((r*cos(a)+xoff,yr*sin(a)+yoff,z))
                if i or closed:
                    h=(i-1)%len(profile);k=(j+1)%seg
                    f.append((h*seg+j,h*seg+k,i*seg+k,i*seg+j))
        if not closed:f.extend([tuple(reversed(range(seg))),tuple(range((len(profile)-1)*seg,len(profile)*seg))])
        cache[key]=geo(v,f,m,smooth,name)
    return mob(cache[key],p,rot,par,scale=sc)
def ball(p,d,m,par=None,rot=zero,q=20,name='Doll'):
    prof=[(max(.0001,cos(pi*(i/q-.5))),sin(pi*(i/q-.5))) for i in range(q+1)]
    return lathe(p,prof,m,par,rot,q*2,name,sc=d)
def cyl(p,r,h,m,b=0,par=None,rot=zero,q=40):
    h=h*.5
    if b:
        b=min(b,h*.98,r*.99)
        profile=[(r-b,-h)]+[(r-b+sin(i*pi/8)*b,-h+b-b*cos(i*pi/8)) for i in range(1,5)]+[(r-b+cos(i*pi/8)*b,h-b+b*sin(i*pi/8)) for i in range(5)]
    else:profile=[(r,-h),(r,h)]
    return lathe(p,profile,m,par,rot,q,'Spindle',bool(b))
def ring(p,r,w,m,par=None,rot=zero,q=48,sc=None,sides=10):
    prof=[(r+w*cos(tau*i/sides),w*sin(tau*i/sides)) for i in range(sides)]
    return lathe(p,prof,m,par,rot,q,'Ring',closed=True,sc=sc)
def beam(a,b,r,m,par=None,r2=None,q=16,ed=0):
    a=V(a);b=V(b);v=b-a; t=v.to_track_quat('Z','Y')
    if r2 is None:return cyl((a+b)*.5,r,v.length,m,ed,par,t,q)
    return lathe((a+b)*.5,[(r,-v.length*.5),(r2,v.length*.5)],m,par,t,q,smooth=True)
def bar(a,b,w,d,m,ed=0,par=None):
    a=V(a);b=V(b);v=b-a
    return box((a+b)*.5,(w,d,v.length),m,ed,par,v.to_track_quat('Z','Y'))
def line(points,r,m,par=None,smooth=True,rad=None,loop=False,res=3,bev=2,name='Cord'):
    c=B.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=res;c.bevel_depth=r;c.bevel_resolution=bev;c.use_fill_caps=True
    if smooth:
        s=c.splines.new('BEZIER');s.bezier_points.add(len(points)-1)
        for k,(b,p) in enumerate(zip(s.bezier_points,points)):
            b.co=p;b.handle_left_type='AUTO';b.handle_right_type='AUTO'
            if rad:b.radius=rad[k]
    else:
        s=c.splines.new('POLY');s.points.add(len(points)-1)
        for k,(b,p) in enumerate(zip(s.points,points)):
            b.co=(*p,1)
            if rad:b.radius=rad[k]
    s.use_cyclic_u=loop;c.materials.append(mat(m));return mob(c,zero,parent=par)
def panel(p,points,d,m,b=0,par=None,rot=zero,name='Panel'):
    pts=points
    if sum(u[0]*v[1]-v[0]*u[1] for u,v in zip(pts,pts[1:]+pts[:1]))<0:pts=pts[::-1]
    n=len(pts);v=[(x,y,z) for y in(-d/2,d/2) for x,z in pts];f=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    for i in range(n):
        j=(i+1)%n;f.append((i,i+n,j+n,j))
    return bevel(mesh(v,f,m,p,par,rot,name=name),b,3)
def star(p,r,m,par=None,rot=zero,inner=.49,depth=.34,edge=.056,arms=5):
    pts=[(sin(i*pi/arms)*r*(inner if i%2 else 1),cos(i*pi/arms)*r*(inner if i%2 else 1)) for i in range(arms*2)]
    return panel(p,pts,r*depth,m,r*edge,par,rot,'Star')
def heart(p,r,m,par=None,rot=zero):
    pts=[]
    for i in range(48):
        t=tau*i/48;pts.append((r*sin(t)**3,r*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t)+2)/16))
    return panel(p,pts,r*.47,m,r*.08,par,rot,'Heart')
def picture(p,w,h,m,par=None,rot=zero):
    return mesh([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)],m,p,par,rot,uv=[(0,0),(1,0),(1,1),(0,1)])
def lamp(p,energy,c='FFE2C1',size=1,target=None,par=None,name='Light',rect=None):
    light=B.data.lights.new(name,'AREA' if target is not None else 'POINT');light.energy=energy;light.color=rgb(c)[:3]
    if target is not None:
        light.shape='DISK' if not rect else 'RECTANGLE';light.size=size
        if rect:light.size_y=rect
    else:light.shadow_soft_size=size
    o=mob(light,p,parent=par)
    if target is not None:o.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
    return o
def suns(p,c,e,soft=.2):
    l=B.data.lights.new('Sunlight','SUN');l.energy=e;l.color=rgb(c)[:3];l.angle=soft
    return mob(l,zero,(-V(p)).to_track_quat('-Z','Y'))
def invisible(o):
    o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False;o.visible_transmission=False;return o
def batch(name,verts,faces,colors,idx,par=None,smooth=False):
    me=geo(verts,faces,None,smooth,name)
    for c in colors:me.materials.append(mat(c))
    me.polygons.foreach_set('material_index',np.asarray(idx,dtype=np.int32))
    return mob(me,zero,parent=par)
class Scatter:
    def __init__(self,colors):
        self.v=[];self.f=[];self.ix=[];self.colors=colors
    def push(self,pts,faces,k):
        j=len(self.v);self.v.extend(pts);self.f.extend(tuple(i+j for i in f) for f in faces);self.ix.extend([k]*len(faces))
    def leaf(self,pt,tip,edge,k=0,normal=zero,both=False):
        a,b,d,e=map(V,[pt,tip,edge,normal]);c=(a+b)*.5
        self.push([a,c+d,b,c-d,c+e],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],k)
    def dot(self,p,r,k=0):
        x,y,z=p
        if isinstance(r,(float,int)):rx=ry=rz=r
        else:rx,ry,rz=r
        self.push([(x-rx,y,z),(x,y-ry,z),(x+rx,y,z),(x,y+ry,z),(x,y,z-rz),(x,y,z+rz)],[(i,(i+1)%4,5) for i in range(4)]+[((i+1)%4,i,4) for i in range(4)],k)
    def obj(self,par=None,smooth=False,name='Confetti'):
        return batch(name,self.v,self.f,self.colors,self.ix,par,smooth)
def setup(world='416391',ambient=.36,exp=0,trans=False):
    global scene,cam,collection
    B.ops.wm.read_factory_settings(use_empty=True);cache.clear();mats.clear();rng.seed(125)
    scene=B.context.scene;collection=scene.collection;scene.render.engine='CYCLES'
    prefs=B.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type='OPTIX';prefs.refresh_devices()
        for d in prefs.devices:d.use=(d.type=='OPTIX')
        scene.cycles.device='GPU' if any(d.use for d in prefs.devices) else 'CPU'
    except Exception as e: print(e)
    print('DEVICE',scene.cycles.device,flush=True)
    c=scene.cycles;c.max_bounces=4;c.transmission_bounces=3;c.transparent_max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=2;c.volume_bounces=0;c.sample_clamp_indirect=4;c.sample_clamp_direct=20
    c.use_denoising=True;c.use_adaptive_sampling=True;c.adaptive_threshold=.055;c.adaptive_min_samples=3
    c.denoiser='OPENIMAGEDENOISE'
    if hasattr(c,'denoising_use_gpu'):c.denoising_use_gpu=True
    scene.render.use_persistent_data=True
    scene.render.fps=24;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.compression=15
    scene.render.film_transparent=trans
    scene.render.image_settings.color_mode='RGBA' if trans else 'RGB'
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=exp
    w=B.data.worlds.new('Studio');w.use_nodes=True;scene.world=w
    bg=next(i for i in w.node_tree.nodes if i.type=='BACKGROUND');bg.inputs[0].default_value=rgb(world);bg.inputs[1].default_value=ambient
    data=B.data.cameras.new('Macro');data.clip_start=.025;data.clip_end=220;data.sensor_width=36;data.dof.aperture_blades=9
    cam=mob(data,zero);scene.camera=cam
    return scene
def camera(pos,aim,lens=50,ap=0,focus=None,roll=0):
    v=V(aim)-V(pos);cam.location=pos;cam.rotation_euler=(v.to_track_quat('-Z','Y')@Quaternion((0,0,1),roll)).to_euler();cam.data.lens=lens
    cam.data.dof.use_dof=ap>0
    if ap>0:cam.data.dof.aperture_fstop=ap
    cam.data.dof.focus_distance=v.length if focus is None else focus if type(focus) in [int,float] else (V(focus)-V(pos)).dot(v.normalized())
def save_blend(path):
    B.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
def render(dst,w=960,n=9,h=None):
    t=time.time();scene.cycles.samples=n
    scene.render.resolution_x=w;scene.render.resolution_y=h or round(w*9/16)
    dst=Path(dst);dst.parent.mkdir(exist_ok=True,parents=True);scene.render.filepath=str(dst)
    B.ops.render.render(write_still=True);print('DONE',dst.name,round(time.time()-t,2),flush=True)
def args():return sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def seq(arg):
    if ':' in arg:return list(range(*map(int,arg.split(':'))))
    return list(map(int,arg.split(',')))
