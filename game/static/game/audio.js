/* Single persistent soundtrack, independent of AJAX scene swaps. */
(() => {
 const audio=document.getElementById('soundtrack');if(!audio)return;
 document.body.append(audio);
 const key='lost-shadows-audio';let prev={};try{prev=JSON.parse(sessionStorage.getItem(key)||'{}')}catch(_){}
 let enabled=!!prev.on;
 audio.volume=Number.isFinite(prev.volume)?Math.max(0,Math.min(1,prev.volume)):.3;
 const save=()=>{try{sessionStorage.setItem(key,JSON.stringify({on:enabled,track:audio.dataset.track,src:audio.getAttribute('src'),time:audio.currentTime,volume:audio.volume}))}catch(_){}};
 const update=()=>{
   const t=document.getElementById('audio-toggle');
   if(t){t.textContent=enabled?'♪ Mute music':'♪ Enable music';t.setAttribute('aria-pressed',String(enabled));}
   const status=document.getElementById('music-now-playing');
   if(status)status.textContent=audio.dataset.track+(audio.error?' · unavailable':audio.ended?' · finished':audio.paused?(enabled?' · paused':' · muted'):' · playing');
 };
 let playGeneration=0;
 const play=()=>{const generation=++playGeneration;return audio.play().then(update).catch(err=>{if(generation!==playGeneration||err?.name==='AbortError')return;enabled=false;save();update();});};
 function bind(){
  const t=document.getElementById('audio-toggle');if(!t||t.dataset.bound){update();return;}
  t.dataset.bound='1';t.addEventListener('click',()=>{enabled=!enabled;if(enabled){if(audio.ended)audio.currentTime=0;play();}else {playGeneration++;audio.pause();}save();update();});
  const label=document.createElement('label');label.className='volume-control';label.textContent='Volume ';
  const range=document.createElement('input');range.type='range';range.min='0';range.max='1';range.step='.05';range.value=audio.volume;range.setAttribute('aria-label','Music volume');
  range.addEventListener('input',()=>{audio.volume=Number(range.value);save();});label.append(range);t.after(label);update();
 }
 window.LostShadowsAudio={bind,effect(){/* Remove synthesized bleeps; dedicated SFX can be added later. */},switchTrack(track,src,loop=true){
  if(!track||!src)return;
  audio.loop=loop&&track!=='victory';
  if(track!==audio.dataset.track||src!==audio.getAttribute('src')){
   audio.dataset.track=track;audio.src=src;audio.load();if(enabled)play();
  }
  save();update();
 }};
 audio.loop=audio.loop&&audio.dataset.track!=='victory';
 if(prev.track===audio.dataset.track&&prev.src===audio.getAttribute('src')&&Number.isFinite(prev.time)&&!audio.ended&&audio.dataset.track!=='victory')audio.addEventListener('loadedmetadata',()=>{try{audio.currentTime=prev.time%audio.duration}catch(_){}},{once:true});
 for(const event of ['play','pause','ended','error'])audio.addEventListener(event,update);
 window.addEventListener('pagehide',save);bind();if(enabled)play();
})();
