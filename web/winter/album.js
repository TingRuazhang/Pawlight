/* The eight prints on the tree share their typesetting and order with the
   physical album. Original photos stay on this device. */
(() => {
  'use strict';
  window.EstateAlbum=({frame,state,slots,load,films,stopFire,resumeFire})=>{
    const host=document.getElementById('photoViewer'),$=id=>host.querySelector('#'+id);
    const {icon}=window.EstateTools;
    const {order,captions}=window.ALBUM_LAYOUT,ids=order.map(k=>k-1);
    const image=$('viewerImg'),title=$('viewerTitle'),catalog=$('photoSheet'),clip=$('albumFilm');
    const custom=i=>state.photoMode===4&&i>=4?null:state.customPhotos[i];
    const words=i=>i<state.photoMode?(state.customWords?.[i]||{}):{};
    let cursor=0,request=0,handle=0,active=false,timer=0,showing=false,last=null;
    const entry=i=>custom(i)||slots[i].src, counter=n=>String(n).padStart(2,'0');
    $('viewerClose').insertAdjacentHTML('afterbegin',icon('return'));
    $('prevPic').innerHTML=icon('return');$('nextPic').innerHTML=icon('next');
    $('movieBack').insertAdjacentHTML('afterbegin',icon('return'));
    $('albumPlay').innerHTML=icon('book')+'<span>翻阅纪念册</span>';
    const turn=$('turnByHand');
    let stopBook=null;
    turn.innerHTML=icon('next')+'<span>亲手翻页</span>';
    turn.hidden=!window.EstateBook;
    $('zoomPhoto').insertAdjacentHTML('afterbegin',icon('spark'));
    const thumbs=ids.map((i,n)=>{
      const b=document.createElement('button');const photo=document.createElement('img');
      b.type='button';b.title=slots[i].label;b.setAttribute('aria-label','查看'+slots[i].label);
      photo.alt='';photo.draggable=false;photo.decoding='async';b.append(photo);
      b.addEventListener('click',()=>select(n));catalog.append(b);return b;
    });
    function refresh(){
      let changed=false;
      ids.forEach((i,n)=>{
        const local=custom(i);
        const thumb=thumbs[n].firstChild,newSrc=local||'./winter/art/print'+i+'.webp';
        if(thumb.getAttribute('src')!==newSrc)thumb.src=newSrc;
        const entry=words(i);
        const label=entry.title||(local?'本机照片 '+(i+1):slots[i].label);
        thumbs[n].title=label;thumbs[n].setAttribute('aria-label','查看'+label);
        changed=changed||!!local||!!entry.title||!!entry.note;
      });
      $('albumPlay').querySelector('span').textContent=changed?'播放我的照片':'翻阅纪念册';
      $('albumPlay').dataset.local=changed?'yes':'no';
    }
    function select(n) {
      if(!active)return;
      cursor=(n+8)%8;const rank=cursor,i=ids[rank],info=slots[i],job=++request;
      thumbs.forEach((b,j)=>b.setAttribute('aria-pressed',String(j===rank)));
      const local=custom(i),[headline,copy,kicker]=captions[rank];
      $('picNum').textContent=counter(rank+1)+'   /   08';
      const personal=words(i);
      $('picNote').textContent=personal.note||(local?'把这一刻，留给以后的我们。':copy);
      $('picKicker').textContent=local||personal.note||personal.title?'OUR MEMORIES':kicker;
      title.textContent=personal.title||(local?'我的第'+counter(rank+1)+'张回忆':headline);
      title.classList.toggle('long-note',title.textContent.length>=8);
      image.alt=personal.title||(local?'本机照片 '+(i+1):info.label);
      const preview=thumbs[rank].firstChild;
      if(preview.complete&&preview.naturalWidth)image.src=preview.src;
      else image.src=entry(i);
      image.getAnimations().forEach(x=>x.cancel());
      image.animate([{opacity:.55},{opacity:1}],{duration:225,easing:'ease-out'});
      load([entry(i),info.src,info.fallback]).then(full=>{
        if(!active||request!==job)return;
        if(full)image.src=full.src;
        else $('picNote').textContent='照片暂时没有读到，可以再选一次。';
      });
    }
    function zoom(value){
      host.classList.toggle('magnify',value);
      $('zoomPhoto').lastElementChild.textContent=value?'回到相簿':'放大欣赏';
      $('zoomPhoto').setAttribute('aria-pressed',String(value));
      $('photoFocus').setAttribute('aria-label',value?'缩小照片':'放大照片');
    }
    function stopShow(){
      if(stopBook){stopBook();return}
      showing=false;handle++;clearTimeout(timer);
      host.classList.remove('screening','local-roll');
      clip.onended=clip.onerror=clip.onplaying=null;
      if(clip.hasAttribute('src')){clip.pause();clip.removeAttribute('src');clip.load();}
      $('movieBack').hidden=true;
      if(active)$('albumPlay').focus({preventScroll:true,focusVisible:false});
    }
    turn.onclick=()=>{
      if(!active||showing||!window.EstateBook)return;
      showing=true;turn.disabled=true;
      turn.querySelector('span').textContent='装订中…';
      stopBook=window.EstateBook({
        host,selected:cursor,
        about(n){
          const i=ids[n];
          return {id:i,photo:custom(i),caption:captions[n],words:words(i)};
        },
        quit(){
          stopBook=null;showing=false;turn.disabled=false;
          turn.querySelector('span').textContent='亲手翻页';
          if(active)turn.focus({preventScroll:true,focusVisible:false});
        },
        problem(){if(active)$('picNote').textContent='这次没能翻开纸质相册，你还可以点左下方的播放按钮。'}
      });
    };
    function play(){
      if(showing||!active)return;
      const token=++handle;
      showing=true;$('movieBack').hidden=false;
      function slides(){
        if(!active||handle!==token)return;
        host.classList.add('local-roll');$('movieBack').focus({preventScroll:true});
        const start=cursor;let step=0;
        function slide(){
          if(!active||handle!==token)return;
          if(step===8){stopShow();return}
          select(start+step++);timer=setTimeout(slide,3240);
        }
        slide();
      }
      if($('albumPlay').dataset.local==='yes'||!films.has('album')){slides();return}
      let failed=false;
      const fallback=()=>{
        if(failed||handle!==token||!active)return;
        failed=true;clearTimeout(timer);
        clip.onerror=clip.onplaying=clip.onended=null;
        clip.pause();clip.removeAttribute('src');clip.load();
        host.classList.remove('screening');slides();
      };
      clip.onplaying=()=>{
        if(handle!==token||!active)return;
        clearTimeout(timer);host.classList.add('screening');$('movieBack').focus({preventScroll:true});
      };
      timer=setTimeout(fallback,3200);
      clip.onended=()=>{if(token===handle)stopShow()};
      clip.onerror=fallback;clip.src=window.EstateReel.source('album');clip.play().catch(fallback);
    }
    function open(i){
      if(state.phase!=='hall'||!ids.includes(i))return;
      if(!active){
        last=document.activeElement;active=true;host.inert=false;
        frame.classList.add('modal-open');host.classList.add('on');
        document.getElementById('upload').classList.remove('on');
        stopFire();refresh();zoom(false);
        $('viewerClose').focus({preventScroll:true,focusVisible:false});
      }
      select(ids.indexOf(i));
    }
    function close(){
      if(!active)return;
      active=false;request++;stopShow();zoom(false);
      frame.classList.remove('modal-open');host.classList.remove('on');host.inert=true;
      const origin=last;last=null;
      if(state.phase==='hall'){
        queueMicrotask(()=>{if(!active&&!frame.matches('.wish-open,.letter-open,.room-open,.modal-open')&&state.phase==='hall'){
          resumeFire();origin?.focus({preventScroll:true,focusVisible:false});
        }});
      }
    }
    function step(dir){if(!showing)select(cursor+dir)}
    $('prevPic').onclick=()=>step(-1);$('nextPic').onclick=()=>step(1);
    $('albumPlay').onclick=play;$('movieBack').onclick=stopShow;
    const flipZoom=()=>{if(!showing)zoom(!host.classList.contains('magnify'))};
    $('zoomPhoto').onclick=flipZoom;
    let down=null,suppress=false;
    const view=$('photoFocus');
    view.onpointerdown=e=>{
      down=[e.clientX,e.clientY];suppress=false;
      view.setPointerCapture(e.pointerId);
    };
    view.onpointerup=e=>{
      if(!down)return;
      const dx=e.clientX-down[0],dy=e.clientY-down[1];down=null;
      if(Math.abs(dx)>Math.max(28,frame.clientWidth*.036)&&Math.abs(dx)>Math.abs(dy)*1.5){
        suppress=true;step(dx<0?1:-1);
      }
    };
    view.onpointercancel=()=>{down=null;suppress=false};
    view.onclick=e=>{if(!suppress||e.detail===0)flipZoom();suppress=false};
    window.addEventListener('keydown',e=>{
      if(!active||e.defaultPrevented||e.metaKey||e.ctrlKey||e.altKey||e.isComposing)return;
      if(e.key==='Escape'){
        e.preventDefault();
        if(showing)stopShow();else if(host.classList.contains('magnify'))zoom(false);else close();
      }else if(!showing&&['ArrowLeft','ArrowRight','Home','End'].includes(e.key)){
        e.preventDefault();if(e.key==='Home')select(0);else if(e.key==='End')select(7);else step(e.key==='ArrowRight'?1:-1);
      }else if(!showing&&e.key.toLowerCase()==='f'){e.preventDefault();flipZoom()}
      else if(e.key==='Tab'){
        const all=[...host.querySelectorAll('button:not([hidden])')].filter(o=>o.getClientRects().length&&getComputedStyle(o).visibility!=='hidden');
        const i=all.indexOf(document.activeElement);
        if(i<0||(!e.shiftKey&&i===all.length-1)||(e.shiftKey&&i===0)){
          e.preventDefault();all[e.shiftKey?all.length-1:0]?.focus({preventScroll:true});
        }
      }
    });
    host.inert=true;
    return {open,close};
  };
})();
