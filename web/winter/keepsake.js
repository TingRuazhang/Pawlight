/* The last camera of the real Cycles dolly, with a second layer of moving
   flakes in the same 3-D sphere. Only the user's chosen PNG leaves memory. */
(() => {
  'use strict';
  const $=s=>document.querySelector(s), {icon,sounds}=window.EstateTools;
  let source;
  const still=()=>{
    if(!source)source=new Promise((yes,no)=>{
      const tag=document.createElement('script');tag.src='./winter/keepsake-data.js';
      const fail=()=>{source=null;tag.remove();no(Error('无法打开雪景'))};
      tag.onerror=fail;
      tag.onload=async()=>{
        try{
          const data=window.DOMED_MANOR;const img=new Image();
          img.src=data.image;await img.decode();
          if(img.naturalWidth!==1920||img.naturalHeight!==1080)throw Error('Incorrect plate');
          tag.remove();delete window.DOMED_MANOR;
          yes({...data,image:img});
        }catch(_){fail()}
      };
      document.head.append(tag);
    });
    return source;
  };
  const clamp=(n,lo,hi)=>Math.max(lo,Math.min(hi,n));
  const tau=Math.PI*2;
  const serif='"STXingkai","华文行楷","KaiTi","STKaiti","Pawlight Serif",serif';
  function inscription(canvas,words){
    const c=canvas.getContext('2d');c.clearRect(0,0,canvas.width,canvas.height);
    c.textAlign='center';c.textBaseline='middle';
    const base=words||'愿你我皆是这人间的幸运儿。';
    const letters=typeof Intl.Segmenter==='function'?Array.from(new Intl.Segmenter('zh-CN',{granularity:'grapheme'}).segment(base),v=>v.segment):Array.from(base);
    c.font='400 44px '+serif;c.letterSpacing='2.9px';
    const wide=c.measureText(base).width>641;
    let lines=[base];
    if(wide){
      let mid=Math.floor(letters.length/2);
      let best=-1e9,cut=mid;
      for(let j=2;j<letters.length-1;j++){
        const s0=letters.slice(0,j).join(''),s1=letters.slice(j).join('');
        const score=-Math.abs(c.measureText(s0).width-c.measureText(s1).width)+
          (/[。，！？、.,!?\s]$/.test(s0)?115:0)-(/^[。？，！、.,!?\s]/.test(s1)?140:0);
        if(score>best){best=score;cut=j}
      }
      lines=[letters.slice(0,cut).join('').trim(),letters.slice(cut).join('').trim()];
    }
    const y=wide?221:244;
    c.lineWidth=1.6;
    const medallion=wide?160:175;
    c.strokeStyle='#ffdc958e';
    for(const dir of [-1,1]){
      c.beginPath();c.moveTo(960+dir*27,medallion);c.lineTo(960+dir*90,medallion);c.stroke();
      c.fillStyle='#ffdfa8';c.beginPath();c.arc(960+dir*99,medallion,2.1,0,tau);c.fill();
    }
    c.fillStyle='#ffe0a2';c.shadowColor='#f8ac3f';c.shadowBlur=15;
    c.beginPath();
    for(let i=0;i<16;i++){
      const radius=i%2?4.7:i%4?8:17;
      c.lineTo(960+Math.sin(i*tau/16)*radius,medallion+Math.cos(i*tau/16)*radius);
    }
    c.closePath();c.fill();
    c.font='400 '+(wide?'40':'44')+'px '+serif;c.letterSpacing=(wide?2.36:3.26)+'px';
    lines.forEach((s,i)=>{
      const cy=y+i*57;
      c.lineWidth=5;c.strokeStyle='#06142c9f';c.shadowColor='#07122e';c.shadowBlur=16;c.strokeText(s,960,cy,i?616:557);
      c.fillStyle='#ffe8b5';c.shadowColor='#ffc95580';c.shadowBlur=13;c.fillText(s,960,cy,i?616:557);
    });
  }
  function snow(canvas,model){
    // The card is also opened in embedded browsers. A transparent, low-latency
    // overlay can be presented there as opaque black. Present complete frames
    // and keep the original photograph visible until a full frame is ready.
    const base=model.image;
    canvas.style.visibility='hidden';
    const ctx=canvas.getContext('2d',{alpha:false});
    const {proj:[px,py,,pw],radius:R,centre:Z,floor:F}=model;
    const R2=(R-.39)**2;
    const list=[];
    function sprite(tint,star){
      const o=document.createElement('canvas');o.width=o.height=48;
      const c=o.getContext('2d');
      const glow=c.createRadialGradient(24,24,0,24,24,24);
      glow.addColorStop(0,'#ffffff');glow.addColorStop(.21,tint+'e0');glow.addColorStop(.46,tint+'49');glow.addColorStop(1,tint+'00');
      c.fillStyle=glow;c.fillRect(0,0,48,48);
      if(star){
        c.fillStyle='#fff9e6';c.beginPath();c.moveTo(24,0);
        c.quadraticCurveTo(25,23,44,24);c.quadraticCurveTo(25,25,24,48);
        c.quadraticCurveTo(23,25,4,24);c.quadraticCurveTo(23,23,24,0);
        c.fill();
      }
      return o;
    }
    const sprites=[sprite('#d5e9ff'),sprite('#ffeecc'),sprite('#ffdc94',true)];
    function start(p,random){
      const angle=Math.random()*tau;
      const radius=Math.sqrt(Math.random())*(R-2.56);
      p.x=Math.sin(angle)*radius;p.y=Math.cos(angle)*radius;
      const top=Z+Math.sqrt(R2-radius*radius);
      p.z=random?F+Math.random()*(top-F):top-.05;
      p.wind=0;p.lift=0;p.age=random?2:0;
    }
    for(let j=0;j<485;j++){
      const p={size:3.3+Math.random()**2*6.2,speed:1.75+Math.random()*1.97,
        phase:tau*Math.random(),tone:j%17===0?2:(j%3===0?1:0),drag:.77+Math.random()*.61};
      start(p,true);list.push(p);
    }
    let prev=0,raf=0,energy=0,drift=0,active=false;
    function reveal(){
      if(!active||!ctx||!base.complete||!base.naturalWidth||ctx.isContextLost?.())return false;
      ctx.globalAlpha=1;
      ctx.drawImage(base,0,0,1920,1080);
      canvas.style.visibility='visible';
      return true;
    }
    canvas.addEventListener('contextlost',()=>{canvas.style.visibility='hidden'});
    canvas.addEventListener('contextrestored',()=>{if(active&&!raf){prev=performance.now()/1000;raf=requestAnimationFrame(frame)}});
    base.addEventListener('load',()=>{if(active&&!raf)raf=requestAnimationFrame(frame)});
    const kick=(side=1,lift=1)=>{
      energy=Math.min(1.7,energy+.849*lift);
      drift=clamp(drift+.69*side*lift,-1.23,1.23);
      for(const p of list){
        p.lift=Math.min(15,p.lift+(1-Math.max(0,p.z-Z)/R)*lift*(3+Math.random()*9));
        p.wind=clamp(p.wind+side*lift*9.3/(Math.sqrt(p.x*p.x+p.y*p.y)+8),-1.67,1.67);
      }
    };
    function frame(ms){
      raf=0;
      if(!reveal())return;
      const t=ms/1000,dt=clamp(t-prev,0,.045);prev=t;
      energy*=Math.exp(-dt*.82);drift*=Math.exp(-dt*.946);
      for(const p of list){
        p.age+=dt;
        const rad=Math.sqrt(p.x*p.x+p.y*p.y);
        const turn=dt*(.076+p.wind+.52*drift+.047*Math.sin(t+p.phase));
        p.wind*=Math.exp(-dt*p.drag);
        const a=Math.cos(turn),b=Math.sin(turn);
        const x=p.x*a-p.y*b,y=p.x*b+p.y*a;
        p.x=x;p.y=y;
        const room=Math.sqrt(Math.max(.01,R2-rad*rad));
        const top=Z+room,bottom=Math.max(F+.31,Z-room);
        p.z+=dt*(p.lift-p.speed+.46*Math.sin(t*1.72+p.phase));
        p.lift*=Math.exp(-dt*1.47);
        if(p.z>top){p.z=top;p.lift*=-.23}
        if(p.z<=bottom){start(p,false);continue}
        const z=p.z;
        if(y>3&&z<17&&Math.abs(x)<22)continue;
        // Homogeneous camera projection exported by Blender. The rear snow
        // is masked below the skyline and the front never crosses the foot.
        const depth=x*pw[0]+y*pw[1]+z*pw[2]+pw[3];
        const sx=960+(x*px[0]+y*px[1]+z*px[2]+px[3])*960/depth;
        const sy=540-(x*py[0]+y*py[1]+z*py[2]+py[3])*540/depth;
        let alpha=clamp(Math.min(p.age*1.3,(z-bottom)/1.52,(top-z)/1.5),0,1);
        if(sy>185&&sy<329&&Math.abs(sx-960)<309)alpha*=.36;
        if(sy>419&&Math.abs(sx-960)<245)alpha*=.56;
        const flicker=.86+.14*Math.sin(t*(3+energy)+p.phase);
        const d=p.size*165/depth*(p.tone===2?2.16:1)*flicker;
        ctx.globalAlpha=Math.min(.99,alpha*(.71-.009*y)*(.78+.12*energy));
        ctx.drawImage(sprites[p.tone],sx-d/2,sy-d/2,d,d);
      }
      ctx.globalAlpha=1;
      raf=requestAnimationFrame(frame);
    }
    return {start(){active=true;prev=performance.now()/1000;if(!raf)raf=requestAnimationFrame(frame)},
      stop(){active=false;cancelAnimationFrame(raf);raf=prev=0;canvas.style.visibility='hidden'},kick};
  }
  window.EstateKeepsake=api=>{
    const f=api.frame,audio=sounds(api),films=new Set(window.WINTER_FILMS||[]);
    const view=document.createElement('section');view.id='snowglobe';view.hidden=true;view.tabIndex=-1;
    view.setAttribute('role','dialog');view.setAttribute('aria-modal','true');view.setAttribute('aria-label','把这场雪带回家');
    view.innerHTML=`
      <div class="snow-image"></div>
      <canvas class="glass-drift" width="1920" height="1080" style="visibility:hidden"></canvas>
      <canvas class="glass-words" width="1920" height="1080"></canvas>
      <div class="glass-reel"></div>
      <button class="tour-return" id="glassExit">${icon('return')} 回到上一幕</button>
      <button class="tour-return" id="glassSkip">直接看雪球 ${icon('next')}</button>
      <button class="dome-touch" aria-label="在玻璃球里扬起一场雪" type="button"></button>
      <div id="domeTip" role="status"></div>
      <form class="dome-form" hidden>
        <input aria-label="雪球里的心愿" maxlength="28" placeholder="写下属于你的心愿" autocomplete="off">
        <button class="tour-key chosen">刻在星空里</button>
        <button type="button" class="tour-key" id="glassCancel">取消</button>
      </form>
      <div class="glass-tools">
        <button class="tour-key" id="glassAgain">${icon('globe')} 重看终章</button>
        <button class="tour-key" id="glassSwirl">${icon('snow')} 摇一场雪</button>
        <button class="tour-key" id="glassWrite">${icon('spark')} 写上心愿</button>
        <button class="tour-key" id="glassSave">${icon('save')} 保存纪念照</button>
        <button class="tour-key chosen" id="glassMail" title="带着心愿和钟声，保存为可独立打开的贺卡">${icon('post')} 存音乐贺卡</button>
      </div>`;
    f.append(view);
    const sel=s=>view.querySelector(s);
    const paper=sel('.glass-words'),drift=sel('.glass-drift'),reel=sel('.glass-reel');
    const tip=sel('#domeTip'),target=sel('.dome-touch'),editor=sel('.dome-form'),field=sel('input'),save=sel('#glassSave');
    const filmsShown=['opening','signed','orb'].filter(k=>films.has(k));
    sel('#glassAgain').hidden=!filmsShown.length;
    let open=false,busy=false,model,flakes,current=0,prior=null,words='',lastW='',drag=null,mode='',timer,lastSound=0;
    function whisper(s,sec=3.5){
      clearTimeout(timer);tip.textContent=s;
      if(sec)timer=setTimeout(()=>tip.textContent='',sec*1000);
    }
    function clear(){
      current++;clearTimeout(timer);tip.textContent='';drag=null;
      for(const node of reel.children){node.pause();node.removeAttribute('src');node.load()}
      reel.replaceChildren();flakes?.stop();
      editor.hidden=true;view.classList.remove('editing','settled','projection');
    }
    function ready(){
      clear();mode='still';
      inscription(paper,words);view.classList.add('settled');flakes.start();
      audio.sparkle(false);
      whisper(api.notes().length?'你弹的旋律已装进雪球，可以保存音乐贺卡了。':'用指尖轻扫玻璃球，让雪再下一会儿。',5.38);
      view.focus({preventScroll:true});
    }
    function film(){
      clear();mode='film';view.classList.add('projection');
      const token=current;let index=0,playing;
      const play=()=>{
        if(token!==current||!open)return;
        if(index===filmsShown.length){ready();return}
        const v=document.createElement('video');v.muted=true;v.playsInline=true;v.disablePictureInPicture=true;v.preload='auto';
        const k=filmsShown[index++];v.dataset.film=k;
        v.style.visibility='hidden';reel.append(v);
        let done=false;
        const next=()=>{
          if(token!==current||!open||done)return;
          done=true;clearTimeout(timer);v.onended=v.onplaying=v.onerror=null;play();
        };
        v.onplaying=()=>{
          if(token!==current||done)return;
          clearTimeout(timer);
          v.style.visibility='visible';view.classList.add('playing');
          if(playing){playing.pause();playing.removeAttribute('src');playing.load();playing.remove()}
          playing=v;
        };
        v.onended=next;v.onerror=next;
        timer=setTimeout(next,3100);
        v.src=window.EstateReel.source(k);v.play().catch(next);
      };
      play();
    }
    async function show(direct=false){
      if(busy||open||api.state.phase!=='hall')return;
      prior=document.activeElement;const token=++current;
      const entry=prior;busy=true;entry?.setAttribute('aria-busy','true');
      try{
        const data=await still();
        if(token!==current||!f.matches('.wish-open,.room-open')||f.matches('.printing')||api.state.phase!=='hall')return;
        if(!model){model=data;sel('.snow-image').append(model.image);flakes=snow(drift,model)}
        const w=$('#skyWishText').textContent.trim();
        if(w!==lastW){words=w===api.defaultWish?'':w;lastW=w}
        open=true;view.hidden=false;f.classList.add('in-globe');
        $('#roomPortal').inert=$('#wish').inert=true;
        api.suspend();view.focus({preventScroll:true});
        if(filmsShown.length&&!direct)film();else ready();
      }catch(e){if(open)close();console.warn(e);entry?.setAttribute('title','雪球暂时未能加载，再点一次可重试。')}
      finally{busy=false;entry?.removeAttribute('aria-busy')}
    }
    function close(resume=true){
      if(busy)current++;
      if(!open)return;
      open=false;clear();view.hidden=true;audio.stop();mode='';
      f.classList.remove('in-globe');
      $('#roomPortal').inert=$('#wish').inert=false;
      if(resume){api.resume();prior?.focus({preventScroll:true,focusVisible:false})}
      prior=null;
    }
    function edit(go){
      editor.hidden=!go;view.classList.toggle('editing',go);
      if(go){field.value=words;field.focus();whisper('',0)}
      else{view.focus({preventScroll:true});inscription(paper,words)}
    }
    editor.onsubmit=e=>{
      e.preventDefault();words=field.value.trim();edit(false);audio.sparkle();flakes.kick(.52,.61);
      whisper(words?'这句话已经留在了雪里。':'把这句祝福送给你。');
    };
    field.oninput=()=>inscription(paper,field.value.trim());
    sel('#glassCancel').onclick=()=>edit(false);
    sel('#glassExit').onclick=()=>close();
    sel('#glassSkip').onclick=ready;
    sel('#glassAgain').onclick=film;
    sel('#glassWrite').onclick=()=>edit(true);
    function shake(dx=1,power=1){
      if(!open||mode!=='still')return;
      flakes.kick(dx,power);
      if(performance.now()-lastSound>566){
        lastSound=performance.now();audio.texture(4310,.708,.033);audio.chime(dx<0?4:6,.22);
      }
    }
    sel('#glassSwirl').onclick=()=>shake(Math.random()>.5?1:-1,1.8);
    target.onpointerdown=e=>{
      if(!e.isPrimary||e.button!==0)return;
      target.setPointerCapture(e.pointerId);drag={id:e.pointerId,x:e.clientX,y:e.clientY};
      const b=target.getBoundingClientRect();
      shake(e.clientX-b.left<b.width*.5?-1:1,1.12);whisper('',0);
    };
    target.onpointermove=e=>{
      if(!drag||drag.id!==e.pointerId)return;
      const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
      if(Math.abs(dx)+Math.abs(dy)<4)return;
      shake(clamp(dx/14,-1,1),Math.min(.4,Math.hypot(dx,dy)/235));drag.x=e.clientX;drag.y=e.clientY;
    };
    target.onlostpointercapture=()=>drag=null;
    target.onclick=e=>{if(e.detail===0)shake(1,1.2)};
    sel('#glassMail').onclick=()=>{
      if(mode!=='still')return;
      try{
        const n=window.MusicParcel.download({model,words,paper,score:api.notes(),snow});
        whisper((n?'已装入你弹的 '+n+' 个音符。':'已装入一首雪夜钟曲。')+'贺卡可单独用浏览器打开。',6.5);
      }catch(_){whisper('没有成功保存，请允许浏览器下载本地文件。')}
    };
    save.onclick=async()=>{
      if(mode!=='still')return;
      const token=current;save.disabled=true;
      try{
        await document.fonts.ready;if(token!==current)return;
        const card=document.createElement('canvas');card.width=1920;card.height=1080;
        const ctx=card.getContext('2d',{alpha:false});
        ctx.drawImage(drift.style.visibility==='visible'?drift:model.image,0,0);ctx.drawImage(paper,0,0);
        const blob=await new Promise(r=>card.toBlob(r,'image/png'));
        if(!blob)throw Error('PNG');
        const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='收藏这场雪 · 2027.png';
        document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),30000);
        if(token===current)whisper('已生成 1920 × 1080 纪念照。');
      }catch(_){if(token===current)whisper('没有成功保存，请允许浏览器下载本地文件。')}
      finally{save.disabled=false}
    };
    window.addEventListener('keydown',e=>{
      if(!open||e.isComposing)return;
      if(e.key==='Escape'){e.preventDefault();if(!editor.hidden)edit(false);else close()}
      if(mode==='film'&&e.key===' '&&e.target===view){e.preventDefault();ready()}
      if(e.key==='Tab'){
        const targets=Array.from(view.querySelectorAll('input,button:not([disabled])')).filter(x=>x.getClientRects().length);
        const j=targets.indexOf(document.activeElement);
        if(e.shiftKey&&j<=0){e.preventDefault();targets.at(-1)?.focus()}else if(!e.shiftKey&&j===targets.length-1){e.preventDefault();targets[0]?.focus()}
      }
    },true);
    return {open:show,reset(){close(false);field.value=lastW=words=''}};
  };
})();

