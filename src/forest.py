from craft import *
import craft as C
from mathutils import noise as ns
from numpy import sin as sn,cos as cs
import numpy as np
frontal=(pi/2,0,0)
def seqspace(n):return [i/(n-1) for i in range(n)]
def rough(x,y,z=0):return ns.noise((x+44.27,y-11.89,z+3.606),noise_basis='PERLIN_NEW')
def arrmesh(vertices,faces,colors,idx=None,name='Needles',par=None,smooth=False):
    me=B.data.meshes.new(name)
    v=np.ascontiguousarray(vertices,dtype=np.float32).reshape(-1,3)
    f=np.ascontiguousarray(faces,dtype=np.int32)
    me.vertices.add(v.shape[0]);me.vertices.foreach_set('co',v.ravel())
    me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*f.shape[1])
    for m in colors:me.materials.append(mat(m))
    if idx is not None:me.polygons.foreach_set('material_index',np.asarray(idx,dtype=np.int32).ravel())
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
    me.update()
    return mob(me,zero,parent=par)
def grid(x,y,z,m,par=None,name='Hills',wrap=False,rev=False):
    x,y,z=np.broadcast_arrays(x,y,z);n,k=z.shape
    a=np.arange((n-1)*k).reshape(n-1,k)
    b=a//k*k+(a+1)%k
    if not wrap:a=a[:,:-1];b=b[:,:-1]
    f=np.stack([a,b,b+k,a+k],axis=2).reshape(-1,4)
    if rev:f=f[:,::-1]
    return arrmesh(np.stack([x,y,z],axis=2),f,[m],par=par,smooth=True,name=name)
def allmats():
    global gold,ebony,bronze,bronzedark,snow,planks,trim,brick,cedar,green,cran,scarlet,pine,bough,lights,ivory,walnut,brass,ruby,ballgold,copper,ice,porcelain,deep,navy,warm,linen,barkM,softgold,crystal,treegeo,smalltree
    gold=metal('F9C060',.22);brass=metal('E2A951',.285);bronze=metal('B9783D',.31);bronzedark=metal('744B32',.36)
    ballgold=mat('FFB541',.154,.77,.048,'lacquer');ruby=mat('D3081C',.177,.48,.025,'glaze')
    ebony=metal('29272A',.37);copper=metal('C87D4F',.26)
    snow=mat('E9F4FF',.74,kind='snow');ice=mat('B7D9F3',.19,.25,.032,'glaze')
    pine=[mat(c,.65,0,.026) for c in ('0F3528','16422C','225B3B','3A6C41','285436','315C42')]
    bough=[mat(c,.66,0,.012) for c in ('061D20','0D2926','113936','154238','0E342A')]
    barkM=bark('49332D')
    planks=[wood(c) for c in ('90482B','7F3E26','A75A35','7C412A','934E30','8B482E')]
    brick=[mat(c,.79,kind='clay') for c in ('773832','823C2C','8C4739','924432','7B3E38','763B2D','904332')]
    cedar=wood('B46C3F');trim=wood('583020');walnut=wood('42251C');deep=wood('28191B')
    green=wood('12433D');navy=wood('143831')
    cran=wood('86202B');scarlet=mat('BD0D1D',.4,.09,.024,'velvet')
    lights=[glow('FFD991',6.9),glow('FFB154',5.55),glow('FFE5B0',8.),glow('FFCE75',6.5)]
    warm=glow('FFAA42',3.2);ivory=mat('F8E3B2',.41);porcelain=gloss('F8E9D1');linen=felt('D0AA7C')
    softgold=mat('FFBA4F',.36,.41,.42);crystal=mat('F0E7D7',.18,.13,.06,'glaze')
    treegeo={};smalltree={}
