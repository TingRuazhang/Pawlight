"""Cinematic gingerbread and winter garden inserts.
Icing travels along Bézier cords. Sugared beads follow independent arcs from
above ending at their own sockets. Each rigid biscuit jumps from planted feet.
"""
from winter_sets import *

def series(ids,pose,proof=False):
    for cut,count in ids.items():
        tracked=cut in ('windows','cocoa','icing')
        steam=[]
        for i in ([0,int(count*.48),count-1] if proof else range(count)):
            path=directory/cut/(str(i).zfill(4)+'.png')
            done=path.exists() and path.stat().st_size>10000
            if done and not tracked:continue
            pose(cut,i/(count-1))
            if tracked:
                # The cup is bolted to the worktop. Project a vertical plume
                # with the current lens, even on a resumed rendering.
                B.context.view_layer.update()
                steam.append([*px((1.68,.041,.59)),*px((1.68,.041,1.05))])
            if done:continue
            plate(cut+'/'+str(i).zfill(4))
        if tracked and not proof:save_meta('cup_'+cut,steam)
def bake(proof=False):
    import snow_kitchen as K
    K.rig();K.kitchen();K.cottage()
    pipe=group('Piping bag',K.snow)
    sweets=group('Candied cherries',K.sweets,0)
    windows=group('Sweethearts',K.lights_on)
    B.context.view_layer.update()
    cookies=[];candy=[];cream=[];shines=[]
    trims=[(o,o.scale.copy()) for o in windows.children if o.type!='LIGHT' and not o.name.startswith('Biscuit')]
    for o in sorted(windows.children_recursive,key=lambda o:o.name):
        if o.name.startswith('Biscuit') and o.type=='EMPTY':
            cookies.append((o,o.location.copy(),o.rotation_euler.copy()))
        if o.type=='LIGHT':shines.append((o,o.data.energy))
    for ob in sorted(pipe.children,key=lambda o:o.name):
        a,b,d=ob.location[:]
        if ob.type=='CURVE':
            spec=ob.data.splines[0]
            p0=spec.bezier_points[0].co if spec.type=='BEZIER' else spec.points[0].co.xyz
            a,b,d=p0[:3]
        offset=.08+.59*clamp((2.02-d)/1.726)+.11*clamp((b+.82)/1.65)+.076*abs(a)
        cream.append((ob,ob.scale.copy(),offset,ob.type=='CURVE'))
    for ob in sorted(sweets.children,key=lambda o:o.name):
        x,y,z=ob.location
        time0=.09+.26*clamp((2.1-z)/1.78)+.13*abs(x)+R(-.082,.141)+(.128 if x<0 else 0)
        free=ob.type not in ('CURVE','LIGHT') and z>.83
        candy.append((ob,ob.location.copy(),ob.scale.copy(),min(time0,.628),free,R(-.211,.211)))
    def pose(cut,t):
        u=t*.36+.64*sm(t)
        frosting=t if cut=='icing' else 1
        sugar=t if cut=='drops' else 0 if cut=='icing' else 1
        lights=t if cut=='windows' else 0 if cut in ('icing','drops') else 1
        for ob,sz,t0,curved in cream:
            w=prog(frosting,t0-.06,t0+.134)
            if curved:
                ob.data.bevel_factor_end=max(.0001,w)
                ob.scale=sz*max(.0001,clamp(w*8))
            else:ob.scale=sz*max(.0001,w)
        for ob,start,sz,t0,fall,dx in candy:
            u0=clamp((sugar-t0)*3.1)
            w=sm(u0)
            if fall:
                ob.location=start+V((dx*(1-u0),-.406*(1-u0),.924*(1-u0*u0)))
                ob.scale=sz*max(.0001,sm(3.2*u0))
            else:ob.scale=sz*max(.0001,w)
        for ob,v in shines:ob.data.energy=v*prog(lights,.158,.325)*(1+.05*sin(21*t))
        for ob,sz in trims:
            ob.scale=sz*max(.0001,prog(lights,.147,.289))
            ob.hide_render=lights<.147
        for j,(ob,p,rot) in enumerate(cookies):
            v=clamp((lights-.193-.132*j)/.39)
            f=(t*2.7+j*.51)%1 if cut=='biscuit' else 0
            hop=clamp((f-.28)/.627)
            rise=4*hop*(1-hop) if cut=='biscuit' else 0
            ob.scale=(max(.0001,[.408,.463][j]*sm(1.38*v)),)*3
            ob.location=p+V((0,-.153*(1-sm(v)),.316*4*v*(1-v)+.073*rise))
            ob.rotation_euler.y=rot.y+(1 if j else -1)*(.51*(1-sm(v))+.122*rise*sin(tau*f))
            ob.rotation_euler.z=rot.z+.083*rise
        if cut=='icing':
            camera((2.326-.71*u,-4.117-.623*u,3.98-.856*u),(.087,-.167,1.236-.082*u),43.72-3.1*u,.992,(.246,-.551,1.663-.453*u))
        if cut=='drops':
            camera((.647+1.854*u,-3.161-.147*u,2.079+.088*u),(.214,-.385,1.571-.236*u),52.27,.984,(.258,-.647,1.513))
        if cut=='windows':
            camera((1.66-2.329*u,-5.154-.674*u,1.766+.27*u),(.012,-.35,1.102-.051*u),43.6-1.6*u,.99,(0,-.727,1.06))
        if cut=='biscuit':
            camera((-1.343+1.546*u,-3.134-.496*u,1.112-.244*u),(-.227+.378*u,-.691,.65),47.74,.841,(-.432+.772*u,-.845,.774))
        if cut=='cocoa':
            camera((2.057+.911*u,-2.862-.173*u,1.535-.204*u),(1.644-.062*u,.152,.428),46.714+2.921*u,.751,(1.631,-.181,.454))
    series(dict(icing=196,drops=143,windows=169,cocoa=180,biscuit=144),pose,proof)
