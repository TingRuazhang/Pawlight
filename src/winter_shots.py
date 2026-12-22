"""Sample the original 3D cameras and light animation at presentation time, 60 fps."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from craft import P, args, render
job=args()[0]
if job=='fireworks':
    from fireworks3d_loop import build_scene
    pose=build_scene().update
    first,last=0,240
elif job in ('outside','bell'):
    from wide import build,west,camera,M,chime
    build()
    def pose(t):
        camera(*west(t))
        M.turn(0,chime(t))
    first,last=(0,310) if job=='outside' else (310,450)
else:
    from entry import stage,doorpose,C,Q,T
    from craft import prog
    stage(False)
    def pose(f):
        doorpose(f)
        # A wave across the actual branch pivots, ending in the exact pose of the hall.
        T.arriving_photos(f)
    first,last=450,840
    if job=='hearth':
        first,last=0,210
        r=C.scene.render
        r.use_border=True
        r.use_crop_to_border=True
        r.border_min_x=.15625
        r.border_max_x=.3125
        r.border_min_y=2/9
        r.border_max_y=.5
        doorpose(335)
        def pose(f):
            # Use two positions on the same continuous flame curves near the seam.
            # Blend the 3D transforms, before Cycles, to close a 3.5 s loop.
            from craft import prog, mix
            a = prog(f, 67, 84)
            Q.flicker((335+f)/24)
            if a <= 0:return
            flames=[(ob.scale.copy(),ob.rotation_euler.y) for ob,*_ in Q.flames]
            light=[ob.data.energy for ob in Q.burn]
            Q.flicker((335+f-84)/24)
            for (ob,*_), (s,rot) in zip(Q.flames,flames):
                ob.scale=s.lerp(ob.scale,a)
                ob.rotation_euler.y=mix(rot,ob.rotation_euler.y,a)
            for ob,e in zip(Q.burn,light):ob.data.energy=mix(e,ob.data.energy,a)
folder=P/'render'/'winter'/('arrival' if job in ('outside','bell','entry') else job)
if len(args())>2:
    # Keep a complete second exposure separate until it passes review.
    folder=folder.parent/args()[2]/folder.name
folder.mkdir(parents=True,exist_ok=True)
exposures=range(first,last)
if len(args())>3:
    from craft import seq
    exposures=[v for v in seq(args()[3]) if first<=v<last]
for i in exposures:
    path=folder/f'{i:04d}.png'
    if path.exists() and path.stat().st_size>10000:continue
    pose(i*24/60)
    render(path,1920,int(args()[1]))