def choose(x):return pick(x) if type(x)==list else x
def fairy(points,count,size=.041,par=None,cord=True,colors=None,drop=.04,bulb=1.13,sockets=True):
    colors=colors or lights
    if cord:line(points,size*.195,'282022',par,res=4,bev=1)
    for i in range(count):
        u=(len(points)-1)*(i+.5)/count;j=int(u);v=u-j
        x,y,z=V(points[j]).lerp(V(points[j+1]),v)
        a=R(.71,1.12);r=size*a
        if sockets:
            beam((x,y,z),(x,y,z-drop),r*.56,bronzedark,par,q=8)
        ball((x,y,z-drop-r*.62),(r,r,r*bulb),pick(colors),par,q=6)
def swag(a,b,h,n=21,amp=0):
    return [V(a).lerp(V(b),u)+V((0,amp*sin(pi*u),-4*h*u*(1-u))) for u in seqspace(n)]
def straight(a,b,n=9):return [V(a).lerp(V(b),u) for u in seqspace(n)]
def spruce_sprig(seed=0,tips=820,shade='pine'):
    # Branch is modelled in local space, with the stem following +Y.
    key=(seed,tips,shade)
    if key in treegeo:return treegeo[key]
    r=np.random.default_rng(seed+2359)
    vlist=[];flist=[];idx=[];lo=0
    cl=(pine if shade=='pine' else bough)+[barkM]
    nodes=[]
    def rod(a,b,d,k):
        nonlocal lo
        a=np.array(a);b=np.array(b);right=np.array([(b-a)[1],-(b-a)[0],0.])
        right/=np.linalg.norm(right)+1e-12
        z=np.array([0,0,1.])
        vlist.append(np.array([a+d*right,a-d*right,a+z*d,b]));flist.append(np.array([[0,1,3],[2,0,3],[1,2,3]])+lo);lo+=4;idx.extend([k]*3)
    def main(t):return np.array([.012*sin(t*4+seed)*t,t,-.159*t+.216*t**3])
    for i in range(10):rod(main(i/10),main((i+1)/10),.015*(1-.058*i),len(cl)-1)
    for side in (-1,1):
        for j in range(9):
            u=.06+j*.093+r.uniform(-.031,.031)
            a=main(u);b=a+np.array([side*(1-u)**.64*r.uniform(.213,.361),(.165+.122*(1-u))*r.uniform(.61,1.22),(.079+r.uniform(-.084,.13))*(1.32-u)])
            nodes.append((a,b));rod(a,b,.006,len(cl)-1)
            for s in (-1,1):
                g=R(.32,.68);c=a+g*(b-a)
                e=c+(b-a)*r.uniform(.23,.48)+np.array([s*.048,.02*s,r.uniform(.008,.066)])
                nodes.append((c,e));rod(c,e,.004,len(cl)-1)
    for j in range(6):nodes.append((main(.20+j*.13),main(.35+j*.13)))
    zn=np.array(nodes);L=np.linalg.norm(zn[:,1]-zn[:,0],axis=1)
    n=tips
    st,ed=zn[r.choice(len(nodes),n,p=L/L.sum())].transpose(1,0,2)
    d=ed-st;d/=np.linalg.norm(d,axis=1)[:,None]
    x=np.cross(d,np.array([0,0,1.]));x/=np.linalg.norm(x,axis=1)[:,None]
    y=np.cross(x,d)
    f=r.uniform(.01,1.06,(n,1));at=st+(ed-st)*f
    a=r.uniform(0,tau,(n,1));cs1=cs(a);sn1=sn(a)
    direction=(x*cs1+y*sn1)*r.uniform(.031,.075,(n,1))+d*r.uniform(.033,.102,(n,1))
    wid=(y*cs1-x*sn1)*r.uniform(.0034,.0073,(n,1))*min(2.44,(1420/tips)**.45)
    vlist.append(np.stack([at-wid,at+wid,at+direction+np.array([0,0,.017])],1).reshape(-1,3));flist.append(np.arange(3*n).reshape(n,3)+lo)
    idx.extend((r.integers(0,len(cl)-1,n)).tolist())
    o=arrmesh(np.concatenate(vlist),np.concatenate(flist),cl,idx,'Balsam sprig')
    me=o.data;B.data.objects.remove(o,do_unlink=True)
    treegeo[key]=me;return me
