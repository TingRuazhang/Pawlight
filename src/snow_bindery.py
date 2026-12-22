"""Fixed-camera plate for the pullable guest album. Use the actual film set.
blender -b -t 3 -P src/winter_sets.py -- bindery 2560 48 cpu binder plate
"""
from winter_sets import *
import snow_album as album
def build():
    album.desk();album.binding()
    # A longer lens keeps the free corner inside the top edge when the
    # reader pulls the paper all the way up toward the camera.
    if variant=='plate':
        camera((0,-1.24,6.92),(0,-.015,.264),37.58,2.52,(0,0,.285))
    else:
        camera((0,-1.23,12.45),(0,.025,.264),67.1,2.52,(0,0,.285))
    B.context.view_layer.update()
    cam=C.cam
    depsgraph=B.context.evaluated_depsgraph_get()
    projection=cam.calc_matrix_camera(depsgraph,x=1920,y=1080) @ cam.matrix_world.inverted()
    save_meta('camera',dict(
        eye=list(cam.location),
        matrix=[round(float(t),10) for row in projection.transposed() for t in row],
        corners=[px((x,y,.343)) for x in (-album.L,album.L) for y in (-album.D*.5,album.D*.5)],
        cocoa=px((2.972,.741,.473)),
        candles=[px((x,y,z)) for x,y,z in [(-2.984,.849,.763),(-2.72,.648,.558),(-2.813,1.156,.469)]],
        length=album.L,depth=album.D))
    Q.flicker(.509)
    plate('desktop')

