/* Soft, additive light sprites. Shader-less machines share the same timing
   with a smaller, pre-baked palette. */
(()=>{
  'use strict';
  function shader(gl,kind,src){
    const sh=gl.createShader(kind);
    gl.shaderSource(sh,src);gl.compileShader(sh);
    if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));
    return sh;
  }
  function system(gl){
    const p=gl.createProgram();
    gl.attachShader(p,shader(gl,gl.VERTEX_SHADER,'#version 300 es\n'+
    'layout(location=0) in vec3 pos;layout(location=1) in vec3 color;layout(location=2) in vec2 kind;'+
    'out vec2 uv;out vec3 light;flat out float mode;'+
    'void main(){'+
    'vec2 d=vec2((gl_VertexID&1)==0?-1.:1.,(gl_VertexID&2)==0?-1.:1.);'+
    'vec2 pt=pos.xy+d*pos.z*.5*vec2(1.,kind.y);'+
    'gl_Position=vec4(pt/vec2(960.,-540.)+vec2(-1.,1.),0.,1.);'+
    'uv=d;light=color;mode=kind.x;}'));
    gl.attachShader(p,shader(gl,gl.FRAGMENT_SHADER,'#version 300 es\nprecision highp float;'+
    'in vec2 uv;in vec3 light;flat in float mode;out vec4 outColor;'+
    'void main(){vec2 q=abs(uv);float r=dot(q,q);'+
    'float f=mode<.5?exp(-6.3*r):.34*exp(-3.9*r)+.82*exp(-11.1*r);'+
    'if(mode>1.5)f=exp(-81.*r)+.88*exp(-min(q.x,q.y)*27.)*exp(-1.6*r);'+
    'vec3 col=light*f;outColor=vec4(col,max(max(col.r,col.g),col.b)*.76);}'));
    gl.linkProgram(p);
    if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
    gl.useProgram(p);
    const vbo=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vbo);
    gl.bufferData(gl.ARRAY_BUFFER,29300*32,gl.DYNAMIC_DRAW);
    for(let i=0;i<3;i++){
      gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,i===2?2:3,gl.FLOAT,false,32,i*12);
      gl.vertexAttribDivisor(i,1);
    }
    gl.disable(gl.DEPTH_TEST);gl.disable(gl.DITHER);gl.enable(gl.BLEND);
    gl.blendEquation(gl.FUNC_ADD);gl.blendFunc(gl.ONE,gl.ONE);gl.clearColor(0,0,0,0);
    return ({data,count})=>{
      gl.clear(gl.COLOR_BUFFER_BIT);
      if(!count)return;
      gl.bufferSubData(gl.ARRAY_BUFFER,0,data,0,count*8);
      gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,count);
    };
  }
  function software(canvas){
    const ctx=canvas.getContext('2d',{alpha:true}),cache=new Map();
    function dot(r,g,b){
      const key=r*4096+g*64+b;
      if(cache.has(key))return cache.get(key);
      const c=document.createElement('canvas');c.width=c.height=32;
      const t=c.getContext('2d'),color=t.createRadialGradient(16,16,0,16,16,16);
      const rgb='rgba('+r*17+','+g*17+','+b*17+',';
      color.addColorStop(0,rgb+'1)');color.addColorStop(.21,rgb+'.74)');
      color.addColorStop(.72,rgb+'.08)');color.addColorStop(1,rgb+'0)');
      t.fillStyle=color;t.fillRect(0,0,32,32);cache.set(key,c);return c;
    }
    return ({data,count})=>{
      ctx.clearRect(0,0,1920,1080);ctx.globalCompositeOperation='lighter';
      const skip=count>4300?2:1;
      for(let j=0;j<count*8;j+=8*skip){
        const x=data[j],y=data[j+1],w=data[j+2],h=w*data[j+7],r=data[j+3],g=data[j+4],b=data[j+5];
        const a=Math.max(r,g,b);if(a<.018)continue;
        ctx.globalAlpha=Math.min(1,a*skip);
        ctx.drawImage(dot(Math.round(r*15/a),Math.round(g*15/a),Math.round(b*15/a)),x-w*.5,y-h*.5,w,h);
      }
      ctx.globalAlpha=1;
    };
  }
  // A separate graphics context for an offline movie, independent of the
  // interactive sky. The encoder reads the result in the same task as draw().
  window.EstateSkyPlate=()=>{
    const stage=()=>{const c=document.createElement('canvas');c.width=1920;c.height=1080;return c};
    let canvas=stage(),draw,gl=canvas.getContext('webgl2',{alpha:true,antialias:false,premultipliedAlpha:true,depth:false,stencil:false});
    if(gl){
      try{draw=system(gl)}
      catch(_){canvas=stage()}
    }
    if(!draw)draw=software(canvas);
    return {image(scene){draw(scene);return canvas},dispose(){canvas.width=canvas.height=1;gl?.getExtension('WEBGL_lose_context')?.loseContext()}};
  };
  window.EstateShow=canvas=>{
    const model=window.EstateFireworks.sky();
    let draw=null,ready=false,cover=null;
    const gl=canvas.getContext('webgl2',{alpha:true,antialias:false,premultipliedAlpha:true,depth:false,stencil:false,powerPreference:'low-power'});
    if(gl){
      function reset(){
        try{draw=system(gl);canvas.dataset.driver='webgl2'}
        catch(e){
          if(!cover){cover=document.createElement('canvas');cover.width=1920;cover.height=1080;
            cover.style.cssText='position:absolute;inset:0;width:100%;height:100%;pointer-events:none';
            canvas.after(cover);}
          draw=software(cover);canvas.dataset.driver='canvas';
        }
      }
      reset();
      canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();draw=null});
      canvas.addEventListener('webglcontextrestored',reset);
    }else{draw=software(canvas);canvas.dataset.driver='canvas'}
    const cut=document.getElementById('silentRoof'),line=document.getElementById('skyDedication');
    const clamp=n=>Math.min(1,Math.max(0,n));
    function paint(t){
      const pic=model.render(t);draw?.(pic);
      if(ready)cut.style.opacity=String(pic.night);
      const a=clamp((pic.age-5.12)*1.46)*clamp((8.84-pic.age)*1.74);
      line.style.opacity=String(a);
    }
    function play(text=''){
      if(!cut.hasAttribute('src')){
        cut.onload=()=>{ready=true};cut.src='./winter/clear.png';
      }
      line.textContent=text||'新年快乐，陌生人';
      line.classList.toggle('long',line.textContent.length>16);
      model.play(performance.now()/1000);
    }
    function stop(){
      draw?.({data:null,count:0});cut.style.opacity=line.style.opacity='0';
    }
    return {paint,play,stop,salute:(x,y)=>model.salute(performance.now()/1000,x,y)};
  };
})();