def sprig(p,vec,par=None,seed=0,n=650,shade='pine',roll=0,wide=1):
    v=V(vec);l=v.length
    o=mob(spruce_sprig(seed,n,shade),p,v.to_track_quat('Y','Z')@Quaternion((0,1,0),roll),par,scale=(l*wide,l,l))
    return o
def garland(points,r,par=None,density=1,balls=True,bulbs=True,detail=0,swagdir=-1):
    points=list(map(V,points))
    line(points,.22*r,mat('112B20'),par)
    d=sum((b-a).length for a,b in zip(points,points[1:]))
    count=int(d/r*4*density)
    if count<2:return
    for i in range(count):
        u=(i+.28)/count*(len(points)-1);j=int(u)
        a=points[j];b=points[j+1];p=a.lerp(b,u-j)
        l=(b-a).normalized();no=V((0,-1,0));ort=l.cross(no)
        u=i*2.424;w=ort*cos(u)+no*sin(u)
        v=(l*(swagdir*R(.32,.97))+w*R(.86,1.21))*r
        sprig(p-l*swagdir*.26*r,v,par,i%4,[380,880,1360][detail],'pine',R(-1,1),1.25)
        if balls and i%3==1:
            t=R(-1.2,1.2);ofs=no*(.92*cos(t))+ort*(.97*sin(t));s=R(.14,.37)*r
            ball(p+ofs*r,s,pick([ruby,ballgold,ruby,softgold]),par,q=9)
    if bulbs:fairy([p+V((0,-r*.94,0)) for p in points],round(d/(r*1.14)),r*.125,par,drop=.06*r,sockets=False)
def ribbon(points,width,m,par=None,normal=(0,-1,0),twists=None,ww=None,border=None,curv=.07):
    pts=[];orig=list(map(V,points));tws=twists or [0]*len(orig);ws=ww or [1]*len(orig)
    def cat(arr,i,t):
        a,b,c,d=arr[max(i-1,0)],arr[i],arr[i+1],arr[min(i+2,len(arr)-1)]
        return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
    for i in range(len(orig)-1):
        for j in range(7):
            t=j/7;pts.append((cat(orig,i,t),cat(tws,i,t),cat(ws,i,t)))
    pts.append((orig[-1],tws[-1],ws[-1]))
    v=[];f=[];ed=[[],[]];n=6
    for i,(p,t,w) in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)][0]-pts[max(i-1,0)][0]).normalized()
        wd=(Quaternion(d,t)@d.cross(V(normal))).normalized()
        no=wd.cross(d).normalized()
        for j in range(n+1):
            u=j/n*2-1;ver=p+(wd*(u*.5)+no*curv*(1-u*u))*width*w;v.append(ver)
            if j in (1,n-1):ed[int(j>1)].append(ver+no*width*.012)
            k=i*(n+1)+j
            if i*j>0:f.append((k-n-2,k-n-1,k,k-1))
    o=mesh(v,f,m,par=par,smooth=True,name='Silk ribbon')
    mod=o.modifiers.new('Silk weave','SOLIDIFY');mod.thickness=width*.02
    if border:
        for ps in ed:line(ps,width*.011,border,par,smooth=False,bev=1)
    return o
def bow(p,s,par=None,rot=zero,m=None,drop=1,border=None):
    m=m or scarlet
    root=empty(p,par,rot,'Bow',s)
    for side in (-1,1):
        ribbon([(side*x,y,z) for x,y,z in [(0,0,0),(.27,.018,.128),(.556,.03,.24),(.646,-.07,.202),(.539,-.18,.137),(.308,-.18,.109),(.061,-.121,.02)]],.245,m,root,twists=[0,.22,.16,.51,.28,0,0],ww=[.38,.88,1.18,1.12,1.15,.85,.39],border=border,curv=.116)
        ribbon([(side*x,y,z*drop) for x,y,z in [(0,0,0),(.151,-.061,-.127),(.221,-.09,-.327),(.31,-.038,-.549),(.469,-.061,-.749),(.477,-.128,-.829)]],.237,m,root,twists=[0,.11,.21,.53,-.23,-.33],ww=[.58,.81,.91,.98,1.11,1.03],border=border,curv=.089)
    box((0,-.116,0),(.253,.25,.249),m,.086,root,deg(0,7,0),6)
    return root
