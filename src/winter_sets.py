"""Pawlight · original winter locations, independent Cycles stills and animation plates.
Examples: Blender -b -t 7 -P src/winter_sets.py -- yard 960 5 cpu preview 5
          Blender -b -P src/winter_sets.py -- yard 1920 56 gpu plates all
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from craft import *
import craft as C
import forest as F
from bpy_extras.object_utils import world_to_camera_view
job,width,samples,device,folder,variant=args()[:6]
W,N=int(width),int(samples)
directory=P/"render"/"winter"/folder
directory.mkdir(parents=True,exist_ok=True)
scene=setup("89ACED",.41,.2)
if device=="cpu":
    scene.cycles.device='CPU'
    scene.cycles.denoising_use_gpu=False
scene.render.fps=60
scene.render.resolution_x=W
scene.render.resolution_y=round(W*9/16)
scene.cycles.adaptive_threshold=.027 if N>=32 else .052
scene.cycles.adaptive_min_samples=min(N,6 if N>20 else 3)
F.allmats()
from forest import *
import stone as S
S.palette()
import room as Q
Q.mantlewood()
import garden as G
import tree as T

def expose(c,e,x):
    bg=next(i for i in scene.world.node_tree.nodes if i.type=='BACKGROUND')
    bg.inputs[0].default_value=rgb(c)
    bg.inputs[1].default_value=e
    scene.view_settings.exposure=x

def px(v):
    u=world_to_camera_view(scene,C.cam,V(v))
    return [round(1920*u.x,2),round(1080*(1-u.y),2)]

def alpha(enabled=True):
    scene.render.film_transparent=enabled
    scene.render.image_settings.color_mode="RGBA" if enabled else "RGB"

def crop(rect=None):
    r=scene.render
    r.use_border=r.use_crop_to_border=bool(rect)
    if rect:
        x0,y0,x1,y1=rect
        r.border_min_x=x0/1920
        r.border_max_x=x1/1920
        r.border_min_y=1-y1/1080
        r.border_max_y=1-y0/1080

def hide(root,hidden=True):
    for ob in root.children_recursive: ob.hide_render=hidden
    root.hide_render=hidden

def plate(name,n=0,res=0):
    path=directory/(name+".png")
    print("Rendering",name,len(B.data.objects),flush=True)
    render(path,res or W,n or N)

def save_meta(name,data):
    print(name,str(data)[:750],flush=True)
    (directory/(name+".json")).write_text(json.dumps(data,ensure_ascii=False),encoding="utf-8")

def switch(groups, active):
    for name,g in groups.items():hide(g, name not in active)

def group(name,fn,*a):
    start=set(C.collection.objects)
    root=empty(name=name)
    fn(*a)
    for obj in set(C.collection.objects)-start-{root}:
        if not obj.parent:obj.parent=root
    return root

def run():
    from importlib import import_module
    mod=import_module("snow_"+job)
    mod.build()

if __name__=="__main__":
    sys.modules["winter_sets"]=sys.modules[__name__]
    run()

