/* Arc-length paper simulation. Identical dimensions, pivots, UVs and lens
   to snow_album.py. Keep this function self-contained for saved books. */
window.WinterPaper=function makePaper(canvas,camera,sheets,whenLost){
  'use strict';
  const gl=canvas.getContext('webgl2',{alpha:true,antialias:true,depth:true,stencil:false,
      premultipliedAlpha:true,preserveDrawingBuffer:false,powerPreference:'low-power'});
  if(!gl)return null;
  let live=true;
  const onLost=e=>{if(live){e.preventDefault();whenLost()}};
  canvas.addEventListener('webglcontextlost',onLost);
  function stage(type,code){
    const sh=gl.createShader(type);
    gl.shaderSource(sh,code);gl.compileShader(sh);
    if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));
    return sh;
  }
  const program=gl.createProgram();
  const shaders=[stage(gl.VERTEX_SHADER,`#version 300 es
    precision highp float;
    uniform mat4 lens;
    layout(location=0) in vec3 point;
    layout(location=1) in vec2 st;
    out vec3 wp;
    out vec2 uv;
    void main(){wp=point;uv=st;gl_Position=lens*vec4(point,1.);}
  `),stage(gl.FRAGMENT_SHADER,`#version 300 es
    precision highp float;
    in vec3 wp;
    in vec2 uv;
    out vec4 paint;
    uniform sampler2D face;
    uniform sampler2D verso;
    uniform vec3 viewpoint;
    uniform vec3 turning;
    uniform float lifted;
    void main(){
      vec3 normal=normalize(cross(dFdx(wp),dFdy(wp)));
      vec3 colour=gl_FrontFacing?texture(face,vec2(uv.x,1.-uv.y)).rgb:texture(verso,1.-uv).rgb;
      float u=uv.x;
      // Use both soft boxes on the writing desk. The outer, right-hand lamp
      // is slightly cooler. A very thin amber highlight catches the page edge.
      vec3 warm=normalize(vec3(-2.31,.61,4.09)-wp);
      vec3 cool=normalize(vec3(2.26,1.47,4.63)-wp);
      vec3 eye=normalize(viewpoint-wp);
      vec3 light=vec3(.546,.528,.505)
          +vec3(.29,.267,.233)*max(0.,dot(warm,normal))
          +vec3(.223,.227,.232)*max(0.,dot(cool,normal));
      float sheen=pow(max(0.,dot(normal,normalize(warm+eye))),24.);
      light+=vec3(.038,.037,.036)*normal.z;
      // Contact darkening near the spine, with two opposing penumbrae
      // cast by the travelling sheet. It gathers near the free edge.
      float base=1.-.225*exp(-abs(u)*19.)-.048*exp(-abs(u)*5.);
      if(lifted<.5 && turning.z>.0001){
        float x=wp.x;
        float z=turning.y;
        float softness=.025+z*.148;
        float a=turning.x-.53*z+.03*wp.y;
        float b=turning.x+.64*z-.03*wp.y;
        float left=1.-smoothstep(a-softness,a+softness,x);
        float right=smoothstep(b-softness,b+softness,x);
        float occlusion=1.-mix(right,left,smoothstep(-.075,.075,x));
        float nearA=exp(-abs(x-a)/softness);
        float nearB=exp(-abs(x-b)/softness);
        base*=1.-turning.z*(.155*occlusion+.095*(nearA+nearB)+.13*exp(-abs(x)*2.1));
      }
      float edge=min(min(uv.y,1.-uv.y),1.-u);
      float rim=1.-smoothstep(0.,.0028,edge);
      vec3 col=colour*light*base+vec3(1.,.876,.63)*(.022*sheen+.021*rim);
      paint=vec4(col,1.);
    }
  `)];
  shaders.forEach(sh=>gl.attachShader(program,sh));gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  const at=k=>gl.getUniformLocation(program,k);
  gl.uniformMatrix4fv(at('lens'),false,camera.matrix);
  gl.uniform3fv(at('viewpoint'),camera.eye||[0,-1.24,6.92]);
  gl.uniform1i(at('face'),0);gl.uniform1i(at('verso'),1);
  const turning=at('turning'),lift=at('lifted');
  const anis=gl.getExtension('EXT_texture_filter_anisotropic');
  const sheetsGL=sheets.map(img=>{
    const texture=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,texture);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    if(anis)gl.texParameterf(gl.TEXTURE_2D,anis.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(4,gl.getParameter(anis.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);
    gl.generateMipmap(gl.TEXTURE_2D);return texture;
  });
  const n=72,h=22,stride=n+1,elements=new Uint16Array(n*h*6);
  let p=0;
  for(let r=0;r<h;r++)for(let j=0;j<n;j++){
    const m=r*stride+j;
    elements[p++]=m;elements[p++]=m+1;elements[p++]=m+1+stride;
    elements[p++]=m+1+stride;elements[p++]=m+stride;elements[p++]=m;
  }
  const index=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,index);
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,elements,gl.STATIC_DRAW);
  const {sin,cos,PI,exp}=Math,L=camera.length,D=camera.depth;
  const [cosine,elastic]=[new Float32Array(n),new Float32Array(n)];
  for(let j=0;j<n;j++){
    const s=(j+.5)/n;cosine[j]=.978*cos(s*PI*.99+.451);elastic[j]=exp(-s*18.5);
  }
  const pages=Array.from({length:5},(_,k)=>{
    const mesh=gl.createBuffer(),vert=new Float32Array((h+1)*stride*5);
    let last=-2;
    return {mesh,shape(t,crease){
      const warp=t>0&&t<1?crease:0;
      if(last===t&&!warp)return;
      last=t;
      const w=t*t*(3-2*t),d=sin(w*PI),gap=.0096*((1-w)*(4-k)+w*k)*.67;
      let zMax=0;
      for(let r=0;r<=h;r++){
        const v=r/h,vc=v-.5,a=w+d*vc*(.089+warp*.032);
        const side=.0096*((1-a)*(4-k)+a*k);
        const q=cos(a*PI),wave=sin(a*PI);
        let x=.003*cos(w*PI),z=.248+gap;
        for(let j=0;j<=n;j++){
          const u=j/n;
          const i=(r*stride+j)*5;
          vert[i]=x;vert[i+1]=vc*D+u*u*d*.024;vert[i+2]=z;
          vert[i+3]=u;vert[i+4]=v;
          if(j===n)break;
          const s=(j+.5)/n;
          const cusp=(.597+side*4.3)*elastic[j]-.052*(1-s);
          const theta=a*PI+q*cusp+wave*(cosine[j]+.218*sin((s-w)*PI*2.166));
          x+=L/n*cos(theta);z+=L/n*sin(theta);
        }
        if(r===h/2){zMax=Math.max(z-.343,.01);gl.uniform3f(turning,x,zMax,Math.min(1,d*3.2))}
      }
      gl.bindBuffer(gl.ARRAY_BUFFER,mesh);
      gl.bufferData(gl.ARRAY_BUFFER,vert,gl.DYNAMIC_DRAW);
    }};
  });
  for(let i=0;i<2;i++)gl.enableVertexAttribArray(i);
  gl.clearColor(0,0,0,0);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.disable(gl.CULL_FACE);
  function draw(position,crease=0){
    if(!live||gl.isContextLost())return;
    gl.viewport(0,0,canvas.width,canvas.height);
    gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    const left=Math.floor(position),part=position-left,active=part>0?left+1:-1;
    const visible=part>0?[left,left+2,active]:[left,left+1];
    // Update the travelling sheet last, so the penumbra is shared across
    // both resting leaves, even when working backwards.
    for(const k of visible)pages[k].shape(k<=left?1:k===active?part:0,crease);
    if(active<0)gl.uniform3f(turning,0,0,0);
    for(const k of visible){
      gl.bindBuffer(gl.ARRAY_BUFFER,pages[k].mesh);
      gl.vertexAttribPointer(0,3,gl.FLOAT,false,20,0);
      gl.vertexAttribPointer(1,2,gl.FLOAT,false,20,12);
      gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,sheetsGL[Math.max(0,2*k-1)]);
      gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,sheetsGL[Math.min(7,2*k)]);
      gl.uniform1f(lift,k===active?1:0);
      gl.drawElements(gl.TRIANGLES,elements.length,gl.UNSIGNED_SHORT,0);
    }
  }
  return {draw,dispose(){
    if(!live)return;live=false;
    canvas.removeEventListener('webglcontextlost',onLost);
    sheetsGL.forEach(t=>gl.deleteTexture(t));pages.forEach(o=>gl.deleteBuffer(o.mesh));
    gl.deleteBuffer(index);gl.deleteProgram(program);shaders.forEach(t=>gl.deleteShader(t));
    gl.getExtension('WEBGL_lose_context')?.loseContext();
  }};
};