def bell(p,r,par=None,rot=zero,m=None):
    m=m or brass
    root=empty(p,par,rot,'Bell',r)
    lathe(zero,[(.12,1.43),(.398,1.371),(.51,1.21),(.589,.81),(.696,.447),(.908,.207),(.994,.111),(1,.042),(.956,0),(.843,.034),(.644,.31),(.526,.616),(.41,1.109),(.27,1.217),(.04,1.217)][::-1],m,root,seg=48)
    for z,rad,w in [(.123,.984,.046),(.341,.798,.024),(1.19,.535,.05)]:ring((0,0,z),rad,w,gold,root)
    ring((0,0,1.562),.178,.054,bronze,root,frontal)
    cyl((0,0,.55),.046,1.17,bronze,.01,root)
    ball((0,0,-.022),.252,gold,root)
    return root
def roundwindow(p,r,par=None):
    pivot=empty(p,par,scale=r)
    cyl(zero,1,.065,glow('FF9E3D',2.45),.02,pivot,frontal,80)
    for k,th,m,y in [(1.025,.127,walnut,-.064),(1.045,.093,cedar,-.113),(.963,.032,gold,-.172),(.711,.035,trim,-.128)]:
        ring((0,y,0),k,th,m,pivot,frontal,q=80)
    for i in range(8):
        a=pi*i/4
        beam((0,-.095,0),(.963*sin(a),-.095,.963*cos(a)),.03,trim,pivot,q=10)
    star((0,-.149,0),.532,bronze,pivot,depth=.17)
    star((0,-.2,0),.417,glow('FFE1A8',5.5),pivot,depth=.13)
    return pivot
def lampion(p,s,par=None,lit=True,hanging=False):
    root=empty(p,par,scale=s)
    for z,r,h,m in [(0,.25,.052,ebony),(.063,.22,.081,bronzedark),(.1,.214,.029,brass),(.579,.271,.027,brass),(.622,.288,.069,ebony),(.662,.277,.032,bronzedark),(.808,.082,.068,ebony)]:
        box((0,0,z),(r*2,r*2,h),m,.016,root)
    for a in [-1,1]:
        for b in [-1,1]:
            beam((.177*a,.177*b,.063),(.226*a,.226*b,.617),.017,ebony,root,q=10)
    lathe((0,0,.656),[(.39,0),(.285,.069),(.129,.13),(.092,.161)],ebony,root,deg(0,0,45),4,smooth=False)
    ring((0,0,.908),.092,.018,brass,root,frontal)
    ball((0,0,.846),.05,gold,root)
    if hanging:
        lathe((0,0,.608),[(.075,-.104),(.058,-.031),(.068,.021)],brass,root)
        ball((0,0,.355),(.102,.102,.164),glow('FFD26E',7.4),root)
    else:
        cyl((0,0,.229),.128,.256,mat('FFE3B2',.55,emit=.44),.017,root)
        ball((0,0,.43),(.028,.028,.075),glow('FFC24B',12),root)
    if lit:lamp((0,-.044,.383),25*s*s,'FFAC4E',.14*s,par=root)
    return root

