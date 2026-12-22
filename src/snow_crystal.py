"""The house we visited is an inlaid snow globe. The camera dollies from the
gardens through the glass crown to the surrounding writing table. In model
units the facade is full scale, and the candles, ribbon and table are giants.
A curved Fresnel shell and two curved soft boxes produce the glass highlight.
"""

from winter_sets import *
import manor as M
import snow_kitchen as K

TOTAL=687
radius=32.82
centre=11.2
floor=-1.24
table=-12.77

def crystal():
    material=mat('BDD8EC',.085,.53,.0,name='Borosilicate, thin polished crown')
    n,L=nodes(material);bs=shader(material)
    out=next(o for o in n if o.type=='OUTPUT_MATERIAL')
    tr=n.new('ShaderNodeBsdfTransparent')
    mix=n.new('ShaderNodeMixShader')
    f=n.new('ShaderNodeFresnel');f.inputs[0].default_value=1.38
    L(f.outputs[0],mix.inputs[0]);L(tr.outputs[0],mix.inputs[1]);L(bs.outputs[0],mix.inputs[2])
    # The rear hemisphere is coated with night-blue enamel. Without this
    # coating an inverted Fresnel at the inner surface creates a false ring.
    face=n.new('ShaderNodeNewGeometry');enamel=n.new('ShaderNodeEmission')
    split=n.new('ShaderNodeSeparateXYZ');coord=n.new('ShaderNodeTexCoord')
    L(coord.outputs['Generated'],split.inputs[0]);grad=n.new('ShaderNodeValToRGB')
    grad.color_ramp.elements[0].color=rgb('254977')
    grad.color_ramp.elements[1].color=rgb('020B21')
    grad.color_ramp.elements.new(.42).color=rgb('102754')
    L(split.outputs[2],grad.inputs['Fac']);L(grad.outputs[0],enamel.inputs[0])
    layers=n.new('ShaderNodeMixShader')
    L(face.outputs['Backfacing'],layers.inputs[0]);L(mix.outputs[0],layers.inputs[1]);L(enamel.outputs[0],layers.inputs[2])
    L(layers.outputs[0],out.inputs[0])
    material.cycles.emission_sampling='NONE'
    return material

def dome():
    a0=math.asin((floor-.42-centre)/radius)
    profile=[(radius*cs(t),centre+radius*sn(t)) for t in np.linspace(a0,pi/2-.0001,113)]
    o=lathe((0,0,0),profile,crystal(),seg=144,name='Hand blown dome')
    o.visible_shadow=False
    def flank(az,r0,r1,delta,a,b,shade):
        points=[];faces=[]
        for i in range(72):
            t=i/71;u=a+(b-a)*t
            for sign in (-1,1):
                phi=az+delta*t+sign*(r0+t*(r1-r0))*pow(max(.0001,sn(t*pi)),.47)
                points.append(((radius+.034)*sn(phi)*cs(u),-(radius+.034)*cs(phi)*cs(u),centre+(radius+.034)*sn(u)))
            if i:faces.append((2*i-2,2*i-1,2*i+1,2*i))
        invisible(mesh(points,faces,shade,smooth=True))
    glint=glow('FFE9CD',2.24)
    ice=glow('DCF0FF',1.375)
    for sign in [-1,1]:
        flank(1.121*sign,.011,.035,-.028*sign,.04,.686,glint if sign<0 else ice)
        flank(1.057*sign,.016,.004,-.055*sign,.263,.718,ice)
        flank(1.342*sign,.009,.018,.041*sign,.34,1.343,glint)
        flank(1.283*sign,.014,.006,.003*sign,-.25,-.029,ice)

def inscription():
    indigo=wood('142C31')
    rosewood=wood('521C18')
    satin=mat('17514C',.27,.31,.06)
    bright=mat('F7C475',.24,.71,.23)
    feet=lathe(zero,[(26.96,table),(29.27,table+.09),(30.149,table+.42),
        (30.517,table+.827),(30.62,table+1.516),(30.144,-10.51),(28.92,-10.233),
        (28.713,-9.769),(28.083,-9.593),(27.639,-8.712),(27.551,-5.398),
        (27.878,-4.873),(29.213,-4.196),(29.633,-3.713),(30.812,-2.631),(30.816,-1.682)],rosewood,seg=128)
    lathe(zero,[(27.692,-9.054),(27.834,-8.793),(27.901,-5.326),(27.675,-5.211)],satin,seg=128)
    for z,r,w in [(-12.29,30.23,.083),(-11.576,30.642,.28),(-10.173,28.948,.124),(-9.306,28.207,.303),(-8.697,27.979,.104),
      (-5.548,27.911,.091),(-4.887,28.039,.217),(-3.726,29.692,.339),(-2.968,30.346,.112),(-2.048,30.751,.317),(-1.6,30.68,.125)]:
        ring((0,0,z),r,w,bright,q=152)
    for i in range(168):
        a=tau*i/168
        ball((30.283*sn(a),-30.283*cs(a),-2.773),.198,bright,q=5)
    for sign in [-1,1]:
        for j in range(11):
            a=sign*(.402+j*.117)
            xyz=(27.925*sn(a),-27.925*cs(a),-7.251)
            star(xyz,.967 if j%2==0 else .533,bright,inner=.357,arms=4,rot=(0,0,a))
        a=.31*sign
        for k in range(2):
            line([((28.294+.22*k)*sn(b),-(28.294+.22*k)*cs(b),-7.23+.251*k) for b in np.linspace(a*.52,a,18)],.051,bright)
    # The enamel cartouche projects slightly in front of the turned wood.
    box((0,-27.863,-7.153),(11.842,.67,4.783),bright,.465,n=6)
    box((0,-28.071,-7.153),(11.506,.535,4.439),indigo,.392,n=6)
    for sg in (-1,1):
        star((4.748*sg,-28.443,-7.155),.536,bright,inner=.324,arms=4)
    font=B.data.curves.new('Date on brass plate','FONT')
    font.body='2027';font.align_x='CENTER';font.align_y='CENTER'
    fp=Path('C:/Windows/Fonts/GARAIT.TTF')
    if fp.is_file():font.font=B.data.fonts.load(str(fp))
    font.size=5.164;font.space_character=1.14;font.extrude=.058;font.bevel_depth=.013
    font.materials.append(bright)
    mob(font,(0,-28.446,-7.136),deg(90,0,0))
    return feet

