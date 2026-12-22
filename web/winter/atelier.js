/* Decorative line work, carillon and Foley. All sound, state and drawings stay on this device. */
(() => {
  'use strict';
  const lines = {
    palace:'<path d="M2 28h28M4 28V15h5v13m14 0V15h5v13M3 15l3.5-8 3.5 8zm19 0 3.5-8 3.5 8zM9 17l7-6 7 6M13 28v-6a3 3 0 0 1 6 0v6M16 1l.85 3.2L20 5l-3.15.8L16 9l-.85-3.2L12 5l3.15-.8z"/>',
    globe:'<path d="M7 23a12 12 0 1 1 18 0M6 23h20l2 5H4zM16 7v7m-3.5-3.5h7M8 20l5-5 3 3 4-4 4 6"/>',
    book:'<path d="M16 8Q9 4 2 6v20q7-2 14 2 7-4 14-2V6q-7-2-14 2v20M6 11l6 1M6 16l6 1M20 12l6-1m-6 6 6-1"/>',
    gala:'<circle cx="16" cy="14" r="11.5"/><circle cx="16" cy="14" r="2.4"/><path d="M9 29l6-13m8 13-6-13M7 29h18M16 3v8m-11 3h8m6 0h8M8 6l6 6m4 0 6-6M8 22l6-6m4 0 6 6"/>',
    yard:'<g><circle cx="16" cy="21.4" r="7.5"/><path d="M11 14a6 6 0 0 1-.2-7m10 7a6 6 0 0 0 .2-7M10 7l13-1M12 6l1-4 7 0 1 4M10 14q6 3.5 12-.2l-1 3q-5 2-11 0zM9 21l-6-4m20 4 6-4M5 18v-3m22 3v-3m-7 3 1 5"/><path stroke-width="2.1" d="M14 10h.2m3.7 0h.2M16 21h.1m-.1 3.5h.1"/></g>',
    kitchen:'<path d="M5 17v11h22V17M3 16q-2-2 0-4L13 3q3-2 6 0l10 9q2 2 0 4t-4-1l-9-8-9 8q-2 3-4 1Zm10 12v-6a3 3 0 0 1 6 0v6M9 18v2m14-2v2"/><circle cx="16" cy="13.8" r="2.3"/>',
    bells:'<path d="M8 16q0-9 8-9t8 9q0 5 4 7v2H4v-2q4-2 4-7Zm5 10a3 3 0 0 0 6 0M14 7V5a2 2 0 0 1 4 0v2M7 21h18M3 8l2 2m24-2-2 2M11 16q0-4 3-5"/>',
    station:'<path d="M4 23h24M5 22V12h13v9m1-12h9v12H18M17 8h12M7 12V8H6V5h6v3h-1v4M2 19h2M4 16h13M3 21l-2 5h4M22 12v3h3v-3z"/><circle cx="10" cy="25" r="3"/><circle cx="21.5" cy="24.5" r="4"/>',
    lake:'<path d="M2 23l8-10 5 6 6-10 9 14M6 22h19M4 26h15m3 0h4m-16 3h10M10 2l1.5 4.5L16 8l-4.5 1L10 13l-1.6-3.8L4 8l4.6-1.5ZM25 3v5m-2.5-2.5h5"/>',
    post:'<rect x="3" y="7" width="26" height="19" rx="2"/><path d="M4 9l12 9L28 9M4 24l8-9m16 9-8-9"/>',
    map:'<path d="M3 6l9-3 8 4 9-3v22l-9 3-8-4-9 3zM12 3v22m8-18v22"/><path d="M6 20q4-6 10-5t9-6" stroke-dasharray="1.5 3.2"/>',
    hall:'<path d="M3 28h26M5 28V12h6v16m10 0V12h6v16M3 12l5-9 5 9zm16 0 5-9 5 9zM11 15l5-8 5 8M14 28v-6a2 2 0 0 1 4 0v6M8 16v2m16-2v2"/>',
    snow:'<path d="M16 2v28M4 9l24 14M4 23 28 9M12 5l4 4 4-4M12 27l4-4 4 4M5 14l5-1-1-5m18 10-5 1 1 5M5 18l5 1-1 5m18-10-5-1 1-5"/>',
    spark:'<path d="M16 1Q17 15 31 16 17 17 16 31 15 17 1 16 15 15 16 1Z"/>',
    tree:'<path d="M16 2l-7 10h4l-7 7h5l-8 8h26l-8-8h5l-7-7h4ZM16 27v4"/>',
    gift:'<path d="M4 15v14h24V15M2 10h28v5H2zm14 0v19m0-19Q13 .5 7 3T8 10m8 0Q19 .5 25 3t-1 7"/>',
    save:'<path d="M16 3v17M9 14l7 7 7-7M4 21v6h24v-6"/>',
    return:'<path d="M28 16H5m9-10L4 16l10 10"/>',
    next:'<path d="M4 16h23M18 6l10 10-10 10"/>',
    check:'<path d="m6 16 6 6L27 8"/>',
    audio:'<path d="M4 12h6l6-6v20l-6-6H4zM21 11q5 5 0 10m4-14q8 9 0 18"/>',
    mute:'<path d="M4 12h6l6-6v20l-6-6H4zM21 12l8 8m-8 0 8-8"/>',
    close:'<path d="M7 7l18 18M25 7 7 25"/>'
  };
  function icon(key) {
    return '<svg class="etch etch-'+key+'" width="32" height="32" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+lines[key]+'</svg>';
  }
  function sounds(api) {
    let output, ctx, saved=null, ducking=false;
    const history=new Set();
    function supply() {
      const ac=api.ensureAudioCtx();
      if (!ac) return false;
      if (ctx!==ac) {ctx=ac;output=ctx.createGain();output.connect(ctx.destination);}
      return true;
    }
    function quiet(yes) {
      if(yes===ducking)return;
      if(yes){saved=api.audio.volume;api.audio.volume=saved*.26;}
      else if(saved!=null){api.audio.volume=saved;saved=null;}
      ducking=yes;
    }
    function stop(){
      quiet(false);
      if(!ctx)return;
      const t=ctx.currentTime;
      const old=output;
      old.gain.setTargetAtTime(.0001,t,.032);
      setTimeout(()=>old.disconnect(),250);
      output=ctx.createGain();output.connect(ctx.destination);
    }
    function pipe(source,when,end,env,pan=0){
      const ac=ctx,g=ac.createGain(),p=ac.createStereoPanner();
      p.pan.value=pan;g.gain.setValueAtTime(.00001,when);
      for(const [offset,v] of env)g.gain.exponentialRampToValueAtTime(Math.max(.00001,v),when+offset);
      source.connect(g);g.connect(p);p.connect(output);
      history.add(source);
      source.onended=()=>{history.delete(source);source.disconnect();g.disconnect();p.disconnect()};
      source.start(when);source.stop(when+end);
    }
    function tone(freq,delay,duration,amp,attack=.011,pan=0,endfreq=0){
      const o=ctx.createOscillator(),t=ctx.currentTime+delay;
      o.frequency.value=freq;
      if(endfreq)o.frequency.exponentialRampToValueAtTime(endfreq,t+duration);
      pipe(o,t,duration+.02,[[attack,amp],[duration,.00001]],pan);
    }
    function chime(i,vel=.7) {
      if(!supply())return;
      const f=523.251*Math.pow(2,[0,2,4,5,7,9,11,12][i]/12);
      for(const [mult,level,ring] of [[.5,.13,2.4],[1,1,2.72],[1.196,.29,1.42],[1.504,.26,1.71],[2.007,.52,1.36],[2.513,.17,.87],[3.011,.092,.62],[4.086,.16,.51],[6.171,.053,.29]]){
        tone(f*mult,0,ring*(1-i*.035),level*.105*vel,.005,(i-3.5)*.136);
      }
    }
    function texture(freq,duration,level,at=0,q=.55){
      if(!supply())return;
      const data=ctx.createBuffer(1,Math.ceil(duration*ctx.sampleRate),ctx.sampleRate);
      const v=data.getChannelData(0);for(let n=0;n<v.length;n++)v[n]=Math.random()*2-1;
      const src=ctx.createBufferSource(),bp=ctx.createBiquadFilter(),gain=ctx.createGain();
      const t=ctx.currentTime+at;
      src.buffer=data;bp.type='bandpass';bp.frequency.value=freq;bp.Q.value=q;
      src.connect(bp);bp.connect(gain);gain.connect(output);
      gain.gain.setValueAtTime(0,t);gain.gain.linearRampToValueAtTime(level,t+.08*duration);
      gain.gain.exponentialRampToValueAtTime(.00001,t+duration);
      src.onended=()=>{src.disconnect();bp.disconnect();gain.disconnect()};src.start(t);
    }
    function steam() {
      if(!supply())return;
      const t=ctx.currentTime;
      for(const [f,v] of [[396,1],[496,.89],[592,.69],[790,.31],[1184,.093]]){
        const o=ctx.createOscillator();
        o.frequency.setValueAtTime(f*.884,t);o.frequency.exponentialRampToValueAtTime(f,t+.159);
        o.frequency.linearRampToValueAtTime(f*.987,t+.705);o.frequency.linearRampToValueAtTime(f*.832,t+1.033);
        pipe(o,t,1.1,[[.146,.035*v],[.642,.025*v],[1.05,.00001]],-.28);
      }
      texture(1640,2.05,.104);texture(261,3,.094);
    }
    // Whistles and steam are separate from wheel impacts. Cache one
    // noise sample, then place it at the locomotive's screen position.
    let cinders=null;
    function carriage(x,velocity,alternate){
      const pan=Math.max(-.95,Math.min(.95,x/960-1));
      const weight=Math.max(0,1-Math.max(0,Math.abs(x-960)-680)/1570);
      if(weight<.075||velocity<.04||!supply())return;
      if(!cinders){
        cinders=ctx.createBuffer(1,Math.floor(.39*ctx.sampleRate),ctx.sampleRate);
        const samples=cinders.getChannelData(0);
        for(let i=0;i<samples.length;i++)samples[i]=Math.random()*2-1;
      }
      const when=ctx.currentTime,grain=ctx.createBufferSource(),bp=ctx.createBiquadFilter(),
        gain=ctx.createGain(),p=ctx.createStereoPanner();
      grain.buffer=cinders;
      grain.playbackRate.value=.872+.25*velocity+.075*Math.random();
      bp.type='bandpass';bp.frequency.value=alternate?1210:916;bp.Q.value=.539;
      p.pan.value=pan;
      grain.connect(bp);bp.connect(gain);gain.connect(p);p.connect(output);
      const len=.277-.146*velocity,amp=(alternate?.031:.043)*weight;
      gain.gain.setValueAtTime(.00001,when);
      gain.gain.linearRampToValueAtTime(amp,when+.021);
      gain.gain.exponentialRampToValueAtTime(.00001,when+len);
      grain.onended=()=>{grain.disconnect();bp.disconnect();gain.disconnect();p.disconnect()};
      grain.start(when);grain.stop(when+len+.02);
      tone(alternate?197:163,.006,.134,.032*weight,.004,pan,71);
      if(!alternate)tone(718,.062,.1,.005*weight,.004,pan,473);
    }
    function sparkle(up=true){
      if(!supply())return;
      (up?[1,1.25,1.5,2]:[1.5,1.25]).forEach((a,i)=>tone(a*659.255,i*.084,.79,.023));
    }
    return {chime,texture,steam,stop,quiet,sparkle,carriage};
  }

  // Each image holds the whole bell rig at one angle. The strip boundaries
  // follow the rendered silhouettes, including the moving clappers.
  function bells(ctx,imgs,angles) {
    const rig=window.BELL_RIG;
    ctx.clearRect(0,rig.origin,1920,282);
    ctx.save();
    ctx.globalCompositeOperation="lighter";
    for(let i=0;i<8;i++){
      const index=Math.max(0,Math.min(18,9+angles[i]));
      const a=Math.floor(index),r=index-a;
      for(let j=0;j<((r>.01&&a<18)?2:1);j++){
        const [l,h]=rig.cuts[a+j].slice(i,i+2);
        ctx.globalAlpha=j?r:(r>.01?1-r:1);
        ctx.drawImage(imgs[a+j],l,0,h-l,282,l,rig.origin,h-l,282);
      }
    }
    ctx.restore();
  }
  window.EstateTools={icon,sounds,bells,lines};
})();
