/* Serialize the exact web show for the compositor. Header {count, clear,
   age} followed by count rect instances of eight float32 values each. */
'use strict';
const fs=require('node:fs');
require('../web/winter/finale.js');
const [kind,count,dest]=process.argv.slice(2);
let herd=null;
if(kind==='herd'){
  globalThis.window=globalThis;
  require('../web/winter/starscore.js');require('../web/winter/constellations.js');
  herd=EstateFlotilla.formation();
}
const stage=globalThis.EstateFireworks.sky(7202747);
stage.play(0);
if(kind==='festival'){
  const firing=[
    [.95,158,183,0,6,.83],[1.047,1762,171,0,6,.83],
    [1.935,843,275,1,1,.944],[2.033,1086,257,1,1,.944],
    [2.67,960,152,2,6,1.127],[2.74,554,178,1,0,1.433],[2.81,1366,178,1,0,1.433],
    [3.47,212,214,1,5,1.397],[3.52,1708,214,1,5,1.397],
    [4.75,461,177,1,3,1.364],[4.82,1459,177,1,3,1.364],
    [5.474,181,165,2,0,1.172],[5.49,1739,165,2,0,1.172],
    [6.377,392,183,1,6,1.751],[6.416,1528,183,1,6,1.751]
  ];
  for(const cue of firing)stage.add(...cue);
}
if(kind==='finale'){
  // 典藏版终极 21.85 秒（1311 帧）漫天烟花高潮：精准覆盖《圣诞星》最后一段满编大副歌至 163.62s 落幕
  const cues=[
    [12.08,478,235,0,2,.8],[12.15,1432,231,0,2,.85],[12.56,965,159,1,6,1.08],
    [13.02,260,280,3,3,.94],[13.31,1660,276,3,3,.94],
    [14.08,667,192,1,1,.97],[14.12,1253,192,1,1,.97],
    [14.69,947,186,4,0,1.04],[15.01,396,270,2,2,.98],[15.14,1524,260,2,2,.98],
    [15.61,565,202,0,6,1.09],[15.74,1355,202,0,6,1.09],
    [16.12,960,147,2,0,1.35],[16.27,313,232,1,0,1.16],[16.28,1607,232,1,0,1.16],
    [17.05,420,210,1,2,1.08],[17.16,1500,206,1,3,1.08],
    [17.78,960,162,4,0,1.28],[18.35,300,248,2,6,1.02],[18.42,1620,244,2,6,1.02],
    [19.08,640,188,1,1,1.18],[19.16,1280,188,1,2,1.18],
    [19.86,960,150,2,0,1.46],[19.98,350,225,1,0,1.22],[20.02,1570,225,1,0,1.22]
  ];
  for (const cue of cues)stage.add(...cue);
}
const fd=fs.openSync(dest,'w');
let total=0;
try{
  for(let i=0;i<Number(count);i++){
    const t=i/60*(kind==='mini'?1.26:kind==='gifts'?1.035:1);
    const info=herd?herd(t*2.2+1.21,122,420,1.05):stage.render(t,false),header=Buffer.alloc(12);
    header.writeUInt32LE(info.count,0);
    header.writeFloatLE(info.night||0,4);
    header.writeFloatLE(info.age||0,8);
    fs.writeSync(fd, header);
    fs.writeSync(fd,Buffer.from(info.data.buffer,0,info.count*32));
    total+=info.count;
  }
}finally{fs.closeSync(fd)}
console.log(kind,count,total);