def park():
    M.building();M.turn(0,0)
    rng.seed(733)
    cyl((0,0,-1.643),30.31,.799,snow,.29,q=156)
    # The path is lined with live bulbs. Everything stands inside the dome.
    box((0,-15.86,-1.219),(6.215,26.01,.066),mat('93A9BE',.291,.24),.029)
    for sgn in [-1,1]:
        for j in range(7):
            x=sgn*(4.613+j*.147);y=-6.531-j*3.475
            G.lampstand((x,y,-1.229),.538+.051*j)
            for k in range(4):
                ball((sgn*R(3.2,4.04),y+.849*k,-1.209),(R(.441,.76),R(.81,1.41),R(.094,.277)),snow,q=9)
        for k,(x,y,z,tree) in enumerate([(7.2,-2.258,4.09,1),(10.18,-3.241,6.42,2),(15,-4,4.67,1),
          (17.6,-5.37,8.35,0),(20.54,-2.1,13.3,1),(17.36,-11.2,11.02,0),(15.54,-16.3,12.42,1),
          (20,8.1,14.2,0),(17.6,13,16.9,0),(11.27,-16.84,5.51,0),(9.72,-21.82,7.15,1)]):
            G.ever((sgn*x,y,-1.218),z,tree,0,R(.97,1.08),k%2+1)
        G.deer(sgn,sgn*7.26,-9.113,-1.183,1.284 if sgn<0 else 1.042)
        for i in range(38):
            a=sgn*R(.12,1.61)
            r=R(25.822,28.626)
            ball((r*sn(a),-r*cs(a),-1.356),(R(.818,2.77),R(.881,2.212),R(.532,1.349)),snow,q=9)
    for x in range(-18,20,3):
        G.ever((x,16.318+R(-2.62,2.534),-1.223),R(10,18),0,0,1.021,2)
    suns((-9,-3,14),'82B8FD',.877,.269)
    lamp((-19,-6,16),3175,'689DE1',11,(0,0,4))
    lamp((11,12,23),17178,'89BAFF',11,(0,0,5))
    lamp((0,-14,9),911,'FFCA99',12,(0,0,7))

def flurry():
    # An analytic swirl inside the actual volume. Each flake is a small
    # octahedron. Drag damps the vortex and gravity carries the flakes down.
    gen=np.random.default_rng(5151)
    n=1217
    a=gen.uniform(0,tau,n);r=np.sqrt(gen.uniform(.02,.993,n))*29.68
    top=centre+np.sqrt((radius-.42)**2-r*r)
    h=top-floor
    t0=gen.uniform(0.,1.,n);v=gen.uniform(1.28,3.54,n)
    size=gen.uniform(.017,.117,n)**1.11
    wave=gen.uniform(0,tau,n)
    sc=Scatter([glow('D4ECFF',1.78),glow('FFF2D7',2.317),mat('F5FCFF',.728,.04,.971)])
    for i in range(n):sc.dot((0,0,0),1.,i%3)
    ob=sc.obj(smooth=True);me=ob.data
    raw=np.array(sc.v).reshape(n,6,3)
    def fall(t):
        turns=(1-math.exp(-.238*t))*1.29
        theta=a+turns*(1+.18*np.sin(r*.52))+.033*np.sin(wave+t*1.123)
        z=(t0*h-v*t-.37*np.sin(t+wave))%h
        size0=size*np.clip(np.minimum(z,h-z)/1.83,0,1)
        c0=np.column_stack([r*np.sin(theta),r*np.cos(theta),z+floor])
        co=c0[:,None,:]+raw*size0[:,None,None]
        me.vertices.foreach_set('co',np.ascontiguousarray(co,dtype='float32').ravel())
        me.update()
    return fall

