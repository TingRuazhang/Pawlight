/* A portable music-box card. Nothing is posted to a server. We serialize
   pixel data, finite numeric notes and our own fixed player only. Recipient
   input never becomes executable HTML, even with embedded closing tags. */
(() => {
  'use strict';
  function player(model,notes,snow){
    const $=s=>document.querySelector(s);
    model.image=$('main img');
    const flakes=snow($('#drift'),model),panel=$('#bells'),toggle=$('#play'),message=$('#message'),touch=$('#touch');
    const slots=[],last=Array(8).fill(-1e6);
    let muted=false,ctx,bus,timers=[],run=false,next=0,drag=null,delay=0;
    function assure(){
      if(!ctx){
        const Audio=window.AudioContext||window.webkitAudioContext;
        if(!Audio)return false;
        ctx=new Audio();
        bus=ctx.createGain();bus.gain.value=.69;bus.connect(ctx.destination);
      }
      if(ctx.state==='suspended')ctx.resume().catch(()=>{});
      return true;
    }
    function ping(k,live){
      if(!Number.isInteger(k)||k<0||k>7)return;
      const t=performance.now();if(live&&t-last[k]<27)return;
      last[k]=t;const key=slots[k];
      key.classList.add('on');
      setTimeout(()=>{if(performance.now()-last[k]>334) key.classList.remove('on')},410);
      if(live||next++%3===0)flakes.kick(k<4?-1:1,live?.56:.41);
      if(!assure()||muted)return;
      const note=523.25113*2**([0,2,4,5,7,9,11,12][k]/12),start=ctx.currentTime;
      const pan=ctx.createStereoPanner();pan.pan.value=(k-3.5)*.11;pan.connect(bus);
      for(const [mul,volume,tail] of [[.5,.15,2.1],[1,.81,2.57],[1.196,.13,1.14],[1.504,.26,1.93],[2.007,.46,1.25],[2.513,.17,.79],[3.011,.094,.59],[4.086,.1,.49]]){
        const osc=ctx.createOscillator(),gain=ctx.createGain(),end=start+tail*(1-.023*k);
        osc.frequency.value=note*mul;gain.gain.setValueAtTime(.00001,start);
        gain.gain.exponentialRampToValueAtTime(.124*volume,start+.008);
        gain.gain.exponentialRampToValueAtTime(.00001,end);
        osc.connect(gain);gain.connect(pan);osc.onended=()=>{osc.disconnect();gain.disconnect()};
        osc.start(start);osc.stop(end+.02);
      }
      setTimeout(()=>pan.disconnect(),3100);
    }
    function stop(){
      for(const t of timers)clearTimeout(t);
      timers=[];run=false;
      toggle.textContent='再听一遍';toggle.setAttribute('aria-pressed','false');
    }
    function play(){
      if(run){stop();return}
      document.body.classList.add('awake');message.hidden=false;
      clearTimeout(delay);delay=setTimeout(()=>message.hidden=true,6670);
      flakes.kick(1,1.32);assure();run=true;next=0;
      toggle.textContent='停止钟声';toggle.setAttribute('aria-pressed','true');
      for(const [key,t] of notes)timers.push(setTimeout(()=>ping(key,false),t*1000+120));
      timers.push(setTimeout(stop,notes.at(-1)[1]*1000+1600));
    }
    function manual(i){if(run)stop();ping(i,true)}
    for(let i=0;i<8;i++){
      const b=document.createElement('button');b.setAttribute('aria-label','第'+(i+1)+'只铜铃');b.textContent=i+1;
      b.onclick=()=>manual(i);panel.append(b);slots.push(b);
    }
    toggle.onclick=play;
    document.addEventListener('keydown',e=>{
      if(e.metaKey||e.altKey||e.ctrlKey||e.repeat)return;
      if(/^[1-8]$/.test(e.key)){e.preventDefault();document.body.classList.add('awake');manual(+e.key-1)}
      if(e.key===' '&&e.target===document.body){e.preventDefault();play()}
    });
    touch.onpointerdown=e=>{
      if(!e.isPrimary||e.button!==0)return;
      touch.setPointerCapture(e.pointerId);drag=[e.pointerId,e.clientX,e.clientY];
      if(!document.body.classList.contains('awake'))play();
      else flakes.kick(Math.random()>.5?1:-1,1.41);
    };
    touch.onpointermove=e=>{
      if(!drag||drag[0]!==e.pointerId)return;
      const dx=e.clientX-drag[1],dy=e.clientY-drag[2];
      if(Math.abs(dx)+Math.abs(dy)<3)return;
      flakes.kick(dx<0?-1:1,Math.min(.46,Math.hypot(dx,dy)/143));drag=[drag[0],e.clientX,e.clientY];
    };
    touch.onlostpointercapture=()=>drag=null;
    touch.onclick=e=>{if(!e.detail){if(!document.body.classList.contains('awake'))play();else flakes.kick(1,1.47)}};
    flakes.start();
  }
  const composition=[0,2,4,7,5,4,2,1,2,4,0,2,4,7,6,5,4,2,1,0].map((k,i)=>[k,[0,.36,.72,1.2,2,2.36,2.72,3.44,3.8,4.16,4.88,5.24,5.60,6.08,6.80,7.16,7.52,7.88,8.48,9.12][i]]);
  const download=({model,words,paper,score,snow})=>{
    const notes=Array.from(score||[]).filter(pair=>Array.isArray(pair)&&pair.length===2&&Number.isInteger(pair[0])&&pair[0]>=0&&pair[0]<8&&Number.isFinite(pair[1])&&pair[1]>=0&&pair[1]<325).slice(0,96);
    const track=notes.length?notes:composition;
    const {proj,radius,centre,floor}=model;
    const safe=document.createElement('span');safe.textContent=words||'愿你我皆是这人间的幸运儿。';
    const page=`<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'">
<title>送你一场雪 · 2027</title>
<style>
*{box-sizing:border-box}body{margin:0;display:grid;place-items:center;min-height:100vh;min-height:100svh;background:radial-gradient(ellipse at center,#1d374d,#040b17);color:#ffe7b0;font-family:"STSong","Songti SC","SimSun",serif}
main{width:min(100vw,177.77778vh);width:min(100vw,177.77778svh);aspect-ratio:16/9;position:relative;overflow:hidden;container-type:inline-size;box-shadow:0 12px 130px #000b}
main img,#touch{position:absolute;inset:0;width:100%;height:100%;user-select:none;pointer-events:none}
#drift{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;visibility:hidden}
#touch{pointer-events:auto;background:none;border:0;cursor:grab;touch-action:none}
button{color:inherit;font:inherit;cursor:pointer;letter-spacing:.1em;white-space:nowrap;touch-action:manipulation}
button:focus-visible{outline:2px solid #fff3c9;outline-offset:3px}
footer{position:absolute;inset:auto 0 2.67%;display:flex;justify-content:center;align-items:center;gap:1.75em;font-size:1.27cqw}
#play{background:linear-gradient(133deg,#98283a,#641429);border:1px solid #ebc781;box-shadow:inset 0 0 0 .11em #7a1b29,inset 0 0 0 .14em #f9d59780,0 6px 21px #19050acc;border-radius:4em;padding:.57em 1.65em}
#play:hover{background:#a7343e}
#bells{display:none;align-items:center;gap:.45em}
.awake #bells{display:flex}
#bells button{border:1px solid #ffce83bc;border-radius:50%;padding:0;width:2.31em;height:2.31em;background:#0c1e30db;font:italic 1em Georgia,serif;box-shadow:0 4px 14px #23080980;transition:background .22s}
#bells button.on,#bells button:hover{color:#460f1a;background:#ffe19d;box-shadow:0 0 26px #e6a14dbf}
#message{position:absolute;left:2.6%;top:5%;font-size:1.06cqw;line-height:1.7;background:#0c1a2cde;letter-spacing:.09em;padding:.83em 1.35em;border-left:1px solid #ffdb86;pointer-events:none}
#message[hidden]{display:none}
@media (max-width:780px){footer{font-size:1.88cqw;bottom:1.1%;gap:.95em}#message{font-size:1.49cqw}}
</style></head>
<body><main>
<img alt="烛光下的玻璃雪球，里面是一座落满白雪的圣诞庄园" src="${model.image.src}">
<canvas id="drift" width="1920" height="1080"></canvas>
<img alt="${safe.innerHTML.replaceAll('"','&quot;')}" src="${paper.toDataURL('image/png')}">
<button id="touch" aria-label="轻扫玻璃球，让雪落下"></button>
<aside id="message" hidden>轻扫玻璃球，让雪飘起来。<br>也可以自己弹一段钟声。</aside>
<footer><button id="play" aria-pressed="false">听一听，雪里的钟声</button><div id="bells" aria-label="八音铜铃"></div></footer>
</main><script>
'use strict';
const clamp=(n,lo,hi)=>Math.max(lo,Math.min(hi,n)),tau=2*Math.PI;
(${player.toString()})(${JSON.stringify({proj,radius,centre,floor})},${JSON.stringify(track)},${snow.toString()});
</script></body></html>`;
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([page],{type:'text/html;charset=utf-8'}));a.download='送你一场雪 · 2027音乐贺卡.html';
    document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),30000);
    return notes.length;
  };
  window.MusicParcel={download};
})();

