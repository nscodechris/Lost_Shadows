/* Adventure interaction. Server validates every use and combination. */
(() => {
 const key='lost-shadows:preferences:'+document.body.dataset.player;
 const defaults={feedback:true,turns:true,damage:true,animations:true,speed:'2500',art:'cinematic'};
 let prefs={...defaults};try{const saved=JSON.parse(localStorage.getItem(key)||'{}');for(const k of Object.keys(defaults)){if(typeof defaults[k]==='boolean'&&typeof saved[k]==='boolean')prefs[k]=saved[k];}if(['1000','2500','4000','manual'].includes(saved.speed))prefs.speed=saved.speed;if(['cinematic','original','immersive'].includes(saved.art))prefs.art=saved.art;}catch(_){}
 let selected='',label='',reveal=false;
 function sync(){
  document.body.dataset.battleArt=prefs.art;
  document.body.classList.toggle('show-puzzle-hotspots',reveal);
  document.body.classList.toggle('pouch-selected',!!selected);
  document.querySelectorAll('[data-game-pref]').forEach(e=>{const v=prefs[e.dataset.gamePref];if(e.type==='checkbox')e.checked=v;else e.value=v;});
  document.querySelectorAll('[data-pouch-item]').forEach(e=>e.setAttribute('aria-pressed',String(e.dataset.pouchItem===selected)));
  document.querySelectorAll('[data-pouch-clear],[data-pouch-scene],[data-pouch-mobile-use]').forEach(e=>e.hidden=!selected);
  window.LostShadowsMobile?.selection(selected,label,reveal);
  document.querySelectorAll('[data-puzzle-reveal]').forEach(e=>e.textContent=reveal?'Hide hotspots':'Show hotspots');
  document.querySelectorAll('.pouch-instruction').forEach(e=>e.textContent=selected?`${label}: ${e.closest('#inventory-panel')?'choose another item or Use selected item on scene.':'choose a room object or another pouch item.'}`:(e.closest('#inventory-panel')?'Select or drag one item onto another to combine. Use the info button to examine.':'Drag an item onto the scene or another item. On touch, select then tap.'));
 }
 function clear(){selected='';label='';sync();}
 function choose(e){selected=e.dataset.pouchItem;label=e.dataset.label;sync();}
 function submit(action,origin){
  const form=document.querySelector('#game-actions');if(!form||form.getAttribute('aria-busy')==='true'||window.LostShadowsPresentation?.isPlaying())return;
  const btn=document.createElement('button');btn.type='submit';btn.name='action';btn.value=action;btn.hidden=true;if(origin)btn.dataset.returnPanel=origin;form.append(btn);
  clear();form.requestSubmit(btn);btn.remove();
 }
 function use(item,target){if(item&&target)submit(`puzzle:use:${item}:${target}`);}
 function combine(a,b){if(a&&b&&a!==b)submit(`puzzle:combine:${a}:${b}`,document.querySelector('#inventory-panel[open]')?'inventory-panel':'');}
 document.addEventListener('change',e=>{const el=e.target.closest('[data-game-pref]');if(!el)return;prefs[el.dataset.gamePref]=el.type==='checkbox'?el.checked:el.value;try{localStorage.setItem(key,JSON.stringify(prefs));}catch(_){}sync();});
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
