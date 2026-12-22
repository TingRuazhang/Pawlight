/* Night tour.  A room has one lifetime, one animation clock, and a decoded
   background beneath every film. Closing a room aborts all its callbacks. */
(() => {
  'use strict';
  const base='./winter/';
  const {icon,sounds}=window.EstateTools;
  const tour=[
    ['yard',   '雪人庭院','冬夜的第一场雪','堆雪人，给它挑一顶帽子','FROST GARDEN'],
    ['kitchen','姜饼厨房','给饼干盖一场雪','挤糖霜，点亮一座小屋','GINGERBREAD'],
    ['bells',  '星愿钟楼','把想念敲成一首歌','演奏并录下自己的旋律','THE BELFRY'],
    ['station','圣诞邮车','开往明天的列车','拉响汽笛，送出礼物','NIGHT EXPRESS'],
    ['lake',   '极光湖畔','把夜空连成一幅画','连起星星，看流星划过','MIRRORMERE']
  ].map(([key,title,poem,game,en],i)=>({key,title,poem,game,en,i}));
  const index=Object.fromEntries(tour.map(row=>[row.key,row]));
  index.gala={key:'gala',title:'星灯集市',en:'CHRISTMAS FAIR',i:5};
  index.palace={key:'palace',title:'冬夜花园',en:'ILLUMINATIONS',i:6};
  index.upstairs={key:'upstairs',title:'二楼回忆画廊',poem:'沿着楼梯上去，看看树上的八段回忆',game:'自由查看照片、信件与星空窗',en:'UPPER GALLERY',i:7};
  const num=n=>String(n+1).padStart(2,'0');
  const media=new Set(window.WINTER_FILMS||[]);
  const $=q=>document.querySelector(q);
  const el=(tag,cls='',str='')=>{const x=document.createElement(tag);x.className=cls;x.textContent=str;return x};
  const fit=(o,x,y,w,h)=>{
    Object.assign(o.style,{left:x/19.2+'%',top:y/10.8+'%',width:w/19.2+'%',height:h/10.8+'%'});
    return o;
  };
  function button(cls,text,click,symbol,aria){
    const b=el('button',cls);b.type='button';
    if(symbol)b.innerHTML=icon(symbol);
    if(text)b.append(el('span','',text));
    if(aria){b.setAttribute('aria-label',aria);b.title=aria;}
    b.addEventListener('click',click);return b;
  }
  const bank=new Map();
  function get(file) {
    if(bank.has(file)){const item=bank.get(file);bank.delete(file);bank.set(file,item);return item;}
    const task=new Promise((yes,no)=>{
      const im=new Image();im.decoding='async';
      im.onload=async()=>{try{await im.decode()}catch(_){}yes(im)};
      im.onerror=()=>{bank.delete(file);no(Error('画面读取失败 '+file))};
      im.src=base+file;
    });
    if(bank.size>=10)bank.delete(bank.keys().next().value);
    bank.set(file,task);return task;
  }
  function newBook(){
    return {yard:0,kitchen:0,ink:new Set(),bells:new Set(),record:[],tune:0,stars:new Set(),pattern:0,trips:0,
      rides:new Set(),lanterns:0,lamps:new Set(),hue:0};
  }
  window.PawlightRooms=api=>{
    const f=api.frame,audio=sounds(api),select=q=>r.querySelector(q);
    let book=newBook(),current=null,seq=0,pending=0,mode='',firstPerson=false;
    const nav=el('nav','journey');nav.id='journey';nav.setAttribute('aria-label','圣诞庄园夜游');
    const door=button('map-invite','夜游地图',()=>open('map'),'map');door.id='estateMap';
    const count=el('em');door.append(count);nav.append(door);
    tour.forEach(st=>{
      const b=button('quick-stop','',()=>open(st.key),st.key,st.title+' · '+st.game);
      b.id='room-'+st.key+'-entry';b.dataset.tip=st.title;b.dataset.to=st.key;nav.append(b);
    });
    const upstairsQuick=button('quick-stop','',()=>open('upstairs'),'album','二楼回忆画廊');
    upstairsQuick.id='room-upstairs-entry';upstairsQuick.dataset.tip='二楼回忆画廊';upstairsQuick.dataset.to='upstairs';nav.append(upstairsQuick);
    $('#brand').after(nav);
    const r=el('section');r.id='roomPortal';r.hidden=true;r.tabIndex=-1;
    r.setAttribute('aria-label','庄园夜游');r.setAttribute('role','dialog');r.setAttribute('aria-modal','true');
    r.innerHTML=`
      <div class="tour-stage"></div>
      <canvas class="weather-layer" width="1440" height="810"></canvas>
      <div class="tour-shade"></div>
      <div class="room-hits"></div>
      <div class="tour-title"><div class="tour-sigil"></div><div><small></small><h2></h2></div></div>
      <div class="tour-tools"></div>
      <div class="tour-tray">
        <div class="tour-message"><span class="tour-index"></span><span class="tour-caption" role="status"></span></div>
        <div class="tour-actions"></div>
      </div>
      <div class="map-spread"></div>
      <div class="ink-flash" aria-live="polite"></div>`;
    f.append(r);
    const stage=select('.tour-stage'),hits=select('.room-hits'),actions=select('.tour-actions'),caption=select('.tour-caption'),
      label=select('.tour-index'),tools=select('.tour-tools'),chart=select('.map-spread'),flash=select('.ink-flash'),
      weather=window.EstateSky.atmosphere(select('.weather-layer'));
    let flashClock=0;
    function notice(msg,symbol='spark',ms=2550){
      clearTimeout(flashClock);flash.innerHTML=icon(symbol);flash.append(el('span','',msg));
      flash.classList.add('visible');flashClock=setTimeout(()=>flash.classList.remove('visible'),ms);
    }
    function sync(){
      count.textContent=book.ink.size+' / 5';
      for(const b of nav.querySelectorAll('[data-to]'))b.classList.toggle('has-ink',book.ink.has(b.dataset.to));
      door.title='夜游地图 · 已收集 '+book.ink.size+' 枚纪念邮戳';
      api.state.yardComplete=book.ink.has('yard');api.state.kitchenComplete=book.ink.has('kitchen');
    }
    function fpLabel(text){const node=document.getElementById('fpLocation');if(node)node.textContent=text;}
    function stamp(key){
      if(book.ink.has(key))return;
      book.ink.add(key);sync();audio.sparkle();
      notice(book.ink.size===5?'五枚邮戳集齐了，可以把它们印在明信片上':'收到一枚「'+index[key].title+'」邮戳',key,3200);
    }
    function dispose(){
      seq++;
      current?.cancel();current=null;
      flash.classList.remove('visible');clearTimeout(flashClock);audio.stop();
      hits.replaceChildren();actions.replaceChildren();tools.replaceChildren();chart.replaceChildren();
      label.textContent=caption.textContent='';stage.replaceChildren();weather.enter('');
      r.removeAttribute('aria-busy');r.className='';
    }
    function leave(resume=true){
      pending++;
      r.removeAttribute('aria-busy');
      if(!mode)return;
      dispose();mode='';f.classList.remove('room-open');r.hidden=true;
      if(firstPerson)fpLabel('大厅');
      sync();
      if(resume&&api.state.phase==='hall'){
        api.startHearthAnimation();door.focus({preventScroll:true,focusVisible:false});
      }
    }
    function card(key){
      window.EstatePrint?.show({key,tour,ink:new Set(book.ink),yard:book.yard,kitchen:book.kitchen});
    }
    function drawMap(){
      r.className='is-map';
      chart.innerHTML=`<div class="atlas-border"></div>
        <div class="atlas-head"><div class="atlas-tiny"><i></i>THE CHRISTMAS ESTATE<i></i></div>
        <h2>雪夜漫游</h2><p>从任意一站出发，收集属于你的五枚圣诞邮戳。</p></div>
        <div class="atlas-track"></div>
        <div class="atlas-foot"><div class="atlas-total"><b>${book.ink.size}</b> / 5 <span>纪念邮戳</span></div>
        <div class="atlas-links"></div></div>`;
      for(const row of tour){
        const {key,title,en,i,game}=row,done=book.ink.has(key);
        const b=button('atlas-door'+(done?' visited':''),'',()=>open(key));
        b.id='route-'+key;
        b.innerHTML=`<div class="atlas-window"><img alt="" src="${base}art/${key}.webp">
          <div class="atlas-cameo">${icon(key)}</div></div>
          <div class="atlas-label"><small>${num(i)} &nbsp; / &nbsp; ${en}</small><strong>${title}</strong><span>${game}</span></div>
          <em>${done?icon('check')+'已盖章':icon('next')+'前往'}</em>`;
        select('.atlas-track').append(b);
      }
      const links=select('.atlas-links');
      const p=button('tour-key','制作明信片',()=>card('manor'),'post');p.id='mapPrint';
      const w=button('tour-key chosen','去看烟花',()=>api.openWishScene(),'spark');w.id='mapFireworks';
      const g=button('tour-key atlas-fair','星灯集市',()=>open('gala'),'gala');g.id='route-gala';
      const palms=button('tour-key atlas-palace','亮灯花园',()=>open('palace'),'palace');palms.id='route-palace';
      const upper=button('tour-key atlas-upper','上二楼',()=>open('upstairs'),'album');upper.id='route-upstairs';
      const extra=el('div','atlas-extras');
      extra.append(upper);
      extra.append(palms);
      if(window.EstateWindow){
        const frosty=button('tour-key','雾窗手笺',()=>{leave();api.openWindow()},'lake');
        frosty.id='route-window';extra.append(frosty);
      }
      chart.append(extra);
      const orb=button('tour-key','收藏这场雪',()=>api.keepsake.open(),'globe');orb.id='mapGlobe';
      if(api.keepsake)links.append(orb);
      links.append(p,w);tools.append(g,button('tour-return','回大厅',()=>leave(),'hall'));
    }
    function makeContext(row,token) {
      const liv=new AbortController(),time=new Set(),tick=new Set();
      let running=0,plate=null,revision=0,film=null,ending=null,point=null,previousFilm=null;
      const alive=()=>token===seq;
      const later=(fn,ms)=>{const t=setTimeout(()=>{time.delete(t);if(alive())fn()},ms);time.add(t);return t};
      const off=t=>{clearTimeout(t);time.delete(t)};
      function release(v){
        if(!v)return;
        v.pause();v.removeAttribute('src');v.load();v.remove();
      }
      function hideFilm(hold=false){
        ending?.();ending=null;
        if(hold&&film&&film.style.visibility==='visible'){
          release(previousFilm);previousFilm=film;film.pause();
        }else{
          release(film);
          if(!hold){release(previousFilm);previousFilm=null}
        }
        film=null;
      }
      function cancel(){
        liv.abort();time.forEach(t=>clearTimeout(t));time.clear();cancelAnimationFrame(running);hideFilm();
      }
      function loop(stamp){
        if(!alive())return;
        const now=stamp/1000;
        for(const fn of tick)fn(now);
        weather.frame(now,film?.currentTime||0,point);
        running=requestAnimationFrame(loop);
      }
      async function display(name,instant=false) {
        const job=++revision;
        let img;
        try{img=await get(name+'.png')}
        catch(err){
          if(alive()){notice('这一页暂时没有打开，点地图可以重试。','map');console.warn(err.message);}
          return false;
        }
        if(!alive()||revision!==job)return false;
        const old=plate;
        if(old===img)return true;
        for(const anim of img.getAnimations())anim.cancel();
        plate=img;img.alt='';img.className='tour-plate';stage.prepend(img);
        if(old){
          if(instant)old.remove();
          else{old.animate([{opacity:1},{opacity:0}],{duration:285,easing:'ease-in-out',fill:'forwards'}).finished.then(()=>{if(plate!==old&&stage.contains(old))old.remove()}).catch(()=>{});}
        }
        return true;
      }
      function canvas(cls='tour-art'){
        const c=el('canvas',cls);c.width=1920;c.height=1080;stage.append(c);return c;
      }
      function movie(name,rect=[0,0,1920,1080],loop=false,hold=false){
        hideFilm(hold);
        if(!media.has(name))return Promise.resolve(false);
        const v=film=fit(el('video','tour-film'),...rect);
        v.muted=true;v.playsInline=true;v.loop=loop;v.disablePictureInPicture=true;
        v.style.visibility='hidden';stage.append(v);
        return new Promise(resolve=>{
          const events=new AbortController();
          const on=(key,fn)=>v.addEventListener(key,fn,{signal:events.signal,once:true});
          let settled=false,watch=0;
          function done(ok){
            if(settled)return;
            settled=true;events.abort();off(watch);
            if(!ok){v.pause();v.style.visibility='hidden'}
            resolve(ok);
          }
          on('error',()=>done(false));
          on('playing',()=>{
            if(alive()&&v===film){
              v.style.visibility='visible';off(watch);
              release(previousFilm);previousFilm=null;
              if(loop)done(true);
              else watch=later(()=>done(false),v.duration*1000+2800);
            }
          });
          on('ended',()=>done(true));
          ending=()=>done(false);watch=later(()=>done(false),3200);
          v.src=window.EstateReel.source(name);v.play().catch(()=>done(false));
        });
      }
      function pin(x,y,txt,fn,kind='spark',size=114){
        const b=button('tour-pin',txt,fn,kind,txt);
        fit(b,x-size/2,y-size/2,size,size);hits.append(b);return b;
      }
      function action(txt,fn,kind='',cls='',aria=''){
        const b=button('tour-key '+cls,txt,fn,kind,aria);actions.append(b);return b;
      }
      function info(txt,part=''){caption.textContent=txt;label.textContent=part;}
      function next(){
        const n=tour[row.i+1];
        const b=action(n?n.title:'烟花许愿',()=>n?open(n.key):api.openWishScene(),'next','tour-next',n?'下一站 · '+n.title:'去看烟花');
        b.dataset.next=n?.key||'wish';
      }
      function run(){weather.enter(row.key);running=requestAnimationFrame(loop);}
      function prep(file){get(file+'.png').catch(()=>{});}
      return {row,run,alive,cancel,tick,later,off,hits,stage,actions,signal:liv.signal,
        stamp:()=>stamp(row.key),audio,fx:weather,book,action,card,button,icon,info,pin,next,el,fit,display,canvas,prep,movie,
        hideFilm,open,globe:()=>api.keepsake?.open(true),hasFilm:key=>media.has(key),stack:fn=>{point=fn},notice,listen:(ev,fn)=>window.addEventListener(ev,fn,{signal:liv.signal}),
        event:(node,ev,fn)=>node.addEventListener(ev,fn,{signal:liv.signal})};
    }
    async function open(key){
      if(api.state.phase!=='hall'||f.matches('.modal-open,.letter-open,.wish-open')||(!index[key]&&key!=='map'))return;
      const previous=mode;
      const token=++pending;
      $('#upload').classList.remove('on');
      const row=index[key];
      const first=key==='yard'?'yard'+book.yard:key==='kitchen'?'kitchen'+book.kitchen:
        key==='bells'?'bells_full':key==='station'?'rail_station':key==='lake'?'mirrormere':key==='gala'?'gala_fair':key==='palace'?(book.lamps.size?'palace':'palace_dusk'):null;
      // Keep the outgoing view fully painted until the new poster has decoded.
      if(first){
        r.setAttribute('aria-busy','true');
        try{await get(first+'.png')}
        catch(_){
          if(token===pending){r.removeAttribute('aria-busy');if(previous)notice('这一站的图片没有读到，请重试。');else api.say('这一站的图片没有读到，请重试。',2500);}
          return;
        }
      }
      if(token!==pending||api.state.phase!=='hall'||f.matches('.modal-open,.letter-open,.wish-open,.printing'))return;
      dispose();mode=key;r.hidden=false;f.classList.add('room-open');api.stopHearthAnimation();api.say('');
      if(!row){drawMap();if(firstPerson)fpLabel('庄园地图');r.focus({preventScroll:true});return;}
      r.className='is-place at-'+key+(firstPerson?' first-person-room':'');
      if(firstPerson)fpLabel(row.title);
      select('.tour-sigil').innerHTML=icon(key);
      select('.tour-title small').textContent=(row.i>=5?'NOËL':num(row.i))+'   /   '+row.en;
      select('.tour-title h2').textContent=row.title;
      tools.append(button('tour-return','地图',()=>open('map'),'map'),button('tour-return','回大厅',()=>leave(),'hall'));
      const c=current=makeContext(row,seq);
      if(first) await c.display(first,true);
      if(!c.alive())return;
      c.run();r.focus({preventScroll:true});
      if(key==='upstairs'){
        c.info('二楼回忆画廊 · 你可以自由停留、看相册或读信','UPPER GALLERY');
        c.action('查看八张回忆',()=>api.openAlbum?.(0),'album');
        c.action('打开新年信',()=>api.openLetter?.(),'letter');
        c.action('回到楼梯口',()=>open('map'),'map');
        await c.movie('album',[0,0,1920,1080],true);
        c.stamp();
      }else try{await window.EstatePlay[key](c)}
      catch(err){if(c.alive()){console.error(err);notice('暂时打不开这个玩法，其他站仍可游览。','map');}}
    }
    window.addEventListener('keydown',e=>{
      if(e.defaultPrevented||f.matches('.printing,.in-globe')||e.ctrlKey||e.altKey||e.metaKey||e.isComposing)return;
      if(firstPerson&&api.state.phase==='hall'&&!mode&&/^[wasdqe]$/i.test(e.key)){
        e.preventDefault();
        const route={w:'yard',a:'kitchen',d:'station',s:'gala',q:'lake',e:'upstairs'}[e.key.toLowerCase()];
        if(route)open(route);
        return;
      }
      if(firstPerson&&api.state.phase==='hall'&&!mode&&e.key.toLowerCase()==='m'){
        e.preventDefault();open('map');return;
      }
      if(!mode)return;
      if(e.key==='Escape'){e.preventDefault();leave();}
      else if(e.key.toLowerCase()==='m'&&mode!=='map'){e.preventDefault();open('map');}
      else if(mode==='map'&&/^[1-8]$/.test(e.key)){e.preventDefault();open(e.key==='8'?'upstairs':e.key==='7'?'palace':e.key==='6'?'gala':tour[Number(e.key)-1].key);}
      else if(mode==='map'&&e.key==='8'&&window.EstateWindow){e.preventDefault();leave();api.openWindow()}
    });
    $('#printWish')?.addEventListener('click',()=>card('fireworks'));
    function enterHall(){
      if(!f.classList.contains('hall-mode'))return;
      sync();
      tour.forEach(row=>get('art/'+row.key+'.webp').catch(()=>{}));
    }
    function reset(){
      seq++;api.keepsake?.reset();leave(false);book=newBook();sync();window.EstatePrint?.reset();
    }
    function setFirstPerson(active){firstPerson=!!active;r.classList.toggle('first-person-room',firstPerson);}
    return {enterHall,open,leave,reset,setFirstPerson,notes:()=>book.record.slice()};
  };
})();

