/* 1080/60 film exporter for the window. All picture timestamps come from
   frame numbers, never from requestAnimationFrame or MediaRecorder.
   ISO BMFF: one chunk per track, closed-GOP AVC, original AAC timing edit.
   The score module loads only when a guest actually requests a movie. */
(() => {
  'use strict';
  const w=1920,h=1080,fps=60,n=900,cut=436,second=60000;
  const bytes=s=>new TextEncoder().encode(s);
  function dec(s){return Uint8Array.fromBase64?Uint8Array.fromBase64(s):Uint8Array.from(atob(s),x=>x.charCodeAt(0))}
  const u32=x=>Uint8Array.of(x>>>24,x>>>16,x>>>8,x);
  const u16=x=>Uint8Array.of(x>>>8,x);
  const gap=n=>new Uint8Array(n);
  function join(...parts){
    const value=gap(parts.reduce((v,p)=>v+p.length,0));
    let at=0;for(const p of parts){value.set(p,at);at+=p.length}return value;
  }
  const integers=a=>join(...a.map(u32));
  const box=(tag,...p)=>join(u32(8+p.reduce((m,b)=>m+b.length,0)),bytes(tag),...p);
  const full=(tag,flags,...p)=>box(tag,u32(flags),...p);
  const unitMatrix=integers([65536,0,0,0,65536,0,0,0,1073741824]);
  const check=(good,context)=>{if(!good)throw Error(context)};
  function avc1(record){
    const cs=record.color||{};
    const iso=(v,def)=>({bt709:1,bt470bg:5,smpte170m:6,'iec61966-2-1':13,bt2020:9,bt470m:4}[v]||def);
    const color=box('colr',bytes('nclx'),u16(iso(cs.primaries,1)),u16(iso(cs.transfer,1)),
      u16(iso(cs.matrix,1)),Uint8Array.of(cs.fullRange?128:0));
    const label=bytes('Pawlight');
    return box('avc1',gap(6),u16(1),gap(16),u16(w),u16(h),u32(72<<16),u32(72<<16),
      gap(4),u16(1),Uint8Array.of(label.length),label,gap(31-label.length),u16(24),u16(65535),
      box('avcC',record.avcc),box('pasp',u32(1),u32(1)),color);
  }
  function videoTrack(record,offset){
    const duration=n*second/fps;
    const header=full('tkhd',7,gap(8),u32(1),gap(4),u32(duration),gap(16),unitMatrix,u32(w<<16),u32(h<<16));
    const mdhd=full('mdhd',0,gap(8),u32(second),u32(duration),u16(0x55c4),gap(2));
    const hdlr=full('hdlr',0,gap(4),bytes('vide'),gap(12),bytes('Pawlight Video\0'));
    const vmhd=full('vmhd',1,gap(8));
    const dinf=box('dinf',full('dref',0,u32(1),full('url ',1)));
    const chunks=record.parts;
    const table=box('stbl',
      full('stsd',0,u32(1),avc1(record)),
      full('stts',0,u32(1),u32(n),u32(second/fps)),
      full('stss',0,u32(record.sync.length),integers(record.sync)),
      full('stsc',0,u32(1),u32(1),u32(n),u32(1)),
      full('stsz',0,gap(4),u32(n),integers(chunks.map(x=>x.length))),
      full('stco',0,u32(1),u32(offset)));
    return box('trak',header,box('mdia',mdhd,hdlr,box('minf',vmhd,dinf,table)));
  }
  function mux(record,cue) {
    check(record.parts.length===n&&record.avcc&&record.sync[0]===1,'Incomplete movie');
    check(cue.frames===n,'Score mismatch');
    const ftyp=box('ftyp',bytes('isom'),u32(512),bytes('isomiso2avc1mp41'));
    const mvhd=dec(cue.header),music=dec(cue.song),track=dec(cue.track);
    const size=record.parts.reduce((v,x)=>v+x.length,0);
    const start=ftyp.length+8+mvhd.length+videoTrack(record,0).length+track.length+8;
    new DataView(track.buffer,track.byteOffset,track.byteLength).setUint32(cue.index,start+size,false);
    const moov=box('moov',mvhd,videoTrack(record,start),track);
    check(start===ftyp.length+moov.length+8&&size+music.length<0x70000000,'Media offset');
    return new Blob([ftyp,moov,u32(size+music.length+8),bytes('mdat'),...record.parts,music],{type:'video/mp4'});
  }
  let load;
  function score(){
    if(!load)load=new Promise((yes,no)=>{
      const tag=document.createElement('script');tag.src='./winter/reel-stock.js';
      tag.onload=()=>{tag.remove();yes(window.WINTER_AUDIO_TRACK)};
      tag.onerror=()=>{load=null;tag.remove();no(Error('Missing local score'))};
      document.head.append(tag);
    });
    return load;
  }
  const saturated=x=>Math.min(1,Math.max(0,x));
  const smooth=(a,b,t)=>{const u=saturated((t-a)/(b-a));return u*u*(3-2*u)};
  function ink(words,y,size,gold=false){
    const layer=document.createElement('canvas');layer.width=w;layer.height=h;
    const c=layer.getContext('2d');
    c.save();c.textAlign='center';c.textBaseline='middle';
    let actual=size;
    const family='STXingkai,"华文行楷",STKaiti,KaiTi,"Pawlight Serif","Noto Serif SC",serif';
    c.font='400 '+actual+'px '+family;c.letterSpacing=(gold?3.5:2)+'px';
    const width=gold?1440:878;
    while(c.measureText(words).width>width&&actual>21){actual--;c.font='400 '+actual+'px '+family}
    c.shadowBlur=15.3;c.shadowColor=gold?'#0c101c':'#2e0903';c.shadowOffsetY=3;
    c.lineWidth=gold?3.39:1.75;c.lineJoin='round';c.strokeStyle=gold?'#172036be':'#3e110e96';
    c.strokeText(words,w*.5,y);
    const paint=c.createLinearGradient(0,y-size*.5,0,y+.61*size);
    paint.addColorStop(0,'#fffff8');paint.addColorStop(.68,'#ffe9ae');paint.addColorStop(1,'#e7b878');
    c.fillStyle=paint;c.shadowBlur=4;c.fillText(words,w*.5,y);c.restore();
    return layer;
  }
  function point(ctx,plume,x,y,r,alpha){
    ctx.globalAlpha=alpha;ctx.drawImage(plume,x-r,y-r,2*r,2*r);
  }
  async function scene(cue,stock,tape,personal,signal){
    const negative=new Image();negative.src=cue.estate;await negative.decode();
    signal.throwIfAborted();
    const stage=document.createElement('div'),page=await window.WinterGlass(stage,stock,signal,null,true);
    signal.throwIfAborted();
    await document.fonts.ready;
    const particle=window.EstateSkyPlate();
    const canvas=document.createElement('canvas');canvas.width=w;canvas.height=h;
    const g=canvas.getContext('2d',{alpha:false});
    const sky=window.EstateFireworks.sky(6071227);sky.play(0);
    for(const spec of [[1.82,965,183,4,3,1.29],[2.12,126,153,1,6,.87],[2.16,1790,156,1,6,.87],
         [3.15,446,150,0,0,.8],[3.18,1474,154,0,0,.8],[5.87,376,224,4,3,1.19],[5.91,1544,224,4,3,1.19],
         [7.03,115,142,1,6,1.01],[7.07,1805,142,1,6,1.01]])sky.add(...spec);
    const chime=[ink('很高兴能以文字的方式，',890,40),ink('与你在这茫茫人海中短暂相遇。',890,40),ink(personal,970,58,true)];
    const shade=g.createLinearGradient(0,766,0,1080);
    shade.addColorStop(0,'#060e1e00');shade.addColorStop(.8,'#020a1fb0');shade.addColorStop(1,'#010817be');
    const plume=document.createElement('canvas');plume.width=92;plume.height=92;
    const a=plume.getContext('2d'),wash=a.createRadialGradient(46,46,0,46,46,46);
    wash.addColorStop(0,'#fffdf7');wash.addColorStop(.33,'#f3fcffd4');wash.addColorStop(.64,'#dfecfc44');
    wash.addColorStop(1,'#e2ecfe00');a.fillStyle=wash;a.fillRect(0,0,92,92);
    const paint=(sheet,opacity)=>{
      if(opacity<=0)return;g.globalAlpha=opacity;g.drawImage(sheet,0,0);g.globalAlpha=1;
    };
    const seconds=Math.min(5.47,Math.max(3.28,tape.at(-1).at(-1)[3]));
    page.show(tape,.48,null,seconds);
    // Exposure time is monotonic. Each viewport is evaluated on the correct
    // side of the edit, including the 18 frames of the optical dissolve.
    const picture=i=>{
      const t=i/fps,blend=smooth(cut-10,cut+8,i);
      if(blend<1){
        page.exposure(g,t);
        paint(chime[0],smooth(2,27,i)*(1-smooth(175,193,i)));
        paint(chime[1],smooth(197,215,i)*(1-smooth(399,422,i)));
      }
      if(blend>0){
        const age=(i-cut+10)/fps+.097;
        g.globalAlpha=blend;g.drawImage(negative,0,0,w,h);
        g.globalCompositeOperation='lighter';
        g.drawImage(particle.image(sky.render(age,false)),0,0);
        for(let j=0;j<263;j++){
          const depth=(j*31.7%103)/103;
          const x=(j*171.67+age*(8.92+12*depth)+6.52*Math.cos(1.37*age+j))%2020-46;
          const y=(j*167.03+age*(44.2+101*depth))%1218-58;
          point(g,plume,x,y,1.86+6*depth**3,.71*blend*(.47+.41*Math.sin(j+t)**2));
        }
        g.globalCompositeOperation='source-over';g.globalAlpha=1;
        const amt=smooth(511,548,i)*(1-smooth(856,891,i));
        if(amt>0){g.globalAlpha=amt;g.fillStyle=shade;g.fillRect(0,766,w,314);paint(chime[2],amt)}
      }
      if(i>867){g.globalAlpha=.22*smooth(867,899,i);g.fillStyle='#061322';g.fillRect(0,0,w,h);g.globalAlpha=1}
      return canvas;
    };
    signal.addEventListener('abort',()=>{particle.dispose();canvas.width=canvas.height=1},{once:true});
    return picture;
  }
  function options(hint){return {codec:'avc1.64002a',width:w,height:h,framerate:fps,bitrate:24_000_000,bitrateMode:'variable',
    latencyMode:'realtime',hardwareAcceleration:hint,avc:{format:'avc'}}}
  async function canUse(){
    if(!window.isSecureContext||!window.VideoEncoder||!window.VideoFrame||!window.EstateSkyPlate)return false;
    try{return (await VideoEncoder.isConfigSupported(options('no-preference'))).supported}catch(_){return false}
  }
  const moment=()=>new Promise(resolve=>setTimeout(resolve,1));
  async function encode(cue,stock,tape,personal,update,signal,config) {
    const record={parts:[],avcc:null,sync:[]};
    let halted=null;
    const exporter=new VideoEncoder({error:e=>{halted=e},output(chunk,meta){
      if(halted||signal.aborted)return;
      if(chunk.timestamp!==Math.round(record.parts.length*1e6/fps)){
        halted=Error('Unordered timestamps or dropped frames at '+record.parts.length);return;
      }
      const d=meta?.decoderConfig;
      if(d?.description){
        const next=new Uint8Array(d.description);
        if(record.avcc&& (next.length!==record.avcc.length||next.some((v,i)=>record.avcc[i]!==v))){
          halted=Error('Encoder changed parameter set');return;
        }
        record.avcc=next;record.color=d.colorSpace;
      }
      const data=gap(chunk.byteLength);chunk.copyTo(data);
      record.parts.push(data);
      if(chunk.type==='key')record.sync.push(record.parts.length);
    }});
    const life=new AbortController();
    try{
      exporter.configure(config);signal.throwIfAborted();
      const exposure=await scene(cue,stock,tape,personal,life.signal);
      let yielding=performance.now(),last=yielding;
      for(let i=0;i<n;i++){
        signal.throwIfAborted();
        if(halted)throw halted;
        while(exporter.encodeQueueSize>=4){
          if(halted)throw halted;signal.throwIfAborted();
          if(performance.now()-last>22000)throw Error('Encoder did not consume input');
          await moment();
        }
        const start=Math.round(i*1e6/fps);
        const frame=new VideoFrame(exposure(i),{timestamp:start,duration:Math.round((i+1)*1e6/fps)-start,alpha:'discard'});
        try{exporter.encode(frame,{keyFrame:i%120===0||i===cut+8})}
        finally{frame.close()}
        last=performance.now();
        if(last-yielding>45||i%20===19){update((i+1)/n);await moment();yielding=last}
      }
      await exporter.flush();signal.throwIfAborted();
      if(halted)throw halted;
      return mux(record,cue);
    }finally{
      if(exporter.state!=='closed')exporter.close();
      life.abort();
    }
  }
  async function compile({stock,tape,personal,update,signal}){
    const cue=await score();
    for(const hint of ['no-preference','prefer-software']){
      signal.throwIfAborted();
      try{
        const config=options(hint);
        if(!(await VideoEncoder.isConfigSupported(config)).supported)throw Error('Encoder unsupported');
        return await encode(cue,stock,tape,personal,update,signal,config);
      }catch(e){
        if(signal.aborted||hint==='prefer-software')throw e;
        update(0,true);
      }
    }
  }
  window.EstateWindowMovie={canUse,compile};
})();

