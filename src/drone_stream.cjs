/* Serialize the exact moving formations shared with the web edition. */
const fs=require('node:fs');
globalThis.window=globalThis;
require('../web/winter/starscore.js');
require('../web/winter/constellations.js');
const run=EstateFlotilla.formation();
const [score,output]=process.argv.slice(2);
const fd=fs.openSync(output,'w');
let lights=0;
try{
  const header=Buffer.alloc(12);
  for(const [b,y,x,k] of JSON.parse(fs.readFileSync(score,'utf-8'))){
    const sky=run(b,y,x,k);
    header.writeUInt32LE(sky.count,0);header.writeFloatLE(b,4);header.writeFloatLE(0,8);
    fs.writeSync(fd,header);fs.writeSync(fd,Buffer.from(sky.data.buffer,0,sky.count*32));
    lights+=sky.count;
  }
}finally{fs.closeSync(fd)}
console.log(lights,'lamp positions');
