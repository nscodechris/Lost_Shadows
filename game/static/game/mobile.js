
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
   const dest=q('#settings-panel[open] .settings-audio-slot')||(isMobile()?slot:meta);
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
   if(active){
     all('dialog[open]').forEach(panel=>panelState(panel));
     all('#puzzle-panel:not([open]) .lock-entry input').forEach(i=>{if(!i.disabled){i.disabled=true;i.dataset.mobileLockDisabled='';}});
   }
   else all('#puzzle-panel .lock-entry input[data-mobile-lock-disabled]').forEach(i=>{i.disabled=false;delete i.dataset.mobileLockDisabled;});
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
 
 function inventoryView(panel,view){
   if(!panel?.querySelector('[data-inventory-tab]'))return;
   panel.dataset.inventoryView=view;
   all('[data-inventory-tab]',panel).forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.inventoryTab===view)));
 }
 function boxView(panel,shape){
   if(!panel?.querySelector('[data-box-tab]'))return;
   const box=all('[data-box-shape]',panel).find(b=>b.dataset.boxShape===shape);
   if(!box)return;
   panel.dataset.boxView=shape;delete panel.dataset.boxCluesOpen;
   all('[data-box-shape]',panel).forEach(b=>{
     b.toggleAttribute('data-box-active',b===box);
     const input=q('.lock-entry input',b);
     if(input){
       if(b!==box&&!input.disabled){input.disabled=true;input.dataset.mobileLockDisabled='';}
       if(b===box&&input.hasAttribute('data-mobile-lock-disabled')){input.disabled=false;delete input.dataset.mobileLockDisabled;}
     }
   });
   all('[data-box-tab]',panel).forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.boxTab===shape)));
   q('[data-box-clues]',panel)?.setAttribute('aria-expanded','false');
   const details=q('details',box);if(details){
     details.open=true;
     const summary=q('summary',details);
     if(summary&&!summary.hasAttribute("data-closeup-bound")){
       summary.dataset.closeupBound='';summary.setAttribute('aria-label','Enlarge lock illustration');
       summary.addEventListener('click',e=>{
         if(!isMobile())return;
         e.preventDefault();const zoom=!details.hasAttribute('data-lock-closeup');
         details.toggleAttribute('data-lock-closeup',zoom);
         summary.setAttribute('aria-label',zoom?'Restore complete lock illustration':'Enlarge lock illustration');
         window.LostShadowsExperience?.effect('select');
       });
     }
   }
   const entry=q('.lock-entry',box), input=entry?.querySelector('input');
   if(input&&!q('.lock-wheels',entry)){
     const wheels=document.createElement('div');wheels.className='mobile-only lock-wheels';wheels.setAttribute('aria-label','Four number wheels');
     if(!input.value)input.value='0000';
     entry.classList.add('interactive-lock');
     const keyboard=document.createElement('button');keyboard.type='button';keyboard.className='mobile-only lock-keyboard';keyboard.textContent='Keyboard';keyboard.setAttribute('aria-expanded','false');
     keyboard.addEventListener('click',()=>{const show=!entry.hasAttribute('data-keyboard-open');entry.toggleAttribute('data-keyboard-open',show);keyboard.setAttribute('aria-expanded',String(show));keyboard.textContent=show?'Use wheels':'Keyboard';if(show)input.focus();});
     entry.prepend(keyboard);
     const hint=document.createElement('p');hint.className='mobile-only lock-gesture-hint';hint.textContent='Swipe a wheel or tap its arrows.';entry.insertBefore(hint,entry.querySelector('button[form]'));

     const values=()=>/^[0-9]{4}$/.test(input.value)?input.value.split('').map(Number):[0,0,0,0];
     function paint(){const v=values();all('output',wheels).forEach((o,i)=>o.textContent=v[i]);}
     for(let i=0;i<4;i++){
       const wheel=document.createElement('div');wheel.className='lock-wheel';
       const output=document.createElement('output');output.setAttribute('aria-label',`Digit ${i+1}`);
       function step(delta){const v=values();v[i]=((v[i]+delta)%10+10)%10;input.value=v.join('');paint();window.LostShadowsExperience?.effect('wheel');if(window.LostShadowsExperience?.motion()&&output.animate)output.animate([{transform:'translateY('+Math.sign(delta)*5+'px)',opacity:.65},{transform:'translateY(0)',opacity:1}],{duration:130});}
       let start=null;
       output.addEventListener('pointerdown',e=>{if(!e.isPrimary||e.button!==0)return;start={id:e.pointerId,y:e.clientY};output.setPointerCapture?.(e.pointerId);});
       output.addEventListener('pointermove',e=>{if(!start||start.id!==e.pointerId)return;const delta=Math.trunc((start.y-e.clientY)/18);if(delta){step(delta);start.y-=delta*18;}});
       const release=e=>{if(start?.id===e.pointerId)start=null;};
       output.addEventListener('pointerup',release);output.addEventListener('pointercancel',release);output.addEventListener('lostpointercapture',release);
       for(const [delta,text] of [[1,'▲'],[-1,'▼']]){
         const b=document.createElement('button');b.type='button';b.textContent=text;
         b.setAttribute('aria-label',`${delta>0?'Increase':'Decrease'} digit ${i+1}`);
         b.addEventListener('click',()=>step(delta));wheel.append(b);
         if(delta>0)wheel.append(output);
       }
       wheels.append(wheel);
     }
     input.addEventListener('input',paint);entry.insertBefore(wheels,entry.querySelector('button[form]'));paint();
   }
 }
 function panelState(panel,action=''){
   if(!isMobile()||!panel)return;
   if(panel.id==='inventory-panel')inventoryView(panel,action.startsWith('puzzle:combine:')?'clues':panel.dataset.inventoryView||'supplies');
   if(panel.id==='puzzle-panel'){
     const shape=action==='rectangle_code'?'rectangle':action==='triangle_code'?'triangle':panel.dataset.boxView||q('[data-box-tab]',panel)?.dataset.boxTab;
     if(shape)boxView(panel,shape);
   }
   if(panel.id==='map-panel'&&q('[data-map-details]',panel)){
     delete panel.dataset.mapDetailsOpen;
     q('[data-map-details]',panel).setAttribute('aria-expanded','false');
     q('[data-map-details]',panel).textContent='Journey';
   }
   moveAudio();
 }
 document.addEventListener('click',e=>{
   if(!isMobile())return;
   const open=e.target.closest('[data-open-panel]');
   if(open){const panel=document.getElementById(open.dataset.openPanel);if(panel?.open)panelState(panel);}
   const tab=e.target.closest('[data-inventory-tab]');
   if(tab)inventoryView(tab.closest('dialog'),tab.dataset.inventoryTab);
   const box=e.target.closest('[data-box-tab]');
   if(box)boxView(box.closest('dialog'),box.dataset.boxTab);
   const clues=e.target.closest('[data-box-clues]');
   if(clues){const panel=clues.closest('dialog');const next=!panel.hasAttribute('data-box-clues-open');panel.toggleAttribute('data-box-clues-open',next);clues.setAttribute('aria-expanded',String(next));}
   const map=e.target.closest('[data-map-details]');
   if(map){const panel=map.closest('dialog');const next=!panel.hasAttribute('data-map-details-open');panel.toggleAttribute('data-map-details-open',next);map.setAttribute('aria-expanded',String(next));map.textContent=next?'Show map':'Journey';}
 });
 document.addEventListener('click',e=>{if(e.target.closest('[data-open-panel="settings-panel"]'))moveAudio();});
 document.addEventListener('close',e=>{
   if(e.target.id==='settings-panel')moveAudio();
   if(isMobile()&&e.target.id==='puzzle-panel')all('.lock-entry input',e.target).forEach(i=>{if(!i.disabled){i.disabled=true;i.dataset.mobileLockDisabled='';}});
 },true);
 window.LostShadowsMobile={sync,selection,pouch,panelState};

 sync();
})();
