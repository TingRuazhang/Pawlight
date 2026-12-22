/* Select, annotate and print the eight personal memories. Privacy by design:
   local blob URLs only. Nothing is written to storage or sent to a server. */
(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const el=(name,cls='')=>{const x=document.createElement(name);x.className=cls;return x};
  const image=async src=>{
    const img=new Image();img.src=src;await img.decode();
    if(!img.naturalHeight||!img.naturalWidth)throw Error('image');
    return img;
  };
  let press;
  function paper(){
    return press??=new Promise((resolve,reject)=>{
      const run=()=>Promise.all(window.MEMORY_PRESS.map(image)).then(resolve,reject);
      if(window.MEMORY_PRESS){run();return}
      const script=el('script');script.src='./winter/room-press.js';
      script.onload=run;script.onerror=reject;document.head.append(script);
    }).catch(error=>{press=null;throw error});
  }
  function fit(g,im,w,h){
    const scale=Math.min(w/im.naturalWidth,h/im.naturalHeight);
    const x=im.naturalWidth*scale,y=im.naturalHeight*scale;
    g.fillStyle='#251910';g.fillRect(0,0,w,h);
    g.imageSmoothingQuality='high';g.drawImage(im,(w-x)*.5,(h-y)*.5,x,y);
    const glow=g.createLinearGradient(0,0,w,h);
    glow.addColorStop(0,'#fff5dc12');glow.addColorStop(.44,'#fff5de00');glow.addColorStop(1,'#ffd28c08');
    g.fillStyle=glow;g.fillRect(0,0,w,h);
  }
  function project(ctx,img,quad,solve){
    // Inverse mapping across the actual glass aperture. Every sample is
    // computed by the same homography, so there is no split down the middle.
    const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
    const w=360,h=Math.round(w*(dist(quad[0],quad[3])+dist(quad[1],quad[2]))/(dist(quad[0],quad[1])+dist(quad[3],quad[2])));
    const copy=el('canvas');copy.width=w;copy.height=h;
    const g=copy.getContext('2d',{willReadFrequently:true});fit(g,img,w,h);
    const src=g.getImageData(0,0,w,h).data;
    const A=[],rhs=[],to=[[0,0],[w,0],[w,h],[0,h]];
    for(let i=0;i<4;i++){
      const [x,y]=quad[i],[u,v]=to[i];
      A.push([x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]);rhs.push(u,v);
    }
    const [a,b,x0,c,d,y0,e,f]=solve(A,rhs);
    const xx=quad.map(p=>p[0]),yy=quad.map(p=>p[1]),x=Math.floor(Math.min(...xx)),y=Math.floor(Math.min(...yy));
    const W=Math.ceil(Math.max(...xx))-x,H=Math.ceil(Math.max(...yy))-y;
    const part=ctx.getImageData(x,y,W,H),out=part.data;
    const offsets=[.125,.375,.625,.875];
    for(let v=0;v<H;v++)for(let u=0;u<W;u++){
      let red=0,green=0,blue=0,keep=16;
      for(const dt of offsets)for(const du of offsets){
        const X=x+u+du,Y=y+v+dt,z=1/(1+e*X+f*Y);
        const s=(a*X+b*Y+x0)*z,t=(c*X+d*Y+y0)*z;
        if(s<0||t<0||s>=w||t>=h)continue;
        const id=(Math.floor(t)*w+Math.floor(s))*4;
        red+=src[id];green+=src[id+1];blue+=src[id+2];keep--;
      }
      const i=4*(u+v*W);
      out[i]=(red+out[i]*keep)/16;out[i+1]=(green+out[i+1]*keep)/16;out[i+2]=(blue+out[i+2]*keep)/16;
    }
    ctx.putImageData(part,x,y);
  }
  async function print(layout,opened,photos,solve){
    const [[base,train,items],pics]=await Promise.all([paper(),Promise.all(photos.map(s=>s?image(s):null))]);
    const canvas=el('canvas');canvas.width=1920;canvas.height=1080;
    const g=canvas.getContext('2d',{alpha:false,willReadFrequently:true});
    g.drawImage(base,0,0,1920,1080);
    const region=(plate,[x0,y0,x1,y1])=>g.drawImage(plate,x0,y0,x1-x0,y1-y0,x0,y0,x1-x0,y1-y0);
    for(const i of opened)region(train,layout.boxEraseRects[i]);
    for(const i of opened)region(items,layout.placedRects[i].rect);
    pics.forEach((im,k)=>{if(im)project(g,im,layout.pics[k],solve)});
    const file=await new Promise(yes=>canvas.toBlob(yes,'image/png'));
    if(!file)throw Error('print');
    const href=URL.createObjectURL(file),link=el('a');link.download='我们的圣诞回忆树.png';
    link.href=href;document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(href),30000);
  }
  window.EstateMemories=({state,slots,layout,solve,refresh})=>{
    const host=$('upload'),open=$('photos'),list=$('uploadList'),num=i=>String(i+1).padStart(2,'0');
    const {order,captions}=window.ALBUM_LAYOUT,icon=window.EstateTools.icon;
    const name=$('memoryName'),note=$('memoryNote'),save=$('saveTree');
    let selected=0,job=0,drag=null,working=false;
    const original=k=>captions[order.indexOf(k+1)];
    const entries=state.customWords=Array.from({length:8},()=>({title:'',note:''}));
    const aspect=layout.pics.map(q=>{
      const length=(i,j)=>Math.hypot(q[i][0]-q[j][0],q[i][1]-q[j][1]);
      return Math.log((length(0,1)+length(2,3))/(length(0,3)+length(1,2)));
    });
    const changed=k=>!!(state.customPhotos[k]||entries[k].title||entries[k].note);
    const elements=[];
    const stamp=msg=>$('memoryStatus').textContent=msg||'只在本页预览，关闭或刷新后不保留。';
    const listSize=()=>state.photoMode;
    $('uploadClose').innerHTML=icon('close');
    save.insertAdjacentHTML('afterbegin',icon('save'));
    $('memoryPick').insertAdjacentHTML('afterbegin',icon('book'));
    function pick(i,focus=false){
      selected=i;
      elements.forEach((p,j)=>{p.wrap.hidden=j>=listSize();p.btn.setAttribute('aria-pressed',String(i===j));});
      name.value=entries[i].title;note.value=entries[i].note;
      const custom=state.customPhotos[i];
      name.placeholder=custom?'给这一天取个名字':original(i)[0];
      note.placeholder=custom?'写一句只有你们才懂的话':original(i)[1];
      $('memoryLabel').textContent='第 '+num(i)+' 幅 · 题笺';
      if(focus)elements[i].btn.focus({preventScroll:true});
      $('memoryUndo').disabled=!changed(i);
    }
    function sync(){
      for(const [j,p] of elements.entries()){
        const addr=state.customPhotos[j]||p.fallback;
        if(p.img.getAttribute('src')!==addr)p.img.src=addr;
        const txt=(j<listSize()&&entries[j].title)||(j<listSize()&&state.customPhotos[j]?'本机照片':slots[j].label.split(' · ').at(-1));
        p.btn.title='画框 '+(j+1)+' · '+txt;
        p.btn.setAttribute('aria-label',p.btn.title);
        p.tag.textContent=listSize()===4?slots[j].season:num(j);p.wrap.classList.toggle('has-memory',changed(j));
        const spot=document.querySelectorAll('.frame-hotspot')[j];
        if(spot){spot.setAttribute('aria-label',p.btn.title);spot.title='点击查看 '+p.btn.title;}
      }
      $('memoryUndo').disabled=!changed(selected);
      $('memoryCount').textContent=state.customPhotos.slice(0,listSize()).filter(Boolean).length+' / '+listSize()+' 已替换';
    }
    function update(){
      for(const i of [4,8]){
        $('mode'+i).classList.toggle('active',listSize()===i);
        $('mode'+i).setAttribute('aria-pressed',String(listSize()===i));
      }
      sync();pick(Math.min(selected,listSize()-1));refresh();
    }
    function lock(value){
      working=value;
      for(const node of host.querySelectorAll('input,textarea,button:not(#uploadClose)'))node.disabled=value;
      if(!value)$('memoryUndo').disabled=!changed(selected);
    }
    function release(i){
      const url=state.customPhotos[i];if(url?.startsWith('blob:'))URL.revokeObjectURL(url);
      state.customPhotos[i]=null;
    }
    // Choose the least letterboxing for a group of incoming pictures. There
    // are at most 256 sets of unused positions. Single-slot edits and the
    // four seasons respect the exact order picked by the visitor.
    function pair(batch,free){
      const cache=new Map();
      function lay(j,used){
        if(j>=batch.length)return [0,[]];
        if(cache.has(used))return cache.get(used);
        let best=[Infinity,[]];
        for(const i of free){
          if(used&(1<<i))continue;
          const [tail,slots]=lay(j+1,used|(1<<i));
          const score=Math.abs(batch[j][1]-aspect[i])+.0039*Math.abs(i-j)+(state.customPhotos[i]?20:0)+tail;
          if(score<best[0])best=[score,[i,...slots]];
        }
        cache.set(used,best);return best;
      }
      return lay(0,0)[1];
    }
    async function importPhotos(files,first=null){
      if(working||!files.length)return;
      const batch=Array.from(files),which=++job,limit=listSize(),used=[];
      const order=first!==null?[first]:[...Array(limit).keys()].sort((i,j)=>Number(!!state.customPhotos[i])-Number(!!state.customPhotos[j]));
      let failed=0;const good=[];lock(true);
      try{
        stamp('正在打开你选的照片…');
        for(const file of batch){
          if(good.length===order.length)break;
          if(file.type&&!file.type.startsWith('image/')){failed++;continue}
          const url=URL.createObjectURL(file);
          try{
            const im=await image(url);
            if(which!==job){URL.revokeObjectURL(url);return}
            good.push([url,Math.log(im.naturalWidth/im.naturalHeight)]);
          }catch(_){URL.revokeObjectURL(url);failed++;continue}
        }
        const sorted=first===null&&limit===8?pair(good,order):order;
        good.forEach(([url],n)=>{const i=sorted[n];release(i);state.customPhotos[i]=url;used.push(i)});
        selected=used[0]??selected;
        update();
        if(!used.length)stamp('没有读到照片，请试试 JPG、PNG 或 WebP。');
        else if(failed||batch.length>used.length)stamp('已挂上 '+used.length+' 张，还有 '+(batch.length-used.length)+' 张未放入。');
        else stamp(state.phase==='hall'?used.length>1&&limit===8?'已按横竖构图配好画框，可拖动照片换位。':'已挂好，轻点树上的相框可以看大图。':'已选好 '+used.length+' 张，进门后就能看见。');
      }finally{lock(false)}
    }
    for(let k=0;k<8;k++){
      const wrap=el('div','memory-frame'),btn=el('button'),img=el('img'),tag=el('span'),field=el('input');
      btn.type='button';btn.draggable=true;btn.dataset.select=String(k);img.alt='';img.draggable=false;
      const fallback='./winter/art/print'+k+'.webp';img.src=fallback;
      field.type='file';field.accept='image/*';field.dataset.slot=String(k);field.hidden=true;
      field.addEventListener('change',()=>{importPhotos(field.files,k);field.value=''});
      btn.onclick=()=>{pick(k);stamp()};
      btn.ondblclick=()=>field.click();
      btn.ondragstart=e=>{
        if(!changed(k)||working){e.preventDefault();return}
        drag=k;e.dataTransfer.setData('text/plain',String(k));e.dataTransfer.effectAllowed='move';
      };
      btn.ondragend=()=>{drag=null};
      btn.ondragover=e=>{if(working)return;e.preventDefault();e.dataTransfer.dropEffect=drag===null?'copy':'move'};
      btn.ondrop=e=>{
        e.preventDefault();e.stopPropagation();if(working)return;
        if(drag!==null){
          const j=drag;drag=null;
          for(const values of [state.customPhotos,entries])[values[j],values[k]]=[values[k],values[j]];
          selected=k;update();stamp('照片和题笺已经换好位置。');
        }else importPhotos(e.dataTransfer.files,k);
      };
      btn.append(img,tag);wrap.append(btn,field);list.append(wrap);elements.push({wrap,btn,tag,img,field,fallback});
    }
    host.ondragover=e=>{e.preventDefault()};host.ondrop=e=>{e.preventDefault();if(!working)importPhotos(e.dataTransfer.files)};
    name.oninput=note.oninput=()=>{entries[selected]={title:name.value.trim(),note:note.value.trim()};sync()};
    $('replaceMemory').onclick=()=>elements[selected].field.click();
    $('memoryPick').onclick=()=>$('memoryMany').click();
    $('memoryMany').onchange=e=>{importPhotos(e.target.files);e.target.value=''};
    $('memoryUndo').onclick=()=>{release(selected);entries[selected]={title:'',note:''};update();stamp('已恢复这一幅原图与题笺。')};
    $('resetPhotos').onclick=()=>{
      for(let k=0;k<8;k++){release(k);entries[k]={title:'',note:''}}
      selected=0;state.photoMode=8;update();stamp('八张原图和题笺已恢复。');
    };
    for(const i of [4,8])$('mode'+i).onclick=()=>{state.photoMode=i;update();stamp(i===4?'先换四季，另外四幅保留原图。':'可选一至八张照片，也能拖动本机照片换位。')};
    save.onclick=async ()=>{
      if(working)return;
      lock(true);stamp('正在冲印回忆树…');
      try{
        await print(layout,[...state.opened],state.customPhotos.map((url,i)=>i<listSize()?url:null),solve);
        stamp('已生成 1920 × 1080 的回忆树纪念照。');
      }catch(_){stamp('未能保存，照片还在树上。请再试一次。')}
      finally{lock(false)}
    };
    function visible(v){
      host.classList.toggle('on',v);
      if(v){sync();stamp();$('uploadClose').focus({preventScroll:true,focusVisible:false})}
      else open.focus({preventScroll:true,focusVisible:false});
    }
    open.onclick=()=>visible(!host.classList.contains('on'));
    $('uploadClose').onclick=()=>visible(false);
    new MutationObserver(()=>open.setAttribute('aria-expanded',String(host.classList.contains('on')))).observe(host,{attributes:true,attributeFilter:['class']});
    document.addEventListener('pointerdown',e=>{
      if(!host.classList.contains('on')||host.contains(e.target)||open.contains(e.target))return;
      host.classList.remove('on');
    },true);
    host.addEventListener('keydown',e=>{
      if(e.key==='Escape'){visible(false);e.preventDefault();return}
      if(e.key==='Tab'){
        const keys=Array.from(host.querySelectorAll('button:not(:disabled),input[type="text"],textarea')).filter(o=>o.offsetWidth);
        if(e.shiftKey&&e.target===keys[0]){e.preventDefault();keys.at(-1)?.focus()}
        if(!e.shiftKey&&e.target===keys.at(-1)){e.preventDefault();keys[0]?.focus()}
      }
    });
    sync();pick(0);stamp();
  };
})();
