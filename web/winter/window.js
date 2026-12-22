/* The library window. Each group of pen strokes can be removed as a whole,
   including a motif. Replays use physical pixel distances and the visitor's
   speed, with long rests removed, and travel with a self-contained HTML card. */
(() => {
  'use strict';
  function download(name,blob) {
    const a=document.createElement('a');a.download=name;
    const url=URL.createObjectURL(blob);a.href=url;
    document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),40000);
  }
  function letter(stock,lines){
    const assets=JSON.stringify({stock,lines}).replaceAll('<','\\u003c');
    return `<!doctype html><html lang="zh-CN"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="color-scheme" content="dark"><title>雾窗手笺 · 写给你</title>
    <style>
    *{box-sizing:border-box}body{margin:0;background:#061322;display:grid;place-items:center;min-height:100dvh;color:#ffefc9}
    main{position:relative;width:min(100vw,177.7777778dvh);aspect-ratio:16/9;isolation:isolate;overflow:hidden;container-type:inline-size}
    #painting,#painting>*{position:absolute;inset:0;width:100%;height:100%;display:block;touch-action:manipulation;user-select:none;pointer-events:none}
    main p{position:absolute;width:60%;left:20%;top:78.4%;height:8.4%;margin:0;display:grid;place-items:center;letter-spacing:.135em;text-align:center;white-space:nowrap;font:500 1.58cqw/1.1 'Kaiti SC','STKaiti','KaiTi','Songti SC','SimSun',serif;color:#ffebbe;text-shadow:0 .09em .43em #1d1006}
    button{position:absolute;bottom:2.9%;left:50%;transform:translateX(-50%);border:1px solid #ffd68ca9;background:#152f2de8;border-radius:.32em;font:500 1.23cqw/1.47 'Songti SC','SimSun',serif;letter-spacing:.13em;color:#ffedc5;padding:.52em 1.56em;cursor:pointer}
    button:hover{background:#622333}button[hidden]{display:none}
    @container(max-width:850px){main p{font-size:2cqw;letter-spacing:.03em}button{font-size:1.88cqw}}
    </style>
    <main><div id="painting"></div><p id="quote">给你留了一杯热可可。</p><button id="again" hidden>再写一遍</button></main>
    <script>
    (async()=>{
      const note=${assets},again=document.getElementById('again'),quote=document.getElementById('quote');
      const view=await (${window.WinterGlass.toString()})(document.getElementById('painting'),note.stock,new AbortController().signal);
      const play=()=>{
        again.hidden=true;quote.textContent='给你留了一杯热可可。';
        view.show(note.lines,.54,()=>{
          quote.textContent='好好吃饭，好好睡觉，好好爱自己。';again.hidden=false;
        });
      };
      again.addEventListener('click',play);play();
    })();
    <\/script></html>`;
  }
  let ticket;
  function stock(){
    if(window.DECEMBER_WINDOW)return Promise.resolve(window.DECEMBER_WINDOW);
    if(!ticket)ticket=new Promise((ok,fail)=>{
      const tag=document.createElement('script');tag.src='./winter/window-stock.js';
      tag.onload=()=>window.DECEMBER_WINDOW?ok(window.DECEMBER_WINDOW):fail(Error('empty glass'));
      tag.onerror=()=>{ticket=null;tag.remove();fail(Error('glass file'))};
      document.head.append(tag);
    });
    return ticket;
  }
  // With SVG path lengths the stylus keeps a natural velocity around bends.
  const strokes={
    heart:['M958 684 C869 579 645 452 668 313 C690 163 875 155 958 288 C1047 146 1230 170 1252 307 C1279 474 1072 563 944 690'],
    tree:['M964 243 Q881 344 796 391 L885 388 Q802 477 722 534 L849 522 Q751 612 653 673 Q953 646 1274 679 Q1172 583 1077 526 L1206 541 Q1122 455 1033 386 L1120 392 Q1042 334 965 244','M954 660 L952 739 L1000 741 L995 666','M963 93 L979 140 L1035 146 L994 180 L1008 232 L962 204 L914 228 L930 177 L890 141 L945 139 Z','M829 471 Q948 540 1096 460','M772 577 Q975 682 1158 553'],
    year:['M502 361 C516 228 695 222 684 336 Q681 383 573 493 L490 596 Q570 585 690 577',
     'M850 247 C732 248 701 597 811 594 C960 592 965 241 854 246',
     'M994 341 C995 220 1190 193 1167 322 Q1158 401 979 577 Q1072 563 1180 563',
     'M1224 248 Q1348 242 1440 228 Q1312 405 1289 560','M544 706 Q888 614 1412 663']
  };
  function sample(name){
    return strokes[name].map((v,k)=>{
      const path=document.createElementNS('http://www.w3.org/2000/svg','path');path.setAttribute('d',v);
      const l=path.getTotalLength(),n=Math.ceil(l/3.05);
      return Array.from({length:n+1},(_,i)=>{
        const t=i/n,f=t-.061*Math.sin(t*2*Math.PI),p=path.getPointAtLength(f*l);
        const size=(name==='heart'?29:name==='tree'?(k>1?12:19):24.6)*(.953+.082*Math.cos(21.3*t)+.06*Math.sin(13*t));
        return [p.x,p.y,size,t*l/755];
      });
    });
  }
  function chronicle(strokes){
    let shift=0;
    return strokes.map(line=>{
      const ff=line.map(([x,y,r,t])=>[x,y,r,t+shift].map(q=>Math.round(q*100)/100));
      shift=ff.at(-1)[3]+.246;return ff;
    });
  }
  window.EstateWindow=function windowNook(api){
    const {overlay,frame}=api;
    const node=document.createElement('section');
    node.id='glassRoom';node.hidden=true;node.tabIndex=-1;
    node.setAttribute('role','dialog');node.setAttribute('aria-modal','true');
    node.setAttribute('aria-label','雾窗手笺');
    node.innerHTML=`<div class="mist-playfield"></div>
      <div id="fogWrite" aria-label="在玻璃上写字或画画。也可以点下方的图案。"></div>
      <button id="fogExit" type="button">回大厅</button>
      <p id="fogHint" role="status"></p>
      <div class="mist-tools" aria-label="窗边工具">
        <button id="fogView" title="换窗景，保留笔迹">换窗景</button>
        <button id="fogDesign" aria-controls="fogSamples" aria-expanded="false">图案</button>
        <button id="fogUndo" title="撤回一笔">撤回</button>
        <button id="fogClear" title="让玻璃重新起雾">重写</button>
        <button id="fogPlay" title="看笔迹重现">回放</button>
        <button id="fogSave" aria-controls="fogKeeps" aria-expanded="false">珍藏</button>
      </div>
      <div class="mist-pop" id="fogSamples" hidden>
        <button data-trace="heart"><svg viewBox="0 0 32 24"><path d="M16 21C-14 3 12-3 16 8C22-4 44 5 16 21Z"/></svg>一颗心</button>
        <button data-trace="tree"><svg viewBox="0 0 32 24"><path d="M16 2L9 10H12L6 15H10L4 20H28L22 15H26L20 10H23Z M16 20V23"/></svg>圣诞树</button>
        <button data-trace="year"><svg viewBox="0 0 36 24"><path d="M2 7Q5-1 8 6Q9 9 2 17H8 M13 4C8 3 8 18 13 17C17 17 18 3 13 4 M19 7Q22-1 25 6Q26 9 19 17H25 M28 4H35L30 17 M4 22Q20 19 32 21"/></svg>新一年</button>
      </div>
      <div class="mist-pop" id="fogKeeps" hidden>
        <button id="fogPrint">保存窗景<small>1920 × 1080 图片</small></button>
        <button id="fogSend">会写字的贺卡<small>独立 HTML 文件</small></button>
        <button id="fogMovie" hidden>剪成短片<small>15 秒 · 有声 MP4</small></button>
      </div>
      <form id="fogStudio" hidden aria-labelledby="nookTitle">
        <div class="pane-editor">
          <div class="mist-label">A WINTER WISH &nbsp; · &nbsp; 2027</div>
          <h2 id="nookTitle">烟花升起时，想对谁说什么？</h2>
          <input id="fogDedication" aria-label="写在片尾的祝福，最多二十八字" autocomplete="off" maxlength="28" placeholder="写一句片尾祝福，最多 28 字">
          <small id="fogTime">雾窗笔迹与新年烟花 · 《圣诞星》 · 1080p 60 帧</small>
          <progress id="fogProgress" value="0" max="900" hidden></progress>
          <div class="pane-buttons"><button id="fogCancel" type="button">返回</button><button type="submit" id="fogMake">生成并下载</button></div>
        </div>
      </form>`;
    frame.append(node);
    const $=q=>node.querySelector(q),target=$('.mist-playfield'),writing=$('#fogWrite'),hint=$('#fogHint');
    const door=document.createElement('button');door.type='button';door.id='windowSeat';door.className='tiny-treasure';
    door.innerHTML='<span>在雾窗上写下心愿</span>';overlay.insertBefore(door,overlay.querySelector('#placedHotspot_0'));
    let serial=0,pen,chosen=0,scene,busy=false,playing=false,queue=[],mode=null,life=null,openHint=0,noticeTimer=0;
    const editor=$('#fogStudio'),dedication=$('#fogDedication'),make=$('#fogMake'),progress=$('#fogProgress'),info=$('#fogTime');
    let writingFilm=null;
    const slogan='愿你日有小暖，岁有小安，所遇皆善，所行皆顺。';
    const defaultInfo=info.textContent;
    function updatePrinting(active){
      progress.hidden=!active;make.disabled=active;dedication.disabled=active;
      $('#fogCancel').textContent=active?'取消生成':'返回';
      make.textContent=active?'正在剪片':'生成并下载';
      if(active)$('#fogCancel').focus({preventScroll:true});
    }
    function leaveStudio(){
      writingFilm?.abort();writingFilm=null;editor.hidden=true;
      updatePrinting(false);$('.mist-tools').inert=false;$('#fogExit').inert=false;
      if(!node.hidden)$('#fogSave').focus({preventScroll:true});
    }
    $('#fogMovie').onclick=()=>{
      if(!queue.length||!pen)return;
      closePop();pen.cancel();editor.hidden=false;$('.mist-tools').inert=true;$('#fogExit').inert=true;
      if(!dedication.value)dedication.value=document.getElementById('personalWish')?.value?.trim()||slogan;
      info.textContent=defaultInfo;progress.value=0;updatePrinting(false);
      dedication.focus({preventScroll:true});dedication.select();
    };
    $('#fogCancel').onclick=leaveStudio;
    editor.addEventListener('submit',async e=>{
      e.preventDefault();
      if(writingFilm||!queue.length||!pen||editor.hidden)return;
      const active=writingFilm=new AbortController();
      updatePrinting(true);info.textContent='正在准备本地画面和音乐…';
      let repair=false;
      try{
        const file=await window.EstateWindowMovie.compile({stock:scene,tape:chronicle(queue.flat()),
          personal:dedication.value.trim()||slogan,signal:active.signal,update(f,again){
            if(active.signal.aborted)return;
            if(again)repair=true;
            progress.value=Math.round(f*900);
            info.textContent=(repair?'切换到软件编码  ·  ':'')+progress.value+' / 900 帧  ·  '+(f<1?'请保持页面打开':'正在合并音乐');
          }});
        if(active.signal.aborted)return;
        download('圣诞庄园_雾窗手笺.mp4',file);leaveStudio();message('十五秒的心愿已经写进短片。',4000);
      }catch(err){
        if(active.signal.aborted)return;
        writingFilm=null;updatePrinting(false);
        info.textContent='这次生成没有完成。可以重试，或返回保存图片和手笺。';
        console.info('Movie export stopped',String(err).slice(0,128));
      }
    });
    const available=()=>api.state.phase==='hall'&&frame.matches('.hall-mode:not(.modal-open,.letter-open,.wish-open,.room-open,.in-globe,.printing)');
    function closePop(){
      for(const b of node.querySelectorAll('[aria-controls]')){
        const panel=$('#'+b.getAttribute('aria-controls'));
        if(panel.contains(document.activeElement))b.focus({preventScroll:true});
        b.setAttribute('aria-expanded','false');panel.hidden=true;
      }
    }
    function sync(){
      for(const k of ['#fogUndo','#fogClear','#fogSend','#fogPlay','#fogMovie'])$(k).disabled=!queue.length||busy;
      $('#fogPlay').textContent=playing?'写完':'回放';
      $('#fogPlay').setAttribute('aria-pressed',String(playing));
      for(const k of ['#fogDesign','#fogView','#fogSave'])$(k).disabled=busy;
      node.dataset.pieces=String(queue.length);node.dataset.view=String(chosen);
    }
    function message(msg='',ms=2400){
      clearTimeout(noticeTimer);
      if(!msg)msg=!queue.length?'用手指或鼠标，在雾气里写几个字吧。':'愿你日有小暖，岁有小安。';
      hint.textContent=msg;
      if(ms)noticeTimer=setTimeout(()=>message('',0),ms);
    }
    async function prepare(no,first) {
      if(busy)return;
      const id=++serial;
      const controller=new AbortController(),layer=document.createElement('div');
      layer.className='mist-stage';busy=true;sync();closePop();
      let data,engine,picture;
      try{
        data=await stock();
        if(id!==serial)return;
        picture={...data.scenes[no],frame:data.frame,candles:data.candles,lamps:data.lamps,tea:data.tea};
        engine=await window.WinterGlass(layer,picture,controller.signal,v=>{
          if(id===serial&&!node.hidden){playing=v;sync()}
        });
      }catch(_){
        controller.abort();
        if(id===serial){busy=false;sync();
          if(first)api.say('窗边的布景没有读到，请重新打开试试。',3000);
          else message('这扇窗暂时打不开，笔迹还在。');
        }
        return;
      }
      if(id!==serial||(first&&!available())||(!first&&node.hidden)){
        controller.abort();if(id===serial){busy=false;sync()}return;
      }
      scene=picture;chosen=no;
      life?.abort();life=controller;pen=engine;playing=false;
      target.replaceChildren(layer);pen.repaint(queue.flat());busy=false;
      if(first){
        window.EstateWindowMovie?.canUse().then(has=>{$('#fogMovie').hidden=!has});
        clearTimeout(openHint);api.say('');api.stopHearthAnimation();
        frame.classList.add('room-open');node.hidden=false;node.focus({preventScroll:true});
        message('',0);
      }else message('窗外是'+data.scenes[no].title+'。');
      sync();
    }
    function open(){if(available()&&node.hidden)prepare(chosen,true)}
    function finish(){
      if(mode){
        const line=mode.line,id=mode.id;
        mode=null;
        if(writing.hasPointerCapture(id))writing.releasePointerCapture(id);
        if(line.length){queue.push([line]);message('',0);sync()}
      }
    }
    function close(resume=true){
      if(!editor.hidden)leaveStudio();
      serial++;busy=false;finish();clearTimeout(openHint);clearTimeout(noticeTimer);closePop();
      life?.abort();life=null;pen=null;scene=null;playing=false;
      if(node.hidden)return;
      node.hidden=true;target.replaceChildren();frame.classList.remove('room-open');
      if(resume&&api.state.phase==='hall'){
        api.startHearthAnimation();door.focus({preventScroll:true,focusVisible:false});
      }
    }
    function pt(ev){
      const box=node.getBoundingClientRect();
      let x=Math.max(183,Math.min(1737,(ev.clientX-box.left)*1920/box.width));
      let y=Math.max(57,Math.min(828,(ev.clientY-box.top)*1080/box.height));
      const last=mode.line.at(-1);
      const dt=last?Math.max(.001,Math.min(.125,(ev.timeStamp-mode.time)*.001)):0;
      const distance=last?Math.hypot(x-last[0],y-last[1]):0;
      if(last&&distance<1.084)return;
      const r=ev.pointerType==='pen'?Math.max(7,ev.pressure*24+7):
            ev.pointerType==='touch'?28.2:18.9;
      const radius=last ? .76*last[2]+.24*r*(1.094-.269*Math.min(1,distance/(dt*1154))) : r;
      const p=[x,y,radius,last?last[3]+Math.max(dt,distance/2960):0];
      mode.line.push(p);mode.time=ev.timeStamp;
      if(last)pen.segment(last,p,true);else pen.dab(x,y,radius);
    }
    function present(group){
      finish();closePop();pen.cancel();
      queue.push(group);pen.show(chronicle(queue.flat()));sync();
    }
    writing.addEventListener('pointerdown',e=>{
      if(!pen||mode||busy||e.button!==0)return;
      if(node.querySelector('.mist-pop:not([hidden])')){closePop();return}
      pen.cancel();e.preventDefault();writing.setPointerCapture(e.pointerId);
      mode={id:e.pointerId,time:e.timeStamp,line:[]};pt(e);
    });
    writing.addEventListener('pointermove',ev=>{
      if(!mode||ev.pointerId!==mode.id)return;
      const coalesced=ev.getCoalescedEvents?.();
      for(const e of (coalesced?.length?coalesced:[ev]))pt(e);
    });
    for(const ev of ['pointerup','pointercancel','lostpointercapture'])writing.addEventListener(ev,e=>{
      if(!mode||e.pointerId!==mode.id)return;
      if(ev==='pointerup'&&e.pointerType!=='pen')pt(e);
      finish();
    });
    for(const control of node.querySelectorAll('[aria-controls]'))control.onclick=()=>{
      const menu=$('#'+control.getAttribute('aria-controls'));
      const wanted=menu.hidden;
      pen.cancel();finish();closePop();
      if(wanted){menu.hidden=false;control.setAttribute('aria-expanded','true')}
    };
    for(const button of node.querySelectorAll('[data-trace]'))button.onclick=()=>{
      present(sample(button.dataset.trace));message('你的笔迹，也能做成会写字的贺卡。');
    };
    $('#fogView').onclick=()=>{finish();pen.cancel();prepare((chosen+1)%window.DECEMBER_WINDOW.scenes.length,false)};
    $('#fogExit').onclick=()=>close();
    $('#fogPlay').onclick=()=>{closePop();finish();if(playing)pen.cancel();else pen.show(chronicle(queue.flat()))};
    $('#fogUndo').onclick=()=>{
      closePop();finish();pen.cancel(false);queue.pop();pen.repaint(queue.flat());message('',0);sync();
    };
    $('#fogClear').onclick=()=>{
      closePop();finish();pen.cancel(false);queue=[];pen.breathe();message('又起雾了。这一次，想写给谁呢？');sync();
    };
    $('#fogPrint').onclick=()=>{
      pen.cancel();closePop();const image=pen.output(),name='雾窗手笺·'+scene.title+'.png';
      image.toBlob(b=>{
        if(b)download(name,b);
        image.width=image.height=1;
      },'image/png');
    };
    $('#fogSend').onclick=()=>{
      pen.cancel();closePop();
      const html=letter(scene,chronicle(queue.flat()));
      download('雾窗手笺·写给你.html',new Blob([html],{type:'text/html;charset=utf-8'}));
      message('贺卡里有这扇窗，和你写下的每一笔。');
    };
    document.addEventListener('keydown',e=>{
      if(node.hidden||e.defaultPrevented||e.isComposing)return;
      if(e.key==='Escape'){
        e.preventDefault();
        if(!editor.hidden){leaveStudio();return}
        const opened=node.querySelector('[aria-expanded=true]');
        if(opened){closePop();opened.focus();return}
        close();
      }else if(e.key==='Tab'){
        const all=[...(editor.hidden?node:editor).querySelectorAll('button:not(:disabled),input:not(:disabled)')].filter(o=>o.getClientRects().length);
        const index=all.indexOf(document.activeElement);
        if(index<0||(!e.shiftKey&&index===all.length-1)||(e.shiftKey&&index===0)){
          e.preventDefault();all.at(e.shiftKey?-1:0)?.focus();
        }
      }else if(editor.hidden&&e.key.toLowerCase()==='z'&&(e.ctrlKey||e.metaKey)){
        e.preventDefault();$('#fogUndo').click();
      }
    });
    door.onclick=open;
    return {open,reset(){close(false);queue=[];chosen=0;dedication.value=''},
      welcome(){
        clearTimeout(openHint);
        openHint=setTimeout(()=>{
          if(available()&&!document.querySelector('#hint.show'))
            api.say('右边的窗起雾了，去写几个字吧。',4250);
        },14400);
      }};
  };
})();