def snowfir(p,h,par=None,wide=1,shape=0,detail=0,load=1):
    key=(shape,detail,load)
    root=empty(p,par,deg(0,0,R(0,360)),'White fir',(h*wide,h*wide,h))
    if key in smalltree:
        for me,pos,rot,scale in smalltree[key]:mob(me,pos,rot,root,scale=scale)
        return root
    logs=[]
    def keep(o):
        o.parent=root;logs.append((o.data,o.location.copy(),o.rotation_euler.copy(),o.scale.copy()))
    keep(beam((0,0,-.045),(0,0,.92),.024,barkM,root,.009))
    count=14 if detail else 12
    for level in range(count):
        u=level/(count-1)
        z=.089+.842*(1-(1-u)**1.39)+R(-.011,.011);r=.224*(1-u)**1.02+.032
        ns=[42,78,100][detail];a=np.arange(ns)*tau/ns
        ph=R(0,tau);phase=R(-2,2)
        fr=round(11-u*6)
        lob=np.cos(fr*a+ph+.44*np.cos(3*a))
        edge=1+.168*lob+.084*sn(a*3+ph)+.037*cs(17*a+phase)+.064*cs(5*a+phase)+.027*cs(22*a)
        base=z+.06*r*cs(a*2+ph)-.07*r*lob+.038*r*cs(4*a+phase)
        for k,m in enumerate([pick(bough),snow]):
            if k and not load:continue
            prof=([(.021,-.11),(.56,-.174),(.84,-.137),(1,-.03),(.93,.034),(.69,.202),(.41,.44),(.162,.62),(.008,.696)] if k==0 else [(.039,.025),(.494,.012),(.699,.053),(.863,.102),(.825,.158),(.711,.215),(.619,.289),(.463,.469),(.292,.624),(.148,.716),(.045,.758),(.015,.768)])
            uv=np.array(prof);s=uv[:,0:1];zv=uv[:,1:2]
            rd=r*s*(1+(edge-1)*s**.67)*(1 if not k else .761+.214*load)
            x=rd*cs(a);y=rd*sn(a)
            high=(.98+.23*u)*r
            if level==count-1:high=(1.015-z)*1.34
            tz=z+zv*high+(base-z)*s+.018*r*cs(7*a-2*s+ph)*s+(.009*load if k else 0)
            keep(grid(x,y,tz,m,root,'Pine snow',True))
        if detail:
            for j in range(fr):
                t=(j*tau-ph)/fr;d=V((cos(t),sin(t),0))
                for K in range(2 if detail>1 and j%2==1 else 1):
                    v=d*r*R(.74,.97)+V((r*R(-.22,.22),r*R(-.22,.22),r*R(-.178,.044)))
                    keep(sprig(V((0,0,z+r*.067))+d*r*.27,v,root,j%3,[180,320,480][detail],'bough',R(-.71,.71),.91))
    smalltree[key]=logs
    return root
def ridge(y,h,material,phase):
    n=460;v=[];f=[]
    for i in range(n):
        x=-85+i*170/(n-1)
        t=h*(.85+.37*sin(x*.31+phase)+.24*sin(x*.51+phase)+.139*cos(x*1.03+phase)+.096*sin(2.1*x-phase)+R(-.053,.052))
        v.extend([(x,y,-3),(x,y,t)])
        if i:f.append((i*2-2,i*2,i*2+1,i*2-1))
    return invisible(mesh(v,f,material))
def night():
    g=gradient('3E729D','040A21',.74,mid=(.38,'112952'))
    invisible(box((0,66,21),(230,.15,53),g))
    # stars & blue hour
    sc=Scatter([glow('ABD7FF',2.2),glow('DBE6FF',3.3),glow('8DBBFF',1.8),glow('FFE1A8',2.7)])
    for i in range(650):
        x=R(-48,48);z=R(2.5,36)
        sc.dot((x,61,z),R(.006,.032),rng.randint(0,3))
    invisible(sc.obj(smooth=True))
    for j in range(3):ridge(49-j*12,6.45-j*.65,glow(['50739E','385887','193A61'][j],.66),1.96*j)
    # silhouette spruces
    for row in range(3):
        far=23-row*4.25
        sc=Scatter([glow(c,.54) for c in [('26476E','2E507D'),('1F3861','163456'),('0F2841','112845')][row]])
        for i in range(143):
            x=-21+i*.301;y=R(far-1,far+1);h=R(1.3,5.6)+1.5*sin(x*.8+row);z=1+.86*cos(x*.42+row)
            k=i%2
            for j in range(9):
                w=(1-j*.081)*h*R(.085,.17)
                sc.push([(x-w,y,z+(j-2)*.12*h),(x+w,y,z+(j-2)*.12*h),(x,y,z+(1.33+j)*.104*h)],[(0,1,2)],k)
        invisible(sc.obj())
    for i in range(78):
        s=pick([-1,1]);x=R(5.5,16)*s
        y=R(8,15);z=R(1,3.8)
        ball((x,y,z),R(.018,.075),pick([warm]+lights),q=6)
