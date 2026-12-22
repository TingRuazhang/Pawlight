"""Cinematic detail shots filmed inside the same original 3-D great hall.
Camera travel is in room coordinates. We sample the lens, lamps, flame and
pendulous frames directly for each exposure.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from inside import *
import bears as soft
import hall_gifts_placed as PL
shot,w,n,device,dir=args()[:5]
w,n=int(w),int(n)
if device=='cpu':
    C.scene.cycles.device='CPU';C.scene.cycles.denoising_use_gpu=False
C.scene.render.fps=60
C.scene.cycles.adaptive_threshold=.043
C.scene.cycles.adaptive_min_samples=4
C.scene.render.image_settings.compression=11
out=P/'render'/'winter'/dir
shots={'crown':144,'lockets':180,'fable':233,'ribbon':205,'sleepy':224,'timetable':165,'home':230,'hush':185}
posed=None
arranged=[]
key_bear=None
fill_bear_left=None
def dress(cut):
    global posed,arranged
    if cut==posed:return
    posed=cut
    count={'sleepy':1,'hush':4,'home':5}.get(cut,0)
    if count>=4 and not arranged:arranged=PL.place_four_more_gifts()
    if arranged:
        for j,(what,anchor) in enumerate(arranged):
            if anchor is not None:PL.set_hierarchy_hidden(anchor,j>=count)
    for root,*_ in soft.teddies:PL.set_hierarchy_hidden(root,count==0)
    for j,(root,*_) in enumerate(G.boxes):PL.set_hierarchy_hidden(root,j<count)
    # sleepy 小熊特写采用 3D 物理左右对称柔光，消除左侧罗马柱遮光与右侧强暖白灯造成的左右脸色差；
    # 其余特写镜头维持原有大厅布光，互不干扰。
    l099=B.data.objects.get('Light.099')
    if cut=='sleepy':
        if key_bear:key_bear.data.energy=11.0
        if fill_bear_left:fill_bear_left.data.energy=24.0
        if l099:l099.data.energy=2.0
    else:
        if key_bear:key_bear.data.energy=18.0
        if fill_bear_left:fill_bear_left.data.energy=0.0
        if l099:l099.data.energy=9.0
def reset():
    global key_bear,fill_bear_left
    H.build(show_bear=True)
    # A diffused reflection card, kept under one tenth of the key on the tree.
    key_bear=lamp((-2.123,-.727,2.733),18,'FFE0C8',1.431,(-3.531,.761,1.121))
    lamp((2.113,.185,4.963),31.1,'FFE3AF',1.476,(0,1.32,2.21))
    # 仅在 sleepy 小熊特写启用的左前方大面积对称柔光灯（避开左侧罗马柱遮挡），补偿左脸与左耳缺失的暖白漫反射光
    fill_bear_left=lamp((-3.82,-1.68,1.98),0.0,'FFE8D6',1.55,(-3.72,.98,1.24),name='BearLeftFill')
def time_at(i,t):
    dress(i)
    tm=12.4+t*shots[i]/60
    H.timepass(tm);T.lightstar(.483+.036*cos(tm*1.353))
    T.setphotos([1]*8,tm);T.treeon(.94+.031*sin(tm*1.777))
    v=t*.58+.42*sm(t)
    G.roll(0)
    if i in ('home','hush'):
        for fn in PL.SP.cue:fn(4.2+t*shots[i]/60,1.)
    aim_lens(i,v)
def aim_lens(i,v):
    if i=='crown':
        p=(-1.322+1.732*v,-1.15+.31*v,4.188+.417*v)
        a=(.132-.249*v,2.536,4.157+.034*v)
        camera(p,a,57+3.26*v,.742,(0,2.458,4.213))
    elif i=='lockets':
        p=(-.69+1.17*v,-1.198+.265*v,3.54-.373*v)
        a=(-.221+.398*v,1.516,3.248)
        camera(p,a,53.42+1.01*v,.934,(0,1.564,3.188))
    elif i=='fable':
        p=(-1.09+2.138*v,-1.923-.419*sin(v*pi),2.284+.413*v)
        a=(-.71+1.472*v,1.211,2.443-.057*v)
        camera(p,a,59.7-5.74*sin(v*pi),1.04,(-.711+1.471*v,1.241,2.429))
    elif i=='ribbon':
        p=(1.552-3.102*v,-2.841-.146*sin(pi*v),1.315+.275*v)
        a=(.988-1.972*v,.883,1.598)
        camera(p,a,59.084+1.589*v,1.05,(.941-1.92*v,.867,1.621))
    elif i=='sleepy':
        p=(-1.95-.4*v,-2.116+.525*v,1.412-.217*v)
        a=(-3.46-.129*v,1.161,1.092+.127*v)
        camera(p,a,46.54+2.18*v,1.345,(-3.51,.846,1.229))
    elif i=='timetable':
        a=(-.516+.986*v,.287,.822)
        p=(-2.16+1.907*v,-2.52-.265*v,1.227+.172*v)
        camera(p,a,42.66+4.141*v,.796,(-.452+.914*v,.308,.734))
    elif i=='home':
        p=(1.397-2.516*v,-6.313-.314*v,1.964+.866*v)
        a=(-.034-.205*v,2.186,2.175)
        camera(p,a,29.42+.497*v,.963,(0,1.268,2.386))
    elif i=='hush':
        p=(-2.95-.52*v,.254+.441*v,1.933+.326*v)
        a=(-3.095-.098*v,2.69,1.623+.263*v)
        camera(p,a,46+5.832*v,1.128,(-3.22,2.79,1.591+.296*v))
if __name__=='__main__':
    reset()
    cuts=['crown','sleepy','hush','home','timetable'] if shot=='test' else shots.keys() if shot=='proof' else shot.split(',')
    for k in cuts:
        frames_to_render=[0,shots[k]-1] if shot in ('proof','test') else range(shots[k])
        if len(args())>5:frames_to_render=[j for j in seq(args()[5]) if 0<=j<shots[k]]
        for i in frames_to_render:
            dst=out/k/f'{i:04d}.png'
            if dst.is_file() and dst.stat().st_size>10000:continue
            print(k,i,flush=True)
            time_at(k,i/(shots[k]-1))
            samples=23 if n==21 and w==1920 and k in ('lockets','fable','ribbon','home') else n
            render(dst,w,samples)

