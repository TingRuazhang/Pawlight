/* Prefer the AVC presentation. Browsers without an AVC decoder can use
   a separate VP9 encode from the same native 60 Hz Blender negatives. */
(() => {
  const v=document.createElement('video'),available=new Set(window.ESTATE_VP9||[]);
  const avc=!!v.canPlayType('video/mp4; codecs="avc1.64002A"');
  const vp9=!!v.canPlayType('video/webm; codecs="vp9"');
  const choose=(key,ext)=>'./winter/'+key+'.'+ext;
  function choices(key){
    const files=[{src:choose(key,'mp4'),type:'video/mp4'}];
    if(vp9&&available.has(key)){
      const opt={src:choose(key,'webm'),type:'video/webm; codecs="vp9"'};
      if(avc)files.push(opt);else files.unshift(opt);
    }
    return files;
  }
  window.EstateReel={
    source(key){return choices(key)[0].src},
    attach(video,key){
      for(const src of choices(key)){
        const track=document.createElement('source');Object.assign(track,src);video.append(track);
      }
    },
    compact:document.documentElement.hasAttribute('data-edition')
  };
})();

