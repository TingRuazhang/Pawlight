/* 132 bpm. Firework times are times at the apex. A shell is prepared
   before its fuse begins, so no trail or descending grain is cut short. */
'use strict';
const fs=require('node:fs');
require('../web/winter/finale.js');
const [frames,file]=process.argv.slice(2);
const night=globalThis.EstateFireworks.sky(142023);
const beat=60/132,score=[];
function shell(b,x,y,mode,hue,power){score.push([b*beat,x,y,mode,hue,power])}
function pair(b,x,y,mode,hue,power,lag=0,hue2=hue){
  shell(b,x,y,mode,hue,power);
  shell(b+lag,1920-x,y,mode,hue2,power);
}
// 0    first peal, in warm gold and ivory.
pair(0,397,172,1,0,1.63);
shell(0,960,131,2,6,1.287);
pair(.75,180,234,0,6,.86,.036);
pair(1.49,668,185,3,3,.933,.084,2);
pair(2.98,452,216,2,2,1.228,.12,3);
shell(4.015,960,164,4,0,1.257);
pair(5.056,219,218,1,0,.98,.063);
pair(5.997,548,241,0,5,.671,.042);
// 8    gold numerals rise in the central lane. Restrict windward shells.
pair(8.341,152,152,3,3,.748,.073,2);
pair(9.984,367,211,1,0,1.31,.084);
pair(12,165,184,0,4,.851,.11,5);
pair(13.886,436,227,4,1,.787,.198,3);
pair(15.999,246,152,1,6,1.211,.079);
pair(18.159,418,208,2,0,1.194,.127);
pair(20.24,695,221,0,2,.945,.167,3);
// 22   the garden turns rose, two small hearts and a ring behind the tower.
pair(22.423,217,141,3,6,.822,.03);
pair(23.116,582,137,4,1,1.157,.159,3);
shell(24.68,958,98,2,0,.778);
pair(25.537,400,129,1,0,1.159,.01);
pair(27.044,123,136,2,6,.823,.157,2);
pair(28.065,680,151,1,0,.69,.063);
// 29   a fan from west to east, and a final long fall of gold.
for(let i=0;i<7;i++)shell(29.226+.327*i,147+i*271,224-76*Math.sin(i*Math.PI/6),i%2?0:3,[4,2,5,0,6,3,1][i],.796);
pair(32.174,554,190,2,0,1.389,.091);
pair(33.001,248,203,1,6,1.498,.061);
shell(34.15,948,155,4,3,1.32);
pair(35.047,446,193,2,2,.944,.057,1);
pair(36.017,196,197,1,0,1.413,.098);
pair(36.796,726,165,1,6,1.515,.103);
shell(37.142,946,124,2,0,1.291);
pair(37.65,378,181,1,0,1.76,.054);
pair(38.036,588,182,1,0,1.67,.074);
score.sort((a,b)=>a[0]-b[0]);
const fd=fs.openSync(file,'w');
let index=0,instances=0,high=0;
try{
  for(let i=0; i<Number(frames);i++){
    const t=i/60;
    while(index<score.length&&score[index][0]<t+1.23)night.add(...score[index++]);
    const cloud=night.render(t,false),header=Buffer.alloc(12);
    header.writeUInt32LE(cloud.count,0);header.writeFloatLE(cloud.night,4);header.writeFloatLE(t,8);
    fs.writeSync(fd,header);fs.writeSync(fd,Buffer.from(cloud.data.buffer,0,cloud.count*32));
    instances+=cloud.count;high=Math.max(high,cloud.count);
  }
}finally{fs.closeSync(fd)}
console.log({shells:index,frames:Number(frames),instances,maxPerFrame:high});

