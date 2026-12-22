/* A clock-driven December sky. One instanced draw per frame on WebGL2.
   Independent sparks and air resistance are evaluated in seconds. The film
   compiler calls the same score at exact 1/60 s intervals without a browser. */
((root)=>{
  'use strict';
  const PI=Math.PI,TAU=PI*2,sin=Math.sin,cos=Math.cos,exp=Math.exp,pow=Math.pow;
  const sat=x=>x<0?0:x>1?1:x;
  const ramp=(a,b,t)=>{const u=sat((t-a)/(b-a));return u*u*(3-2*u)};
  function random(seed){return ()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)}
  const gold=[1,.72,.31],paper=[1,.95,.77],milk=[.98,1,1];
  const colors=[gold,[1,.38,.28],[.42,.84,1],[1,.72,.81],[.81,.59,1],[.55,.97,.89],paper];
  const CAP=29300,STRIDE=8;
  // Cubic pen strokes in a 90 × 142 point grid. Arc-length samples keep
  // the luminous pearls equally spaced along both the serif and the bowl.
  function numbers(){
    const two=[
      [[8,35],[11,-8,83,-12,82,32],[81,65,21,91,5,137],[28,137,64,137,80,137],[84,137,85,121,86,118]],
      [[9,36],[23,21,4,22,9,36]],
      [[66,8],[95,53,24,80,5,137]]
    ];
    const zero=[
      [[46,2],[97,2,97,139,46,139],[ -6,139,-6,2,46,2]],
      [[46,2],[86,2,86,139,46,139], [5,139,5,2,46,2]]
    ];
    const seven=[
      [[4,21],[6,14,7,9,9,5],[32,5,57,5,85,5],[80,25,24,106,32,137]],
      [[9,12],[32,12,57,12,80,12]],[[35,137],[32,111,52,63,75,27]]
    ];
    const dice=random(20271225),pts=[];
    [two,zero,two,seven].forEach((shapes,n)=>{
      const x0=960+(n-1.5)*164-57,y0=71;
      shapes.forEach((shape,k)=>{
        let [x,y]=shape[0],left=0;
        for(let l=1;l<shape.length;l++){
          const [a,b,c,d,e,f]=shape[l];let xx=x,yy=y;
          for(let j=0;j<=120;j++){
            const t=j/120,q=1-t;
            const tx=q**3*x+3*q*q*t*a+3*q*t*t*c+t**3*e;
            const ty=q**3*y+3*q*q*t*b+3*q*t*t*d+t**3*f;
            left+=Math.hypot((tx-xx)*1.3,(ty-yy)*1.28);
            if(left>(k?6.26:5.86)){
              pts.push([x0+tx*1.3,y0+ty*1.28,5.3+dice()*2.9,dice()*TAU,dice(),dice(),k,n]);
              left=0;
            }
            xx=tx;yy=ty;
          }
          x=e;y=f;
        }
      });
    });
    return pts;
  }
  const glyphs=numbers();
  function sky(seed=71127){
    const data=new Float32Array(CAP*STRIDE);
    let at=0,queue=[],epoch=0,next=0,dice=random(seed),season=0;
    const stars=Array.from({length:154},()=>[dice()*1920,dice()*359,dice()*TAU,1.3+dice()*2.5]);
    function point(x,y,w,color,a,t=0,h=1){
      if(at>=data.length||a<.006||x< -w||x>1920+w||y< -w||y>1080+w)return;
      data[at++]=x;data[at++]=y;data[at++]=w;
      data[at++]=color[0]*a;data[at++]=color[1]*a;data[at++]=color[2]*a;
      data[at++]=t;data[at++]=h;
    }
    function add(time,x,y,mode=0,palette=0,rad=1,personal=false){
      const size=(mode===2?150:mode===1?138:116);
      const shell={x,y,time,mode,r:rad,dx:dice()*92-46,duration:.72+dice()*.31,
                   color:colors[palette],personal,bits:[]};
      for(let j=0;j<size;j++){
        const a=j*2.39996323+(dice()-.5)*.084,b=1-2*(j+.5)/size;
        const c=Math.sqrt(1-b*b),z=cos(a)*c,phi=j/size*TAU;
        let vx=b,vy=sin(a)*c;
        const inner=j%3===0;
        let speed=(mode===1?225:277)*rad*(.8+.24*dice())*(mode===2&&inner?.52:1);
        if(mode===3){vx=cos(phi);vy=sin(phi)*.816+.184*vx;speed=(inner?128:254)*rad*(.98+dice()*.057)}
        if(mode===4){vx=sin(phi)**3;vy=-(13*cos(phi)-5*cos(2*phi)-2*cos(3*phi)-cos(4*phi))/16;speed=211*rad*(.965+dice()*.091)}
        const grav=mode===1?141:mode===4?33:72;
        const drag=(mode===1?1.27:1.55)+dice()*.22;
        const span=(mode===1?2.77:mode===4?2.46:1.93)*(.72+dice()*.35);
        const hue=j%7===1?paper:inner&&mode===2?colors[5]:shell.color;
        shell.bits.push([vx*speed,vy*speed,z*.125,grav,drag,span,hue,dice()*TAU,3.8+dice()*3.4]);
      }
      queue.push(shell);if(queue.length>34)queue.shift();
    }
    function play(when=0){
      epoch=when;next=when+11.95;queue=[];season++;
      // The centre is left open while the year is in the sky.
      const show=[
        [.64,355,247,1,0,1.23],[.76,1565,242,1,0,1.23],[1.28,960,158,2,0,1.06],
        [1.73,616,218,3,2,.8],[1.87,1304,201,3,3,.8],
        [2.41,336,212,2,1,1],[2.46,1584,216,2,2,1],
        [4.96,293,206,1,0,.92],[5.16,1627,206,1,0,.92],
        [6.8,442,270,3,2,.79],[6.91,1478,270,3,1,.79],
        [8.14,250,169,2,6,.86],[8.18,1670,169,2,6,.86],
        [9.44,960,184,4,3,1.26],[10.07,557,283,1,0,1.18],[10.2,1363,283,1,0,1.18],
        [10.89,306,191,0,2,.9],[11.01,1614,191,0,2,.9],[11.45,960,184,2,0,1.5]
      ];
      for(const row of show)add(when+row[0],...row.slice(1));
    }
    function salute(when,x,y){
      add(when+.75,Math.max(76,Math.min(1844,x)),Math.max(91,Math.min(y,485)),
          [4,2,1,3,0][Math.floor(dice()*5)],Math.floor(dice()*7),.8+dice()*.32,true);
    }
    function year(t){
      if(t<3.12||t>=10.03)return;
      let j=0;
      for(const [x,y,w,phase,s,z,tag,n] of glyphs){
        const lift=ramp(3.21+z*.61+n*.074,5.13+z*.378+n*.042,t);
        const fall=sat((t-8.46-s*.445-n*.03)/1.086);
        const strength=ramp(3.21+z*.636,4.118+z*.372,t)*(1-ramp(.14,1,fall));
        if(strength<.001)continue;
        const wave=sin(phase+t*2.03);
        const x1=x+(1-lift)*(sin(phase)*143+(x-960)*.62)+fall*(cos(phase)*227)
          +.72*wave;
        const y1=y+(1-lift)*(443-y+99*s)+fall*fall*247+fall*sin(phase)*107+.63*cos(phase+t*2.79);
        const a=strength*(.77+.216*sin(phase+t*4.8));
        point(x1,y1,w*(tag?.95:1.22),tag?gold:paper,1.52*a,1);
        point(x1,y1,w*3.67,gold,.265*a);
        if((j++%9)===0)point(x1,y1,w*4.85,paper,a*1.14*pow(.5+.5*wave,5),2);
      }
    }
    function render(clock,autoplay=true){
      at=0;
      const t=clock-epoch;
      const night=ramp(2.84,4.51,t)*(1-ramp(8.57,10.19,t));
      for(const [x,y,phase,d] of stars){
        const a=.39+.29*sin(clock*1.78+phase);
        point(x,y,d,paper,a,1);
      }
      if(autoplay&&clock>=next){
        next=clock+1.23+dice()*.97;
        add(clock+.95,218+1484*dice(),163+dice()*187,Math.floor(dice()*5),Math.floor(dice()*7),.71+dice()*.49);
      }
      const limit=queue.length>26?5:7;
      for(let i=queue.length-1;i>=0;i--){
        const shell=queue[i],age=clock-shell.time;
        const {x,y,mode,r,dx,duration,color,bits}=shell;
        if(age>3.18){queue.splice(i,1);continue}
        if(age< -duration)continue;
        // The narrow ascending comet decelerates toward the shell's apex.
        if(age<.07){
          for(let j=0;j<20;j++){
            const u=-(age-.0061*j)/duration;
            if(u>1||u<0)continue;
            const c=1-j/20,xx=x+dx*u,yy=y+(668-y)*(.66*u*u+.34*u);
            const fade=ramp(1,.74,u)*c;
            point(xx,yy,(3.4+c*3.7),paper,fade,1,1.88);
            if(j===0)point(xx,yy,37,gold,fade*.9);
          }
        }
        if(age<0)continue;
        if(age<.42){
          const a=pow(1-age/.42,3);
          point(x,y,219*r,color,a*.48);point(x,y,82*r,paper,a,2);
        }
        const trail=mode===1?.049:.023;
        for(const [vx,vy,z,g,drag,span,hue,phase,d] of bits){
          if(age>=span)continue;
          const p=age/span,shimmer=sin(phase+age*28.6);
          const f=1-ramp(.37,1,p);
          const lum=f*(.96+.185*shimmer)*(1-.4*ramp(.68,.76,p)*(shimmer<0?1:0))*(1+.33*night);
          const size=d*(1-p*.43)*(1+z*.54);
          let lastx=-9999,lasty=-9999;
          for(let k=0;k<limit;k++){
            const u=age-k*trail;
            if(u<0)break;
            const q=(1-exp(-drag*u))/drag,depth=1+q*z;
            const xx=x+vx*q*depth+9.1*u*u,yy=y+vy*q*depth+g*(u-q)/drag;
            const kf=1-k/limit;
            if(k===0){
              point(xx,yy,size*1.11,hue,lum*1.36,1);point(xx,yy,size*4.06,hue,lum*.272);
            }else{
              const ddx=xx-lastx,ddy=yy-lasty,segments=Math.min(4,Math.ceil(Math.sqrt(ddx*ddx+ddy*ddy)/3.03));
              for(let j=1;j<=segments;j++)point(lastx+ddx*j/segments,lasty+ddy*j/segments,size*(.71+.27*kf),hue,.64*lum*kf,1);
            }
            lastx=xx;lasty=yy;
          }
        }
      }
      year(t);
      return {data,count:at/STRIDE,night,age:t};
    }
    return {play,salute,add,render};
  }
  root.EstateFireworks={sky};
})(typeof window!=='undefined'?window:globalThis);
