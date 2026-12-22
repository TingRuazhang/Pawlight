"""Reproducible, native 1920 × 1080/60 conform. The export path refuses to
render with missing frames. Stills mode can use watermarked contact proofs.
Usage from Pawlight: python src/winter_edit.py full | short | parcel
  --proof          contact sheets (proxy frames permitted for the sheet only)
  --frames 10 101  stills of individual frames at full resolution
  --clean          separate no-text negative with the same timing and music
"""
import sys,time,json,subprocess as sp,argparse,os
from concurrent.futures import ThreadPoolExecutor
from collections import deque
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from winter_score import W,WEB,P,D,TITLES,FULL,FPS,length,timeline,write,subs
from winter_gl import Laboratory
from winter_footage import Weather,plate,verify_media,fetch,negative

PROOF=P/'tests/winter/conform'
def encoder(filepath,frames,name):
    tail=frames!=FULL
    cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-f','rawvideo','-pix_fmt','rgb24',
        '-s','1920x1080','-framerate','60','-i','pipe:0']
    cmd+=['-i',str(P/'audio/star.m4a'),'-map','0:v:0','-map','1:a:0','-map_metadata','-1',
        '-filter_threads','2','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
        '-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-color_range','tv',
        # 使用 NVIDIA h264_nvenc 硬件编码（高画质 VBR 16M / 峰值上限 22M，封闭式 2 秒 GOP），
        # 既保证 1080p60 暗部无色带与极速导出，又避免极端高码率尖峰造成普通播放器切镜掉帧。
        '-c:v','h264_nvenc','-preset','p5','-profile:v','high','-level:v','4.2',
        '-rc','vbr','-cq','17','-b:v','16M','-maxrate','22M','-bufsize','32M',
        '-g','120','-bf','2','-spatial-aq','1','-temporal-aq','1',
        '-video_track_timescale','60000','-fps_mode:v','cfr','-metadata','title='+name,
        '-metadata','comment=Original procedural animation | 1920 x 1080 | 60 fps']
    if tail:
        cmd+=['-af',f'atrim=start_sample={(FULL-frames)*44100//FPS},asetpts=PTS-STARTPTS,apad=pad_dur=0.06,atrim=duration={frames/FPS},volume=-2.7dB,afade=t=in:st=0:d=0.175,afade=t=out:st={frames/FPS-1.6}:d=1.57',
              '-c:a','aac','-b:a','256k']
    else:cmd+=['-c:a','copy']
    cmd+=['-movflags','+faststart',str(filepath)]
    return sp.Popen(cmd,stdin=sp.PIPE,bufsize=1024*1024)
def world(film):
    for j,k in enumerate(film):
        for i in range(k.n):yield j,k,i
def loader(graph,proof):
    pending=deque()
    with ThreadPoolExecutor(max_workers=3,thread_name_prefix='exposure') as executor:
        for index,j,cut,i in graph:
            job=executor.submit(fetch,cut,i,proof)
            pending.append((index,j,cut,i,job))
            if len(pending)>8:yield pending.popleft()
        yield from pending
def contact(shots,label):
    width=516;h=290
    for page in range((len(shots)+11)//12):
        subset=shots[page*12:(page+1)*12]
        sheet=Image.new('RGB',(width*3,((len(subset)+2)//3)*(h+31)),(15,20,27))
        draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',17)
        for j,(f,key,k,image) in enumerate(subset):
            x=(j%3)*width;y=(j//3)*(h+31)
            sheet.paste(image,(x,y))
            draw.text((x+14,y+h+4),f'{f:5}   {f/60:6.2f}s    {key} {k}',fill='#ffe4b2',font=font)
        sheet.save(PROOF/f'{label}_{page}.jpg',quality=95,subsampling=0)
def verify(file,frames):
    data=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,avg_frame_rate,r_frame_rate,width,height,nb_frames,duration,pix_fmt,color_space,sample_rate,channels','-of','json',file]))
    v,a=data['streams']
    assert v['codec_name']=='h264' and a['codec_name']=='aac' and int(v['nb_frames'])==frames,data
    assert (v['width'],v['height'],v['pix_fmt'])==(1920,1080,'yuv420p') and v['r_frame_rate']==v['avg_frame_rate']=='60/1',data
    assert abs(float(a['duration'])-float(v['duration']))<.03,data
    print('VERIFIED',data,flush=True)
def main(opt):
    film=timeline(opt.which);N=length(opt.which)
    PROOF.mkdir(parents=True,exist_ok=True)
    still=opt.proof or opt.frames
    if not still:verify_media(film)
    title=TITLES[opt.which]+('_无字幕' if opt.clean else '')
    out=D/(title+'.mp4')
    tmp=W/(title+'.working.mp4')
    print(title,len(film),'shots',N,'frames',flush=True)
    lab=Laboratory(plate('clear'),opt.which)
    weather=Weather(opt.which,opt.proof)
    moments=set(opt.frames or [])
    at=0;edl=[]
    for j,cut in enumerate(film):
        edl.append([j,at,cut.n,cut.name,cut.source,cut.kind])
        if opt.proof:
            moments.add(at+cut.n//2)
            if cut.name=='fireworks':
                for dt in [98,233,355,433,520,602,863,1032]:
                    if dt<cut.n:moments.add(at+dt)
            elif cut.name in ['orb','album','opening','signed']:
                for dt in [0,111,225,279,420,605,685,809,953,cut.n-1]:
                    if dt<cut.n:moments.add(at+dt)
        at+=cut.n
    graph=[(idx,j,k,i) for idx,(j,k,i) in enumerate(world(film)) if not still or idx in moments]
    if not graph:raise ValueError('No matching frames')
    if not still:
        (W/(opt.which+'_edit.json')).write_text(json.dumps(edl,indent=2),encoding='utf8')
        job=encoder(tmp,N,title)
    start=time.monotonic();previous=-1;contact_list=[]
    try:
        for index,j,cut,i,slot in loader(graph,opt.proof):
            if (previous!=j or index%240==0) and not still:
                print(f'{index:05}/{N} {index/60:6.2f}s {cut.name:12} {time.monotonic()-start:6.1f}s',flush=True)
            previous=j
            pic=slot.result()
            night,particles=weather.effect(cut,i,index)
            rgb=lab.frame(pic,cut,i,index,night,particles,weather.energy(index+FULL-N),not opt.clean)
            if still:
                image=Image.frombytes('RGB',(1920,1080),rgb)
                if opt.proof:
                    key=cut.name+(' *proof*' if cut.name!='bells' and not negative(cut,i).exists() else '')
                    contact_list.append((index,key,i,image.resize((516,290),Image.Resampling.LANCZOS)))
                else:image.save(PROOF/f'{opt.which}_{index:05}.png',compress_level=2)
            else:job.stdin.write(rgb)
    finally:
        if not still:
            job.stdin.close()
            ret=job.wait()
            if ret:raise RuntimeError('ffmpeg exit '+str(ret))
    if opt.proof:
        contact(contact_list,opt.which)
    if not still:
        verify(tmp,N)
        tmp.replace(out)
        if not opt.clean:write(opt.which)
    print('DONE',len(graph),round(time.monotonic()-start,1),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('which',choices=list(TITLES))
    ap.add_argument('--proof',action='store_true')
    ap.add_argument('--clean',action='store_true')
    ap.add_argument('--frames',type=int,nargs='+')
    opt=ap.parse_args()
    if opt.which=='lights':
        raise SystemExit('For the concert use python src/winter_concert.py')
    if opt.which=='midnight':
        raise SystemExit('For the countdown use python src/midnight_edit.py')
    main(opt)