def beanie(proof=False):
    import snow_yard as Y
    Y.rig();Y.environment()
    b=Y.lump((0,0,.495),.589,14);h=Y.lump((0,0,1.36),.423,21)
    Y.trimmings()
    scarf=group('Handknit scarf',Y.scarf,0);hat=group('Winter cap',Y.hat,0)
    bird=B.data.objects.get('Robin');here=bird.location.copy();base=bird.rotation_euler.copy()
    def pose(cut,t):
        u=.372*t+.628*sm(t)
        v=prog(t,.16,.597) if cut=='cap' else 1
        tilt=sin(tau*2.31*clamp((t-.597)/.41))*exp(-6*max(0,t-.597)) if cut=='cap' else 0
        hat.location=(.236*(1-v),-.146*(1-v),1.566*(1-v)+.057*abs(tilt))
        hat.rotation_euler.y=.414*(1-v)+.027*tilt
        scarf.scale=(1,1,1)
        scarf.location.z=0
        if cut=='robin':
            v2=clamp((t-.138)/.299);jump=4*v2*(1-v2)
            v3=prog(t,.53,.852)
            bird.location=here+V((.019*jump,-.003*jump,.093*jump))
            bird.rotation_euler.z=base.z+.377*sm(v2)-.713*v3
            bird.rotation_euler.x=base.x-.133*jump+.075*v3*sin(24.1*t)
            camera((-1.98+.574*u,-1.725-.539*u,1.204+.183*u),(-.81+.155*u,0,1.164+.073*u),56.581-5.377*u,1.127,(-.978+.114*u,-.038,1.161))
        else:
            camera((.664-.987*u,-4.929+.512*u,1.87-.463*u),(-.024,.028,1.185+.051*u),41.52+1.92*u,1.288,(0,-.389,1.328))
    series(dict(cap=166,robin=134),pose,proof)
def build():
    if variant in ('bake','cakeproof'):bake(variant=='cakeproof')
    elif variant in ('beanie','birdproof'):beanie(variant=='birdproof')
    else:raise KeyError(variant)

