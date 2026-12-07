/* Replace only the game region, keeping the soundtrack alive. Native form
 * submission remains the fallback when the browser lacks enhancement support. */
(() => {
 let busy=false,uncertain=false;
 document.addEventListener('submit',async e=>{
  const form=e.target, button=e.submitter;
  if(form.id!=='game-actions'||document.querySelector('[data-cinematic]'))return;
  if(!button||!window.fetch)return;
  // Form controls named "action" shadow form.action (RadioNodeList).
  // Read the URL attribute, not the named property. External form-associated
  // buttons (map, character sheet) belong to this same form.
  const endpoint=button.getAttribute('formaction')??form.getAttribute('action');
  if(!endpoint||!button.name)return;
  const url=new URL(endpoint,document.baseURI);
  if(url.origin!==location.origin)return;
  e.preventDefault();if(busy||uncertain)return;busy=true;
  const data=new FormData(form);data.set(button.name,button.value);
  form.setAttribute('aria-busy','true');
  const action=String(data.get('action')||'');
  const openSheet=button.closest('dialog[open]')?.id;
  const fromMap=button.closest('.world-map');
  if(action==='attack'||action.startsWith('magic')||action==='open_chest'||action.startsWith('buy'))window.LostShadowsAudio?.effect(action);
  try {
   const response=await fetch(url.href,{method:'POST',body:data,credentials:'same-origin',redirect:'follow'});
   // A failed POST may have committed; never retry the action automatically.
   if(!response.ok)throw Error(`Request failed (${response.status})`);
   const doc=new DOMParser().parseFromString(await response.text(),'text/html');
   const next=doc.querySelector('main.container'), main=document.querySelector('main.container');
   if(!next||!main||!next.querySelector('#game-actions')){location.assign(response.url);return;}
   const audio=document.getElementById('soundtrack'), incoming=next.querySelector('#soundtrack');
   if(audio&&incoming){incoming.remove();window.LostShadowsAudio?.switchTrack(incoming.dataset.track,incoming.getAttribute('src'));}
   main.replaceWith(next);document.title=doc.title;
   if(response.url!==location.href)history.replaceState(null,'',response.url);
   window.LostShadowsAudio?.bind();window.LostShadowsCharacters?.();
   next.querySelector('.scene')?.classList.add('scene-enter');
   if(action==='attack'||action.startsWith('magic'))next.querySelector('.enemy-lineup')?.classList.add('impact');
   const sheet=openSheet&&document.getElementById(openSheet);
   if(sheet&&openSheet!=='map-panel'&&typeof sheet.showModal==='function'){sheet.showModal();const notice=next.querySelector('.notice');if(notice)sheet.querySelector('.rpg-dialog-content, .sheet-header')?.prepend(notice);if(openSheet==='inventory-panel'&&action.startsWith('use:')){const result=next.querySelector('.discovery-feedback');if(result&&!notice){const feedback=result.cloneNode(true);sheet.querySelector('.rpg-dialog-content')?.prepend(feedback);}const item=action.split(':')[2];[...sheet.querySelectorAll('[data-item]')].find(d=>d.dataset.item===item)?.setAttribute('open','');}}
   else if(fromMap){const heading=next.querySelector('.scene-top');heading?.setAttribute('tabindex','-1');heading?.focus();heading?.scrollIntoView({block:'start'});}
  } catch(err) {
   uncertain=true;
   console.error('Lost Shadows action failed; reload to read the saved state.',err);
   const status=document.createElement('p');status.className='notice';status.setAttribute('role','alert');
   status.textContent='The action could not be confirmed. Reload the adventure to see your saved progress before trying again.';
   const reload=document.createElement('button');reload.type='button';reload.textContent='Reload adventure';reload.addEventListener('click',()=>location.reload());status.append(' ',reload);
   const modal=document.querySelector('dialog[open]'); (modal||document.querySelector('main.container'))?.prepend(status);
  } finally{busy=false;form.removeAttribute('aria-busy');}
 });
})();
