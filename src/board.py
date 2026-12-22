from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from entry import *
from bpy_extras.object_utils import world_to_camera_view

def px(v):
    u=world_to_camera_view(C.scene,C.cam,V(v))
    return [round(1920*u.x,3),round(1080*(1-u.y),3)]
def quad(ob,w,h):
    return [px(ob.matrix_world@V((x*w*.5,0,z*h*.5))) for x,z in [(-1,1),(1,1),(1,-1),(-1,-1)]]
def shot(f):
    doorpose(335)
    if f<=28:
        u=prog(f,0,28)
        T.setphotos([u]*4)
    elif f==29:
        T.lightstar(1)
    else:
        Q.flicker(335/24+(f-30)/18)
    B.context.view_layer.update()
    return {'pics':[quad(o[-1],T.pw,T.ph) for o in T.frames],'gifts':[px(c.matrix_world@V((0,-.335,.28))) for c,*_ in G.boxes],'star':px(T.toppers[-1].matrix_world.translation)}
def main():
    a=args();job,frames,width,samples=a[:4]
    stage()
    C.scene.render.resolution_x=1920;C.scene.render.resolution_y=1080
    data={}
    for f in seq(frames):
        data[f]=shot(f)
        out=P/(a[4] if len(a)>4 else 'tests')/(job+'_%04d.png'%f)
        if 'resume' in a and out.exists(): continue
        if f<=28 and 'crop' in a:
            r=scene.render;r.use_border=True;r.use_crop_to_border=True
            r.border_min_x=.30;r.border_max_x=.70;r.border_min_y=1/4;r.border_max_y=.75
        elif f>=30:
            r=scene.render;r.use_border=True;r.use_crop_to_border=True
            r.border_min_x=.15625;r.border_max_x=.3125;r.border_min_y=2/9;r.border_max_y=.5
        else:C.scene.render.use_border=False
        render(out,int(width),int(samples))
    (P/'render'/(job+'.json')).write_text(json.dumps(data),encoding='utf8')
if __name__=='__main__':main()
