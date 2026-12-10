/* Single persistent soundtrack, independent of AJAX scene swaps. */
(() => {
 const audio=document.getElementById('soundtrack');if(!audio)return;
 document.body.append(audio);
 const key='lost-shadows-audio';let prev={};try{prev=JSON.parse(sessionStorage.getItem(key)||'{}')}catch(_){}
 let enabled=!!prev.on;
 let volume=Number.isFinite(prev.volume)?Math.max(0,Math.min(1,prev.volume)):.3;
 let musicContext=null,musicGain=null;
 function applyVolume(){if(musicGain){audio.volume=1;musicGain.gain.value=volume;}else audio.volume=volume;}
 applyVolume();
 // iOS may ignore HTMLMediaElement.volume; a user-activated Web Audio
 // gain node provides actual application-level volume control.
 function unlockMixer(e){
   if(!e.isTrusted)return;
   const Ctx=window.AudioContext||window.webkitAudioContext;
   if(!Ctx)return;
   try{
     if(!musicContext){musicContext=new Ctx();const gain=musicContext.createGain();const source=musicContext.createMediaElementSource(audio);source.connect(gain);gain.connect(musicContext.destination);musicGain=gain;applyVolume();}
     if(musicContext.state!=='running')musicContext.resume().catch(()=>{});
   }catch(_){}
 }
 document.addEventListener?.('click',unlockMixer,true);
 document.addEventListener?.('input',e=>{if(e.target.getAttribute?.('aria-label')==='Music volume')unlockMixer(e);},true);
 const save=()=>{try{sessionStorage.setItem(key,JSON.stringify({on:enabled,track:audio.dataset.track,src:audio.getAttribute('src'),time:audio.currentTime,volume:volume}))}catch(_){}};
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
  const range=document.createElement('input');range.type='range';range.min='0';range.max='1';range.step='.05';range.value=volume;range.setAttribute('aria-label','Music volume');
  range.addEventListener('input',()=>{volume=Math.max(0,Math.min(1,Number(range.value)));applyVolume();save();});label.append(range);t.after(label);update();
 }
 window.LostShadowsAudio={bind,effect(kind){window.LostShadowsExperience?.effect(kind);},switchTrack(track,src,loop=true){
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
