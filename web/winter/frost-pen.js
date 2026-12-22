/* The same drawing engine runs in the room and in a visitor's saved note.
   No server, font fetch or camera access is needed. Coordinates fit 1920 × 1080. */
window.WinterGlass=async function WinterGlass(element,stock,signal,onChange,film){
  'use strict';
  const w=1920,h=1080,pi=Math.PI,TAU=2*pi;
  const reduced=film?{matches:false}:matchMedia('(prefers-reduced-motion: reduce)');
  const image=async src=>{
    const im=new Image();
    im.src=src;await im.decode();
    if(im.naturalWidth!==w||im.naturalHeight!==h)throw Error('window resolution');
    return im;
  };
  const blank=(a=w,b=h)=>{
    const node=document.createElement('canvas');node.width=a;node.height=b;return node;
  };
  const dust=blank(1280,720),glass=blank(),air=blank(1280,720);
  const c=glass.getContext('2d'),d=dust.getContext('2d'),g=air.getContext('2d');
  for(const ctx of [g,d])ctx.scale(2/3,2/3);
  const [trim,dry,mist]=await Promise.all([image(stock.frame),image(stock.winter),image(stock.steam)]);
  if(signal.aborted)return;
  dry.alt='雪夜的窗外';trim.alt='窗台上的蜡烛与热可可';
  element.replaceChildren(dry,dust,glass,trim,air);
  const brush=blank(144,144),pen=brush.getContext('2d');
  const kernel=pen.createRadialGradient(72,72,0,72,72,72);
  for(const [t,a] of [[0,1],[.6,.994],[.75,.885],[.829,.35],[.883,.076],[.927,.022],[1,0]])
    kernel.addColorStop(t,'rgba(0,0,0,'+a+')');
  pen.fillStyle=kernel;pen.fillRect(0,0,144,144);
  let seed=9416;
  function rr(){seed=(seed*1664525+1013904223)>>>0;return seed/4294967296}
  const sprite=(color,flare=false)=>{
    const node=blank(92,92),a=node.getContext('2d');
    const f=a.createRadialGradient(46,46,0,46,46,46);
    for(const [p,v] of [[0,1],[.118,.88],[.33,.361],[.66,.08],[1,0]])
      f.addColorStop(p,'rgba('+color+','+v+')');
    a.fillStyle=f;a.fillRect(0,0,92,92);
    if(flare){
      a.save();a.translate(46,46);a.rotate(-.16);
      a.fillStyle='#fffee6';a.beginPath();
      for(let j=0;j<8;j++){
        const angle=j*pi/4,s=j%2?2.36:j%4?44:33;
        a.lineTo(Math.cos(angle)*s,Math.sin(angle)*s);
      }
      a.closePath();a.fill();a.restore();
    }
    return node;
  };
  const light=sprite('255,184,76'),flake=sprite('239,250,255'),flare=sprite('255,231,184',true);
  const snow=Array.from({length:358},()=>{
    const depth=rr()**2;
    return [rr()*w,rr()*h,rr()*TAU,33+depth*106,3.8+depth*19,.49+rr()*.51];
  });
  const drops=[];
  let frame=0,live=true,time=0,prev=0,active=null,now=0;
  let tape=null,showing=false,lastLine=-1,lastPoint=0,origin=0;
  function place(ctx,shape,x,y,size,opacity) {
    if(opacity<.012)return;
    ctx.globalAlpha=Math.min(1,opacity);
    ctx.drawImage(shape,x-size/2,y-size/2,size,size);
  }
  function climate(t){
    d.clearRect(0,0,w,h);
    for(const [x,y,a,s,r,b] of snow){
      const vx=21*Math.cos(x*.0041+a)+s*.136;
      const xx=((x+vx*t+16*Math.sin(.63*t+a))%(w+128)+(w+128))%(w+128)-64;
      const yy=(y+t*s)%(h+132)-66;
      place(d,flake,xx,yy,r,b*(.84+.16*Math.sin(1.7*t+a)));
    }
    g.clearRect(0,0,w,h);g.globalCompositeOperation='lighter';
    for(const [x,y] of stock.candles){
      const k=.48+.08*Math.sin(11.04*t+y)+.084*Math.sin(4.7*t-x)+.03*Math.sin(16.33*t+x);
      place(g,light,x,y,191,k*.58);
      place(g,light,x+1.79*Math.cos(t*7.9+x),y-6,64+9*k,1.08*k);
    }
    for(const [x,y] of stock.lamps){
      const power=(.5+.5*Math.sin(1.79*t+x*.358+y*.486))**9;
      place(g,light,x,y,64,.28+.26*power);
      place(g,flare,x,y,47+44*power,.69*power);
    }
    // Warm plumes start slowly, then accelerate and spread as they rise.
    const [teaX,teaY]=stock.tea;
    for(let j=0;j<51;j++){
      const side=j%3,p=(t*(.311+side*.033)+j*.26477)%1;
      const x=teaX-17+side*22+(7+27*p)*Math.sin(t*1.72-p*8.83+1.584*side);
      const y=teaY-11-(p*.35+.65*p*p)*(147+side*18);
      place(g,flake,x,y,42+75*p,.066*Math.sin(p*pi)**.82);
    }
    g.globalCompositeOperation='source-over';g.globalAlpha=1;
    for(let i=drops.length-1;i>=0;i--){
      const e=drops[i];if(t-e.s>e.life){drops.splice(i,1);continue}
      const q=(t-e.s)/e.life;
      // Surface tension arrests each bead after the initial slip.
      const yy=e.y+e.dy*(1-(1+6*q)*Math.exp(-6*q));
      const xx=e.x+1.2*Math.sin(q*5.79+e.x*.751)*q;
      g.globalAlpha=Math.min(1,3.6*(1-q));g.beginPath();
      g.ellipse(xx,yy,e.r,e.r*(1.053+.26*Math.sin(q*pi)),.041,0,TAU);
      g.fillStyle='rgba(8,28,39,.32)';g.fill();
      g.fillStyle='rgba(239,254,255,.82)';g.beginPath();g.arc(xx-e.r*.38,yy-e.r*.4,.39*e.r,0,TAU);g.fill();
    }
    g.globalAlpha=1;
    if(active && active.tip && !reduced.matches){
      const [x,y,r]=active.tip;
      g.lineWidth=1.42;g.strokeStyle='#fffbcdcd';
      g.beginPath();g.arc(x,y,r*.786,0,TAU);g.stroke();
    }
  }
  function breathe(){
    c.globalCompositeOperation='source-over';c.globalAlpha=.914;
    c.clearRect(0,0,w,h);c.drawImage(mist,0,0);c.globalAlpha=1;
    c.globalCompositeOperation='destination-out';drops.length=0;
  }
  function dab(x,y,r){
    c.drawImage(brush,x-r,y-r,r*2,r*2);
  }
  function drip(x,y,r){
    if(reduced.matches||drops.length>56||x<263||x>1614||y>723)return;
    drops.push({x,y:y+1.9+r*.83,r:1.04+rr()*2.68,s:time,dy:7.8+rr()*35,life:1.94+rr()*3.526});
  }
  function segment(a,b,wet){
    const len=Math.hypot(b[0]-a[0],b[1]-a[1]);
    const n=Math.max(1,Math.ceil(len/Math.min(5.3,a[2]*.278)));
    for(let j=1;j<=n;j++){
      const t=j/n,r=(1-t)*a[2]+t*b[2];
      const x=(1-t)*a[0]+t*b[0],y=(1-t)*a[1]+t*b[1];
      dab(x,y,r*(.991+.021*Math.sin(x*.076+y*.087)));
      if(wet&&rr()<.028*len/n*.27)drip(x,y,r);
    }
  }
  function print(points,wet=false){
    if(!points.length)return;
    dab(...points[0]);for(let i=1;i<points.length;i++)segment(points[i-1],points[i],wet);
  }
  function repaint(lines){breathe();for(const line of lines)print(line)}
  function show(lines,delay=0,done=null,seconds=0) {
    cancel(false);
    const total=lines.length?lines.at(-1).at(-1)?.[3]||0:0;
    tape=lines;showing=!!lines.length;origin=time+delay;
    lastLine=-1;lastPoint=0;
    if(!showing){breathe();return}
    const speed=seconds?Math.max(.001,total/seconds):Math.max(.82,total/11);
    active={done,speed};breathe();onChange?.(true);
    if(reduced.matches){cancel(true);done?.();return}
    request();
  }
  function cancel(complete=true){
    if(!showing)return;
    if(complete)repaint(tape);
    showing=false;active=null;tape=null;onChange?.(false);
  }
  function advance(){
    if(!showing||time<origin)return;
    const t=(time-origin)*active.speed;
    if(lastLine<0)lastLine=0;
    while(lastLine<tape.length){
      const line=tape[lastLine];
      while(lastPoint<line.length&&line[lastPoint][3]<=t){
        const p=line[lastPoint];
        if(lastPoint===0)dab(...p);else segment(line[lastPoint-1],p,true);
        lastPoint++;active.tip=p;
      }
      if(lastPoint<line.length){
        if(!lastPoint)active.tip=null;
        return;
      }
      lastLine++;lastPoint=0;
    }
    const done=active?.done;cancel(false);done?.();
  }
  function request(){
    if(!film&&live&&!document.hidden&&!frame)frame=requestAnimationFrame(run);
  }
  function run(stamp){
    frame=0;if(!live||document.hidden)return;
    now=stamp*.001;
    time+=prev?Math.min(now-prev,.094):0;prev=now;
    advance();climate(reduced.matches?0.17:time);
    if(!reduced.matches||showing)request();
  }
  function pause(){
    cancelAnimationFrame(frame);frame=0;prev=0;
    if(!document.hidden)request();
  }
  if(!film){
    document.addEventListener('visibilitychange',pause,{signal});
    reduced.addEventListener('change',()=>{if(reduced.matches)cancel();request()},{signal});
  }
  signal.addEventListener('abort',()=>{
    live=false;cancelAnimationFrame(frame);frame=0;onChange=null;
    for(const node of [glass,air,dust,brush])node.width=node.height=1;
    if(element.contains(dry))element.replaceChildren();
  },{once:true});
  breathe();climate(.17);request();
  return {show,cancel,repaint,breathe,print,segment,dab,drip,
    exposure(ctx,seconds){
      time=seconds;advance();climate(time);
      for(const img of [dry,dust,glass,trim,air])ctx.drawImage(img,0,0,w,h);
    },
    output(){
      const canvas=blank(),ctx=canvas.getContext('2d');
      for(const img of [dry,dust,glass,trim,air])ctx.drawImage(img,0,0,w,h);
      return canvas;
    }};
};

