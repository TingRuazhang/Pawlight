/* Architectural light organ.  The lighting cues are computed in metres on
   the actual buildings.  All five exposures are bundled for file:// use. */
(() => {
  'use strict';
  const now=()=>performance.now()*.001, bpm=132/60, track=document.getElementById('audio');
  const smooth=v=>{v=Math.max(0,Math.min(1,v));return v*v*(3-2*v)};
  let loading;
  const stock=()=>loading??=new Promise((yes,no)=>{
    const start=async()=>{
      try{
        const data=window.WINTER_PALACE;
        const images=await Promise.all(data.plates.map(async url=>{
          const im=new Image();im.src=url;await im.decode();return im;
        }));yes({data,images});
      }catch(e){no(e)}
    };
    if(window.WINTER_PALACE){start();return;}
    const tag=document.createElement('script');tag.src='./winter/palace-stock.js';
    tag.onload=start;tag.onerror=()=>no(Error('palace-stock'));document.head.append(tag);
  }).catch(e=>{loading=null;throw e;});
  // No DOM canvas read-back. The texture rows and pointer coordinates share
  // a top origin. WebGL rasterization itself still starts at the lower left.
  function gpu(c,assets,lost){
    const surf=c.canvas('tour-art palace-canvas');
    const gl=surf.getContext('webgl2',{alpha:false,antialias:false,depth:false,stencil:false,powerPreference:'high-performance'});
    if(!gl){surf.remove();return null}
    surf.style.visibility='hidden';
    let released=false;
    const buffers=[],program=gl.createProgram();
    function dispose(){
      if(released)return;
      released=true;
      for(const b of buffers)gl.deleteTexture(b);
      gl.deleteProgram(program);surf.remove();
      gl.getExtension('WEBGL_lose_context')?.loseContext();
    }
    function compile(kind,src){
      const sh=gl.createShader(kind);gl.shaderSource(sh,src);gl.compileShader(sh);
      if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS)){
        const error=gl.getShaderInfoLog(sh);gl.deleteShader(sh);throw Error(error);
      }
      gl.attachShader(program,sh);gl.deleteShader(sh);
    }
    try{
      compile(gl.VERTEX_SHADER,`#version 300 es
      out vec2 uv;
      void main(){
        vec2 p=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);
        gl_Position=vec4((p*2.-1.),0.,1.); uv=vec2(p.x,1.-p.y);
      }`);
      compile(gl.FRAGMENT_SHADER,'#version 300 es\nprecision highp float;\nprecision highp sampler2D;\n'+assets.data.shader);
      gl.linkProgram(program);
      if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
      gl.useProgram(program);gl.viewport(0,0,surf.width,surf.height);
      gl.disable(gl.DITHER);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);
      const uniforms={};
      const u=name=>uniforms[name]??=gl.getUniformLocation(program,name);
      const positions=[3,5,8,6].map(i=>assets.data.nodes[i]);
      gl.uniform4fv(u('rigX'),positions.map(p=>p[0]/1080));gl.uniform4fv(u('rigY'),positions.map(p=>p[1]/1080));
      gl.uniform3f(u('westFlash'),0,0,0);gl.uniform3f(u('eastFlash'),0,0,0);
      for(const [i,name] of ['dawnMap','goldMap','polarMap','roseMap','xyzMap'].entries()){
        const tex=gl.createTexture();buffers.push(tex);gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,tex);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
        gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,assets.images[i]);gl.uniform1i(u(name),i);
      }
      if(gl.getError()!==gl.NO_ERROR)throw Error('texture upload');
      c.signal.addEventListener('abort',dispose,{once:true});
      c.event(surf,'webglcontextlost',()=>{if(!released&&c.alive()){released=true;surf.remove();lost()}});
      let first=true;
      surf.dataset.mode='stage';
      return ({t,beat,throb,ice,rose,ages,tap,dim})=>{
        if(released)return;
        gl.uniform1f(u('timeSec'),t);gl.uniform1f(u('beat'),beat);
        gl.uniform1f(u('throb'),throb);gl.uniform1f(u('lily'),ice);gl.uniform1f(u('merlot'),rose);
        gl.uniform1f(u('dimmer'),dim);gl.uniform1fv(u('age[0]'),ages);gl.uniform3fv(u('tap'),tap);
        gl.drawArrays(gl.TRIANGLES,0,3);
        if(first){first=false;surf.style.visibility='visible';}
      };
    }catch(error){dispose();throw error;}
  }
  // Alternate path for browsers which have disabled hardware acceleration.
  // Feather the five regions once. No per-pixel Javascript while playing.
  function scenic(c,assets){
    const surf=c.canvas('tour-art palace-canvas');surf.dataset.mode='paint';
    const ctx=surf.getContext('2d',{alpha:false}),w=1920,h=1080;
    const [blue,gold,polar,rose]=assets.images;
    const reveal=document.createElement('canvas'),mem=reveal.getContext('2d');
    reveal.width=w;reveal.height=h;
    const edges=[0,532,821,1099,1388,1920];
    let last='',lastFrame=-10;
    const range=(b,a,z,f)=>smooth((b-a+f)/(2*f))*(1-smooth((b-z+f)/(2*f)));
    function blend(g,im,v){g.globalAlpha=Math.min(1,Math.max(0,v));g.drawImage(im,0,0,w,h)}
    return ({t,beat:b,throb,ice,rose:r,ages,dim})=>{
      const show=b>=0;
      if(show&&t-lastFrame<1/64)return;
      if(show){ice=range(b,15,32,2.85)+range(b,48,55,1.54);r=range(b,32,48,2.85)}
      const shade=ages.map((a,i)=>show?smooth((b-.97*Math.abs(i-2))/2.2):dim*smooth(a/1.26));
      const key=[Math.round(ice*255),Math.round(r*255),...shade.map(e=>Math.round(e*255))].join('/');
      if(!show&&key===last)return;
      last=key;lastFrame=t;
      mem.globalCompositeOperation='source-over';blend(mem,gold,1);
      if(ice>.001)blend(mem,polar,ice);
      if(r>.001)blend(mem,rose,r);
      mem.globalAlpha=1;
      const grad=mem.createLinearGradient(0,0,w,0);
      for(let j=0;j<5;j++){
        const a=`rgba(255,255,255,${shade[j]})`;
        grad.addColorStop((edges[j]+50)/w,a);grad.addColorStop((edges[j+1]-50)/w,a);
      }
      mem.globalCompositeOperation='destination-in';mem.fillStyle=grad;mem.fillRect(0,0,w,h);
      blend(ctx,blue,1);blend(ctx,reveal,1);
      if(show){
        ctx.globalCompositeOperation='lighter';blend(ctx,reveal,.019+.044*throb+.022*Math.sin(b*1.6));
        ctx.globalCompositeOperation='source-over';
      }
    };
  }
  window.EstatePlay.palace=async c=>{
    c.info('正在为你准备冬夜的灯火。','冬夜花园');
    const portal=c.stage.closest('#roomPortal'),b=c.book,lamps=b.lamps;
    let a;
    try{a=await stock()}catch(_){
      if(c.alive()){c.info('整座花园为你亮着。');c.action('寄明信片',()=>c.card('palace'),'post');c.next()}
      return;
    }
    if(!c.alive())return;
    let paint;
    try{paint=gpu(c,a,()=>{paint=scenic(c,a)})}catch(e){console.info('花园使用分区灯光',e.message)}
    if(!paint)paint=scenic(c,a);
    const pins=[],names=['西庭门廊','西翼尖塔','中央钟楼','东翼尖塔','东庭门廊'],
      hue=['金色','冰蓝','莓红'],tone=['#ffd884','#a3e6ff','#ff927d'];
    const done=['愿有一盏灯，等你回家。','愿有一扇窗，留给远道而来的朋友。','愿这一刻的暖意，陪你走过四季。'];
    const nodes=[3,5,0,8,6].map(k=>a.data.nodes[k]);
    let playing=false,origin=0,prologue=1,tap=[0,0,-1],ice=+(b.hue===1),rose=+(b.hue===2),
      last=now(),phase=-1,previousAudio=0,clock=0,quiet=false,finished=false;
    const lit=nodes.map((_,i)=>lamps.has(i)?now()-4:NaN);
    function toggle(value){
      portal.classList.toggle('palace-theatre',quiet=value);
      portal.querySelector('.tour-tray').inert=value;portal.querySelector('.tour-tools').inert=value;
      back.tabIndex=value?0:-1;back.hidden=!value;
      if(value)portal.focus({preventScroll:true});
    }
    const back=c.button('palace-curtain','恢复操作',()=>toggle(false),'return','恢复操作');
    back.id='palaceCurtain';back.hidden=true;c.hits.append(back);
    c.signal.addEventListener('abort',()=>toggle(false),{once:true});
    function status(){
      if(playing)return;
      c.info(lamps.size===5?done[b.hue]:'轻点星光，依次点亮五座塔楼。',`${lamps.size} / 5   ${hue[b.hue]}灯火`);
      pins.forEach((v,i)=>{v.hidden=lamps.has(i)||quiet});
    }
    function light(i){
      if(playing||quiet||lamps.has(i))return;
      const [x,y]=nodes[i];tap=[x/1920,y/1080,lit[i]=now()];lamps.add(i);
      c.audio.chime([0,2,4,5,7][i],.44);c.fx.burstAt(x,y);
      status();
      if(lamps.size===5){c.later(()=>{if(!playing)c.audio.sparkle()},655);buttons()}
    }
    nodes.forEach(([x,y],i)=>{
      const p=c.pin(x,y,names[i],()=>light(i),'spark',135);
      p.id='palaceLight'+i;p.classList.add('palace-lamp');pins.push(p);
    });
    function setHue(){
      b.hue=(b.hue+1)%3;
      c.audio.chime([2,4,7][b.hue],.26);
      if(!lamps.size)light(2);
      status();paintButton();
    }
    function paintButton(){
      const btn=portal.querySelector('#palaceColor');
      if(!btn)return;
      btn.style.setProperty('--swatch',tone[b.hue]);btn.title='切换为'+hue[(b.hue+1)%3]+'灯光';
    }
    function reset(){
      for(let i=0;i<5;i++)lit[i]=NaN;
      lamps.clear();finished=false;status();buttons();
    }
    function start(){
      if(playing)return;
      playing=true;phase=-1;clock=now();previousAudio=track?.currentTime||0;
      const pos=(previousAudio+.022)*bpm;
      prologue=(2-(pos%1))/bpm;
      origin=clock+prologue;
      pins.forEach(p=>p.hidden=true);c.audio.chime(7,.25);
      c.info('听，第一排窗灯就要亮了。','序曲');
      buttons();
    }
    function stop(complete=false){
      playing=false;finished=true;toggle(false);phase=-1;b.hue=0;
      for(let j=0;j<5;j++){lamps.add(j);lit[j]=now()-5}
      if(complete)c.audio.sparkle();
      status();buttons();
    }
    function buttons(){
      c.actions.replaceChildren();
      if(playing){
        c.action('只看演出',()=>toggle(true),'spark','chosen').id='palaceHide';
        c.action('结束演出',()=>stop(),'return').id='palaceStop';
      }else{
        c.action(finished?'再看一场':'灯光秀',start,'palace','chosen').id='palaceShow';
        c.action('换灯色',setHue,'','fabric').id='palaceColor';paintButton();
        if(lamps.size===5)c.action('再点一次',reset,'return').id='palaceReset';
        c.action('寄明信片',()=>c.card('palace'),'post').id='palacePost';
      }
      c.next();
    }
    c.listen('keydown',e=>{
      if(e.defaultPrevented||e.metaKey||e.ctrlKey||e.altKey||e.isComposing||portal.closest('.printing,.in-globe'))return;
      if(/^[1-5]$/.test(e.key)){light(+e.key-1);e.preventDefault()}
      else if(e.key.toLowerCase()==='h'&&playing){toggle(!quiet);e.preventDefault()}
      else if((e.key===' '||e.key==='Enter')&&e.target===portal&&!e.repeat){
        e.preventDefault();if(quiet)toggle(false);else if(!playing)start();
      }
    });
    const chapters=[['Ⅰ　雪橇铃','驯鹿跑进了星空。'],['Ⅱ　雪晶','看雪花落在石墙上。'],['Ⅲ　常青','给你一棵会发光的圣诞树。'],['Ⅳ　归家','所有灯火，为你而亮。']];
    let flightBeat=-1;
    c.stack(()=>flightBeat);
    c.tick.add(t=>{
      const d=Math.min(.09,Math.max(0,t-last));last=t;
      let beat=-1,dim=1;
      if(playing){
        const song=track?.currentTime||0;
        // Correct small audio-clock drift. Pausing, seeking and looping the
        // song cannot send the installation backwards or jump past a cue.
        const wall=t-clock,ds=song-previousAudio;
        if(!track?.paused&&ds>0&&Math.abs(ds-wall)<.1)origin+=Math.min(.004,Math.max(-.004,(wall-ds)));
        previousAudio=song;clock=t;
        if(t<origin)dim=smooth((origin-t)/prologue);
        else{
          beat=(t-origin)*bpm;
          if(beat>=64){beat=-1;ice=rose=0;stop(true)}
          else{
            const j=Math.min(3,Math.floor(beat/16));
            if(j!==phase){phase=j;c.info(chapters[j][1],chapters[j][0]);}
          }
        }
      }
      ice+=(+(b.hue===1)-ice)*(1-Math.exp(-5.3*d));rose+=(+(b.hue===2)-rose)*(1-Math.exp(-5.3*d));
      flightBeat=beat;
      paint({t,beat,throb:beat<0?0:Math.exp(-4.81*(beat%1)),ice,rose,dim,
        ages:lit.map(m=>Number.isFinite(m)?Math.min(7,t-m):-1),tap:[tap[0],tap[1],tap[2]>=0?t-tap[2]:-1]});
    });
    status();buttons();
  };
})();
