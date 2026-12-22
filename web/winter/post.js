/* 1920 × 1080 souvenir cards. File-URL safe: all print stock is packaged
   in a local script, read only on the first visit to the writing table. */
(() => {
  'use strict';
  const $=s=>document.querySelector(s), frame=$('#frame');
  const {icon,lines}=window.EstateTools;
  const stockNames={
    manor:['灯火庄园','THE CHRISTMAS ESTATE'],hall:['炉边来信','HOME FOR CHRISTMAS'],
    yard:['雪人庭院','FROST GARDEN'],kitchen:['姜饼厨房','GINGERBREAD HOUSE'],
    bells:['星愿钟楼','THE BELFRY'],station:['午夜邮车','NIGHT EXPRESS'],lake:['极光湖畔','MIRRORMERE'],
    gala:['星灯集市','CHRISTMAS FAIR'],palace:['冬夜花园','ILLUMINATIONS'],fireworks:['新年烟花','MIDNIGHT WISHES']
  };
  const msgList=[
    '愿你日有小暖，岁有小安，所遇皆善，所行皆顺。',
    '好好吃饭，好好睡觉，好好爱自己。',
    '愿你有钱可花，有梦可做，有人可念，有家可归。',
    '人间辽阔，岁月漫长，许多美好的事情，或许还在赶来的路上。',
    '新年快乐，陌生人。愿你我皆是这人间的幸运儿。'
  ];
  let j=0,promise,session,prior,stamp=0,dirty=false,openWish='',pending=0;
  const db=new Map();
  function stock(){
    if(!promise)promise=new Promise((res,rej)=>{
      if(window.POST_STOCK){res();return;}
      const tag=document.createElement('script');tag.src='./winter/poststock.js';
      tag.onload=res;tag.onerror=()=>{promise=null;tag.remove();rej(Error('纸张资源暂时没有读到。'))};
      document.head.append(tag);
    });
    return promise;
  }
  async function get(name){
    if(!db.has(name)){
      const im=new Image();im.src=window.POST_STOCK[name];db.set(name,im.decode().then(()=>im));
    }
    return db.get(name);
  }
  const panel=document.createElement('section');panel.id='desk';panel.hidden=true;
  panel.setAttribute('role','dialog');panel.setAttribute('aria-modal','true');panel.setAttribute('aria-label','圣诞邮局');
  panel.innerHTML=`
    <header class="desk-header"><div><small>CHRISTMAS POST &nbsp; / &nbsp; 2027</small><h2>雪夜邮局</h2></div>
      <button class="tour-key" id="deskExit">${icon('return')} 回到上一幕</button></header>
    <div class="post-proof"><canvas width="1920" height="1080" id="cardPreview"></canvas><div class="stock-wait">正在备好纸笔……</div></div>
    <form class="desk-fields">
      <label>收信人<input id="postTo" maxlength="12" placeholder="素未谋面的你" autocomplete="off"></label>
      <label>写给对方的话<textarea id="postText" maxlength="64" rows="3" placeholder="愿新年温柔待你。" autocomplete="off"></textarea></label>
      <button class="scribble" id="postSample" type="button">从信里选一句 ${icon('next')}</button>
      <label>落款<input id="postSign" maxlength="12" placeholder="一个远方的朋友" autocomplete="off"></label>
      <button type="submit" class="tour-key chosen" id="postDownload">${icon('save')} 保存明信片</button>
      <div class="desk-note" role="status">仅保存在你的设备上</div>
    </form>
    <nav id="postViews" aria-label="选择明信片风景"></nav>`;
  frame.append(panel);
  const el=id=>panel.querySelector(id),canvas=el('canvas'),ctx=canvas.getContext('2d',{alpha:false});
  const busy=el('.stock-wait'),field=el('#postText'),who=el('#postTo'),sign=el('#postSign'),save=el('#postDownload'),status=el('.desk-note');
  const serif='"Pawlight Serif","Noto Serif SC","Songti SC","SimSun",serif',
    hand='"STXingkai","华文行楷","KaiTi","STKaiti",'+serif,
    eng='Georgia,"Times New Roman",serif';
  function rect(x,y,w,h,paint,edge,line=1){
    if(paint){ctx.fillStyle=paint;ctx.fillRect(x,y,w,h)}
    if(edge){ctx.strokeStyle=edge;ctx.lineWidth=line;ctx.strokeRect(x,y,w,h)}
  }
  function bar(x,y,xx,yy,col,lw=1){
    ctx.strokeStyle=col;ctx.lineWidth=lw;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(xx,yy);ctx.stroke();
  }
  function disc(x,y,r,fill,edge,lw=1){
    ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);
    if(fill){ctx.fillStyle=fill;ctx.fill()}
    if(edge){ctx.strokeStyle=edge;ctx.lineWidth=lw;ctx.stroke()}
  }
  function text(s,x,y,font,ink,align='left',spacing=0,max=1630){
    ctx.font=font;ctx.fillStyle=ink;ctx.textBaseline='middle';ctx.textAlign=align;
    ctx.letterSpacing=spacing+'px';ctx.fillText(s,x,y,max);ctx.letterSpacing='0px';
  }
  function mark(key,x,y,size,color){
    const svg=document.createElement('div');svg.innerHTML=icon(key);
    ctx.save();ctx.translate(x-size*.5,y-size*.5);ctx.scale(size/32,size/32);ctx.strokeStyle=color;
    ctx.lineWidth=1.6;ctx.lineJoin='round';ctx.lineCap='round';
    for(const node of svg.querySelectorAll('path,circle,rect')){
      const n=k=>Number(node.getAttribute(k));
      if(node.tagName==='path'){ctx.stroke(new Path2D(node.getAttribute('d')));continue}
      ctx.beginPath();
      if(node.tagName==='circle')ctx.arc(n('cx'),n('cy'),n('r'),0,Math.PI*2);
      else ctx.rect(n('x'),n('y'),n('width'),n('height'));
      ctx.stroke();
    }
    ctx.restore();
  }
  function scene(im,key,x,y,w,h){
    const sc=Math.max(w/im.width,h/im.height),ww=w/sc,hh=h/sc;
    const pos=key==='station'?.33:key==='yard'?.46:.5;
    ctx.drawImage(im,(im.width-ww)*pos,(im.height-hh)*.48,ww,hh,x,y,w,h);
  }
  function postage(source,key){
    const green='#1a5046';
    ctx.save();ctx.translate(1716,184);ctx.rotate(.098);
    ctx.shadowColor='#50251245';ctx.shadowBlur=6;ctx.shadowOffsetY=3;
    rect(-81,-97,162,194,'#fff8e4','#bf9a59');ctx.shadowColor='transparent';
    for(const k of [-1,1]){
      for(let j=0;j<12;j++)disc(k*81,j*16-88,4.2,'#ede2c9',null);
      for(let j=0;j<10;j++)disc(j*16-72,k*97,4.2,'#ede2c9',null);
    }
    rect(-70,-86,140,172,green);rect(-64,-80,128,160,null,'#f1d398',2);
    if(source)ctx.drawImage(source,-58,-73,116,112);
    else mark(key==='station'?'station':key==='lake'?'lake':'hall',0,-14,98,'#ffdea2');
    text('2 0 2 7',1,60,'italic 28px '+eng,'#ffe7ba','center',1);
    ctx.restore();
    ctx.save();ctx.translate(1589,218);ctx.rotate(-.196);ctx.globalAlpha=.78;
    disc(0,0,64,null,green,2.4);disc(0,0,57,null,green,1.3);
    for(let i=0;i<3;i++){
      ctx.strokeStyle=green;ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(-168,21*i-31);
      ctx.bezierCurveTo(-128,21*i-56,-109,21*i-12,-62,21*i-29);ctx.stroke();
    }
    text('N O Ë L',1,-27,'italic 18px '+eng,green,'center');
    text('24  DEC',0,1,'bold 21px '+eng,green,'center',1.3);
    mark('snow',0,29,25,green);ctx.restore();
  }
  function wrap(value,width){
    const arr=[];
    ctx.font='500 38px '+serif;
    const units=typeof Intl.Segmenter==='function'?Array.from(new Intl.Segmenter('zh-CN',{granularity:'grapheme'}).segment(value),t=>t.segment):Array.from(value);
    let s='';
    for(const token of units){
      if(token==='\n'||(s&&ctx.measureText(s+token).width>width&&!/^[，。！？；：、”）…]$/.test(token))){
        const tail=[...s.matchAll(/[，。！？；、]/g)].at(-1)?.index??-1;
        if(token!=='\n' && tail>=s.length*.52 && tail<s.length-1){
          arr.push(s.slice(0,tail+1));s=s.slice(tail+1)+token;
        }else{if(s.trim())arr.push(s.trim());s=token==='\n'?'':token;}
      }else s+=token;
    }
    if(s.trim())arr.push(s.trim());return arr;
  }
  async function render(){
    const token=++stamp,view=session;
    if(!view)return;
    const {key,ink,tour}=view;
    save.disabled=true;
    try{
      await stock();
      const toy=(key==='kitchen'&&view.kitchen>=5)?'ginger'+(view.kitchen-5):
        (key==='yard'&&view.yard>=4)?'mini'+(view.yard-4):null;
      const [picture,towns,grain,seal,sprig,toyImage]=await Promise.all([get(key),get('panorama'),get('grain'),get('seal'),get('spray'),toy?get(toy):null,
        document.fonts.load('500 38px '+serif,'新年快乐')]);
      if(token!==stamp||!session)return;
      const g=ctx,green='#184a43',red='#8b1c2a',copper='#ab743b';
      const sheet=g.createLinearGradient(0,0,1920,1080);
      sheet.addColorStop(0,'#e5cfa5');sheet.addColorStop(.31,'#fff4dd');sheet.addColorStop(.66,'#fff9e7');sheet.addColorStop(1,'#eedbb5');
      rect(0,0,1920,1080,green);
      rect(23,23,1874,1034,sheet,'#ddb66f',3);rect(36,36,1848,1008,null,'#b78338',1.5);
      g.save();g.globalAlpha=.61;g.fillStyle=g.createPattern(grain,'repeat');g.fillRect(23,23,1874,1034);g.restore();
      g.drawImage(towns,18,923,1885,116);
      rect(67,66,963,910,'#fdf2d9','#aa7d3b',2);
      scene(picture,key,80,79,937,777);
      rect(90,89,917,757,null,'#fff4c6a9',2);
      g.drawImage(sprig,44,44,269,179);
      text(stockNames[key][0],548,897,'600 34px '+serif,green,'center',10);
      text(stockNames[key][1],548,943,'20px '+eng,copper,'center',5.1);
      g.save();g.translate(990,875);g.rotate(-.25);g.shadowColor='#27180f66';g.shadowBlur=10;g.shadowOffsetY=5;g.drawImage(seal,-76,-76,152,152);g.restore();
      bar(1078,84,1078,933,'#b28b4d80',1.2);
      text('POST CARD',1146,144,'italic 47px '+eng,green,'left',5);
      text('雪 夜 邮 局',1152,201,'500 22px '+serif,copper,'left',5);
      postage(toyImage,key);
      const to=(who.value||'素未谋面的你').trim()||'素未谋面的你';
      text('致  '+to,1147,335,'49px '+hand,red,'left',2,640);
      let value=field.value.trim()||msgList[0];
      let rows=wrap(value,597);
      if(rows.length>4)rows=wrap(value.replace(/\n+/g,' '),620);
      if(rows.length>4){
        const letters=Array.from(value.replace(/\n+/g,' ')),n=Math.ceil(letters.length/4);
        rows=[];for(let i=0;i<letters.length;i+=n)rows.push(letters.slice(i,i+n).join(''));
      }
      const space=76;
      const top=498-(rows.length-1)*.5*space;
      for(let k=0;k<rows.length;k++){
        const py=top+space*k;
        bar(1148,py+34,1784,py+34,'#bd8c5075');
        text(rows[k],1149,py,'500 38px '+serif,'#352820','left',.8,642);
      }
      text('—  '+(sign.value.trim()||'一个远方的朋友'),1780,710,'42px '+hand,red,'right',1.3,645);
      if(ink.size){
        const d=132;
        tour.filter(row=>ink.has(row.key)).forEach((row,i)=>{
          const x=1466+(i-(ink.size-1)/2)*d;
          const clr=[red,green,'#784062','#8f482b','#2d536c'][row.i];
          g.save();g.translate(x,830);g.rotate([-.14,.077,-.12,.154,-.073][row.i]);g.globalAlpha=.90;
          disc(0,0,53,null,clr,2.7);disc(0,0,46,null,clr,1.2);mark(row.key,0,-8,49,clr);
          text('Nº 0'+(row.i+1),1,25,'bold 15px '+eng,clr,'center',1.3);g.restore();
        });
      }else{
        bar(1170,839,1404,839,copper);mark('snow',1467,839,61,copper);bar(1532,839,1763,839,copper);
      }
      busy.hidden=true;save.disabled=false;status.textContent='只在本机生成，不会寄出或上传。';
    }catch(e){if(token===stamp){busy.hidden=false;busy.textContent='画面读取失败，请换一处风景。';status.textContent='请检查本地素材。';console.warn(e.message)}}
  }
  function choose(key){
    if(!session)return;session.key=key;
    for(const item of el('nav').children)item.setAttribute('aria-pressed',String(item.dataset.view===key));
    render();
  }
  function show(data){
    if(session)return;
    session=data;prior=document.activeElement;
    const wish=$('#personalWish').value.trim();
    if(wish&&wish!==openWish){openWish=wish;field.value=wish;dirty=true}
    if(!dirty)field.value=msgList[j];
    panel.hidden=false;frame.classList.add('printing');
    $('#roomPortal').inert=$('#wish').inert=true;
    busy.hidden=false;busy.textContent='正在备好纸笔……';
    el('nav').replaceChildren();
    for(const [key,[label]] of Object.entries(stockNames)){
      const b=document.createElement('button');b.type='button';b.textContent=label;b.dataset.view=key;b.onclick=()=>choose(key);
      el('nav').append(b);
    }
    choose(data.key);el('#deskExit').focus({preventScroll:true});
  }
  function close(){
    if(!session)return;
    stamp++;session=null;panel.hidden=true;frame.classList.remove('printing');
    $('#roomPortal').inert=$('#wish').inert=false;prior?.focus({preventScroll:true});prior=null;
  }
  function reset(){
    close();j=0;dirty=false;who.value=sign.value=field.value=openWish='';
    ctx.clearRect(0,0,1920,1080);
  }
  function saveFile(e){
    e.preventDefault();if(!session||save.disabled)return;
    const key=session.key;save.disabled=true;
    try{
      canvas.toBlob(blob=>{
        save.disabled=false;
        if(!blob){status.textContent='没有保存成功，请再试一次。';return}
        const url=URL.createObjectURL(blob),a=document.createElement('a');
        a.href=url;a.download='2027 · '+stockNames[key][0]+'明信片.png';
        document.body.append(a);a.click();a.remove();
        status.textContent='已生成 1920 × 1080 明信片。';
        setTimeout(()=>URL.revokeObjectURL(url),20000);
      },'image/png');
    }catch(_){status.textContent='请允许浏览器保存本地文件。';save.disabled=false;}
  }
  el('#postSample').onclick=()=>{dirty=true;j=(j+1)%msgList.length;field.value=msgList[j];render()};
  el('#deskExit').onclick=close;
  el('form').onsubmit=saveFile;
  el('form').oninput=e=>{if(e.target===field)dirty=true;cancelAnimationFrame(pending);pending=requestAnimationFrame(render)};
  window.addEventListener('keydown',e=>{if(session&&e.key==='Escape'){e.preventDefault();close()}},true);
  // Downloading a sibling file with the download attribute navigates away
  // from a file: page in Chromium. A local blob keeps the entire journey open.
  const letterLink=$('#letterSave');
  let letterArchive;
  letterLink.addEventListener('click',async e=>{
    e.preventDefault();
    if(letterLink.getAttribute('aria-busy')==='true')return;
    letterLink.setAttribute('aria-busy','true');letterLink.textContent='准备信笺…';
    try{
      if(!letterArchive)letterArchive=new Promise((res,rej)=>{
        const script=document.createElement('script');
        script.src='./winter/letterfile.js';
        script.onload=()=>{
          const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(window.LETTER_FILE):Uint8Array.from(atob(window.LETTER_FILE),x=>x.charCodeAt(0));
          delete window.LETTER_FILE;script.remove();res(new Blob([bytes],{type:'image/png'}));
        };
        script.onerror=()=>{letterArchive=null;script.remove();rej()};document.head.append(script);
      });
      const url=URL.createObjectURL(await letterArchive);
      const link=document.createElement('a');link.download=letterLink.download;link.href=url;
      document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),20000);
      letterLink.textContent='已生成信笺';
    }catch(_){letterLink.textContent='请再试一次'}
    finally{letterLink.removeAttribute('aria-busy');setTimeout(()=>letterLink.textContent='保存信笺',2200)}
  });
  window.EstatePrint={show,reset};
})();

