/* A hero can be opened from the compact HUD or from the party/materia menus. */
window.LostShadowsCharacters = () => {};
(() => {
 let opener=null;
 document.addEventListener('click',e=>{
  const button=e.target.closest('[data-character]');
  if(button){const dialog=document.getElementById(button.dataset.character);if(dialog?.showModal&&!dialog.open){button.closest('dialog[open]')?.close();opener=button;dialog.showModal();}return;}
  const close=e.target.closest('[data-close-character]');if(close){close.closest('dialog')?.close();return;}
  if(e.target.matches('dialog.character-sheet[open]')){const r=e.target.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)e.target.close();}
 });
 document.addEventListener('close',e=>{if(e.target.matches('dialog.character-sheet')&&opener?.isConnected){if(!opener.closest('dialog')||opener.closest('dialog').open)opener.focus();else document.querySelector('.hero-open[data-character="'+e.target.id+'"]')?.focus();opener=null;}},true);
})();
