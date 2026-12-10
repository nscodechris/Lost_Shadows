/* Presentation only: no automatic game actions, ending acknowledgement is a normal POST. */
(() => {
 let timer=null;
 function next(root){const shots=[...root.querySelectorAll('.ending-shot')];let i=shots.findIndex(x=>!x.hidden);if(i<0)i=0;if(i>=shots.length-1){root.querySelector('[data-ending-next]').hidden=true;return;}shots[i].hidden=true;shots[i+1].hidden=false;if(i+1===shots.length-1)root.querySelector('[data-ending-next]').hidden=true;}
 function bind(){clearInterval(timer);const root=document.querySelector('[data-chapter-ending]');if(!root)return;if(!matchMedia('(prefers-reduced-motion: reduce)').matches&&window.LostShadowsPreferences?.get().motion!==false)timer=setInterval(()=>{if(!root.isConnected||document.hidden){clearInterval(timer);return;}next(root);if(root.querySelector('[data-ending-next]').hidden)clearInterval(timer);},6500);}
 document.addEventListener('click',e=>{const button=e.target.closest('[data-ending-next]');if(button){clearInterval(timer);next(button.closest('[data-chapter-ending]'));}});
 document.addEventListener('click',e=>{const open=e.target.closest('[data-film-open]');if(open){clearInterval(timer);const dialog=document.getElementById(open.dataset.filmOpen);if(dialog?.showModal){dialog.showModal();dialog.querySelector('video')?.play().catch(()=>{});}}if(e.target.closest('[data-film-close]'))e.target.closest('dialog')?.close();});
 document.addEventListener('close',e=>{if(e.target.matches('.chapter-film'))e.target.querySelector('video')?.pause();},true);
 window.LostShadowsChapter={bind};
 bind();
})();
