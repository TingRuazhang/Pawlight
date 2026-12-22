"""The grand illumination as seen from the lantern walk and the snow court.
All cameras look into the very same winter garden as snow_palace.py.
"""
from winter_sets import *
import snow_palace as parish
# x right, +y leads into the warm house, -y toward the entrance to the drive.
VIEWS={
  'choir':((0,-94.711,6.419),(0,-5.552,15.474),33.564),
  'colonnade':((-25.211,-36.788,.673),(-24.107,-13.212,2.117),25.641),
  'midnight':((-4.88,-9.41,16.438),(.036,3.407,16.649),46.987),
  'avenue':((18.478,-68.277,17.716),(-.473,-16.162,4.632),26.198),
  'crown':((-7.333,-31.342,1.429),(-.073,-21.88,2.626),28.476),
  'deer':((-8.964,-40.457,.593),(-5.306,-28.724,.617),25.729),
  'arrival':((-.152,-49.271,1.105),(.319,-8.006,5.742),27.9),
  'golden':((-22.78,-31.331,4.457),(-1.436,-14.722,3.54),25.884),
}
def build():
    parish.variant='parade'
    parish.stage()
    cue=parish.booth()
    if variant=='test':
        cue('amber')
        for k,pos in VIEWS.items():
            camera(*pos);plate(k)
        return
    view,*states=variant.split('-')
    camera(*VIEWS[view])
    B.context.view_layer.update()
    def item(p):return [*px(p),*[round(float(t),3) for t in p]]
    props=[(0,0,12.137),(0,-21.896,3.55),(0,3.681,16.04)]
    for s in (-1,1):props.extend([(s*29.04,-18.445,7.6),(s*16.8,-28,1.24),(s*15.13,-.227,8.35)])
    save_meta('party',dict(nodes=[item(k) for k in props],spark=[item(k) for k in parish.points],camera=VIEWS[view]))
    for k in states or ['amber','blue','polar','rose']:
        if (directory/(k+'.png')).exists():continue
        cue(k);plate(k)
    parish.position_map()
