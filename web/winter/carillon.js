/* December 31. The hands, jewels and candle flames use coordinates from
   Blender. Hall light positions and snow visibility use the actual tree
   and window masks. The same monotonic clock drives sound and movement. */
(() => {
  'use strict';
  const qs=q=>document.querySelector(q), TAU=Math.PI*2;
  const stamp=performance.now.bind(performance);
  const clamp=x=>Math.min(1,Math.max(0,x));
  const plate=window.DecemberPlate;
  if(!plate || !window.EstateTools)return;
  const soft=matchMedia('(prefers-reduced-motion: reduce)');
  function halo(cold,star){
    const c=document.createElement('canvas'),g=c.getContext('2d');
    c.width=c.height=124;
    const wash=g.createRadialGradient(62,62,1,62,62,62);
    for(const [d,alpha] of [[0,1],[.08,.88],[.19,.47],[.42,.177],[.71,.045],[1,0]]){
      const color=cold?'219,240,255':d<.1?'255,253,216':d<.2?'255,231,141':'255,164,50';
      wash.addColorStop(d,'rgba('+color+','+alpha+')');
    }
    g.fillStyle=wash;g.fillRect(0,0,124,124);
    if(star){
      g.translate(62,62);g.rotate(-.083);
      g.fillStyle='#fffae4ed';
      g.beginPath();
      for(let i=0;i<8;i++){
        const a=i/8*TAU,r=i%2?3.7:i%4?57:43;
        g.lineTo(r*Math.cos(a),r*Math.sin(a));
      }
      g.closePath();g.fill();
    }
    return c;
  }
  const warm=halo(false),blue=halo(true),diamond=halo(false,true);
  function dot(g,img,x,y,w,a) {
    if(a<.018 || w<.2)return;
    g.globalAlpha=clamp(a);g.drawImage(img,x-.5*w,y-.5*w,w,w);
  }
  const glass=plate.windows.map(([x,y,d])=>({x,y,mask:Uint8Array.from(atob(d),ch=>ch.charCodeAt(0))}));
  // Clockwise angle is measured from the twelve o'clock position in radians.
  const blades=[
    'M-10 34 L-8 -48 Q-9 -68 -19 -90 Q-27 -106 -14 -121 L0 -172 L14 -121 Q27 -106 19 -90 Q9 -68 8 -48 L10 34 L0 60Z M0 -133 Q-18 -105 0 -88 Q18 -105 0 -133Z',
    'M-3.5 46 L-5 -148 L-12 -182 L-8 -204 L0 -267 L8 -204 L12 -182 L5 -148 L3.5 46 L0 65 Z M0 -211 Q-10 -184 0 -171 Q10 -184 0 -211Z',
    'M-2.22 86 L-1.42 -278 L0 -297 L1.42 -278 L2.22 86 L0 93Z'
  ].map(str=>new Path2D(str));
  function hands(g,seconds){
    const [x,y]=plate.center,sc=plate.unit/206.8;
    g.save();g.translate(x,y);g.scale(sc,sc);
    const angles=[seconds/43200,seconds/3600,seconds/60];
    function metal(dx,colors){
      const fill=g.createLinearGradient(-dx,0,dx,0);
      colors.forEach((v,i)=>fill.addColorStop(i/(colors.length-1),v));
      return fill;
    }
    for(let i=0;i<3;i++){
      const path=blades[i];
      g.save();g.translate(-1.28*i,.07*i);g.rotate(angles[i]*TAU);
      g.fillStyle='rgba(25,11,7,.54)';g.translate(3.43,4.59);g.fill(path,'evenodd');g.translate(-3.43,-4.59);
      g.strokeStyle=i===2?'#611522':'#301a14';g.lineWidth=i===2?1.18:2.08;
      g.lineJoin='round';g.stroke(path);
      g.fillStyle=i===2?metal(2.4,['#941320','#f6542b','#a01818']):
        metal(i===0?11:7,['#90501b','#f2b34e','#fff4ba','#e3b454','#99541f']);
      g.fill(path,'evenodd');
      if(i===2){
        g.strokeStyle='#6b1b1a';g.lineWidth=7;g.beginPath();g.arc(0,76,11,0,TAU);g.stroke();
        g.strokeStyle='#d83527';g.lineWidth=4;g.stroke();
        g.fillStyle='#fff7dc';g.beginPath();g.arc(-8,69,2.1,0,TAU);g.fill();
      }
      g.restore();
    }
    g.fillStyle=metal(17,['#552819','#ae833b','#fff5b4','#cb8341','#6b3422']);
    g.strokeStyle='#6c421e';g.lineWidth=2;g.beginPath();g.arc(0,0,17,0,TAU);g.fill();g.stroke();
    const cabochon=g.createRadialGradient(-4,-5,1,0,0,10.45);
    ['#fff8c7','#db3424','#780412','#410912'].forEach((v,i)=>cabochon.addColorStop(i/3,v));
    g.fillStyle=cabochon;g.beginPath();g.arc(0,0,10,0,TAU);g.fill();g.restore();
  }

  window.EstateClock=function(api){
    const {frame,overlay,state}=api;
    const dial=qs('#carillon'),canvas=qs('#clockHands'),g=canvas.getContext('2d'),image=qs('#clockNegative');
    const form=qs('#clockForm'),text=qs('#clockWish'),numbers=qs('#countLines'),seconds=qs('#secondsLeft');
    const film=qs('#clockFilm');
    const sound=window.EstateTools.sounds(api);
    const disabled='.modal-open,.letter-open,.wish-open,.room-open,.in-globe,.printing';
    const inHall=()=>state.phase==='hall'&&frame.classList.contains('hall-mode')&&!frame.matches(disabled);
    let elapsed=0,base=0,waiting=0,cycle=0,openId=0,tick=-1,ready=false,playing=false;
    let hint=0,last=-1,accent=0,inTune=false,timers=[];
    let activeFilm=false,filmAttempt=0,frameRequest=0;
    function warmFilm(){
      if(!window.WINTER_FILMS?.includes('chimes')||soft.matches||!window.EstateReel)return;
      if(!film.childElementCount){
        window.EstateReel.attach(film,'chimes');
        film.preload='auto';film.load();
      }else if(film.readyState)film.currentTime=0;
    }
    function stopFilm(){
      filmAttempt++;
      if(frameRequest)film.cancelVideoFrameCallback?.(frameRequest);
      frameRequest=0;film.pause();activeFilm=false;
      dial.classList.remove('projecting');
    }
    function runningFilm(){
      if(soft.matches||!film.childElementCount||film.error||!film.requestVideoFrameCallback)return;
      const request=++filmAttempt;
      const fail=()=>{if(request===filmAttempt)stopFilm()};
      frameRequest=film.requestVideoFrameCallback((time,data)=>{
        frameRequest=0;
        if(request!==filmAttempt)return;
        if(!playing||!ready||elapsed>225||film.videoWidth!==1920||data.mediaTime>.27){fail();return}
        activeFilm=true;dial.classList.add('projecting');
      });
      film.play().catch(fail);
    }
    film.addEventListener('error',stopFilm);
    const pop=(id,label,fn)=>{
      const b=document.createElement('button');b.type='button';b.id=id;b.className='tiny-treasure';
      const span=document.createElement('span');span.textContent=label;b.append(span);
      b.addEventListener('click',fn);
      // The unwrapped globe can partially cover the bottom of the mantel clock.
      overlay.insertBefore(b,qs('#placedHotspot_0'));return b;
    };
    const clock=pop('newYearClock','一起倒数，迎接 2027',show);
    const star=pop('treeChime','听听星星的旋律',playTune);
    star.setAttribute('aria-pressed','false');
    function quietTree(){
      timers.forEach(clearTimeout);timers=[];inTune=false;last=-1;
      star.setAttribute('aria-pressed','false');
      if(!playing)sound.stop();
    }
    function playTune(){
      if(!inHall())return;
      clearTimeout(hint);
      if(inTune){quietTree();api.say('');return}
      const record=api.notes(),notes=record.length?record:[[0,0],[4,.377],[5,.77],[7,1.52],[4,2.06],[2,2.598],[1,2.95],[0,3.54]];
      api.ensureAudioCtx();
      inTune=true;star.setAttribute('aria-pressed','true');
      api.say(record.length?'树顶的星星，记住了你在钟楼弹的旋律':'听，树顶的星星在给你回信',3050);
      for(const [i,t] of notes)timers.push(setTimeout(()=>{
        if(!inHall()){quietTree();return}
        last=i;accent=stamp()*.001;sound.chime(i,.594);
      },t*1000));
      timers.push(setTimeout(quietTree,notes.at(-1)[1]*1000+1862));
    }
    // Stop a tune immediately when a different room or modal takes over.
    new MutationObserver(()=>{if(!inHall()){clearTimeout(hint);if(inTune)quietTree()}})
      .observe(frame,{attributes:true,attributeFilter:['class']});
    function twinkle(c,t){
      const now=stamp()*.001;
      c.save();
      if(!soft.matches){
        for(const {x,y,mask} of glass)for(let i=0;i<66;i++){
          const dx=128+111*Math.sin(i*42.744+x*.775)+11*Math.sin(t*.6+i*.7227);
          const dy=(t*(23+(i%13)*1.911)+i*174.9+x*.117)%592;
          const alpha=mask[(dx>>2)+(dy>>2)*64]*.00232;
          dot(c,blue,x+dx,y+dy,6+(i%5)*2.1,alpha);
        }
      }
      c.globalCompositeOperation='lighter';
      const wave=inTune&&last>=0?Math.exp(-3.8*(now-accent)):0;
      for(let i=0;i<plate.tree.length;i++){
        const [x,y]=plate.tree[i];
        const a=soft.matches?0:.386*(.5+.5*Math.sin(i*9.144+t*(1.799+i%9*.237)))**16;
        const b=wave*Math.exp(-((y-(765-71*last))**2)/14392);
        dot(c,diamond,x,y,39+11*a+11*b,a+.534*b);
        if(b>.05)dot(c,warm,x,y,88,b*.366);
      }
      dot(c,warm,958,164,174,.093+wave*.58);
      if(!soft.matches){
        dot(c,diamond,961,103,84,.58*(.5+.5*Math.sin(t*1.713))**11+wave*.432);
        dot(c,diamond,480,382,52,.53*(.5+.5*Math.sin(t*1.46-.82))**12);
      }
      c.restore();
    }

    function prepare(){
      if(!image.getAttribute('src'))image.src='./winter/timepiece.png';
      return image.decode().catch(()=>{if(!image.naturalWidth)throw Error('clock plate')});
    }
    function welcome(){
      clearTimeout(hint);
      prepare().catch(()=>{});
      hint=setTimeout(()=>{
        if(inHall()&&!qs('#hint').classList.contains('show')&&!inTune)
          api.say('点座钟一起倒数，或轻触树顶的星星',4120);
      },7210);
    }
    function lights(now,spent){
      g.clearRect(0,0,1920,1080);
      const t=now*.001;
      if(!soft.matches){
        for(let i=0;i<122;i++){
          const u=(i*167.28+t*(31.3+i%9*5.31))%820;
          const x=995+(i*187.311%754)+Math.sin(i+t*.438)*23;
          const edge=clamp((x-977)/235)*clamp((1720-x)/149)*clamp((802-u)/182)*clamp((u-124)/142);
          dot(g,blue,x,u,10+(i%13)*1.12,edge*.54);
        }
      }
      g.globalCompositeOperation='lighter';
      for(const [x,y] of plate.candles){
        const d=soft.matches?.54:.576+.091*Math.sin(t*7.66+x)+.115*Math.sin(t*4.116+y);
        dot(g,warm,x,y,191,d*.627);dot(g,warm,x,y-4,73,d*.941);
      }
      for(const [x,y] of plate.lamps){
        if(x>0 && x<1920)dot(g,warm,x,y,85,soft.matches?.253:.16+.32*(.5+.5*Math.sin(t*2.377+x))**3);
      }
      for(let j=0;j<12;j++){
        const [x,y]=plate.marks[j];
        const a=playing?clamp(spent*.001*1.235-j+.31):(.33+.32*Math.sin(t*1.81-j*.551))**4;
        const finish=clamp((spent-9673)*.0024);
        dot(g,warm,x,y,95,.65*a+.275*finish);
        dot(g,diamond,x,y,51,.835*a+finish*.12);
      }
      g.globalAlpha=1;g.globalCompositeOperation='source-over';
      // The hour and minute hands almost coincide just before midnight.
      hands(g,Math.min(0,-10+spent*.001));
    }
    function render(now){
      if(!ready)return;
      if(playing&&base===null)base=now;
      elapsed=playing?Math.max(0,now-base):0;
      // The clock never waits for a decoder. Return to the projected hands
      // if playback falls behind or if the first frame fails to arrive.
      if((frameRequest&&elapsed>245)||(activeFilm&&(Math.abs(film.currentTime*1000-elapsed)>211||elapsed>=10000)))stopFilm();
      const n=Math.min(10,Math.floor(elapsed*.001));
      if(playing&&tick!==n){
        tick=n;seconds.textContent=n===10?'新年快乐':String(10-n);
        seconds.classList.toggle('reveal',false);
        if(!soft.matches){
          seconds.getAnimations().forEach(a=>a.cancel());
          void seconds.offsetWidth;seconds.classList.add('reveal');
        }
        if(n===10){
          dial.classList.add('strike');sound.chime(0,.64);sound.chime(4,.51);sound.chime(7,.47);
        }else sound.chime([0,2,4,5,4,2,0,2,4,6][n],.31+.023*n);
      }
      if(!activeFilm)lights(now,elapsed);
      if(playing&&elapsed>=11185){launch();return}
      cycle=requestAnimationFrame(render);
    }
    function launch(){
      if(!ready)return;
      const wish=text.value.trim();
      close(true);
      api.fireworks(wish);
    }
    function begin(e){
      e.preventDefault();
      if(!ready||playing)return;
      api.ensureAudioCtx();
      playing=true;base=null;tick=-1;
      form.hidden=true;numbers.hidden=false;
      runningFilm();
      qs('#countWish').textContent=text.value.trim()||'愿你我皆是这人间的幸运儿。';
      qs('#skipClock').focus({preventScroll:true,focusVisible:false});
    }
    async function show(){
      if(!inHall()||ready)return;
      clearTimeout(hint);quietTree();
      const id=++openId;
      api.ensureAudioCtx();
      try{await prepare()}catch(_){
        if(inHall()&&id===openId)api.say('座钟正在休息，点「许愿」也能看烟花。');
        return;
      }
      if(id!==openId||!inHall())return;
      api.say('');api.stopHearthAnimation();
      ready=true;playing=false;waiting=0;
      warmFilm();
      text.value=qs('#personalWish').value;
      form.hidden=false;numbers.hidden=true;seconds.textContent='';
      frame.classList.add('room-open');dial.hidden=false;
      dial.focus({preventScroll:true});render(stamp());
    }
    function close(forSky=false,resume=true){
      openId++;clearTimeout(hint);cancelAnimationFrame(cycle);
      if(!ready)return;
      ready=playing=false;waiting=0;
      stopFilm();
      dial.hidden=true;dial.classList.remove('strike');
      frame.classList.remove('room-open');
      if(!forSky)sound.stop();
      if(resume&&state.phase==='hall'){
        api.startHearthAnimation();
        if(!forSky)requestAnimationFrame(()=>{if(inHall())clock.focus({preventScroll:true,focusVisible:false})});
      }
    }
    // A background tab should resume its countdown rather than skip the wish.
    document.addEventListener('visibilitychange',()=>{
      if(!ready)return;
      if(document.hidden){waiting=stamp();cancelAnimationFrame(cycle);film.pause();return}
      if(waiting&&playing&&base!==null)base+=stamp()-waiting;
      if(activeFilm)film.play().catch(stopFilm);
      waiting=0;cancelAnimationFrame(cycle);render(stamp());
    });
    document.addEventListener('keydown',e=>{
      if(!ready||e.defaultPrevented||e.isComposing)return;
      if(e.key==='Escape'){e.preventDefault();close();return}
      if(e.key==='Tab'){
        const targets=playing?[qs('#leaveClock'),qs('#skipClock')]:[qs('#leaveClock'),text,qs('#startClock')];
        const i=targets.indexOf(document.activeElement);
        if(i<0||(!e.shiftKey&&i===targets.length-1)||(e.shiftKey&&i===0)){
          e.preventDefault();targets[e.shiftKey?targets.length-1:0].focus();
        }
      }else if(!playing&&e.key==='Enter'&&document.activeElement===dial)begin(e);
    });
    form.onsubmit=begin;
    qs('#leaveClock').onclick=()=>close();
    qs('#skipClock').onclick=launch;
    function reset(){
      quietTree();close(false,false);text.value='';qs('#countWish').textContent='';
    }
    return {welcome,twinkle,reset};
  };
})();

