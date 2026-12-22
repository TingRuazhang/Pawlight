/* This same reader runs in the estate and in the self-contained keepsake.
   The latter has no build tools, external resources or network calls. */
window.WinterReader=async function readBook(container,data,makePaper,hooks){
  'use strict';
  hooks=hooks||{};
  const embed=!!hooks.close,{camera}=data;
  const root=container.attachShadow({mode:'open'}),q=s=>root.querySelector(s);
  function img(src){return new Promise((ok,no)=>{
    if(typeof src!=='string'){ok(src);return}
    const im=new Image();im.decoding='async';im.onload=()=>ok(im);im.onerror=no;im.src=src;
  })}
  const [backdrop,...sheets]=await Promise.all([data.desktop,...data.sheets].map(img));
  if(!container.isConnected)return;
  const pencil={
    return:'M19 11H4m6-6-6 6 6 6',next:'M4 11h15m-6-6 6 6-6 6',
    full:'M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6',
    book:'M12 6C10 4 6 3.5 2 4v15c4-.7 8-.5 10 1.5C14 18.5 18 18.3 22 19V4c-4-.5-8 0-10 2v14.5',
    save:'M12 2v13m-5-5 5 5 5-5M4 14v6h16v-6',
    play:'M7 4v16l13-8Z',pause:'M8 5v14m8-14v14'
  };
  const icon=id=>`<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${pencil[id]}"/></svg>`;
  root.innerHTML=`<style>
    :host{display:block;position:absolute;inset:0;container-type:inline-size;isolation:isolate;outline:0;z-index:42;background:#221611;color:#fce8bb;-webkit-tap-highlight-color:transparent;overflow:hidden}
    *{box-sizing:border-box}
    article{position:absolute;inset:0;font:500 1.07cqw/1.35 "Pawlight Serif","Noto Serif SC","Songti SC","SimSun",serif;user-select:none;-webkit-user-select:none;touch-action:none}
    article>.scenery,canvas,.shade{position:absolute;inset:0;width:100%;height:100%;display:block;pointer-events:none}
    .shade{background:linear-gradient(to bottom,#11090785,transparent 11%,transparent 87%,#0d0606b5)}
    header,footer,.keys,.cue,.folio,button{display:flex;align-items:center;justify-content:center}
    header{position:absolute;left:2.6%;right:2.6%;top:3.3%;justify-content:space-between}
    header>.keys{margin-left:auto;justify-content:flex-end;gap:.68cqw}
    button{position:relative;color:#fff4d4;gap:.55em;font:inherit;letter-spacing:.065em;white-space:nowrap;cursor:pointer;background:linear-gradient(170deg,#402c21ed,#261810ed);border:1px solid #e6c59490;border-radius:.23em;outline:1px solid transparent;box-shadow:0 .25em .6em #140a0887,inset 0 0 0 .11em #321e17,inset 0 0 0 .14em #ffe5b726;padding:.54em .96em;transition:background .15s,filter .15s}
    button svg{width:1.04em;height:1.04em;flex:none;color:#f6cb83}
    button.chosen{background:linear-gradient(170deg,#a6323d,#72131e);border-color:#e4b571}
    button[hidden],[hidden]{display:none!important}
    button[disabled]{opacity:.47;cursor:default}
    button:not([disabled]):hover{filter:brightness(1.34);border-color:#ffe0a6}
    button:focus-visible{outline:2px solid #fff;outline-offset:3px}
    .legend{position:absolute;left:50%;top:4.15%;transform:translateX(-50%);white-space:nowrap;display:flex;align-items:center;text-shadow:0 .1em .45em #0d0705,0 .03em .21em #301704;color:#ffedc8;font-size:1.17em;letter-spacing:.34em;text-indent:.34em}
    .legend:before,.legend:after{content:'';display:block;width:4em;height:1px;margin:0 .6em;background:linear-gradient(90deg,transparent,#e9bd7a)}
    .legend:after{transform:rotate(180deg)}
    .flip{position:absolute;inset:12% 1.3% 12.4%;cursor:grab;outline:0}
    .flip:active{cursor:grabbing}
    footer{position:absolute;bottom:2.3%;left:0;right:0;gap:.75em}
    .folio{gap:.7em;color:#ffe9bb;text-shadow:0 .14em .46em #100503;background:#281912b8;border:1px solid #dcb57870;padding:.54em .97em;border-radius:.23em;line-height:1.35}
    .folio i{display:block;width:.45em;height:.45em;background:#deb775;transform:rotate(45deg);outline:1px solid #edcd8a;outline-offset:2px;margin:0 .27em}
    .folio span{font-family:Georgia,serif;font-variant-numeric:tabular-nums;letter-spacing:.12em}
    .cue{position:absolute;left:50%;bottom:10.1%;padding:.46em 1.1em;background:#251710eb;color:#fff3d4;letter-spacing:.08em;font-size:.98em;border:1px solid #edcd8a8c;border-radius:.21em;transform:translateX(-50%);opacity:0;pointer-events:none;transition:opacity .25s;text-align:center;white-space:nowrap}
    .cue.show{opacity:1}
    .candle{position:absolute;pointer-events:none;transform:translate(-50%,-50%);width:10.75%;aspect-ratio:1;border-radius:50%;background:radial-gradient(circle,#ffe5a763 0%,#ffb14222 23%,transparent 68%);animation:flicker 2.64s ease infinite alternate;mix-blend-mode:screen;opacity:.7}
    @keyframes flicker{0%,78%{opacity:.42}15%,52%{opacity:.63}36%,100%{opacity:.83}}
    article.moving .legend{opacity:0}
    .legend{transition:opacity .22s}
    @container(max-width:900px){article{font-size:1.53cqw}header{top:2.3%}footer{bottom:1.6%}button,.folio{padding:.37em .77em}.legend{top:3.45%;font-size:1em}.cue{font-size:1em}}
    @container(max-width:560px){article{font-size:1.85cqw}.legend{font-size:.92em;left:47%}.legend:before,.legend:after{display:none}.folio,button{padding:.39em .62em}}
    @media(prefers-reduced-motion:reduce){.candle{animation:none}.cue,.legend{transition:none}}
  </style>
  <article aria-label="冬日纪念册" role="dialog" aria-modal="true">
    <canvas width="1920" height="1080" aria-label="两张并排的照片，拖动纸页或使用左右方向键翻页"></canvas>
    <div class="shade"></div>
    <div class="legend">一册冬天</div>
    <header>
      <button id="leaveBook" `+(embed?'':'hidden')+`>${icon('return')} 回到相簿</button>
      <div class="keys">
      <button id="saveSpread" title="保存这两页照片和题笺">${icon('save')} 存这一页</button>
      <button id="keepBook" class="chosen" title="保存带八张照片和题笺的独立网页" `+(embed?'':'hidden')+`>${icon('book')} 保存整册</button>
      <button id="bookFull" `+(embed?'hidden':'')+`>${icon('full')} <span>全屏欣赏</span></button>
      </div>
    </header>
    <div class="flip" aria-hidden="true"></div>
    <div class="cue" role="status" aria-live="polite"></div>
    <footer>
      <button id="paperLeft">${icon('return')} 上一页</button>
      <div class="folio" aria-live="polite"><span>01</span><i></i><span>02</span></div>
      <button id="paperRight">下一页 ${icon('next')}</button>
      <button id="autoBook">${icon('play')} 自动翻页</button>
    </footer>
  </article>`;
  const article=q('article'),prev=q('#paperLeft'),next=q('#paperRight'),auto=q('#autoBook'),work=q('.flip');
  const controller=new AbortController(),opts={signal:controller.signal};
  backdrop.className='scenery';backdrop.alt='';backdrop.draggable=false;
  article.prepend(backdrop);
  for(const [j,[x,y]] of camera.candles.entries()){
    const l=document.createElement('span');l.className='candle';
    l.style.cssText='left:'+x/19.2+'%;top:'+y/10.8+'%;animation-delay:'+(-1.22*j)+'s';
    article.insertBefore(l,q('canvas'));
  }
  let canvas=q('canvas'),paper=null,position=hooks.spread||0,settled=position,go=0,timer=0,lastStill=-1;
  let holding=null,closed=false,packing=false,autoOn=false,noticeTimer=0,ambience;
  const range=(x,a,b)=>Math.max(a,Math.min(b,x));
  const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
  const stamp=k=>String(k).padStart(2,'0');
  function whisper(text,ms=3300){
    const tag=q('.cue');clearTimeout(noticeTimer);
    tag.textContent=text;tag.classList.toggle('show',!!text);
    if(ms)noticeTimer=setTimeout(()=>tag.classList.remove('show'),ms);
  }
  function soft(){
    paper?.dispose();paper=null;
    const fresh=canvas.cloneNode(false);canvas.replaceWith(fresh);canvas=fresh;
    container.dataset.mode='paper';lastStill=-1;pose(position);
  }
  function resting(pos){
    const spread=Math.round(pos);
    if(lastStill===spread)return;
    lastStill=spread;
    const g=canvas.getContext('2d',{alpha:true});g.clearRect(0,0,1920,1080);
    // Parallel scan lines are projected on the same book boards. This
    // remains legible even when the browser has disabled WebGL entirely.
    const corners=camera.corners,top=Math.round(corners[1][1]),bottom=Math.round(corners[0][1]);
    for(let i=0;i<2;i++){
      const sheet=sheets[2*spread+i];
      for(let y=top;y<bottom;y++){
        const f=(y-top)/(bottom-top),edge=corners[1][0]*(1-f)+corners[0][0]*f;
        g.drawImage(sheet,0,f*sheet.height,sheet.width,sheet.height/(bottom-top),i?960:edge,y,960-edge,1);
      }
    }
    const tone=g.createLinearGradient(898,0,1022,0);
    tone.addColorStop(0,'#5d301000');tone.addColorStop(.5,'#40200d66');tone.addColorStop(1,'#5d301000');
    g.fillStyle=tone;g.fillRect(898,top,124,bottom-top);
  }
  function pose(x,grip=0){
    position=range(x,0,3);
    if(paper)paper.draw(position,grip);
    else resting(position);
  }
  try{paper=makePaper(canvas,camera,sheets,soft)}catch(_){paper=null}
  if(!paper)soft();else container.dataset.mode='spatial';
  function tick(){
    const folio=q('.folio').querySelectorAll('span');
    folio[0].textContent=stamp(settled*2+1);folio[1].textContent=stamp(settled*2+2);
    prev.disabled=settled===0;next.disabled=settled===3;
    container.dataset.spread=String(settled);
    article.classList.toggle('moving',!!(go||holding));
    auto.innerHTML=autoOn?icon('pause')+'暂停翻页':icon('play')+'自动翻页';
    auto.setAttribute('aria-pressed',String(autoOn));
  }
  function rustle(level=1){
    try{
      const CTX=window.AudioContext||window.webkitAudioContext;
      if(!CTX)return;
      const ctx=ambience||(ambience=new CTX());
      if(ctx.state==='suspended')ctx.resume().catch(()=>{});
      const buff=ctx.createBuffer(1,Math.floor(.46*ctx.sampleRate),ctx.sampleRate);
      const points=buff.getChannelData(0);
      for(let i=0;i<points.length;i++)points[i]=Math.random()*2-1;
      const src=ctx.createBufferSource(),amp=ctx.createGain(),band=ctx.createBiquadFilter(),t=ctx.currentTime;
      src.buffer=buff;band.type='bandpass';band.frequency.setValueAtTime(810,t);band.Q.value=.75;
      band.frequency.exponentialRampToValueAtTime(3330,t+.21);band.frequency.exponentialRampToValueAtTime(550,t+.44);
      amp.gain.setValueAtTime(.00001,t);amp.gain.linearRampToValueAtTime(.033*level,t+.153);
      amp.gain.exponentialRampToValueAtTime(.001,t+.355);amp.gain.linearRampToValueAtTime(.016*level,t+.378);
      amp.gain.exponentialRampToValueAtTime(.0001,t+.458);
      src.connect(band).connect(amp).connect(ctx.destination);src.start();
    }catch(_){}
  }
  function stopAuto(){autoOn=false;clearTimeout(timer);tick()}
  function schedule(){
    clearTimeout(timer);
    if(autoOn){
      timer=setTimeout(()=>{
        if(closed)return;
        if(settled>=3){stopAuto();return}
        flip(1);
      },4950);
    }
  }
  function finish(target=settled){
    cancelAnimationFrame(go);go=0;settled=range(Math.round(target),0,3);
    holding=null;pose(settled);tick();schedule();
  }
  function animate(to,grip=0){
    if(closed)return;
    cancelAnimationFrame(go);go=0;
    const start=position,end=range(to,0,3);
    if(start===end||!paper||reduce){finish(end);return}
    const duration=Math.max(.31,Math.sqrt(Math.abs(start-end)))*1100;
    const origin=performance.now();
    article.classList.add('moving');
    function next(now){
      if(closed)return;
      const t=range((now-origin)/duration,0,1);
      if(t>=1){finish(end);return}
      // The mesh uses smoothstep at both ends. Preserve the release
      // velocity when the reader lets go of a partly lifted leaf.
      const distance=start-settled;
      const travel=distance===0?t:1-Math.pow(1-t,1.18);
      pose(start+(end-start)*travel,grip*(1-t));
      go=requestAnimationFrame(next);
    }
    go=requestAnimationFrame(next);
    rustle();
  }
  function flip(sign){
    if(!go&&!holding&&!packing){whisper('');animate(settled+sign)}
  }
  prev.onclick=()=>{stopAuto();flip(-1)};
  next.onclick=()=>{stopAuto();flip(1)};
  auto.onclick=()=>{
    if(autoOn){stopAuto();return}
    if(go||holding)return;
    if(settled===3)finish(0);
    autoOn=true;tick();whisper('');schedule();
  };
  work.addEventListener('pointerdown',e=>{
    if(go||holding||!e.isPrimary||e.button!==0||packing)return;
    stopAuto();whisper('');
    const rect=work.getBoundingClientRect();
    const startSide=e.clientX>=rect.x+rect.width/2?1:-1;
    holding={id:e.pointerId,x:e.clientX,dir:startSide,y:e.clientY,width:rect.width,t:e.timeStamp,
      reach:range((e.clientY-rect.top)/rect.height,0,1)*2-1};
    work.setPointerCapture(e.pointerId);
  });
  work.addEventListener('pointermove',e=>{
    if(!holding||e.pointerId!==holding.id)return;
    const s=holding,dx=s.x-e.clientX;
    if(Math.abs(dx)<4&&!s.dragging)return;
    if(!s.dragging){
      s.dragging=true;
      s.dir=dx>=0?1:-1;
      article.classList.add('moving');
    }
    const a=range(s.dir*dx/(s.width*.63),0,1);
    // Area-preserving roll: convert the horizontal travel into an angle.
    const u=Math.acos(1-2*a)/Math.PI;
    pose(settled+s.dir*u,s.reach);
  });
  function drop(e,interrupted=false){
    if(!holding||e.pointerId!==holding.id)return;
    const s=holding;holding=null;
    if(work.hasPointerCapture(e.pointerId))work.releasePointerCapture(e.pointerId);
    const dist=(s.x-e.clientX)*s.dir/s.width;
    const commit=!interrupted&&(!s.dragging||dist>.234||(dist>.053&&e.timeStamp-s.t<385));
    if(settled+s.dir<0||settled+s.dir>3){
      finish();whisper(settled===3?'最后一页了。愿我们还有下一本。':'这里是故事的开头。',2150);return;
    }
    animate(settled+(commit?s.dir:0),s.reach);
  }
  work.onpointerup=e=>drop(e);
  work.onpointercancel=work.onlostpointercapture=e=>drop(e,true);
  function download(blob,name){
    if(!blob||closed)return;
    const link=document.createElement('a'),address=URL.createObjectURL(blob);
    link.href=address;link.download=name;
    document.body.append(link);link.click();link.remove();
    setTimeout(()=>URL.revokeObjectURL(address),32000);
  }
  function exportPNG(){
    if(packing||holding||go){whisper('等这页轻轻落下，再保存吧。');return}
    stopAuto();
    const c=document.createElement('canvas');c.width=1920;c.height=1080;
    const g=c.getContext('2d',{alpha:false});
    pose(settled);g.drawImage(backdrop,0,0,c.width,c.height);g.drawImage(canvas,0,0);
    const name='一册冬天 · '+stamp(settled*2+1)+'-'+stamp(settled*2+2)+'.png';
    c.toBlob(blob=>{
      if(!closed){download(blob,name);whisper('这两页已经装好，去下载里看看吧。')}
    },'image/png');
  }
  q('#saveSpread').onclick=exportPNG;
  q('#keepBook').onclick=async()=>{
    if(!embed||packing||go||holding)return;
    stopAuto();packing=true;
    q('#keepBook').disabled=true;
    try{
      const paperStock=[];
      for(let j=0;j<8;j++){
        if(closed)return;
        whisper('正在装订第 '+(j+1)+' 页…',0);
        await new Promise(y=>requestAnimationFrame(y));
        paperStock.push(sheets[j].toDataURL('image/webp',.963));
      }
      if(closed)return;
      const tag='<scr'+'ipt>',end='</scr'+'ipt>';
      const serialized=JSON.stringify({desktop:data.desktop,camera,sheets:paperStock}).replaceAll('<','\\u003c');
      const output=`<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
        <meta name="color-scheme" content="dark"><title>一册冬天 · 八张回忆</title>
        <style>*{box-sizing:border-box}body{margin:0;display:grid;place-items:center;height:100dvh;background:radial-gradient(ellipse,#443027,#1b1416 60%,#0e0e16);overflow:hidden}
        main{position:relative;width:min(100vw,177.7777778dvh);aspect-ratio:16/9;box-shadow:0 2vh 6vh #0006}#reader{position:absolute;inset:0}p{position:absolute;left:0;right:0;top:44%;font:clamp(12px,1.4vw,25px)/1.4 serif;color:#fce5b3;text-align:center;letter-spacing:.24em}</style></head>
        <body><main><p id="label">正在翻开这一册冬天…</p><div id="reader"></div></main>
        ${tag}
        (${readBook.toString()})(document.getElementById("reader"),${serialized},${makePaper.toString()})
          .then(book=>{document.getElementById("label").remove();book.focus()})
          .catch(()=>{document.getElementById("reader").remove();document.getElementById("label").textContent="请用浏览器打开完整的相册文件。"});
        ${end}</body></html>`;
      download(new Blob([output],{type:'text/html;charset=utf-8'}),'一册冬天 · 八张回忆.html');
      whisper('整本相册已生成。文件里有八张照片和题笺，请妥善保管。',5700);
    }catch(_){if(!closed)whisper('装订没能完成，请再试一次。')}
    finally{packing=false;if(!closed)q('#keepBook').disabled=false}
  };
  const full=q('#bookFull');
  if(!document.fullscreenEnabled)full.hidden=true;
  full.onclick=async()=>{
    try{
      if(document.fullscreenElement)await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    }catch(_){whisper('当前窗口不支持全屏。')}
  };
  document.addEventListener('fullscreenchange',()=>full.querySelector('span').textContent=document.fullscreenElement?'退出全屏':'全屏欣赏',opts);
  q('#leaveBook').onclick=()=>hooks.close?.();
  function key(e){
    if(closed||e.metaKey||e.ctrlKey||e.altKey||e.isComposing)return;
    if(e.key==='Escape'&&hooks.close){e.preventDefault();e.stopImmediatePropagation();hooks.close();return}
    if(e.key==='Tab'){
      const all=[...root.querySelectorAll('button:not([disabled]):not([hidden])')];
      const i=all.indexOf(root.activeElement);
      if(i<0||(!e.shiftKey&&i===all.length-1)||(e.shiftKey&&i===0)){
        e.preventDefault();all[e.shiftKey?all.length-1:0]?.focus({preventScroll:true});
      }
      e.stopImmediatePropagation();return;
    }
    if(['ArrowRight','ArrowLeft','Home','End','PageUp','PageDown'].includes(e.key)){
      e.preventDefault();e.stopImmediatePropagation();
      if(go||holding||packing)return;
      stopAuto();
      if(e.key==='Home'||e.key==='End')finish(e.key==='Home'?0:3);
      else flip(e.key==='ArrowRight'||e.key==='PageDown'?1:-1);
    }
  }
  window.addEventListener('keydown',key,{capture:true,signal:controller.signal});
  document.addEventListener('visibilitychange',()=>{
    if(document.hidden&&autoOn)stopAuto();
  },opts);
  pose(settled);tick();
  return {
    destroy(){
      closed=true;controller.abort();cancelAnimationFrame(go);
      clearTimeout(timer);clearTimeout(noticeTimer);
      if(ambience)ambience.close().catch(()=>{});
      paper?.dispose();root.replaceChildren();
    },
    focus(){
      (embed?q('#leaveBook'):next).focus({preventScroll:true,focusVisible:false});
      whisper(paper?'轻拖书页，或按左右方向键翻页。':'轻点左页或右页，就能翻页。',3340);
    }
  };
};
