"""Package our own Cycles plates for the offline estate tour and print shop.
The data-URI set keeps a file:/// canvas origin-clean when saving a PNG.
"""
from pathlib import Path
from base64 import b64encode
import subprocess as sp
import sys,json
P=Path(__file__).resolve().parents[1]
web=P/'web/winter'
art=web/'art'
art.mkdir(exist_ok=True)
def webp(src,scale=0,q=88):
    args=['ffmpeg','-nostdin','-v','error','-i',str(src),'-frames:v','1']
    if scale:args+=['-vf',f'scale={scale}:-2:flags=lanczos']
    return sp.check_output(args+['-threads','3','-c:v','libwebp','-quality',str(q),'-compression_level','5','-f','webp','-'])
def dump(path,key,data):
    temp=path.with_suffix('.next')
    temp.write_text('window.'+key+'='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
    temp.replace(path)
def generate():
    for k,v in dict(yard='yard4',kitchen='kitchen5',bells='bells_full',station='rail_station',lake='mirrormere',gala='gala_fair').items():
        (art/(k+'.webp')).write_bytes(webp(web/(v+'.png'),930,91))
    for i in range(8):
        (art/f'print{i}.webp').write_bytes(webp(P/f'assets/user/user_{i+1:02}.png',192,88))
    layout=json.loads((P/'render/winter/pages/layout.json').read_text(encoding='utf8'))
    dump(web/'captions.js','ALBUM_LAYOUT',layout)
    for k in ('mini','ginger'):
        for i in range(3):
            filename=k+str(i)
            (art/(filename+'.webp')).write_bytes(webp(P/('render/winter/ornaments/'+filename+'.png'),384,95))
    cards=dict(manor=P/'raw/outside_0000.png',yard=web/'yard4.png',kitchen=web/'kitchen5.png',station=web/'rail_station.png',lake=web/'mirrormere.png',hall=P/'raw/hall_all_placed_0335.png')
    cards.update(gala=web/'gala_fair.png',bells=web/'bells_full.png')
    cards.update(palace=web/'palace.png')
    rocket=P/'render/winter/fireworks/0078.png'
    if not rocket.exists():rocket=P/'raw/fireworks3d_loop_0032.png'
    if rocket.exists():cards.update(fireworks=rocket)
    encoded={}
    for k,v in cards.items():
        encoded[k]='data:image/webp;base64,'+b64encode(webp(v,1700,92)).decode('ascii')
    for k in ('spray','seal','panorama','grain'):
        encoded[k]='data:image/svg+xml;base64,'+b64encode((art/(k+'.svg')).read_bytes()).decode('ascii')
    for k in ('mini','ginger'):
        for i in range(3):
            name=k+str(i)
            encoded[name]='data:image/webp;base64,'+b64encode((art/(name+'.webp')).read_bytes()).decode('ascii')
    dump(web/'poststock.js','POST_STOCK',encoded)
    print('Local paper stock:',list(encoded),sum(map(len,encoded.values())))
def rail():
    m=P/'render/winter/extra/station.json'
    if m.exists():
        a=json.loads(m.read_text())
        assert len(a)==720
        dump(web/'rail.js','RAIL_STACK',a)
    elif not (web/'rail.js').exists():dump(web/'rail.js','RAIL_STACK',[])
def keepsake():
    folder=P/'render/winter/keepsake'
    data=json.loads((folder/'dome.json').read_text())
    data['image']='data:image/webp;base64,'+b64encode(webp(folder/'souvenir.png',1920,98)).decode('ascii')
    dump(web/'keepsake-data.js','DOMED_MANOR',data)
    print('Packed the lens and plate for 1920 × 1080 prints',len(data['image']))
def room_press():
    # Keep the exported tree origin-clean even when the user has opened
    # the folder via file:// on a browser with per-file security origins.
    data=['data:image/webp;base64,'+b64encode(webp(P/'raw'/(k+'_0335.png'),q=98)).decode('ascii')
          for k in ('photos8','hall_empty_boxes','hall_all_placed')]
    dump(web/'room-press.js','MEMORY_PRESS',data)
    print('Packed hall plates',sum(map(len,data)))
def bindery(folder='binder_long'):
    # Keep both the physical desk and every source for a guest print
    # independent of network requests and browser file-origin rules.
    desk=P/'render/winter'/folder
    def uri(file,w=0,q=96):
        return 'data:image/webp;base64,'+b64encode(webp(file,w,q)).decode('ascii')
    data=json.loads((desk/'camera.json').read_text(encoding='utf-8'))
    data['desktop']=uri(desk/'desktop.png',2240,97)
    data['spray']='data:image/svg+xml;base64,'+b64encode((art/'spray.svg').read_bytes()).decode('ascii')
    data['source']=[uri(P/f'assets/user/user_{i+1:02}.png',1350 if i<4 else 1040,95) for i in range(8)]
    dump(web/'binding-stock.js','WINTER_BINDING',data)
    print('Packed still, original photographs and camera for the interactive album', (web/'binding-stock.js').stat().st_size)
if __name__=='__main__':
    if 'bindery' in sys.argv:bindery(sys.argv[2] if len(sys.argv)>2 else 'binder_long')
    elif 'press' in sys.argv:room_press()
    elif 'keepsake' in sys.argv:keepsake()
    else:
        rail()
        if 'rail' not in sys.argv:generate()

