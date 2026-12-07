(() => {
 const audio=document.getElementById('soundtrack');if(!audio)return;
 // Keep this node outside the replaceable game region.
 document.body.append(audio);
 let prev={};const key='lost-shadows-audio';try{prev=JSON.parse(sessionStorage.getItem(key)||'{}')}catch(_){}
 let enabled=!!prev.on;audio.volume=Number.isFinite(prev.volume)?Math.max(0,Math.min(1,prev.volume)):.3;
 const save=()=>{try{sessionStorage.setItem(key,JSON.stringify({on:enabled,track:audio.dataset.track,time:audio.currentTime,volume:audio.volume}))}catch(_){}};
 const update=()=>{const t=document.getElementById('audio-toggle');if(t){t.textContent=audio.paused?'♪ Enable music':'♪ Mute music';t.setAttribute('aria-pressed',String(!audio.paused));}};
 const play=()=>audio.play().then(update).catch(update);
 function bind(){const t=document.getElementById('audio-toggle');if(!t||t.dataset.bound)return;t.dataset.bound='1';t.addEventListener('click',()=>{enabled=audio.paused;if(enabled)play();else audio.pause();save();update();});const label=document.createElement('label');label.className='volume-control';label.textContent='Volume ';const range=document.createElement('input');range.type='range';range.min='0';range.max='1';range.step='.05';range.value=audio.volume;range.setAttribute('aria-label','Music volume');range.addEventListener('input',()=>{audio.volume=Number(range.value);save();});label.append(range);t.after(label);update();}
 let fx=null;
 function effect(action){if(!enabled||audio.volume===0)return;try{fx=fx||new (window.AudioContext||window.webkitAudioContext)();fx.resume().catch(()=>{});let o=fx.createOscillator(),g=fx.createGain(),now=fx.currentTime;o.type='sine';let f=action.startsWith('magic')?620:action==='attack'?160:action.includes('chest')?430:250;o.frequency.setValueAtTime(f,now);o.frequency.exponentialRampToValueAtTime(f*(action==='attack'?.55:1.55),now+.12);g.gain.setValueAtTime(.035*audio.volume,now);g.gain.exponentialRampToValueAtTime(.001,now+.16);o.connect(g);g.connect(fx.destination);o.start();o.stop(now+.18);}catch(_){}}
 window.LostShadowsAudio={bind,effect,switchTrack(track,src){if(track!==audio.dataset.track){audio.dataset.track=track;audio.src=src;if(enabled)play();}save();}};
 if(prev.track===audio.dataset.track&&Number.isFinite(prev.time))audio.addEventListener('loadedmetadata',()=>{try{audio.currentTime=prev.time}catch(_){}},{once:true});
 audio.addEventListener('play',update);audio.addEventListener('pause',update);window.addEventListener('pagehide',save);bind();if(enabled)play();
})();
