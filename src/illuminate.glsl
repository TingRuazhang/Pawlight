// Color cues for the two orangeries and formal garden. The position map
// stores real model coordinates at the same lens as the Cycles exposures.
in vec2 uv;
out vec4 color;
uniform sampler2D dawnMap,goldMap,polarMap,roseMap,xyzMap;
uniform float timeSec,beat,throb,lily,merlot,age[5],dimmer;
uniform vec3 tap; // visible point in UV, elapsed time
uniform vec4 rigX,rigY;
uniform vec3 westFlash,eastFlash;
const float pi=3.14159265359;
float sat(float v){return clamp(v,0.,1.);}
float ease(float x,float a,float b){return smoothstep(a,b,x);}
float range(float v,float a,float b,float feather){
  return smoothstep(a-feather,a+feather,v)*(1.-smoothstep(b-feather,b+feather,v));
}
float lum(vec3 c){return dot(c,vec3(.243,.673,.084));}
float gauss(float x){return exp(-x*x);}
float noise(vec2 p){
  vec3 q=fract(p.xyx*vec3(.1031,.1027,.0973));
  q+=dot(q,q.yzx+33.33);
  return fract((q.x+q.y)*q.z);
}
float glint(vec2 c,float r){
  vec2 p=abs(c)/r;
  return .73*exp(-dot(p,p)*3.95)+.47*exp(-8.*p.x-1.6*p.y)+.61*exp(-8.*p.y-1.6*p.x);
}
float scatter(vec2 p,float dim,float scale){
  vec2 grid=p*scale;
  vec2 box=floor(grid);
  float q=noise(box);
  vec2 here=fract(grid)-vec2(.13+.74*noise(box+.5),.17+.66*noise(box+23.4));
  float flash=.52+.44*sin(2.51*timeSec+q*58.56+sin(p.x*.87)*5.);
  float r=mix(.018,.056,pow(q,12.))*(.97+.16*flash);
  return smoothstep(.58,.93,q)*glint(here,r)*(.214+.667*flash)*dim;
}
float sector(vec3 w,float x,float y,float z,float t){
  float dt=t-.034*length((w-vec3(x,y,z))*vec3(1.,.817,1.31));
  return smoothstep(.0,.79,dt);
}
vec2 rotate(vec2 p,float a){
  float c=cos(a),s=sin(a);return mat2(c,s,-s,c)*p;
}
float segment(vec2 p,vec2 a,vec2 b){
  vec2 l=b-a;return length(p-a-l*sat(dot(p-a,l)/dot(l,l)));
}
float crystal(vec2 p,float ang){
  // Six branches on the stone walls, each branch with two subsidiary spurs.
  float a=atan(p.y,p.x)+ang;
  a=abs(mod(a+pi/6.,pi/3.)-pi/6.);
  vec2 xy=vec2(cos(a),sin(a))*length(p);
  float d=segment(xy,vec2(0.),vec2(.82,0.));
  d=min(d,segment(xy,vec2(.43,0.),vec2(.61,.177)));
  d=min(d,segment(xy,vec2(.64,0.),vec2(.75,.11)));
  d=min(d,segment(xy,vec2(.31,0.),vec2(.22,.15)));
  return .733*(1.-smoothstep(.007,.031,d))+.241*exp(-18.*d);
}
float rays(vec2 p,float x,float y,float phase){
  vec2 dir=vec2(p.x-x,y-p.y);
  float t=max(.03,dir.y);
  float u=dir.x/t+.28*sin(.627*timeSec+phase);
  float r=0.;
  float w=.087+.026*throb;
  float m=.214+.058*sin(.58*timeSec+phase);
  r+=.75*gauss((u-m)/w)+gauss(u/(w*.78))+.75*gauss((u+m)/w);
  return r*smoothstep(.03,.138,dir.y)*(1.-smoothstep(.23,.77,t));
}
void main(){
  vec2 top=vec2(uv.x,uv.y*.5);
  vec3 raw=(texture(xyzMap,top).rgb*256.+texture(xyzMap,top+vec2(0.,.5)).rgb)/257.;
  vec3 w=raw*vec3(108.,100.,30.)-vec3(54.,59.,2.);
  vec2 q=vec2(uv.x*1.7777778,uv.y);
  vec3 dim=texture(dawnMap,uv).rgb,lit=texture(goldMap,uv).rgb;
  vec3 ice=texture(polarMap,uv).rgb,red=texture(roseMap,uv).rgb;
  float stage=step(-.01,beat);
  float a=abs(w.x);
  float e=clamp(beat,0.,64.);
  float focus=step(.992,raw.g);
  float sky=focus*smoothstep(14.92,23.41,w.z)*smoothstep(.0,.86,1.-uv.y);
  float environment=1.-smoothstep(18.,39.,w.y);
  float castle=environment*smoothstep(-.22,1.12,w.z)*(1.-smoothstep(41.,45.,a));
  float at=sector(w,-29.04,-18.445,7.6,age[0]);
  at=mix(at,sector(w,-15.13,-.227,8.35,age[1]),smoothstep(-24.,-19.5,w.x));
  at=mix(at,sector(w,0.,0.,12.14,age[2]),smoothstep(-8.,-4.1,w.x));
  at=mix(at,sector(w,15.13,-.227,8.35,age[3]),smoothstep(4.1,8.,w.x));
  at=mix(at,sector(w,29.04,-18.445,7.6,age[4]),smoothstep(19.5,24.,w.x));
  float rise=clamp(.094*a+.051*max(0.,-w.y-5.)+.047*abs(w.z-8.),0.,6.);
  float progress=e-rise;
  float hill=mix(at*dimmer,.035+.965*smoothstep(-.52,1.57,progress),stage);
  // A soft travelling cue follows the actual bays and the two curved beds.
  float phase=e*.83-.273*a+.087*w.y+.23*w.z;
  float core=.5+.5*cos(phase);
  float ripples=pow(core,2.)*range(e,7.,60.,3.);
  float icy=mix(lily,range(e-.054*a,15.,32.,2.85)+range(e+.07*a,48.,55.,1.54),stage);
  float rosy=mix(merlot,range(e+.037*w.x,32.,48.,2.85),stage);
  icy=sat(icy);rosy=sat(rosy);
  vec3 bright=mix(mix(lit,ice,icy),red,rosy);
  float slow=.48+.31*sin(.82*timeSec+.261*w.x)+.21*cos(1.46*timeSec-.96*w.z);
  float tone=stage*(.081+.248*ripples+.085*throb);
  float brightness=clamp(1.007+.065*slow-.027+tone-.18*stage,.8,1.31);
  vec3 c=mix(dim,bright*brightness,sat(hill+.057*slow));
  vec3 amber=vec3(1.,.686,.282),cyan=vec3(.248,.801,1.),rosey=vec3(1.,.155,.079);
  vec3 tint=mix(mix(amber,cyan,icy),rosey,rosy);
  float path=length((w.xy-vec2(0.,-21.896))*vec2(1.,.981));
  float grain=lum(max(vec3(.0),lit-dim));
  float lane=pow(.5+.5*cos(path*1.129-1.203*e),4.)*environment;
  float glow=stage*range(e,4.35,63.,1.54)*(.046+.172*lane+.089*ripples);
  c+=mix(tint,vec3(1.),.247)*(glow*grain+stage*.118*gauss((progress-.396)/.993)*environment);
  float show=stage*range(e,5.,62.,2.04);
  if(show>.0001){
    // Projected snowflake gobos use façade coordinates, never the sky.
    vec2 stone=vec2(w.x+.312*w.y,w.z-.131*w.y);
    vec2 snow=vec2(w.x,w.y+22.);
    vec2 pat=mix(snow,stone,castle);
    float span=mix(6.414,8.673,castle);
    vec2 cell=pat/vec2(span,6.901)+vec2(.059*e,.103*e);
    float h=noise(floor(cell));
    vec2 offset=fract(cell)-.5;
    float flake=crystal(offset*1.92,.133*e+h*4.3);
    vec3 shine=mix(vec3(1.,.838,.473),vec3(.646,.928,1.),icy);
    float moving=range(e,17.,30.,2.)+.56*range(e,48.,57.,2.);
    c+=show*environment*flake*moving*shine*(.174+.201*castle)*(.5+h*.5);
    // Warm cove lighting over the retaining wall and a radial crown of ice.
    float goldStrip=gauss((w.z-3.738-3.271*cos(a*.32-e*.416))*.871);
    c+=show*castle*goldStrip*(.086+.12*grain)*tint;
    float circle=gauss((path-mod(e*.934,12.))/.696)*float(path<11.)*(1.-castle);
    c+=show*circle*vec3(.132,.165,.197);
    float aurora=range(e,14.,33.,2.94)+.47*range(e,46.,56.,3.2);
    float band0=.128+.062*sin(q.x*4.3-e*.242)+.026*cos(q.x*7.7+e*.396);
    float ion=gauss((q.y-band0)/.107)*(1.-smoothstep(.174,.254,q.y));
    float curtain=.81+.11*cos(q.x*183.68+q.y*2.+timeSec)+.079*sin(q.x*87.-timeSec*2.7);
    c+=sky*ion*curtain*vec3(.036,.278,.234)*aurora;
    float fans=rays(q,rigX.x,rigY.x,.2)+rays(q,rigX.w,rigY.w,3.04)+
               .713*(rays(q,rigX.y,rigY.y,2.38)+rays(q,rigX.z,rigY.z,5.595));
    c+=focus*fans*mix(tint,vec3(1.),.31)*(.094+.053*throb)*show;
    c+=show*range(e,53.,60.,1.66)*vec3(.963,.682,.326)*gauss((w.z+.211*w.y-(e-54.)*3.)/2.1)*grain;
  }
  if(sky>.025){
    float stars=scatter(q,1.48,35.8)+scatter(q+vec2(.19,.07),1.,20.6);
    float nova=glint(q-vec2(1.2574,.093),.031)+glint(q-vec2(.4043,.074),.021);
    c+=sky*(vec3(.801,.909,1.)*stars+nova*(1.-range(e,1.97,63.,1.26))*vec3(.987,.83,.576));
  }
  if(tap.z>0.&&tap.z<1.6){
    float r=length((uv-tap.xy)*vec2(1.777778,1.));
    float arc=gauss((r-.194*pow(tap.z,.691))/.0099)*exp(-2.436*tap.z);
    c+=tint*(.719*arc+.63*glint((uv-tap.xy)*vec2(1.777778,1.),.072)*exp(-3.3*tap.z));
  }
  vec3 reflected=mix(westFlash,eastFlash,smoothstep(.02,.98,uv.x));
  float lightSnow=smoothstep(.13,.74,lum(c))*environment;
  float haze=.61*sky*(1.-smoothstep(.15,.55,abs(uv.y-.236)));
  c+=reflected*(.25*environment+.94*lightSnow+haze)*(1.-.86*min(c,vec3(1.)));
  float frost=pow(sat(lum(c)),4.436);
  vec3 film=c*(1.014+.019*frost);
  film*=1.-.142*dot(uv-.5,uv-.5);
  // Broad shoulder above 76% preserves the stone mullions in the crescendo.
  vec3 hi=max(film-.757,vec3(0.));
  film=min(film,vec3(.757))+.249*(1.-exp(-hi/.245));
  color=vec4(clamp(film,0.,1.),1.);
}

