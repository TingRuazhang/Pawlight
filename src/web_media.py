"""Make both browser encodings directly from complete 60 Hz negatives.

Primary H.264 and a VP9 track for Chromium builds without AVC. The transfer
matches the sRGB still frames that share the same screen space. No audio
from the user's song is added to the room films, so the one music player
continues across visits.
"""
from pathlib import Path
import sys,os,subprocess as sp,json,time,shutil
P=Path(__file__).resolve().parents[1]
W=P/'render/winter';WEB=P/'web/winter'
ENC=W/'browser'
ENC.mkdir(exist_ok=True,parents=True)
DIRECT={'arrival','hearth','fireworks',*[f'gift{i}' for i in range(5)]}
SHOTS=dict(arrival=840,roll0=90,roll1=84,hearth=210,fireworks=240,
  gift0=210,gift1=210,gift2=210,gift3=270,gift4=270,station=720,lake=480,
  fair=480,flight=352,pavilion=185,wheel=160,skate=214,album=1091,orb=687,opening=199,signed=230,chimes=600)
SIZES=dict(roll0=(940,632),roll1=(918,1010),hearth=(300,300),station=(1920,476))
def run(*a):sp.run(list(a),check=True)
def stream(path,count=False):
    a=sp.check_output(['ffprobe','-v','error',*(['-count_frames'] if count else []),'-show_entries','stream=codec_name,color_space,color_transfer,color_primaries,pix_fmt,nb_frames,width,height,avg_frame_rate,r_frame_rate,nb_read_frames','-of','json',path])
    return json.loads(a)['streams'][0]
def check(file,name,codec):
    info=stream(file,True)
    wh=SIZES.get(name,(1920,1080))
    assert (info['width'],info['height'])==wh,info
    assert info['codec_name']==codec and info.get('color_space')=='bt709' and info['pix_fmt']=='yuv420p',info
    assert info['r_frame_rate']=='60/1' and int(info['nb_read_frames'])==SHOTS[name],info
def commit(file):
    output=WEB/file.name;temp=WEB/(file.name+'.new')
    shutil.copyfile(file,temp)
    for i in range(5):
        try:temp.replace(output);return
        except PermissionError:
            if i==4:raise
            time.sleep(2)
def publish():
    db=[k for k in SHOTS if (WEB/(k+'.webm')).exists()]
    tmp=WEB/'compat.js.next'
    tmp.write_text('window.ESTATE_VP9='+json.dumps(db,separators=(',',':'))+';\n',encoding='utf-8')
    tmp.replace(WEB/'compat.js')
def print_film(shot):
    source=(W if shot in DIRECT else W/'extra')/shot
    dest=WEB/(shot+'.mp4')
    if not dest.exists() and not (shot=='chimes' and (source/'0599.png').is_file()):print(shot,'not published yet');return
    first=source/'0000.png';last=source/('%04d.png'%(SHOTS[shot]-1))
    if not first.is_file() or not last.is_file():raise RuntimeError('incomplete source '+shot)
    if dest.exists() and (WEB/(shot+'.webm')).is_file() and (WEB/(shot+'.webm')).stat().st_mtime>last.stat().st_mtime and stream(dest).get('color_space')=='bt709':
        print(shot,'current',flush=True);return
    start=time.monotonic()
    print('encoding',shot,SHOTS[shot],flush=True)
    master=ENC/(shot+'.mp4');alt=ENC/(shot+'.webm')
    flag='scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=iec61966-2-1:colorspace=bt709'
    codec1=['-c:v','libx264','-threads','3','-preset','fast','-crf','15','-profile:v','high','-level:v','4.2',
            '-x264-params','colorprim=bt709:transfer=iec61966-2-1:colormatrix=bt709:keyint=120','-movflags','+faststart',master]
    codec2=['-c:v','libvpx-vp9','-threads','3','-crf','23','-b:v','0','-deadline','good','-cpu-used','4','-row-mt','1','-tile-columns','1',
            '-g','120','-aq-mode','0','-lag-in-frames','21','-auto-alt-ref','1','-color_primaries','bt709','-colorspace','bt709','-color_trc','iec61966-2-1',alt]
    args=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-framerate','60','-start_number','0','-i',source/'%04d.png','-filter_complex_threads','1','-filter_complex','[0:v]'+flag+',split=2[a][b]',
        '-map','[a]','-an',*codec1,'-map','[b]','-an',*codec2]
    run(*args)
    check(master,shot,'h264');check(alt,shot,'vp9')
    commit(alt);commit(master);publish()
    print('ok',shot,round(time.monotonic()-start,1),'sec',round(master.stat().st_size/1e6,2),round(alt.stat().st_size/1e6,2),'MB',flush=True)
def music():
    song=P/'audio/star.m4a';alt=ENC/'star.webm'
    if (WEB/alt.name).exists() and (WEB/alt.name).stat().st_mtime>song.stat().st_mtime:return
    run('ffmpeg','-nostdin','-y','-v','error','-i',song,'-map','0:a:0','-map_metadata','-1','-c:a','libopus','-b:a','160k','-af','volume=-1.2dB','-threads','1',alt)
    assert stream(alt)['codec_name']=='opus';commit(alt)
if __name__=='__main__':
    music()
    publish()
    for shot in (sys.argv[1:] or SHOTS):print_film(shot)

