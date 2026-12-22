"""The fixed camera from fireworks3d_loop without the shells, used between
movements, as the New Year's constellation is drawn by the interactive layer."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from fireworks3d_loop import *
scene.cycles.device='CPU'
scene.cycles.denoising_use_gpu=False
M.building()
G.build()
sky=gradient('1B3B66','020614',.74,mid=(.45,'0A1D42'))
invisible(box((0,74,42),(320,.4,130),sky))
enable_optical_glare()
camera((0,-61.8,4.4),(0,0,12.6),33.2,0)
M.turn(0,0)
render(P/'render/winter/plates/clear.png',1920,41)
