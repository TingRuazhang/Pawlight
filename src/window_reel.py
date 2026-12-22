"""15-second score, under the writer's own window. For a file:// export
retain FFmpeg's AAC track, exact priming edit, sample lengths and flags.
Only the track ID and its one absolute media offset change at mux time.
Build: python src/window_reel.py
"""
from pathlib import Path
import base64,hashlib,struct,subprocess as sp,json
from winter_score import P,W,FULL,FPS
from winter_paper import dump,webp
q=W/'window_final'
web=P/'web/winter'
def b64(buf):return base64.b64encode(buf).decode('ascii')
def box(data,label,top=False):
    pos=0 if top else 8
    while pos+8<=len(data):
        n,code=struct.unpack_from('>I4s',data,pos)
        assert 8<=n<=len(data)-pos
        if code==label:return data[pos:pos+n]
        pos+=n
    raise LookupError(label)
def four(b,i):return struct.unpack_from('>I',b,i)[0]
def main():
    rate=44100;frames=900;lead=(FULL-frames)*rate//FPS
    count=frames*rate//FPS
    name=q/'window.m4a'
    score=P/'audio/star.m4a'
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',score,'-map','0:a:0','-vn','-map_metadata','-1',
        '-af',f'atrim=start_sample={lead}:end_sample={lead+count},asetpts=PTS-STARTPTS,volume=-3.1dB,afade=t=in:st=0:d=0.193,afade=t=out:st=13.53:d=1.439',
        '-ar',str(rate),'-ac','2','-c:a','aac','-b:a','256k','-movflags','+faststart','-movie_timescale','60000',name],check=True)
    data=name.read_bytes()
    moov=box(data,b'moov',True)
    h=bytearray(box(moov,b'mvhd'))
    assert h[8]==0 and four(h,20)==60000 and four(h,24)==900000
    h[-4:]=struct.pack('>I',3)
    audio=bytearray(box(moov,b'trak'))
    md=box(audio,b'mdia');head=box(md,b'mdhd')
    assert four(head,20)==rate and 0<=four(head,24)-count<=2048
    table=box(box(md,b'minf'),b'stbl')
    off=box(table,b'stco')
    assert four(off,12)==1
    old=four(off,16)
    media=box(data,b'mdat',True)[8:]
    assert data[old:old+len(media)]==media
    pos=audio.index(off)+16
    tid=audio.index(box(audio,b'tkhd'))+20
    struct.pack_into('>I',audio,tid,2)
    struct.pack_into('>I',audio,pos,0)
    assert b'elst' in audio and b'mp4a' in audio
    sky=webp(W/'plates/clear.png',1920,98)
    pack=dict(frames=frames,header=b64(h),track=b64(audio),index=pos,song=b64(media),
        estate='data:image/webp;base64,'+b64(sky))
    dump(web/'reel-stock.js','WINTER_AUDIO_TRACK',pack)
    print('AAC offset',lead,'samples',count,'data length',len(media),'source sha256',hashlib.sha256(score.read_bytes()).hexdigest())
if __name__=='__main__':main()

