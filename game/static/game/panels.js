/* Event delegation survives replacement of the adventure region. */
(() => {
 const openers=new WeakMap();
 document.addEventListener('click',e=>{
  const open=e.target.closest('[data-open-panel]');
  if(open){const dialog=document.getElementById(open.dataset.openPanel);if(dialog?.showModal&&!dialog.open){let opener=open;if(open.closest('#mobile-menu-panel[open]')){open.closest('dialog').close();opener=document.querySelector('.mobile-explore-dock [data-open-panel="mobile-menu-panel"], .battle-command-row [data-open-panel="mobile-menu-panel"]');}openers.set(dialog,opener);dialog.showModal();}return;}
  const close=e.target.closest('[data-close-panel]');
  if(close){close.closest('dialog')?.close();return;}
  if(e.target.matches('dialog.rpg-dialog[open]')){const r=e.target.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)e.target.close();}
 });
 document.addEventListener('close',e=>{if(!e.target.matches('dialog.rpg-dialog'))return;const opener=openers.get(e.target);openers.delete(e.target);if(opener?.isConnected&&!document.querySelector('dialog[open]'))opener.focus();},true);
})();

/* Inventory selection is deliberate: select a recipient, then confirm. */
(() => {
 document.addEventListener('click',e=>{
  const target=e.target.closest('[data-item-target]');
  if(target&&!target.disabled){
   const card=target.closest('.inventory-card');
   const confirm=card.querySelector('.item-confirm');
   card.querySelectorAll('[data-item-target]').forEach(b=>b.setAttribute('aria-pressed',String(b===target)));
   confirm.hidden=false;confirm.querySelector('.item-confirm-text').textContent=`Use ${target.dataset.itemLabel} on ${target.dataset.targetName}?`;
   const submit=confirm.querySelector('.item-confirm-button');submit.value=target.dataset.itemTarget;submit.disabled=false;submit.focus();
  }
  const cancel=e.target.closest('[data-cancel-item]');
  if(cancel){const card=cancel.closest('.inventory-card');const confirm=cancel.closest('.item-confirm');confirm.hidden=true;confirm.querySelector('button[type=submit]').disabled=true;card.querySelectorAll('[data-item-target]').forEach(b=>b.setAttribute('aria-pressed','false'));card.querySelector('summary').focus();}
  const journal=e.target.closest('[data-journal-all]');
  if(journal)journal.closest('dialog').querySelectorAll('details.journal-chapter').forEach(d=>d.open=journal.dataset.journalAll==='open');
 });
})();