def studio():
    rng.seed(3721)
    backdrop=gradient('174454','020B20',.421,mid=(.48,'122848'))
    invisible(box((0,62,38),(285,.45,123),backdrop))
    for j in range(12):
        box((0,j*9-46,table-.68),(198,8.966,1.36),pick(planks),.147)
    # Warm strings of lights beyond the plane of focus.
    for i in range(17):
        x=-96+12*i
        strand=[]
        for j in range(12):
            xx=x+2.44*sin(j*.607+i*.552)
            z=-7.206+j*6.342+3.377*sin(i*1.714)
            y=R(48,57)
            strand.append((xx,y,z))
            ball((xx,y,z),R(.25,.761),glow(pick(['FFCA81','FFF5DA','FFB85D','FFE19A']),R(3.62,9.443)),q=8)
        line(strand,.08,brass)
    for s in (-1,1):
        for n in range(3):
            G.ever((s*(52+n*19.33),38.6+7.13*sn(n*2.),table),R(51,99),1 if n!=1 else 0,0,1.3,2)
        # Oversized pine boughs, baubles, presents and hot wax.
        for j in range(9):
            pt=(s*R(32.4,61.439),R(-27,9),table+1)
            sprig(pt,(s*R(-13,15),R(2,17),R(.53,5.6)),None,j%3,728,roll=.41*j)
        for j in range(8):
            pos=(R(31.5,53)*s,R(-28,12),table+R(1.8,4.6))
            ball(pos,R(2.1,5.2),pick([ruby,ruby,ballgold]),q=20)
        for j in range(3):
            xx=s*(45.8+7.13*j)
            Q.gift((xx,R(2,31),table),(18.3,14.2,14.18),pick([green,ruby,Q.vermilion]),gold,angle=11*j-24)
    for i,(x,y,h) in enumerate([(-40.6,-1.32,.819),(-50.2,4.71,1.25),(-46.26,-9.288,.53)]):
        root=Q.candle((x,y,table),h,r=.14);root.scale=(26.,)*3
        lamp((x,y,table+(h+.094)*26),507,'FF7A25',2.12)
    K.cocoa((42.83,-7.21,table+1.),47.6,deg(0,0,12))
    for i in range(2):K.snowcookie((39.82+4.52*i,-19.517,table+1.57+i),6.143,rot=deg(90,0,24-61*i))
    lamp((28.6,-47.6,47),11221,'FFC791',23,(16,-19,-4))
    lamp((-43.25,8.29,54),14238,'FFAC5A',24,(-29,4,0))
    lamp((-15,-51,12),4652,'F3D0A7',21,(0,-27,-6))
    lamp((39,11,45),9183,'B7DDFF',13,(0,0,19))
    for light in B.data.lights:
        if light.type in ('SUN','AREA') and (light.type=='SUN' or light.size>=10):
            light.specular_factor=.075
    for o in B.data.objects:
        if o.type=='LIGHT' and o.data.type=='AREA' and o.data.size>=10:
            o.visible_glossy=False
    # Fine botanical collars, two turned brass lines and wax droplets.
    for i,(x,y,h) in enumerate([(-40.6,-1.32,.819),(-50.2,4.71,1.25),(-46.26,-9.288,.53)]):
        for w in [1.328,1.742]:
            ring((x,y,table+w),3.657,.081,gold,q=60)
        for j in range(7):
            a=tau*j/7+.36*i
            z=table+(h+.019)*26
            d=R(.414,2.184)
            ball((x+3.59*sn(a),y-3.59*cs(a),z-d*.5),(.264,.241,d*.5),Q.wax,q=10)

def build():
    expose('88A9D7',.18,-.07)
    park();dome();inscription();studio();snowfall=flurry()
    C.cam.data.clip_end=370
    def pose(i):
        u=i/(TOTAL-1)
        t=i/60
        pan=sm(min(1,u*1.196))
        v=.224*u+.776*pan
        theta=.15*sn(pi*1.32*u)+.014
        dist=55.18+106.89*v
        x=theta*dist
        z=5.246+27.432*v-6.102*sin(pi*u)
        aimz=9.291+1.285*v
        lens=40.46+1.58*v-5.64*sn(pi*v)
        camera((x,-dist,z),(0,0,aimz),lens,.113-.077*v,(0,-5.24,7.443))
        snowfall(t);Q.flicker(t)
        for j,(ob,a) in enumerate(Q.filaments):
            ob.scale.z=1+.088*sn(5.831*t+a*1.74)
    # A higher sample count plate for the personalized photograph. The lens
    # and projection are identical to the last frame of the dolly.
    if variant=='souvenir':
        pose(TOTAL-1)
        B.context.view_layer.update()
        matrix=C.cam.calc_matrix_camera(B.context.evaluated_depsgraph_get(),x=1920,y=1080) @ C.cam.matrix_world.inverted()
        save_meta('dome',dict(proj=[list(v) for v in matrix],radius=radius,centre=centre,floor=floor))
        plate('souvenir')
        return
    for i in ([0,257,489,686] if variant=='preview' else range(TOTAL)):
        out=directory/'orb'/f'{i:04d}.png'
        if out.exists() and out.stat().st_size>10000:continue
        pose(i);plate('orb/'+str(i).zfill(4))
