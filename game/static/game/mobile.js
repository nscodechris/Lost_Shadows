
/* Mobile interaction shell. No duplicate gameplay requests or client-side
   combat logic: open drawers, then use the existing server-validated actions. */
(() => {
 const mq=matchMedia('(max-width:650px), (pointer:coarse) and (max-width:1000px), (max-width:1100px) and (max-height:500px)');
 let selected='',label='',reveal=false;
 const q=(s,r=document)=>r.querySelector(s);
 const all=(s,r=document)=>[...r.querySelectorAll(s)];
 const isMobile=()=>document.body.classList.contains('mobile-game');
 function closeCombat(){
   all('.combat-options[data-open]').forEach(x=>delete x.dataset.open);
   all('[data-combat-menu]').forEach(x=>x.setAttribute('aria-expanded','false'));
 }
 function pouch(open){
   const scene=q('.world-scene'),button=q('[data-mobile-pouch]');
   if(!scene||!button)return;
   if(open){scene.dataset.mobilePouchOpen='';closeHints();}else delete scene.dataset.mobilePouchOpen;
   button.setAttribute('aria-expanded',String(open));
   if(!open&&reveal)showHints();
 }
 function moveAudio(){
   const toggle=q('#audio-toggle'),slot=q('.mobile-audio-slot'),meta=q('.rpg-toolbar .meta');
   if(!toggle||!slot||!meta)return;
   const volume=toggle.parentElement.querySelector('.volume-control');
   const dest=isMobile()?slot:meta;
   if(toggle.parentElement!==dest){dest.append(toggle);if(volume)dest.append(volume);}
 }
 function closeHints(){q('.mobile-hotspot-list')?.remove();}
 function showHints(){
   closeHints();
   const scene=q('.world-scene');
   if(!scene||!reveal||!isMobile()||scene.hasAttribute('data-mobile-pouch-open'))return;
   const points=all(selected?'.puzzle-map [data-puzzle-target]':'.puzzle-map .puzzle-hotspot',scene);
   if(!points.length)return;
   const list=document.createElement('div');list.className='mobile-hotspot-list';list.setAttribute('aria-label','Scene hotspots');
   points.forEach(point=>{
     const b=document.createElement('button');b.type='button';
     b.textContent=point.querySelector('small')?.textContent||point.getAttribute('aria-label')||point.title;
     b.addEventListener('click',()=>{if(!unavailable())point.click();});
     list.append(b);
   });
   scene.append(list);
 }
 function selection(item,text,hints){
   selected=item||'';label=text||'';reveal=!!hints;
   const button=q('[data-mobile-pouch]');
   if(button){
     button.setAttribute('aria-label',selected?`Adventure pouch: ${label} selected`:'Adventure pouch');
     button.title=selected?`${label} selected — tap a scene object or reopen pouch to combine`:'Adventure pouch';
     button.querySelector('span').textContent=selected?label:'Pouch';
   }
   const hint=q('[data-mobile-reveal]');
   if(hint){
     hint.setAttribute('aria-pressed',String(reveal));
     hint.setAttribute('aria-label',reveal?'Hide hotspots':'Show hotspots');
   }
   if(!reveal)closeHints();else showHints();
 }
 function sync(){
   const active=mq.matches&&document.body.classList.contains('rpg-page')&&!!q('.game-shell');
   document.body.classList.toggle('mobile-game',active);
   closeCombat();pouch(false);moveAudio();selection(selected,label,reveal);
 }
 function unavailable(){
   return q('#game-actions[aria-busy="true"]')||window.LostShadowsPresentation?.isPlaying();
 }
 document.addEventListener('click',e=>{
   if(!isMobile())return;
   const t=e.target;
   if(t.closest('[data-mobile-pouch]')){
     if(unavailable())return;
     pouch(!q('.world-scene')?.hasAttribute('data-mobile-pouch-open'));return;
   }
   if(t.closest('[data-mobile-pouch-close]')){pouch(false);return;}
   if(t.closest('[data-pouch-prev],[data-pouch-next]')){
     const cards=q('#scene-pouch .pouch-cards');
     if(cards)cards.scrollBy({left:(t.closest('[data-pouch-prev]')?-1:1)*Math.max(108,cards.clientWidth*.75),behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
     return;
   }
   if(t.closest('[data-mobile-reveal]')){
     pouch(false);q('#scene-pouch [data-puzzle-reveal]')?.click();return;
   }
   if(t.closest('[data-mobile-framing]')){
     q('[data-scene-framing-toggle]')?.click();
     q('#mobile-menu-panel[open]')?.close();return;
   }
   const menu=t.closest('[data-combat-menu]');
   if(menu){
     if(unavailable()||menu.disabled)return;
     const target=q(`#mobile-${menu.dataset.combatMenu==='magic'?'magic':'item'}-options`);
     const wasOpen=target?.hasAttribute('data-open');closeCombat();
     if(!wasOpen&&target){target.dataset.open='';menu.setAttribute('aria-expanded','true');}
     return;
   }
   if(t.closest('[data-combat-close]')){closeCombat();return;}
   if(!t.closest('.combat-options'))closeCombat();
   // Leave the drawer open for combinations. A separate Use on scene
   // control closes it without clearing the selected clue.
   if(t.closest('[data-open-panel]'))pouch(false);
 });
 document.addEventListener('submit',e=>{
   if(isMobile()&&e.target.id==='game-actions'){closeCombat();pouch(false);}
 });
 document.addEventListener('keydown',e=>{if(e.key==='Escape'){closeCombat();pouch(false);}});
 if(mq.addEventListener)mq.addEventListener('change',sync);else mq.addListener(sync);
 window.LostShadowsMobile={sync,selection,pouch};
 sync();
})();
