/* Adventure interaction. Server validates every use and combination. */
(() => {
 const key='lost-shadows:preferences:'+document.body.dataset.player;
 const defaults={feedback:true,turns:true,damage:true,animations:true,motion:true,effects:true,ambience:true,soundLevel:'quiet',effectsVolume:'0.22',ambienceVolume:'0.12',speed:'2500',art:'cinematic'};
 let prefs={...defaults};try{const saved=JSON.parse(localStorage.getItem(key)||'{}');for(const k of Object.keys(defaults)){if(typeof defaults[k]==='boolean'&&typeof saved[k]==='boolean')prefs[k]=saved[k];}if(['1000','2500','4000','manual'].includes(saved.speed))prefs.speed=saved.speed;if(['cinematic','original','immersive'].includes(saved.art))prefs.art=saved.art;if(['quiet','normal','loud'].includes(saved.soundLevel))prefs.soundLevel=saved.soundLevel;for(const k of ['effectsVolume','ambienceVolume']){if(saved[k]!==undefined&&Number.isFinite(Number(saved[k])))prefs[k]=String(Math.max(0,Math.min(1,Number(saved[k]))));else if(saved.soundLevel&&k==='effectsVolume')prefs[k]=String(({quiet:.22,normal:.42,loud:.65})[prefs.soundLevel]);}}catch(_){}
 let selected='',label='',reveal=false;
 function sync(){
  document.body.dataset.battleArt=prefs.art;
  document.body.classList.toggle('show-puzzle-hotspots',reveal);
  document.body.classList.toggle('pouch-selected',!!selected);
  document.querySelectorAll('[data-game-pref]').forEach(e=>{const v=prefs[e.dataset.gamePref];if(e.type==='checkbox')e.checked=v;else e.value=v;});
  document.querySelectorAll('[data-pouch-item]').forEach(e=>e.setAttribute('aria-pressed',String(e.dataset.pouchItem===selected)));
  document.querySelectorAll('[data-pouch-clear],[data-pouch-scene],[data-pouch-mobile-use]').forEach(e=>e.hidden=!selected);
  window.LostShadowsMobile?.selection(selected,label,reveal);
  window.LostShadowsExperience?.sync();
  document.querySelectorAll('[data-puzzle-reveal]').forEach(e=>e.textContent=reveal?'Hide hotspots':'Show hotspots');
  document.querySelectorAll('.pouch-instruction').forEach(e=>e.textContent=selected?`${label}: ${e.closest('#inventory-panel')?'choose another item or Use selected item on scene.':'choose a room object or another pouch item.'}`:(e.closest('#inventory-panel')?'Select or drag one item onto another to combine. Use the info button to examine.':(mobile()?'Drag artwork to a hotspot or item. Swipe item names to browse.':'Drag an item onto the scene or another item. On touch, select then tap.')));
 }
 // Pointer-based touch drag: native HTML drag/drop is unreliable on iOS.
 let drag=null, suppressUntil=0;
 const mobile=()=>document.body.classList.contains('mobile-game');
 const blocked=()=>document.querySelector('#game-actions[aria-busy="true"]')||window.LostShadowsPresentation?.isPlaying();
 function dropAt(x,y){
  const node=document.elementFromPoint(x,y);
  const target=node?.closest('[data-puzzle-target],[data-pouch-item]');
  if(!target||target.disabled||!target.isConnected)return null;
  if(target.dataset.pouchItem===drag?.item.dataset.pouchItem)return null;
  return target;
 }
 function markTarget(target){
  if(drag.target===target)return;
  drag.target?.classList.remove('touch-drop-target');
  drag.target=target;
  target?.classList.add('touch-drop-target');
 }
 function finishDrag(e,cancel=false){
  if(!drag||e.pointerId!==drag.id)return;
  const d=drag;
  if(d.active){
   const target=cancel?null:dropAt(e.clientX,e.clientY);
   markTarget(null);
   d.ghost?.remove();document.body.classList.remove('pouch-dragging');
   suppressUntil=performance.now()+400;
   drag=null;
   if(document.body.hasPointerCapture?.(d.id))document.body.releasePointerCapture(d.id);
   if(!cancel&&!blocked()&&target){
    if(target.dataset.puzzleTarget)use(d.item.dataset.pouchItem,target.dataset.puzzleTarget);
    else combine(d.item.dataset.pouchItem,target.dataset.pouchItem);
   }else if(d.scene){window.LostShadowsMobile?.pouch(true);}
   if(cancel)clear();
  }else drag=null;
 }
 document.addEventListener('pointerdown',e=>{
  if(!mobile()||e.pointerType==='mouse'||!e.isPrimary||blocked()||drag)return;
  // Swipe on the item name or tray background; drag the actual illustration.
  const art=e.target.closest('.pouch-art,.pouch-symbol');
  const item=art?.closest('[data-pouch-item]');
  if(!item||item.disabled)return;
  drag={id:e.pointerId,item,x:e.clientX,y:e.clientY,active:false,scene:!!item.closest('#scene-pouch'),target:null};
 },true);
 document.addEventListener('pointermove',e=>{
  if(!drag||e.pointerId!==drag.id)return;
  if(!drag.active){
   if(Math.hypot(e.clientX-drag.x,e.clientY-drag.y)<8)return;
   if(blocked()){drag=null;return;}
   drag.active=true;choose(drag.item);window.LostShadowsExperience?.effect("select");
   const ghost=document.createElement('div');ghost.className='pouch-drag-ghost';ghost.setAttribute('aria-hidden','true');
   const art=drag.item.querySelector('.pouch-art,.pouch-symbol');
   if(art)ghost.append(art.cloneNode(true));
   (drag.item.closest('dialog[open]')||document.body).append(ghost);drag.ghost=ghost;
   document.body.classList.add('pouch-dragging');
   try{document.body.setPointerCapture(e.pointerId);}catch(_){}
  }
  if(e.cancelable)e.preventDefault();
  drag.ghost.style.left=e.clientX+'px';drag.ghost.style.top=e.clientY+'px';
  if(drag.scene){
   const tray=document.querySelector('#scene-pouch');
   const dock=document.querySelector('[data-mobile-pouch]');
   const r=tray?.getBoundingClientRect();
   const b=dock?.getBoundingClientRect();
   // Retract on leaving the tray toward the scene. Returning to the pouch
   // control reopens it, allowing a different item to be combined.
   if(b&&e.clientY>=b.top&&e.clientX>=b.left&&e.clientX<=b.right){
    if(!r?.height){window.LostShadowsMobile?.pouch(true);drag.reopened=true;}
   }else if(r?.height&&(e.clientY<r.top-8||e.clientX<r.left-8||e.clientX>r.right+8||(!drag.reopened&&e.clientY<drag.y-30))){
    window.LostShadowsMobile?.pouch(false);drag.reopened=false;
   }
  }
  markTarget(dropAt(e.clientX,e.clientY));
 },{capture:true,passive:false});
 document.addEventListener('pointerup',e=>finishDrag(e),true);
 document.addEventListener('pointercancel',e=>finishDrag(e,true),true);
 function interruptDrag(){if(drag)finishDrag({pointerId:drag.id},true);}
 window.addEventListener('pagehide',interruptDrag);
 window.addEventListener('blur',interruptDrag);
 document.addEventListener('visibilitychange',()=>{if(document.hidden)interruptDrag();});

 document.body.addEventListener('lostpointercapture',e=>{if(e.target===document.body&&drag?.id===e.pointerId)finishDrag(e,true);});
 document.addEventListener('click',e=>{
  if(performance.now()<suppressUntil&&e.detail!==0){e.preventDefault();e.stopImmediatePropagation();suppressUntil=0;}
 },true);
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&drag)finishDrag({pointerId:drag.id},true);},true);
 function clear(){selected='';label='';sync();}
 function choose(e){selected=e.dataset.pouchItem;label=e.dataset.label;sync();}
 function submit(action,origin){
  const form=document.querySelector('#game-actions');if(!form||form.getAttribute('aria-busy')==='true'||window.LostShadowsPresentation?.isPlaying())return;
  const btn=document.createElement('button');btn.type='submit';btn.name='action';btn.value=action;btn.hidden=true;if(origin)btn.dataset.returnPanel=origin;form.append(btn);
  clear();form.requestSubmit(btn);btn.remove();
 }
 function use(item,target){if(item&&target)submit(`puzzle:use:${item}:${target}`);}
 function combine(a,b){if(a&&b&&a!==b)submit(`puzzle:combine:${a}:${b}`,document.querySelector('#inventory-panel[open]')?'inventory-panel':'');}
 function updatePreference(e){const el=e.target.closest('[data-game-pref]');if(!el)return;if(e.type==='input'&&el.type!=='range')return;const k=el.dataset.gamePref;if(!(k in defaults))return;prefs[k]=el.type==='checkbox'?el.checked:el.type==='range'?String(Math.max(0,Math.min(1,Number(el.value)))):el.value;try{localStorage.setItem(key,JSON.stringify(prefs));}catch(_){}sync();}
 document.addEventListener('change',updatePreference);
 document.addEventListener('input',updatePreference);
 document.addEventListener('click',e=>{
  if(e.target.closest('[data-dismiss-reward]')){e.target.closest('.discovery-reward')?.remove();return;}
  if(e.target.closest('[data-pouch-scene]')){document.querySelector('#inventory-panel[open]')?.close();return;}
  if(e.target.closest('[data-dismiss-chest]')){e.target.closest('.chest-result')?.remove();return;}
  const item=e.target.closest('[data-pouch-item]'),target=e.target.closest('[data-puzzle-target]'),info=e.target.closest('[data-pouch-info]');
  if(info){const pouch=info.closest('.adventure-pouch');pouch.querySelector('.pouch-status').textContent=info.dataset.pouchInfo;return;}
  if(e.target.closest('[data-pouch-clear]')){clear();return;}
  if(e.target.closest('[data-puzzle-reveal]')){reveal=!reveal;sync();return;}
  if(item&&!item.disabled){if(selected===item.dataset.pouchItem)clear();else if(selected)combine(selected,item.dataset.pouchItem);else{choose(item);}return;}
  if(target&&selected){e.preventDefault();use(selected,target.dataset.puzzleTarget);}
 });
 document.addEventListener('dragstart',e=>{const item=e.target.closest('[data-pouch-item]');if(!item||item.disabled)return;choose(item);e.dataTransfer.setData('application/x-lost-shadows-item',selected);e.dataTransfer.effectAllowed='copy';});
 document.addEventListener('dragover',e=>{if(selected&&e.target.closest('[data-puzzle-target],[data-pouch-item]')){e.preventDefault();e.dataTransfer.dropEffect='copy';}});
 document.addEventListener('drop',e=>{const target=e.target.closest('[data-puzzle-target],[data-pouch-item]');if(!target||!selected||e.dataTransfer.getData('application/x-lost-shadows-item')!==selected)return;e.preventDefault();if(target.dataset.puzzleTarget)use(selected,target.dataset.puzzleTarget);else combine(selected,target.dataset.pouchItem);});
 document.addEventListener('keydown',e=>{if(e.key==='Escape')clear();});
 window.LostShadowsPreferences={get:()=>({...prefs}),sync,clear};
 sync();
})();
