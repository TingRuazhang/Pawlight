/* Time-based snow, steam, and a tiny planetarium. The underlying cameras and
   the 3-D simulation are rendered offline at 60 Hz. */
(() => {
  'use strict';
  const w=1920,h=1080,PI=Math.PI,T=2*PI;
  const sprite=(stops,size=64)=>{
    const c=document.createElement('canvas'),s=size/2;
    c.width=c.height=size;const g=c.getContext('2d'),r=g.createRadialGradient(s,s,0,s,s,s);
    stops.forEach(([x,col])=>r.addColorStop(x,col));g.fillStyle=r;g.fillRect(0,0,size,size);return c;
  };
  const white=sprite([[0,'#fffdfa'],[.36,'#eff8ffdb'],[1,'#daefff00']]);
  const beam=sprite([[0,'#fffde4'],[.08,'#fff4c4'],[.21,'#ffd392bd'],[.42,'#ffb55f62'],[1,'#ef831300']]);
  const fog=sprite([[0,'#fffbeecc'],[.48,'#ecf0f995'],[.85,'#d9edfb1d'],[1,'#d9edfb00']],128);
  const target=sprite([[0,'#fdfbda'],[.12,'#fff4be'],[.28,'#ffe0917e'],[1,'#ffd77d00']]);
  const sat=x=>Math.min(1,Math.max(0,x));
  const ease=x=>sat(x)**2*(3-2*sat(x));
  const rng=n=>()=>((n=(Math.imul(n,1664525)+1013904223)>>>0)/4294967296);
  function glint(ctx,x,y,r,a) {
    ctx.globalAlpha=sat(a);
    ctx.drawImage(beam,x-3.8*r,y-3.8*r,7.6*r,7.6*r);
    ctx.fillStyle='#fffae7';ctx.beginPath();
    for(let i=0;i<8;i++){const t=PI*i*.25,R=i%2?r*.176:r*(i%4?1.64:1.04);ctx.lineTo(x+Math.cos(t)*R,y+Math.sin(t)*R)}
    ctx.closePath();ctx.fill();
  }
  function atmosphere(canvas) {
    const ctx=canvas.getContext('2d',{alpha:true});
    const random=rng(273);
    const flakes=Array.from({length:171},()=>{
      const k=random();return [random()*2080-80,random()*1240-80,random()*T,k*2+1,36+86*k,random()*.61+.21];
    });
    let t0=0,scene='',spawn=[],notes=[],lanterns=[];
    const drift=(t,amount)=>{
      for(let i=0;i<amount;i++){
        const [u,v,p,r,s,opacity]=flakes[i],y=((v+t*s+1320)%1240)-80,
        x=((u+80+41*Math.sin(t*.61+p)+t*(.172*s+7*Math.sin(p)))%2080)-80;
        const d=r*(i%13?2.36:6.7);
        ctx.globalAlpha=opacity*(i%13?.83:.44);
        ctx.drawImage(white,x-d*.5,y-d*.5,d,d);
      }
    };
    function jet(x,y,count,kind='sugar'){
      const powder=kind==='sugar';
      const t=performance.now()/1000;
      for(let i=0;i<count;i++){
        const r=random(),p=(random()-.5)*2;
        spawn.push([t+random()*(powder?.43:.15),x+p*(powder?291:64),y+random()*54,p*(118+random()*184),powder?(random()*81+38):(-274-random()*374),.5+r*.641,(powder?2.23:5.33)+8*r,powder]);
      }
      if(spawn.length>330)spawn.splice(0,spawn.length-330);
    }
    function burstAt(x,y){notes.push([performance.now()/1000,x,y]);if(notes.length>32)notes.shift();}
    function particles(clock) {
      for(let i=spawn.length-1;i>=0;i--){
        const [start,x,y,vx,vy,ttl,d,powder]=spawn[i],dt=clock-start;
        if(dt<0)continue;
        if(dt>ttl){spawn.splice(i,1);continue;}
        const px=x+vx*dt+7*Math.sin(dt*5+i),py=y+vy*dt+(powder?631:728)*dt*dt;
        ctx.globalAlpha=sat((1-dt/ttl)*1.42);ctx.drawImage(white,px,py,d,d);
      }
      for(let i=notes.length-1;i>=0;i--){
        const [start,x,y]=notes[i],dt=clock-start;
        if(dt<0)continue;
        if(dt>.98){notes.splice(i,1);continue;}
        ctx.globalAlpha=.54*(1-dt)**2;ctx.strokeStyle='#ffdb90';ctx.lineWidth=2;ctx.beginPath();
        ctx.ellipse(x,y,34+dt*128,35+dt*123,0,0,T);ctx.stroke();
        for(let j=0;j<7;j++){
          const a=j*T/7,sz=13*(1-dt);const d=(dt+1)*54+dt*71;
          glint(ctx,x+Math.cos(a)*d,y+Math.sin(a)*d+91*dt*dt,sz,.931-dt*.956);
        }
      }
    }
    function vapor(x,y,t,k,opacity=1){
      for(let j=0;j<4;j++){
        ctx.beginPath();
        for(let i=0;i<17;i++){
          const u=i/16,age=t*1.35-u*2.7+j*3.1;
          const vx=x+k*((j-1.6)*33+13*Math.sin(age)+u*19*Math.cos(age*1.3));
          const vy=y-u*k*193-k*12*Math.sin(t+j);
          ctx.moveTo(vx,vy);
          const d=(27+u*24)*k;
          ctx.globalAlpha=opacity*.064*Math.sin(.28+u*2.851);
          ctx.drawImage(fog,vx-d,vy-.7*d,d*2,d*1.44);
        }
      }
    }
    function locomotive(t,p,mark){
      for(let j=0;j<38;j++){
        const age=((t*.59+j/38)%1);
        const old=mark?mark(Math.max(0,p-age*1.48)):null;
        const [x0,y0]=old||[435,485];
        const d=19+age*(91+18*Math.sin(j*3.7));
        const x=x0+age*(73+31*Math.cos(t*2.48-age*7))+Math.sin(j)*d*.28;
        const y=y0-194*age-16*Math.sin(j)*age;
        if(x<-d||x>w+d)continue;
        ctx.globalAlpha=(.196+.043*Math.sin(t*7.174-age*11))*(1-age)**1.85;
        ctx.drawImage(fog,x-d*.521,y-d*.65,d*1.32,d);
      }
    }
    function lantern(x=960,y=934,n=1){
      const start=performance.now()/1000;
      for(let j=0;j<n;j++){
        const k=.74+.57*random();
        lanterns.push([start+(n>1?random()*2.2:0),x+(n>1?(random()-.5)*1400:0),y,k,
          random()*T,10+random()*26,79+k*54]);
      }
      if(lanterns.length>36)lanterns.splice(0,lanterns.length-36);
    }
    function floatLights(now){
      for(let i=lanterns.length-1;i>=0;i--){
        const [start,u,v,scale,phase,vx,vy]=lanterns[i],t=now-start;
        if(t<0)continue;
        const rise=t-.77*(1-Math.exp(-t/.77));
        const x=u+vx*rise+21*(Math.sin(t*1.22+phase)-Math.sin(phase));
        const y=v-vy*rise,r=scale*(1-.067*t);
        if(y< -80||r<.28){lanterns.splice(i,1);continue}
        ctx.save();ctx.translate(x,y);ctx.scale(r,r);
        ctx.rotate(.082*Math.sin(2.42*t+phase)-.069);
        ctx.globalAlpha=ease(t*3)*(.9+.076*Math.sin(t*14.23+phase));
        ctx.drawImage(beam,-77,-76,154,158);
        const gold=ctx.createLinearGradient(-18,1,18,0);
        gold.addColorStop(0,'#d85821');gold.addColorStop(.24,'#ffb44d');gold.addColorStop(.55,'#fff6bb');
        gold.addColorStop(.88,'#ffbd50');gold.addColorStop(1,'#c35525');
        ctx.fillStyle=gold;ctx.strokeStyle='#ffcb74';ctx.lineWidth=1.04;
        ctx.beginPath();ctx.moveTo(-11,21);ctx.bezierCurveTo(-15,8,-22,-9,-17,-20);
        ctx.quadraticCurveTo(0,-29,17,-20);ctx.bezierCurveTo(22,-9,15,8,11,21);
        ctx.closePath();ctx.fill();ctx.stroke();
        ctx.fillStyle='#be562c';ctx.beginPath();ctx.ellipse(0,21,11,2,0,0,T);ctx.fill();
        ctx.fillStyle='#fffcd3';ctx.beginPath();ctx.ellipse(0,20,7,1.4,0,0,T);ctx.fill();
        ctx.strokeStyle='#da71334f';ctx.beginPath();ctx.moveTo(-11,20);ctx.lineTo(-14,-21);
        ctx.moveTo(11,20);ctx.lineTo(14,-21);ctx.stroke();ctx.restore();
      }
    }
    function frame(clock,rail=0,project) {
      const t=clock-t0;
      ctx.clearRect(0,0,w,h);
      if(scene==='yard')drift(t,131);
      if(scene==='palace'){
        window.EstateFlotilla?.paint(ctx,project?project():-1);
        drift(t,165);
        const lights=window.WINTER_PALACE?.spark;
        if(lights)for(let i=0;i<lights.length;i+=3){
          const [x,y]=lights[i],a=(.5+.5*Math.sin(i*42.346+t*(2.14+.162*(i%9))))**22;
          if(a>.045&&x>0&&y>0)glint(ctx,x,y,1.35+4.65*a,.726*a);
        }
      }
      if(scene==='gala'){floatLights(clock);drift(t,124)}
      if(scene==='bells'){
        ctx.save();ctx.beginPath();ctx.rect(146,239,1612,547);ctx.clip();drift(t,73);ctx.restore();
      }
      if(scene==='kitchen'){
        vapor(1512,702,t,.831,.941);
        for(let j=0;j<3;j++){
          const x=[293,375,410][j],y=[611,551,606][j];
          ctx.globalAlpha=.21+.066*Math.sin(t*5+j*3)+.052*Math.cos(t*11.8+j);
          ctx.drawImage(beam,x-49,y-61,98,122);
        }
      }
      if(scene==='station'){locomotive(t,rail,project);drift(t,154);}
      if(scene==='lake'){
        drift(t,52);
        for(let i=0;i<23;i++){
          const a=(Math.sin(t*1.6+i*2.36)*.5+.5)**8;
          if(a>.045)glint(ctx,501+((i*179)%904),25+(i*113)%286,2.4+3*a,a*.88);
        }
      }
      particles(clock);
      ctx.globalAlpha=1;
    }
    function enter(kind){scene=kind;spawn=[];notes=[];lanterns=[];ctx.setTransform(canvas.width/w,0,0,canvas.height/h,0,0);ctx.clearRect(0,0,w,h);t0=performance.now()/1000;}
    return {enter,frame,jet,burstAt,lantern};
  }
  // Chart the stars in any order. The drawings are deliberately small enough
  // to float above the chapel spire in the central area of the sky.
  const patterns=[
    {name:'北极星',line:[[950,45],[1001,140],[1115,155],[1030,229],[1052,330],[950,276],[852,330],[872,227],[792,155],[901,143]],finish:'愿每次出发，都有一盏灯指向回家的路。'},
    {name:'一颗心',line:[[951,134],[871,79],[779,98],[738,168],[782,237],[951,341],[1117,237],[1161,167],[1120,98],[1031,79]],finish:'愿你在爱别人的日子里，也没有忘记自己。'},
    {name:'小帆船',line:[[933,60],[739,223],[1139,223],[966,100],[966,251],[1173,251],[1098,315],[799,315],[729,251],[932,251]],edges:[[0,1],[1,2],[2,3],[3,4],[4,5],[5,6],[6,7],[7,8],[8,9],[9,0]],finish:'愿你在自己的海上，有风，也有靠岸的自由。'}
  ];
  function constellation(c,idx,completed,onStep,finish) {
    const plan=patterns[idx],points=plan.line;
    const ctx=c.getContext('2d');
    ctx.setTransform(c.width/w,0,0,c.height/h,0,0);
    const edges=plan.edges||points.map((_,i)=>[i,(i+1)%points.length]);
    const used=new Set(completed?points.keys():[]),times=points.map(()=>0);
    let at=completed?-10:0,started=0;
    function light(i){
      if(used.has(i))return;
      used.add(i);times[i]=performance.now()/1000;
      onStep(used.size,i,points[i]);
      if(used.size===points.length){at=times[i];finish(plan.finish);}
    }
    function step(t){
      ctx.clearRect(0,0,w,h);
      if(started&&t>=started){
        const i=points.findIndex((_,j)=>!used.has(j));
        if(i<0)started=0;else{light(i);started=t+.248;}
      }
      ctx.lineWidth=1.6;
      for(const [a,b] of edges){
        const A=points[a],B=points[b],ok=used.has(a)&&used.has(b);
        const p=ok?ease((t-Math.max(times[a],times[b]))/.278):1;
        const [from,to]=times[a]>times[b]?[B,A]:[A,B];
        ctx.setLineDash(ok?[]:[4,8]);ctx.strokeStyle=ok?'#ffde94':'#eff7ff';
        ctx.globalAlpha=ok?.88:.26;ctx.beginPath();ctx.moveTo(...from);
        ctx.lineTo(from[0]+(to[0]-from[0])*p,from[1]+(to[1]-from[1])*p);ctx.stroke();
      }
      ctx.setLineDash([]);
      points.forEach(([x,y],i)=>{
        const glow=used.has(i),a=.5+.5*Math.cos(t*2.581+i*.81);
        if(glow)glint(ctx,x,y,10.48+a*2.6,.951);
        else{
          ctx.globalAlpha=.53+.214*a;ctx.drawImage(target,x-27,y-27,54,54);
          ctx.beginPath();ctx.arc(x,y,10.4+a*1.93,0,T);ctx.strokeStyle='#ffefb9';ctx.lineWidth=1.21;ctx.stroke();
          ctx.beginPath();ctx.arc(x,y,4.52,0,T);ctx.fillStyle='#fff4c6';ctx.fill();
        }
      });
      if(at){
        const u=(t-at)/2.273;
        if(u>0&&u<1)for(let i=0;i<47;i++){
          const v=u-i*.00163;
          const x=369+1122*v,y=297-278*Math.sin(PI*v)+44*v;
          ctx.globalAlpha=.98*(1-i/47)**2*Math.sin(Math.PI*u);
          ctx.drawImage(beam,x-17,y-18,34,36);
        }
        for(const [x,y] of points){
          const rx=949+(x-949)*.749+4.41*Math.sin(t*2+y),ry=876-y*.189;
          ctx.globalAlpha=.28+.111*Math.sin(8*t+x);
          ctx.drawImage(target,rx-26,ry-8,52,16);
        }
      }
      ctx.globalAlpha=1;
    }
    const nearest=(x,y)=>{const i=points.findIndex(([a,b])=>Math.hypot(a-x,b-y)<47);if(i>=0)light(i)};
    return {plan,step,light,nearest,auto(){started=performance.now()/1000;}};
  }
  window.EstateSky={atmosphere,constellation,patterns,glint};
})();
