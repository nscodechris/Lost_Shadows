/* Replace only the game region, keeping the soundtrack alive. Native form
 * submission remains the fallback when the browser lacks enhancement support. */
(() => {
 let busy=false,uncertain=false;

 // Keep the illustrated coordinate plane and visible hotspot targets in sync.
 // If a cropped object is outside the viewport, its labeled edge marker remains
 // usable; Full painting reveals the exact original object position.
 const framingKey='lost-shadows:scene-framing:'+document.body.dataset.player;
 let framing='';try{const saved=localStorage.getItem(framingKey);if(['fill','original'].includes(saved))framing=saved;}catch(_){}
 const mobileKey=framingKey+':mobile';
 let mobileFraming='';try{const saved=localStorage.getItem(mobileKey);if(['fill','original'].includes(saved))mobileFraming=saved;}catch(_){}
 const mobileMode=()=>mobileFraming||(['crossing','town','forest','mountains','snow','castle_approach','item_shop','weapon_shop','materia_shop','inn','reception'].includes(document.querySelector('.world-scene')?.dataset.scene)?'fill':'original');
 const original=()=>document.body.classList.contains('mobile-game')?mobileMode()==='original':framing==='original'||(!framing&&innerWidth<=650);
 let resizeObserver, battleObserver, frameRequest=0;
 function fitBattle(){
  const scene=document.querySelector('.battle-scene'),stage=scene?.querySelector('.battle-stage'),image=stage?.querySelector('.battle-terrain');
  if(!scene||!stage||!image)return;
  if(document.body.classList.contains('mobile-game')||!matchMedia('(min-width:1000px) and (min-height:601px)').matches||document.body.dataset.battleArt==='immersive'){
   scene.style.removeProperty('--battle-fit-width');delete scene.dataset.wideCommandRail;return;
  }
  const ratio=image.naturalWidth&&image.naturalHeight?image.naturalWidth/image.naturalHeight:16/9;
  const w=Math.max(0,scene.clientWidth),h=stage.clientHeight;
  if(!w||!h)return;
  const artWidth=Math.round(Math.min(w-260,h*ratio));
  const next=artWidth+'px';
  if(scene.style.getPropertyValue('--battle-fit-width')!==next)scene.style.setProperty('--battle-fit-width',next);
  if(w-artWidth>=335)scene.dataset.wideCommandRail='';else delete scene.dataset.wideCommandRail;
 }
 function updateFraming(){
  fitBattle();
  const mode=document.body.classList.contains('mobile-game')?mobileMode():framing;
  if(mode)document.body.dataset.sceneFraming=mode;else delete document.body.dataset.sceneFraming;
  document.querySelectorAll('[data-scene-framing-toggle]').forEach(button=>{
   button.textContent=original()?'Fill scene':'Full painting';button.setAttribute('aria-pressed',String(original()));
   document.querySelectorAll('[data-mobile-framing]').forEach(mobile=>{if(!mobile.classList.contains('mobile-frame-icon'))mobile.textContent=button.textContent;else{mobile.title=button.textContent;mobile.setAttribute('aria-label',button.textContent);}mobile.setAttribute('aria-pressed',String(original()));});
  });
  const plane=document.querySelector('.scene-art-plane'),map=plane?.querySelector('.puzzle-map');
  if(!map)return;
  const image=map.querySelector('img');
  if(image?.naturalWidth&&image.naturalHeight)map.style.setProperty('--painting-ratio',String(image.naturalWidth/image.naturalHeight));
  const p=plane.getBoundingClientRect(),m=map.getBoundingClientRect();
  if(!m.width||!m.height)return;
  const mobile=document.body.classList.contains('mobile-game'), placed=[];
  const controls=mobile?[...plane.closest('.world-scene').querySelectorAll('.scene-top button')].filter(e=>e.getClientRects().length).map(e=>e.getBoundingClientRect()):[];
  map.querySelectorAll('.puzzle-hotspot').forEach(button=>{
   const x=parseFloat(button.style.getPropertyValue('--x')), y=parseFloat(button.style.getPropertyValue('--y'));
   if(!Number.isFinite(x)||!Number.isFinite(y))return;
   const bx=m.left+m.width*x/100,by=m.top+m.height*y/100;
   const edge=!original()&&(bx<p.left+22||bx>p.right-22||by<p.top+22||by>p.bottom-22);
   button.classList.toggle('framing-edge',edge);
   if(!button.dataset.framingTitle)button.dataset.framingTitle=button.title||button.getAttribute('aria-label')||'Scene object';
   button.title=button.dataset.framingTitle+(edge?' — at edge of view; select Full painting to see its exact position':'');
   const r=button.getBoundingClientRect();
   const marginX=Math.min(p.width/2,Math.max(22,r.width/2+3)),marginY=Math.min(p.height/2,Math.max(22,r.height/2+3));
   const clamp=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
   let vx=clamp(bx,p.left+marginX,p.right-marginX),vy=clamp(by,p.top+marginY,p.bottom-marginY);
   if(mobile){
    const bounds=original()?{left:Math.max(p.left,m.left),right:Math.min(p.right,m.right),top:Math.max(p.top,m.top),bottom:Math.min(p.bottom,m.bottom)}:p;
    const clampX=x=>clamp(x,bounds.left+22,bounds.right-22),clampY=y=>clamp(y,bounds.top+22,bounds.bottom-22);
    vx=clampX(bx);vy=clampY(by);
    const free=(x,y)=>placed.every(a=>Math.abs(a.x-x)>=44||Math.abs(a.y-y)>=44)&&controls.every(a=>x+22<=a.left||x-22>=a.right||y+22<=a.top||y-22>=a.bottom);
    if(!free(vx,vy)){
     const candidates=[];
     for(const distance of [24,36,48,60])for(let k=0;k<8;k++){const angle=k*Math.PI/4;const x=clampX(bx+Math.cos(angle)*distance),y=clampY(by+Math.sin(angle)*distance);if(free(x,y))candidates.push({x,y,d:Math.hypot(x-bx,y-by)});}
     candidates.sort((a,b)=>a.d-b.d);if(candidates.length){vx=candidates[0].x;vy=candidates[0].y;}
    }
    placed.push({x:vx,y:vy});
   }
   const leader=Math.hypot(bx-vx,by-vy);
   button.classList.toggle('mobile-offset-point',mobile&&!edge&&leader>8);
   if(mobile&&!edge&&leader>8){button.style.setProperty('--leader-length',leader+'px');button.style.setProperty('--leader-angle',Math.atan2(by-vy,bx-vx)+'rad');}
   button.style.setProperty('--framed-x',((original()&&!mobile?bx:vx)-m.left)+'px');
   button.style.setProperty('--framed-y',((original()&&!mobile?by:vy)-m.top)+'px');
  });
 }
 function queueFraming(){cancelAnimationFrame(frameRequest);frameRequest=requestAnimationFrame(updateFraming);}
 function bindFraming(){
  resizeObserver?.disconnect();battleObserver?.disconnect();
  const battle=document.querySelector('.battle-scene'),stage=battle?.querySelector('.battle-stage');
  if(battle&&stage&&window.ResizeObserver){battleObserver=new ResizeObserver(queueFraming);battleObserver.observe(battle);battleObserver.observe(stage);}
  stage?.querySelector('.battle-terrain')?.addEventListener('load',queueFraming,{once:true});
  const plane=document.querySelector('.scene-art-plane');
  if(plane&&window.ResizeObserver){resizeObserver=new ResizeObserver(queueFraming);resizeObserver.observe(plane);}
  plane?.querySelector('.puzzle-map > img')?.addEventListener('load',queueFraming,{once:true});
  queueFraming();
 }
 window.addEventListener('resize',queueFraming);
 if(window.MutationObserver)new MutationObserver(queueFraming).observe(document.body,{attributes:true,attributeFilter:['data-battle-art']});
 document.addEventListener('click',e=>{
  if(e.target.closest('[data-scene-framing-toggle]')){
   if(document.body.classList.contains('mobile-game')){mobileFraming=original()?'fill':'original';try{localStorage.setItem(mobileKey,mobileFraming);}catch(_){}}
   else{framing=original()?'fill':'original';try{localStorage.setItem(framingKey,framing);}catch(_){}}
   queueFraming();
  }else if(e.target.closest('[data-puzzle-reveal]'))queueFraming();
 });
 bindFraming();

 document.addEventListener('click',e=>{
  const toggle=e.target.closest('[data-toggle-scene-dialogue]');
  if(!toggle)return;
  const panel=toggle.closest('[data-scene]')?.querySelector('.scene-context');
  if(!panel)return;
  panel.hidden=!panel.hidden;
  toggle.setAttribute('aria-expanded',String(!panel.hidden));
  toggle.textContent=panel.hidden?'Show dialogue':'Hide dialogue';
 });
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
  e.preventDefault();if(busy||uncertain||window.LostShadowsPresentation?.isPlaying())return;busy=true;window.LostShadowsPresentation?.clearToast();
  const data=new FormData(form);data.set(button.name,button.value);
  form.setAttribute('aria-busy','true');
  const action=String(data.get('action')||'');
  const openSheet=button.dataset.returnPanel||button.closest('dialog[open]')?.id;
  const fromMap=button.closest('.world-map');
  if(action==='open_chest'||action.startsWith('buy'))window.LostShadowsAudio?.effect(action);
  try {
   const response=await fetch(url.href,{method:'POST',body:data,credentials:'same-origin',redirect:'follow'});
   // A failed POST may have committed; never retry the action automatically.
   if(!response.ok)throw Error(`Request failed (${response.status})`);
   const doc=new DOMParser().parseFromString(await response.text(),'text/html');
   const next=doc.querySelector('main.container'), main=document.querySelector('main.container');
   if(!next||!main||!next.querySelector('#game-actions')){location.assign(response.url);return;}
   const feedback=window.LostShadowsPresentation?.read(next);
   await window.LostShadowsPresentation?.beforeSwap(main,feedback);
   const audio=document.getElementById('soundtrack'), incoming=next.querySelector('#soundtrack');
   if(audio&&incoming){incoming.remove();window.LostShadowsAudio?.switchTrack(incoming.dataset.track,incoming.getAttribute('src'),incoming.loop);}
   // Decode the incoming painting before touching the visible scene. Reuse an
   // already displayed image for same-location interactions.
   const painting=next.querySelector('.puzzle-map > img, .battle-terrain');
   const oldPainting=main.querySelector('.puzzle-map > img, .battle-terrain');
   if(painting&&oldPainting&&painting.getAttribute('src')===oldPainting.getAttribute('src')){
     painting.replaceWith(oldPainting);
   }else if(painting){
     const preload=new Image();preload.src=painting.src;
     try{await preload.decode();}catch(_){}
   }
   const scroll=window.scrollY;
   const sceneChanged=main.querySelector('[data-scene]')?.dataset.scene!==next.querySelector('[data-scene]')?.dataset.scene;
   main.replaceWith(next);document.title=doc.title;bindFraming();
   window.scrollTo({top:0,left:0,behavior:'instant'});
   if(response.url!==location.href)history.replaceState(null,'',response.url);
   window.LostShadowsAudio?.bind();window.LostShadowsCharacters?.();window.LostShadowsPreferences?.clear();window.LostShadowsMobile?.sync();queueFraming();

   const sheet=openSheet&&document.getElementById(openSheet);
   if(sheet&&openSheet!=='map-panel'&&!(openSheet==='puzzle-panel'&&next.querySelector('.battle-stage'))&&typeof sheet.showModal==='function'){sheet.showModal();window.LostShadowsMobile?.panelState(sheet,action);const notice=next.querySelector('.notice');if(notice)sheet.querySelector('.rpg-dialog-content, .sheet-header')?.prepend(notice);if(openSheet==='inventory-panel'&&action.startsWith('puzzle:combine:')){
     const reward=next.querySelector('.discovery-reward');const content=sheet.querySelector('.rpg-dialog-content');
     if(reward){reward.classList.add('inventory-discovery');content?.prepend(reward);}
     else if(!notice&&feedback?.events?.length){const status=document.createElement('p');status.className='notice';status.setAttribute('role','status');status.textContent=feedback.events.at(-1).text;content?.prepend(status);}
    }
    if(openSheet==='puzzle-panel'&&['rectangle_code','triangle_code'].includes(action)){
     const reward=next.querySelector('.discovery-reward');if(reward){reward.classList.add('inventory-discovery');sheet.querySelector('.rpg-dialog-content')?.prepend(reward);}
    }
    if(openSheet==='inventory-panel'&&action.startsWith('use:')){const result=next.querySelector('.discovery-feedback');if(result&&!notice){const feedback=result.cloneNode(true);sheet.querySelector('.rpg-dialog-content')?.prepend(feedback);}const item=action.split(':')[2];[...sheet.querySelectorAll('[data-item]')].find(d=>d.dataset.item===item)?.setAttribute('open','');}}
   else if(fromMap){const heading=next.querySelector('.scene-top');heading?.setAttribute('tabindex','-1');heading?.focus();}
   await window.LostShadowsPresentation?.afterSwap(next,feedback,action);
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
