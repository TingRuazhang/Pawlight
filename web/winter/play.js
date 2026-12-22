/* Five small experiences. The map, return and escape controls always remain live. */
(() => {
  'use strict';
  const resetUI=c=>{c.actions.replaceChildren();c.hits.replaceChildren()};
  const lines=[
    '愿今夜有灯等你回家。','愿你晚归的路上，总有热饭。','愿这一冬，想到的人也正好想起你。'
  ];
  function dress(c,now,vals,act){
    vals.forEach(([label,col],i)=>{
      const b=c.action(label,()=>act(i),'','fabric'+(i===now?' picked':''));b.style.setProperty('--swatch',col);
      b.setAttribute('aria-pressed',String(i===now));
    });
  }
  function yard(c){
    const {book,fx,audio}=c;
    let busy=false;
    const steps=['滚第一颗雪球','放上小雪球','装上胡萝卜','戴上帽子'];
    const notes=['提灯旁边有两颗雪球，从左边的大雪球开始。','我们给它安个脑袋吧。','还少一双会笑的眼睛和一根胡萝卜。','知更鸟也来了。挑一套过冬的衣服吧。'];
    const pts=[[668,843],[1312,875],[956,413],[961,253]];
    const choices=[['莓果红','#bd293c'],['黑礼帽','#1b2a42'],['冬青蓝','#66afce']];
    async function go(to){
      if(busy||book.yard===to)return;
      busy=true;const from=book.yard;
      resetUI(c);c.prep('yard'+to);
      if(to===from+1&&from<2){
        c.info(from?'小心，扶稳了……':'雪球越滚越圆了……','雪人庭院');
        fx.jet(...pts[from],78,'snow');
        audio.texture(913,1.34,.097);audio.texture(541,1.18,.047,.31);
        await c.movie('roll'+from,from?[634,18,918,1010]:[360,414,940,632]);
        if(!c.alive())return;
        fx.jet(935,from?613:922,49,'snow');
      }else if(to>=3){
        audio.sparkle(false);
        fx.burstAt(967,to===3?475:221);
        fx.jet(966,to===3?486:288,66,'snow');
      }
      if(await c.display('yard'+to,to<=2)){
        book.yard=to;if(to>=4)c.stamp();
      }
      if(!c.alive())return;
      c.hideFilm();busy=false;update();
    }
    function update(){
      resetUI(c);
      const n=book.yard;
      if(n<4){
        c.info(notes[n],(n+1)+' / 4');
        const step=()=>go(n+1);c.prep('yard'+(n+1));
        c.pin(...pts[n],steps[n],step,'snow',186);
        c.action(steps[n],step,'snow','chosen');
        if(n===3)dress(c,-1,choices,i=>go(i+4));
      }else{
        c.info(lines[n-4],'冬装');
        dress(c,n-4,choices,i=>go(i+4));
        const bird=c.pin(572,478,'听听知更鸟',()=>{
          audio.chime(5,.37);c.later(()=>audio.chime(7,.35),133);fx.burstAt(575,478);
          c.notice('吱啾。它说这顶帽子很衬你。','snow');
        },'spark',109);bird.classList.add('soft-pin');
        c.action('重新堆',()=>go(0),'return');
      }
      if(n>=4)c.next();
    }
    update();
  }
  function kitchen(c){
    const {book,audio,fx}=c;
    const toppings=[['圣诞红','#c02e37'],['莓果紫','#9d517c'],['薄荷青','#3bbbab']];
    const messages=['新鲜出炉。沿着屋顶，挤上一层雪白的糖霜。','选一盘糖果，给屋顶添点颜色。','轻点圆窗，叫醒住在里面的小人吧。','小屋亮灯了。尝一口热可可，等雪慢慢落。'];
    const labels=['挤上糖霜','粘上糖果','点亮窗灯'];
    const points=[[1014,374],[1155,943],[882,458]];
    let busy=false;
    async function ice(n){
      if(busy||n===book.kitchen)return;
      busy=true;
      const prev=book.kitchen;
      c.prep('kitchen'+n);
      if(n===1){fx.jet(918,138,165);audio.texture(4311,.814,.045);}
      if(n>=2&&n<5){fx.jet(953,152,55);audio.sparkle(false);}
      if(n>=5){fx.burstAt(877,480);fx.burstAt(1017,603);audio.sparkle(false);}
      if(n===1||n>=2&&prev===1){
        c.hits.replaceChildren();c.actions.replaceChildren();
        await new Promise(res=>c.later(res,n===1?334:225));
      }
      if(!c.alive())return;
      if(await c.display('kitchen'+n)){book.kitchen=n;if(n>=5)c.stamp()}
      if(c.alive()){busy=false;update()}
    }
    function update(){
      resetUI(c);
      const v=book.kitchen,p=v<2?v:v<5?2:3;
      c.info(messages[p],p===3?'暖香厨房':(p+1)+' / 3');
      if(p<3){
        const a=[1,2,v+3][p],change=()=>ice(a);c.prep('kitchen'+a);
        c.pin(...points[p],labels[p],change,['snow','spark','kitchen'][p],148);
        c.action(labels[p],change,['snow','spark','kitchen'][p],'chosen');
      }
      if(p>=1)dress(c,v<2?-1:(v-2)%3,toppings,i=>ice((p===3?5:2)+i));
      if(p>=2)c.action('撒糖粉',()=>{fx.jet(941,129,248);audio.texture(3850,.917,.07)},'snow');
      if(p===3){
        const mug=c.pin(1528,757,'暖暖手',()=>{audio.chime(4,.3);fx.burstAt(1517,672);c.notice('给你留的这一杯，多放了三颗棉花糖。','kitchen')},'spark',134);
        mug.classList.add('soft-pin');
        c.action('再烤一间',()=>ice(0),'return');c.next();
      }
    }
    update();
  }
  function bells(c){
    const {book,audio,fx}=c;
    audio.quiet(true);
    const rig=window.BELL_RIG,layer=c.canvas(),g=layer.getContext('2d');
    const names=['Do','Re','Mi','Fa','Sol','La','Si','Do′'];
    const hits=[],t0=Array(8).fill(-100);
    const song=[[2,1],[2,1],[2,2],[2,1],[2,1],[2,2],[2,1],[4,1],[0,1.5],[1,.5],[2,4]];
    let recording=false,startedAt=0,queue=[],replay=false,frames=null,redraw=false,guide=false,cursor=0;
    async function mount(){
      try{
        const imgs=await Promise.all(rig.cuts.map((_,j)=>{
          const im=new Image();im.src='./winter/belfry/'+String(j).padStart(2,'0')+'.webp';return im.decode().then(()=>im);
        }));
        if(c.alive()&&await c.display('belfry',true)){frames=imgs;redraw=true}
      }catch(_){/* A complete still stays behind the soundboard if WebP is unavailable. */}
    }
    function flashKeys(){
      hits.forEach((key,i)=>key.classList.toggle('guide-me',guide&&song[cursor]?.[0]===i));
    }
    function cancel(){
      queue.forEach(c.off);queue=[];replay=false;recording=false;guide=false;flashKeys();
    }
    function hit(i,auto=false){
      if(!c.alive())return;
      const time=performance.now()/1000;
      if(replay&&!auto){cancel();ui()}
      const [,,x,y]=rig.locs[i];t0[i]=time;redraw=true;
      audio.chime(i);fx.burstAt(x,y);
      const b=hits[i];b.classList.add('ringing');
      c.later(()=>{if(performance.now()/1000-t0[i]>.204)b.classList.remove('ringing')},230);
      if(recording){
        if(!book.record.length)startedAt=time;
        const prev=book.record.at(-1),at=prev?Math.min(time-startedAt,prev[1]+3.3):0;
        book.record.push([i,at]);c.info('已录下 '+book.record.length+' 个音符。','正在录音');
        if(book.record.length>=96){cancel();ui();c.notice('旋律已经收好，点回放听一听。','bells')}
      }else if(guide&&!auto){
        if(i===song[cursor][0])cursor++;
        if(cursor===song.length){
          guide=false;ui();c.stamp();c.notice('《铃儿响叮当》响遍了雪镇。','bells');
        }else{
          flashKeys();c.info('试试第 '+(1+song[cursor][0])+' 只铜铃。',cursor+' / '+song.length);
        }
      }
      if(!auto)book.bells.add(i);
      if(book.bells.size>=3)c.stamp();
    }
    for(let i=0;i<8;i++){
      const [,,x,y]=rig.locs[i];
      const b=c.button('bell-key',(i+1)+'  '+names[i],()=>hit(i),'','第 '+(i+1)+' 只铜铃 '+names[i]);
      b.dataset.note=i;c.fit(b,x-95,y-126,190,305);c.hits.append(b);hits.push(b);
    }
    c.listen('keydown',e=>{
      if(e.defaultPrevented||e.isComposing||e.metaKey||e.ctrlKey||e.altKey||e.repeat||c.signal.aborted||document.querySelector('#frame.printing,#frame.in-globe'))return;
      if(/^[1-8]$/.test(e.key)){e.preventDefault();hit(Number(e.key)-1)}
    });
    function listen(track,title){
      cancel();if(!track.length)return;
      replay=true;ui();c.info(title,'演奏中');
      track.forEach(([i,t])=>queue.push(c.later(()=>hit(i,true),t*1000)));
      queue.push(c.later(()=>{cancel();ui();c.stamp()},track.at(-1)[1]*1000+775));
    }
    function demo(){let t=0;listen(song.map(([k,d])=>{const event=[k,t];t+=.281*d;return event}),'《铃儿响叮当》')}
    function ui(){
      c.actions.replaceChildren();
      if(replay){c.action('停止播放',()=>{cancel();ui()},'close','chosen');return}
      if(recording){
        c.info('弹第一个音时，录制才会开始。','录制旋律');
        c.action('保存旋律',()=>{cancel();ui();if(book.record.length)c.notice('旋律已收好，可以把它装进音乐贺卡。','bells')},'check','chosen');
        return;
      }
      if(guide){
        c.info('跟着亮起的数字，敲一首《铃儿响叮当》。','跟奏');
        c.action('结束跟奏',()=>{cancel();ui()},'return');return;
      }
      c.info(book.record.length?'已录下 '+book.record.length+' 个音符。':'轻点铜铃，或按数字键 1 到 8。','八音铜铃');
      c.action('听一遍',demo,'audio');
      c.action('跟奏',()=>{cursor=0;guide=true;flashKeys();ui()},'bells','chosen');
      c.action(book.record.length?'重录':'录旋律',()=>{recording=true;book.record=[];ui()},'spark');
      if(book.record.length){
        c.action('回放',()=>listen(book.record,'你的雪夜旋律'),'audio');
        c.action('装进雪球',c.globe,'globe','chosen').id='composeCard';
      }
      c.next();
    }
    c.tick.add(now=>{
      if(!frames||!redraw)return;
      const a=t0.map((v,i)=>{const u=Math.max(0,now-v);return u>2.65?0:(i%2?1:-1)*8.8*Math.sin(10.21*u)*Math.exp(-2.01*u)});
      window.EstateTools.bells(g,frames,a);redraw=t0.some(v=>now-v<=2.65);
    });
    ui();mount();
  }
  function station(c){
    const {book,fx,audio}=c,points=window.RAIL_STACK||[];
    const stack=t=>points[Math.max(0,Math.min(points.length-1,Math.round(t*60)))]||[412,522];c.stack(stack);
    const destinations=['想念的人','明年的自己','远方的朋友'];
    const arrivals=['有空的话，就给想念的人打个电话吧。','愿明年的你，已经走到了想去的地方。','愿远方的人，冬有暖衣，身边有爱。'];
    let playing=false,choice=0,railway=null,whistleTime=-2,pulse=0;
    function whistle(){
      const now=performance.now()/1000;if(now-whistleTime<.93)return;
      whistleTime=now;audio.steam();const [x,y]=stack(c.stage.querySelector('video')?.currentTime||0);
      if(x>-50&&x<1970)fx.burstAt(x,y);
    }
    async function depart(){
      if(playing)return;
      playing=true;pulse=0;whistle();update();
      const ok=await c.movie('station',[0,362,1920,476]);
      if(!c.alive())return;
      c.hideFilm();playing=false;
      if(ok){book.trips++;c.stamp();audio.chime(4,.6)}
      else c.notice('邮车还停在站台，可以再试一次或去逛集市。','station');
      update(ok);
    }
    function update(arrived=false){
      resetUI(c);railway=null;
      if(!playing){
        c.info(arrived?arrivals[choice]:'这一趟圣诞邮车，想把礼物送给谁？',book.trips?'第 '+book.trips+' 趟':'站台 27');
        const b=c.pin(541,617,'鸣笛发车',depart,'station',236);
        b.classList.add('engine-pin');
        c.action(destinations[choice],()=>{choice=(choice+1)%3;audio.sparkle(false);update()},'post','','更换收件人');
        c.action(book.trips?'再发一班':'鸣笛发车',depart,'station','chosen');
        c.action('星灯集市',()=>c.open('gala'),'gala');
        if(book.trips)c.action('做张明信片',()=>c.card('station'),'post');
      }else{
        c.info('寄给'+destinations[choice]+'的礼物，出发了。','行驶中');
        railway=c.el('div','rail-timeline');railway.innerHTML='<i></i>';c.actions.append(railway);
        c.action('拉响汽笛',whistle,'audio','chosen');
      }
      c.next();
    }
    c.tick.add(()=>{
      if(!playing||!railway)return;
      const v=c.stage.querySelector('video');
      if(!v)return;
      const t=v.currentTime;
      railway.firstChild.style.transform='scaleX('+Math.min(1,t/12)+')';
      // Same 2.5 s acceleration and .469 m driving wheel as snow_express.py.
      const s=Math.max(0,Math.min(t,12-t)),u=Math.min(1,s/2.5);
      const distance=8.94*(2.5*(u**3-.5*u**4)+Math.max(0,s-2.5));
      const beat=Math.floor((distance+.33)/(Math.PI*.469));
      if(beat!==pulse){
        pulse=beat;audio.carriage(stack(t)[0],u*u*(3-2*u),beat%2);
      }
    });
    update();
  }
  function lake(c){
    const {book,audio,fx}=c;
    c.movie('lake',undefined,true);
    const chart=c.canvas('tour-art sky-chart');
    const target=c.el('div','sky-draw');c.fit(target,566,0,792,457);c.hits.append(target);
    let star,done=false,step=0,drag=null;
    const notes=[0,2,4,5,7,5,4,2,1,7];
    function change(next,redo=false){
      book.pattern=next;
      done=book.stars.has(next)&&!redo;step=done?10:0;
      star=window.EstateSky.constellation(chart,next,done,(k,i,p)=>{
        step=k;fx.burstAt(...p);audio.chime(notes[i],.42);c.info('再点亮 '+(10-step)+' 颗星。',star.plan.name+' · '+k+' / 10');
      },()=>{
        done=true;book.stars.add(next);c.stamp();show();
        if(book.stars.size===3)c.notice('三幅星图，替你照亮回家的路。','lake');
      });
      show();
    }
    function show(){
      c.actions.replaceChildren();
      c.info(done?star.plan.finish:'点亮夜空里的十颗星，也可以用手指划过它们。',star.plan.name+' · '+step+' / 10');
      if(done)c.action('重连',()=>change(book.pattern,true),'return');
      else c.action('自动连星',()=>star.auto(),'spark','chosen');
      c.action('换一幅星图',()=>change((book.pattern+1)%3),'lake');
      if(done)c.action('制作明信片',()=>c.card('lake'),'post');
      c.next();
    }
    function draw(e){
      if(done)return;
      const box=chart.getBoundingClientRect();
      star.nearest((e.clientX-box.left)*1920/box.width,(e.clientY-box.top)*1080/box.height);
    }
    target.onpointerdown=e=>{drag=e.pointerId;target.setPointerCapture(drag);draw(e)};
    target.onpointermove=e=>{if(e.pointerId===drag)draw(e)};
    target.onpointerup=target.onpointercancel=()=>{drag=null};
    change(book.pattern);c.tick.add(t=>star.step(t));
  }
  function gala(c){
    const {book,audio,fx}=c;
    const rides=[
      ['wheel','摩天轮',479,528,232,'愿这一次，慢慢抵达你想去的高度。'],
      ['pavilion','旋转木马',1263,699,218,'那首小时候的歌，你还记得吗？'],
      ['skate','冰面滑行',923,918,128,'从冰面上看，一棵树有两颗星星。'],
      ['flight','飞越庄园',1110,184,158,'飞过灯火，再看一眼这座下雪的城。']
    ];
    let task=0,mode='idle',last=-5000,complete=false;
    function light(x,y,count=1){
      const t=performance.now();
      if(t-last<180)return;
      last=t;fx.lantern(x,y,count);audio.chime([0,2,4,5,7][book.lanterns%5],.55);
      book.lanterns+=count;
    }
    function pano(){
      const stamp=++task;
      mode='idle';resetUI(c);
      c.stage.parentNode.classList.remove('on-ride');
      c.movie('fair',undefined,true,true).then(ok=>{if(c.alive()&&stamp===task&&!ok)c.hideFilm()});
      const sky=c.el('div','gala-lights');
      c.hits.append(sky);
      sky.onpointerdown=e=>{
        const rect=sky.getBoundingClientRect();
        const x=(e.clientX-rect.left)*1920/rect.width,y=(e.clientY-rect.top)*1080/rect.height;
        if(e.button===0&&y<967)light(x,y);
      };
      rides.forEach(([key,name,x,y,r],j)=>{
        const b=c.pin(x,y,name,()=>play([j]),book.rides.has(key)?'check':'spark',r);
        b.classList.add('ride-pin');b.id='ride-'+key;
        if(book.rides.has(key))b.classList.add('ridden');
      });
      c.info(book.rides.size===4?'四处风景都看过了，在喜欢的地方放盏灯吧。':'点一处风景去玩，轻点空白处就能放飞星灯。','游园票 · '+book.rides.size+' / 4');
      c.action('放飞星灯',()=>light(910,914,12),'spark');
      c.action('环游一圈',()=>play([3,0,1,2]),'gala','chosen').id='gala-tour';
      c.action('寄明信片',()=>c.card('gala'),'post');
      c.action('极光湖畔',()=>c.open('lake'),'next','tour-next');
      if(book.rides.size===4&&!complete){complete=true;audio.sparkle();light(981,935,18)}
    }
    async function play(order){
      if(mode==='riding')return;
      mode='riding';const stamp=++task;
      resetUI(c);c.stage.parentNode.classList.add('on-ride');
      c.action('回到广场',pano,'return','tour-next').id='exitRide';
      fx.enter('gala');
      for(const j of order){
        const [key,name,,,size,note]=rides[j];
        c.info(note,name);audio.chime([4,7,5,2][j],.48);
        const ok=await c.movie(key,undefined,false,true);
        if(!c.alive()||stamp!==task)return;
        if(!ok){c.notice('没有读到这段旅程，已回到广场。','gala');break}
        book.rides.add(key);
      }
      if(c.alive()&&stamp===task)pano();
    }
    c.listen('keydown',e=>{
      if(e.defaultPrevented||e.metaKey||e.altKey||e.ctrlKey||document.querySelector('#frame.printing'))return;
      if(mode==='idle'&&/^[1-4]$/.test(e.key)){e.preventDefault();play([Number(e.key)-1])}
    });
    pano();
  }
  window.EstatePlay={yard,kitchen,bells,station,lake,gala};
})();

