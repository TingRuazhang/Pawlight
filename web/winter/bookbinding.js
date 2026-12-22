/* Print all eight leaves locally. No filenames or user strings are
   interpolated into the standalone document, which only receives baked,
   metadata-free page artwork and the required reader. */
(() => {
  'use strict';
  let stock;
  function loadBinding(){
    if(window.WINTER_BINDING)return Promise.resolve(window.WINTER_BINDING);
    if(stock)return stock;
    return stock=new Promise((yes,no)=>{
      const s=document.createElement('script');
      s.src='./winter/binding-stock.js';
      s.onload=()=>window.WINTER_BINDING?yes(window.WINTER_BINDING):no(Error('装帧未就绪'));
      s.onerror=()=>{stock=null;no(Error('书桌底片未加载'))};
      document.head.append(s);
    });
  }
  async function decode(src){
    const im=new Image();im.decoding='async';im.src=src;await im.decode();return im;
  }
  const pause=()=>new Promise(y=>requestAnimationFrame(y));
  const two=n=>String(n).padStart(2,'0');
  function pageArtwork(n,image,spray,label,title,words){
    const c=document.createElement('canvas'),s=1536;
    c.width=c.height=s;
    const g=c.getContext('2d',{alpha:false});
    g.scale(s/2000,s/2000);
    const right=n%2===1;
    const shade=g.createLinearGradient(150,0,1800,2000);
    shade.addColorStop(0,'#fff7e2');shade.addColorStop(.58,'#f9edcf');shade.addColorStop(1,'#eed7aa');
    g.fillStyle=shade;g.fillRect(0,0,2000,2000);
    // Warm uneven small fibres are printed into the stock, away from the images.
    const fib=document.createElement('canvas');fib.width=252;fib.height=252;
    const f=fib.getContext('2d'),noise=f.createImageData(252,252);
    let seed=21771+n;
    function rng(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}
    for(let i=0;i<noise.data.length;i+=4){
      const k=rng()>.58?254:82;
      noise.data[i]=k;noise.data[i+1]=k;noise.data[i+2]=k;noise.data[i+3]=Math.floor(rng()*12);
    }
    f.putImageData(noise,0,0);
    g.fillStyle=g.createPattern(fib,'repeat');g.fillRect(0,0,2000,2000);
    for(const [a,w,col] of [[48,3,'#b68c47'],[62,1.8,'#c59850']]){
      g.strokeStyle=col;g.lineWidth=w;g.strokeRect(a,a,2000-2*a,2000-2*a);
    }
    g.save();
    if(right){g.translate(2000,0);g.scale(-1,1)}
    g.drawImage(spray,12,10,428,284);g.restore();
    for(let j=0;j<68;j++){
      const x=rng()*1770+115,y=rng()*1390+260,r=5+rng()*12;
      g.beginPath();
      for(let k=0;k<8;k++) {
        const a=k*Math.PI/4,b=k%2?r*.23:r;
        g.lineTo(x+Math.sin(a)*b,y-Math.cos(a)*b);
      }
      g.fillStyle='rgba(168,111,41,'+(.16+rng()*.27)+')';g.fill();
    }
    function characters(t){
      return typeof Intl.Segmenter==='function'? Array.from(new Intl.Segmenter('zh',{granularity:'grapheme'}).segment(t),q=>q.segment):Array.from(t);
    }
    function centered(text,y,size,maxWidth,font,period,color){
      const chars=characters(text);
      g.font=font.replace('@',String(size));
      let widths=chars.map(m=>g.measureText(m).width);
      let w=widths.reduce((a,b)=>a+b,0)+(widths.length-1)*period;
      if(w>maxWidth){
        const scale=maxWidth/w;
        g.font=font.replace('@',String(size*scale));period*=scale;
        widths=chars.map(m=>g.measureText(m).width);w=widths.reduce((a,b)=>a+b,0)+(widths.length-1)*period;
      }
      g.textBaseline='middle';g.fillStyle=color;
      let x=1000-w*.5;
      chars.forEach((v,i)=>{g.fillText(v,x,y);x+=widths[i]+period});
      return w;
    }
    const labelWidth=centered(label,150,43,890,'500 @px Georgia, serif',13,'#784420');
    for(const sign of [-1,1]){
      const x=1000+sign*(labelWidth/2+40),l=107;
      const grad=g.createLinearGradient(x,0,x+sign*l,0);grad.addColorStop(0,'#997031');grad.addColorStop(1,'#c6914308');
      g.fillStyle=grad;g.fillRect(x,149,sign*l,3);
      g.save();g.translate(x,150);g.rotate(Math.PI/4);g.fillStyle='#aa7d3c';g.fillRect(-6,-6,12,12);g.restore();
    }
    // Fit by both dimensions. Photo corners are held by clips on the
    // white mount alone. None of the image is covered or cropped.
    const aspect=image.naturalWidth/image.naturalHeight;
    const rows=characters(words.replace(/[\n\r]+/g,' '));
    const long=rows.length>21;
    const maxH=long?1195:1286;
    const h=Math.min(maxH,1550/aspect),w=aspect*h;
    g.save();g.translate(1000,long?902:946);g.rotate(right ? .037 : -.037);
    g.shadowColor='#43220460';g.shadowBlur=18;g.shadowOffsetX=7;g.shadowOffsetY=10;
    g.fillStyle='#fffef5';g.fillRect(-w/2-32,-h/2-32,w+64,h+64);
    g.shadowColor='transparent';g.strokeStyle='#c19c60';g.lineWidth=2;
    g.strokeRect(-w/2-32,-h/2-32,w+64,h+64);
    g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';
    g.drawImage(image,-w*.5,-h*.5,w,h);
    for(const sx of [-1,1])for(const sy of [-1,1]){
      g.save();g.translate(sx*(w/2+33),sy*(h/2+33));g.scale(-sx,-sy);
      let l=g.createLinearGradient(13,0,49,32);
      l.addColorStop(0,'#82501b');l.addColorStop(.39,'#ebc780');l.addColorStop(.59,'#a57532');l.addColorStop(1,'#664622');
      g.fillStyle=l;g.beginPath();g.moveTo(-2,-2);g.lineTo(57,-2);g.lineTo(-2,57);g.fill();g.restore();
    }
    g.restore();
    const chinese='500 @px "Pawlight Serif","Noto Serif SC","Songti SC",SimSun,serif';
    const pen='400 @px STXingkai,"STKaiti","KaiTi","Pawlight Serif","Noto Serif SC",serif';
    const heading=long?1655:1725;
    centered(title,heading,110,1470,pen,13,'#841e29');
    const lines=[];
    if(long){
      let m=Math.ceil(rows.length/2);
      const punct=/[。，、！？：；”）,.!?:;…]/;
      if(punct.test(rows[m]))m++;
      if(m>1&&/[（“《]/.test(rows[m-1]))m--;
      lines.push(rows.slice(0,m).join(''),rows.slice(m).join(''));
    }else lines.push(rows.join(''));
    lines.forEach((t,i)=>centered(t,heading+119+69*i,52,1465,chinese,3,'#56371f'));
    g.fillStyle='#95652a';g.font='italic 53px Georgia,serif';g.textAlign='center';
    g.fillText(two(n+1),right?1845:155,1848);
    return c;
  }
  function launchAlbum({about,host,selected,quit,problem}){
    let live=true,book;
    const panel=document.createElement('div');
    panel.id='bookDesk';
    const original=[...host.children].filter(x=>!x.inert);
    const stop=()=>{
      if(!live)return;
      live=false;
      book?.destroy();panel.remove();
      original.forEach(e=>{e.inert=false});quit();
    };
    (async()=>{
      const [master]=await Promise.all([loadBinding(),document.fonts.ready]);
      const {desktop,source,spray,...camera}=master;
      if(!live)return;
      const sprig=await decode(spray);
      const sheets=[];
      for(let i=0;i<8;i++){
        if(!live)return;
        const {id,photo,caption,words}=about(i);
        const im=await decode(photo||source[id]);
        if(!live)return;
        const data=(photo||words.title||words.note)?'OUR MEMORIES':caption[2];
        const head=words.title||(photo?'冬日记忆 · '+two(i+1):caption[0]);
        const note=words.note||(photo?'把这一刻，留给以后的我们。':caption[1]);
        sheets.push(pageArtwork(i,im,sprig,data,head,note));
        await pause();
      }
      if(!live)return;
      host.append(panel);
      book=await window.WinterReader(panel,{desktop,camera,sheets},window.WinterPaper,
        {spread:Math.floor(selected/2),close:stop});
      if(!live){book?.destroy();return}
      original.forEach(e=>{e.inert=true});book.focus();
    })().catch(err=>{if(live){stop();problem(err)}});
    return stop;
  }
  window.EstateBook=launchAlbum;
})();
