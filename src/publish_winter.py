"""Publish only fully encoded, playable assets. Never register half-finished renders."""
from pathlib import Path
import json,subprocess,sys,shutil
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parents[1]
src=P/'render/winter/plates'
www=P/'web/winter'
def dump(path,name,payload):
    tmp=path.with_suffix('.next')
    tmp.write_text('window.'+name+' = '+json.dumps(payload,separators=(',',':'),ensure_ascii=False)+';\n',encoding='utf8')
    tmp.replace(path)
def films():
    media={}
    for path in sorted(www.glob('*.mp4')):
        if path.name.startswith('_'):continue
        info=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=codec_name,width,height,avg_frame_rate,nb_frames,duration','-of','json',path]))
        s=info['streams'][0]
        if s['avg_frame_rate']!='60/1' or s['codec_name']!='h264':
            raise ValueError(f'not 60 fps: {path.name} {s}')
        media[path.stem]=[s['width'],s['height'],int(s['nb_frames'])]
    dump(www/'media.js','WINTER_FILMS',list(media))
    print(media)
def bells():
    # Boundaries between each pair of bells move with their 3-D pose.
    d=www/'belfry'
    d.mkdir(exist_ok=True)
    locs=json.loads((src/'bells.json').read_text())['locs']
    cuts=[]
    for f in range(19):
        name=f'{f:02d}'
        file=src/('bell_arc/'+name+'.png')
        with Image.open(file) as im:
            opaque=np.asarray(im)[:,:,3].max(axis=0)>16
            edges=np.nonzero(np.diff(opaque))[0]
            assert len(edges)==16
            split=[0]+[(int(edges[2*i-1])+int(edges[2*i]))//2 for i in range(1,8)]+[1920]
            cuts.append(split)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',file,'-vf','crop=1920:282:0:58','-c:v','libwebp','-quality','95','-compression_level','5',d/(name+'.webp')],check=True)
    for n in ('belfry','bells_full'):
        shutil.copyfile(src/(n+'.png'),www/(n+'.png'))
    dump(www/'chimes.js','BELL_RIG',dict(origin=314,locs=locs,cuts=cuts))
if __name__=='__main__':
    if 'bells' in sys.argv:bells()
    films()