def snowy_ground():
    x,y=np.meshgrid(np.linspace(-21,21,491),np.linspace(-18,20,456))
    a=abs(x-.24*sn(y*.6));edge=np.clip((a-1.42-.042*y)/1.77,0,1)
    z=-.43+.03*cs(3.35*x+y)+.017*sn(6*x+y*.9)+.024*sn(y*7-x+sn(x*3+y))+.013*sn(x*12+y*5)*cs(y*13-x)
    z+=edge*(.31+.075*cs(y*1.42)+.149*cs(x*2+sn(y*.42))+.061*cs(y*.96-x*2.88)+.098*sn(5*x+y*1.48))
    z+=np.clip((y-1)*.164,0,2.4)+np.clip((abs(x)-5)*.046,0,1.3)+np.clip((-y-8)*.026,0,.94)
    # leave room for the folding walls
    z=np.where((abs(x)<7.69)&(y<.38)&(y>-5.1),np.minimum(z,-.067),z)
    # individual footprints
    for j in range(14):
        px=(-1)**j*.148+.64*sin(j*.39);py=-1.38-j*.627
        dx=x-px+.09*(y-py)
        z-=.092*np.exp(-((dx/.123)**4+((y-py)/.236)**4))
    z=np.where((abs(x)<4.69)&(y>-.32)&(y<6.4),np.minimum(z,-.18),z)
    grid(x,y,z,snow,name='Snowdrifts')
def grove():
    for s in (-1,1):
        for j in range(16):
            x=s*R(8.99,16);y=R(4.5,12.4)
            snowfir((x,y,R(-.73,.54)),R(3.7,9.33),wide=R(.69,1.3),shape=j%3)
        for j,(x,y,h,w) in enumerate([(6.85,2.79,8.5,1.06),(8.44,-.21,6.11,.96),(7.13,-.02,4.12,.96),(5.63,1.04,3.22,.9),(8.15,-5.15,4.28,.97),(8.5,-4.21,6.8,.99),(6.33,-5.69,2.79,.93),(5.581,-5.92,1.8,.81),(4.86,-6.29,1.27,1.04),(3.86,-6.72,.79,1.07)]):
            snowfir((s*(x+.977 if j<4 else x),y,-.19),h*R(.86,1.07),wide=w,shape=j%3,detail=1 if j<4 else 2)
        for i in range(39):
            x=s*R(4.44,11.41);y=pick([R(-6.25,-5.1),R(.55,4)])
            ball((x,y,-.14),(R(.38,1.19),R(.45,.99),R(.27,.57)),snow,q=10)
        for i in range(9):
            x=s*R(2.32,5.66);y=R(-7.3,-4.92)
            p=V((x,y,-.22))
            for j in range(4):
                v=V((R(-.54,.54),R(-.38,.38),R(.39,.81)))
                line([p,p+v*.63,p+v],.012,trim,rad=[1,.72,.24])
                for k in range(3):
                    a=p+v*R(.58,.93);b=a+V((R(-.148,.148),0,R(.065,.191)))
                    beam(a,b,.006,trim,r2=.003,q=6)
                    for g in range(3):ball(b+V((R(-.031,.031),R(-.025,.025),R(-.02,.024))),.027,ruby,q=6)
def outside():
    night();snowy_ground();grove()
    suns((-7,2,11),'A1C4F9',.85,.224)
    lamp((-7,-5,9),670,'8FC4FF',6,(1,-.9,0))
    lamp((4,4,10),1370,'7DA2FF',5.5,(1,-2,1.4))
