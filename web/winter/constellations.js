/* 612 individual lights. Paired outlines have been matched in model space.
   Minimum-jerk flight between successive designs includes depth separation
   and slow, genuine rotation of each crystalline structure. */
((host)=>{
  'use strict';
  const {sin,cos,min,max,sqrt,PI}=Math,turn=PI*2;
  const colors=[[1,.691,.235],[1,.968,.837],[.434,.868,1],[1,.136,.078],[.203,.932,.653]];
  function glide(x){x=max(0,min(1,x));return x*x*x*(10+x*(6*x-15))}
  function plan(b){
    if(b<11.61)return [0,0,0];
    if(b<18.12)return [0,1,glide((b-11.61)/6.51)];
    if(b<27.24)return [1,1,0];
    if(b<34.56)return [1,2,glide((b-27.24)/7.32)];
    if(b<42.52)return [2,2,0];
    if(b<50.08)return [2,3,glide((b-42.52)/7.56)];
    return [3,3,0];
  }
  function formation(score=host.ESTATE_FLOTILLA){
    const count=score[0][0].length,output=new Float32Array(count*2*8);
    const route=[-1,1].map(s=>Array.from({length:count},(_,i)=>{
      const r=sin(21.33*i+s*5.13);
      return [cos(i*13.673)*31,r*29,(.5+.5*sin(i*7.718+1.53))**2,cos(i*.351)*104];
    }));
    function point(v,k,b,s){
      let [x,y,z,j]=v;
      if(k===0){
        const t=(b-8)*.076;
        const x1=cos(t*.16)*x+sin(t*.16)*y*s;
        y=cos(t*.16)*y-sin(t*.16)*x*s-8*cos(t*3.);
        x=x1-s*t*45;z+=sin(t*3)*11;
      }else if(k===1){
        const a=s*(b-20)*.07457, sn=sin(a),cs=cos(a);
        const X=x*cs-y*sn;y=x*sn+y*cs;x=X;
        const phi=.401*sin(b*.29);const X0=x;x=X0*cos(phi)-z*sin(phi);z=X0*sin(phi)+z*cos(phi);
      }else if(k===2){
        const a=s*(b-38)*.1721, sn=sin(a),cs=cos(a);
        const X=x*cs-z*sn;z=(x*sn+z*cs)*.963;x=X;y+=3;
      }
      return [x,y,z,j];
    }
    function flight(b,centre=120,span=411,k=1){
      let n=0;if(!score||b<2.66||b>=64)return {data:output,count:0};
      const [a,c,f]=plan(b),w=f*(1-f);
      for(let wing=0;wing<2;wing++){
        const s=wing*2-1,g=score[wing],way=route[wing];
        for(let i=0;i<count;i++){
          const [sx,sy,phase,cross]=way[i];
          const [u,v,d,h]=point(g[a][i],a,b,s);
          const [U,V,D,H]=a===c?[u,v,d,h]:point(g[c][i],c,b,s);
          const lift=glide((b-2.67-phase*.887)*.212);
          const exit=glide((b-58.74-phase*1.061)/4.21);
          const lit=glide((b-2.72-phase*.894)/2.481)*(1-glide((b-59.7-phase*1.21)/2.46));
          if(lit<.01)continue;
          const z=d+(D-d)*f+cross*w+sy*(1.-lift)+exit*sx;
          const dist=841/(841+z);
          const cx=960+s*span,cy=centre;
          const xx=u+(U-u)*f+sx*w*.48+((exit-(1-lift))*(sx+99)*s);
          const yy=v+(V-v)*f+sy*w*.544+(1.-lift)*(98+phase*39)-exit*(41+sy*1.81);
          const x=cx+xx*dist*k+.41*sin(37.141*i+b*.527);
          const y=cy+yy*dist*k+.365*cos(2.84*i+b*.817);
          const strength=lit*(.864+.128*sin(i*31.237+b*1.348)+.126*cos(y*.078+b*.973))*(1.-1.284*w);
          const hueA=colors[h],hueB=colors[H];
          output[n++]=x;output[n++]=y;output[n++]=k*dist*(5.227+(+(a===3)+f*(+(c===3)-+(a===3)))*.94)*(1+.067*sin(phase+b*1.427));
          output[n++]=(hueA[0]+(hueB[0]-hueA[0])*f)*strength;
          output[n++]=(hueA[1]+(hueB[1]-hueA[1])*f)*strength;
          output[n++]=(hueA[2]+(hueB[2]-hueA[2])*f)*strength;
          output[n++]=1;output[n++]=1;
        }
      }
      return {data:output,count:n/8};
    }
    return flight;
  }
  function lightBrush(rgb){
    const c=document.createElement('canvas');c.width=c.height=72;
    const g=c.getContext('2d');const u=g.createRadialGradient(36,36,0,36,36,36);
    const color='rgba('+rgb.join(',')+',';
    u.addColorStop(0,'rgba(255,255,255,1)');u.addColorStop(.087,color+'1)');
    u.addColorStop(.153,color+'.81)');u.addColorStop(.245,color+'.31)');u.addColorStop(.462,color+'.083)');
    u.addColorStop(.7,color+'.037)');u.addColorStop(1,color+'0)');
    g.fillStyle=u;g.fillRect(0,0,72,72);
    return c;
  }
  let flight,palette;
  function paint(ctx,b){
    if(b<2.66||b>=64||!host.ESTATE_FLOTILLA)return;
    if(!flight){
      flight=formation();palette=[[255,191,73],[255,245,219],[117,219,255],[255,63,38],[77,255,179]].map(lightBrush);
    }
    const {count,data}=flight(b);
    ctx.save();ctx.globalCompositeOperation='lighter';
    for(let i=0;i<count*8;i+=8){
      const size=data[i+2]*3.17,r=data[i+3],g=data[i+4],v=data[i+5];
      const j=g>r*1.24?(v>g?2:4):g<.384*r?3:v<.62*r?0:1;
      ctx.globalAlpha=Math.min(1,1.08*Math.max(r,g,v));
      ctx.drawImage(palette[j],data[i]-size*.5,data[i+1]-size*.5,size,size);
    }
    ctx.restore();
  }
  host.EstateFlotilla={formation,paint};
})(globalThis);
