/* v4.1.3: one local audio mixer and presentation-only, confirmed interaction
 * effects. No invented outcomes, game mutations, requests to external services
 * or duplicate form submissions. The existing music player is independent. */
(() => {
 const q=(s,r=document)=>r?.querySelector(s);
 const settings=()=>window.LostShadowsPreferences?.get()||{};
 const motion=()=>settings().motion!==false&&!window.matchMedia('(prefers-reduced-motion: reduce)').matches;
 const known=new Set(['select','wheel','pickup','mechanism','no-change','door','footsteps','attack','magic','chest','ambient-wind','ambient-forest','ambient-room','ambient-fire','ambient-cave']);
 const anchor=document.body.dataset.sfxAnchor;
 const Ctx=window.AudioContext||window.webkitAudioContext;
 let context=null, unlocked=false, ambient=null, desired='', generation=0, pending='', active=new Set(), lastEffect=0,effectEpoch=0;
 const buffers=new Map(), effectGains=new Map();
 function volume(key,fallback){const value=settings()[key];return value===undefined||!Number.isFinite(Number(value))?fallback:Math.max(0,Math.min(1,Number(value)));}
 function level(){return volume('effectsVolume',({quiet:.22,normal:.42,loud:.65})[settings().soundLevel]||.22);}
 function ambientLevel(){return volume('ambienceVolume',level()*.24);}
 async function buffer(name){
   if(!anchor||!known.has(name)||!context)return null;
   if(!buffers.has(name)){
     const url=new URL(name+'.wav',new URL(anchor,document.baseURI));
     const promise=fetch(url,{credentials:'same-origin'}).then(r=>{if(!r.ok)throw Error('Sound unavailable');return r.arrayBuffer();}).then(data=>context.decodeAudioData(data)).catch(()=>{buffers.delete(name);return null;});
     buffers.set(name,promise);
   }
   return buffers.get(name);
 }
 function stopAmbient(){
   generation++;pending='';const old=ambient;ambient=null;
   if(old){try{old.source.stop();}catch(_){}}
 }
 function sceneBed(){
   const scene=q('.world-scene[data-scene]');
   if(!scene)return '';
   const s=scene.dataset.scene;
   if(['mountains','climb','climb_left','snow','snow_pass','castle_approach','crossing'].includes(s))return 'ambient-wind';
   if(/forest|moonwell/.test(s))return 'ambient-forest';
   if(/cave|basement|tunnel|tree_door|lion_door|castle_passage/.test(s))return 'ambient-cave';
   if(/inn|reception|lobby|room|mountain_refuge|snow_shelter/.test(s)&&s!=='round_room')return 'ambient-fire';
   return 'ambient-room';
 }
 async function sync(){
   const prefs=settings();
   for(const gain of effectGains.values())gain.gain.value=level();
   if(prefs.effects===false){effectEpoch++;for(const s of active){try{s.stop();}catch(_){}}active.clear();}
   desired=prefs.ambience!==false&&!document.hidden?sceneBed():'';
   if(!desired){if(ambient||pending)stopAmbient();return;}
   if(!unlocked||!context||context.state!=='running')return;
   if(ambient?.name===desired){ambient.gain.gain.value=ambientLevel();return;}
   if(pending===desired)return;
   stopAmbient();
   const token=generation,name=desired;pending=name;
   const data=await buffer(name);
   if(token!==generation)return;
   pending='';
   if(!data||desired!==name||document.hidden||settings().ambience===false||context.state!=='running')return;
   const source=context.createBufferSource(),gain=context.createGain();
   source.buffer=data;source.loop=true;gain.gain.value=ambientLevel();
   source.connect(gain);gain.connect(context.destination);source.start();
   ambient={source,gain,name};
 }
 async function unlock(e){
   if(!e.isTrusted||!Ctx||!anchor||document.hidden||!q('.game-shell'))return;
   if(settings().effects===false&&settings().ambience===false)return;
   try{
     if(!context)context=new Ctx();
     if(context.state!=='running')await context.resume();
     unlocked=context.state==='running';
     if(unlocked)sync();
   }catch(_){}
 }
 document.addEventListener('pointerdown',unlock,{passive:true,capture:true});
 document.addEventListener('click',unlock,true);
 document.addEventListener('keydown',unlock,true);
 document.addEventListener('visibilitychange',()=>{
   if(document.hidden){effectEpoch++;stopAmbient();for(const s of active){try{s.stop();}catch(_){}}active.clear();if(context)context.suspend().catch(()=>{});}
   else if(context&&unlocked)context.resume().then(sync).catch(()=>{});
 });
 window.addEventListener('pagehide',()=>{effectEpoch++;stopAmbient();for(const s of active){try{s.stop();}catch(_){}}active.clear();if(context)context.suspend().catch(()=>{});});
 window.addEventListener('pageshow',()=>{if(context&&unlocked&&!document.hidden)context.resume().then(sync).catch(()=>{});});
 async function effect(name){
   if(!unlocked||!context||context.state!=='running'||settings().effects===false||document.hidden||!known.has(name)||name.startsWith('ambient-'))return;
   if((name==='select'||name==='wheel')&&performance.now()-lastEffect<65)return;
   lastEffect=performance.now();
   const epoch=effectEpoch,data=await buffer(name);
   if(epoch!==effectEpoch||!data||settings().effects===false||document.hidden||context.state!=='running')return;
   if(active.size>=4){try{active.values().next().value.stop();}catch(_){}}
   const source=context.createBufferSource(),gain=context.createGain();
   source.buffer=data;gain.gain.value=level();source.connect(gain);gain.connect(context.destination);
   source.onended=()=>{active.delete(source);effectGains.delete(source);source.disconnect();gain.disconnect();};
   active.add(source);effectGains.set(source,gain);source.start();
 }
 function capture(root,action){
   if(!root)return {};
   const parts=action.split(':');
   const target=parts[0]==='puzzle'&&parts[1]==='use'?parts[3]:null;
   const item=target?parts[2]:null;
   const button=target?[...root.querySelectorAll('[data-puzzle-target]')].find(x=>x.dataset.puzzleTarget===target):null;
   const art=item?[...root.querySelectorAll('[data-pouch-item]')].find(x=>x.dataset.pouchItem===item)?.querySelector('img'):null;
   const b=button?.getBoundingClientRect();
   return {scene:q('[data-scene]',root)?.dataset.scene,position:b?{x:b.left+b.width/2,y:b.top+b.height/2}:null,src:art?.getAttribute('src')};
 }
 function pulse(root,target,kind,old){
   const el=target.startsWith('rune:')?[...root.querySelectorAll('[data-rune]')].find(x=>x.dataset.rune===target.slice(5)&&x.getClientRects().length):[...root.querySelectorAll('[data-puzzle-target]')].find(x=>x.dataset.puzzleTarget===target);
   if(el){
     el.classList.remove('interaction-success','interaction-neutral');void el.offsetWidth;
     el.classList.add(['no-change','inspect'].includes(kind)?'interaction-neutral':'interaction-success');
     setTimeout(()=>el.classList.remove('interaction-success','interaction-neutral'),850);
   }
   // Brief visual snap of the used item at the confirmed object, not a fake
   // mechanism animation. Never display a success effect for an ineffective use.
   if(kind==='mechanism'&&old?.src&&old.position&&el){
     const b=el.getBoundingClientRect();
     const ghost=document.createElement('img');ghost.className='confirmed-item-snap';ghost.alt='';ghost.src=old.src;
     ghost.style.left=(b.left+b.width/2)+'px';ghost.style.top=(b.top+b.height/2)+'px';
     document.body.append(ghost);ghost.addEventListener('animationend',()=>ghost.remove(),{once:true});setTimeout(()=>ghost.remove(),900);
   }
 }
 async function beforeTransition(root,feedback,old={}){
   const cue=feedback?.interaction;
   if(!cue?.moved||cue.kind!=='mechanism'||!motion()||!root?.isConnected||document.hidden)return;
   if(cue.target)pulse(root,cue.target,cue.kind,old);
   const stage=q('.scene-art-plane',root);
   stage?.animate?.([{opacity:1,filter:'brightness(1)'},{opacity:.75,filter:'brightness(1.16)'}],{duration:230,fill:'forwards'});
   await new Promise(resolve=>setTimeout(resolve,240));
 }
 function confirmed(root,feedback,old={}){
   if(!root)return;
   sync();
   const cue=feedback?.interaction;
   if(!cue)return;
   const sound={pickup:'pickup',combine:'mechanism',mechanism:cue.moved?'door':'mechanism','no-change':'no-change',chest:'chest',travel:'footsteps',inspect:'select'}[cue.kind];
   if(sound)effect(sound);
   if(cue.pickup&&cue.kind!=='pickup')setTimeout(()=>effect('pickup'),240);
   if(!motion())return;
   if(cue.moved){
     const stage=q('.scene-art-plane,.battle-stage',root);
     if(stage?.animate)stage.animate([{opacity:.42,filter:'brightness(.7)'},{opacity:1,filter:'brightness(1)'}],{duration:420,easing:'ease-out'});
   }
   if(cue.target&&!cue.moved)requestAnimationFrame(()=>{if(root.isConnected)pulse(root,cue.target,cue.kind,old);});
   if(cue.kind==='mechanism'||cue.kind==='combine'){
     const art=q('#puzzle-panel[open] [data-box-active] img,.discovery-reward img',root);
     art?.animate?.([{filter:'brightness(1)'},{filter:'brightness(1.25)'},{filter:'brightness(1)'}],{duration:520});
   }
   if(cue.pickup){
     const reward=q('.discovery-reward',root);
     reward?.classList.add('experience-reward');
     reward?.querySelectorAll('.reward-item img').forEach((el,i)=>el.animate?.([{opacity:0,transform:'translateY(12px) scale(.8)'},{opacity:1,transform:'none'}],{duration:440,delay:Math.min(i*80,240),fill:'backwards',easing:'cubic-bezier(.16,1,.3,1)'}));
   }
 }
 document.addEventListener('click',e=>{
   const t=e.target.closest('button:not(:disabled)');
   if(!t)return;
   if(t.matches('[data-mobile-pouch],[data-mobile-pouch-close],[data-pouch-info],[data-open-panel],[data-close-panel],[data-combat-menu]'))effect('select');
   if(t.matches('[data-dismiss-reward]')&&motion()){
     const dock=q('[data-mobile-pouch]');
     if(dock?.getClientRects().length){
       dock.animate?.([{boxShadow:'0 0 0 0 #e7c18188'},{boxShadow:'0 0 0 8px #e7c18100'}],{duration:550});
       const b=dock.getBoundingClientRect();
       const reward=t.closest('.discovery-reward');
       for(const item of reward?.querySelectorAll('[data-reward-pouch] img')||[]){
         const a=item.getBoundingClientRect();
         if(!a.width||!a.height||!item.animate)continue;
         const ghost=item.cloneNode(false);ghost.className='reward-flight';ghost.alt='';
         Object.assign(ghost.style,{left:a.left+'px',top:a.top+'px',width:a.width+'px',height:a.height+'px'});
         document.body.append(ghost);
         const dx=b.left+b.width/2-a.left-a.width/2,dy=b.top+b.height/2-a.top-a.height/2;
         const anim=ghost.animate([{transform:'translate(0,0) scale(1)',opacity:1},{transform:`translate(${dx}px,${dy}px) scale(.22)`,opacity:.15}],{duration:460,easing:'cubic-bezier(.5,0,.4,1)',fill:'forwards'});
         anim.finished.then(()=>ghost.remove(),()=>ghost.remove());setTimeout(()=>ghost.remove(),900);
       }
     }
   }
 },true);
 window.LostShadowsExperience={sync,effect,capture,beforeTransition,confirmed,motion};
 // Initial server-rendered result (native POST fallback). AJAX swaps call
 // confirmed exactly once from navigation.js.
 document.addEventListener('DOMContentLoaded',()=>{
   const root=q('main.container');
   if(!root)return;
   let feedback;try{feedback=JSON.parse(q('#action-feedback-data',root)?.textContent||'null');}catch(_){}
   confirmed(root,feedback);
 },{once:true});
})();
