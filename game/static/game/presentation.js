/* Server-confirmed presentation events, not a second combat engine. */
(() => {
 let playing=false, toastTimer=null;
 const prefs=()=>window.LostShadowsPreferences?.get()||{feedback:true,turns:true,damage:true,animations:true,speed:"2500"};
 const reduced=()=>!prefs().animations||window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
 const labels={hero_turn:'Your turn',enemy_turn:'Enemy turn',hit:'Physical attack',magic:'Magic attack',enemy_hit:'Damage taken',miss:'Miss / resisted',heal:'Recovery',status:'Status effect',defeated:'Defeated',victory:'Victory',defeat:'Defeat',escape:'Escape',reward:'Progression',encounter:'Encounter',travel:'New location',info:'Adventure update'};
 const node=(tag,cls,text)=>{const el=document.createElement(tag);if(cls)el.className=cls;if(text!==undefined)el.textContent=text;return el;};
 function read(root){try{return JSON.parse(root.querySelector('#action-feedback-data')?.textContent||'null');}catch(_){return null;}}
 function animateGil(el){
  const start=Number(el.dataset.gilStart),end=Number(el.dataset.gilEnd);
  if(!Number.isFinite(start)||!Number.isFinite(end))return;
  const set=n=>{el.textContent=Math.round(n).toLocaleString('en-US')+' gil';};
  if(reduced()||!window.requestAnimationFrame){set(end);return;}
  let first;set(start);
  const tick=t=>{if(!el.isConnected)return;if(first===undefined)first=t;const progress=Math.min(1,(t-first)/1200);set(start+(end-start)*(1-(1-progress)**3));if(progress<1)window.requestAnimationFrame(tick);};
  window.requestAnimationFrame(tick);
 }
 function clearToast(){clearTimeout(toastTimer);document.querySelectorAll('.adventure-toast').forEach(e=>e.remove());}
 function sceneNotice(root,events){
  if(!events?.length||root.querySelector('.chapter-trial,.scene-challenge,.victory-overlay,.scene-conversation:not(.scene-action-overlay),.chest-result,.discovery-reward')||document.querySelector('dialog[open]'))return;
  const stage=root.querySelector('.scene-art-plane')||root.querySelector('.scene-illustration');
  const relevant=events.filter(e=>e.kind!=='travel');
  if(!stage||!relevant.length)return;
  clearToast();
  const el=node('aside','adventure-toast scene-notice');el.setAttribute('role','status');
  el.append(node('small','feedback-kicker','Discovery'));
  for(const event of relevant.slice(-4))el.append(node('p','',event.text));
  const close=node('button','scene-result-close','Continue exploring');close.type='button';close.onclick=()=>el.remove();el.append(close);
  stage.append(el);
 }
 function toast(events){if(!events?.length)return;clearToast();const last=events.slice(-4);const el=node('aside','adventure-toast');el.setAttribute('role','status');el.setAttribute('aria-live','polite');el.append(node('small','feedback-kicker',labels[last[0].kind]||'Adventure update'));for(const event of last)el.append(node('p','',event.text));const close=node('button','toast-close','×');close.type='button';close.setAttribute('aria-label','Dismiss update');close.onclick=()=>el.remove();el.append(close);(document.querySelector('dialog[open]')||document.body).append(el);toastTimer=setTimeout(()=>el.remove(),5200);}
 function updateMeter(root,event){
  if(event.hp===undefined||event.index===undefined)return;
  const resource=event.resource||'hp';
  const elements=event.side==='enemy'?root.querySelectorAll(`.enemy-target[value="target:${event.index}"]`):root.querySelectorAll(`[data-hero-index="${event.index}"]`);
  for(const el of elements){const meter=el.querySelector(event.side==='enemy'?'progress':`progress.${resource}`);if(!meter)continue;meter.value=event.hp;
   const label=event.side==='enemy'?el.querySelector('.enemy-label small:last-child'):meter.previousElementSibling?.querySelector('span:last-child');
   if(label)label.textContent=`${event.hp} / ${meter.max}${event.side==='enemy'?' HP':''}`;
   if(event.hp===0&&resource==='hp')el.classList.add('feedback-fallen');
  }
 }
 function turnEvent(root){const name=root.querySelector('[data-active-hero]')?.dataset.activeHero;return name?{kind:'hero_turn',text:`${name}’s turn`,actor:name}:null;}
 async function play(root,events){
  if(!events?.length)return;
  const stage=root.querySelector('.battle-stage');if(!stage){toast(events);return;}
  if(playing)return;const settings=prefs();if(!settings.feedback)return;events=events.filter(e=>settings.turns||!e.kind.endsWith("_turn"));if(!events.length)return;clearToast();playing=true;
  const overlay=node('div','battle-feedback');const card=node('div','battle-feedback-card');const kicker=node('small','feedback-kicker');const title=node('strong','feedback-title');const detail=node('span','feedback-detail');const count=node('span','feedback-count');const skip=node('button','feedback-skip','Skip sequence ›');skip.type='button';
  card.setAttribute('role','status');card.setAttribute('aria-live','polite');card.setAttribute('aria-atomic','true');const amount=node('strong','feedback-amount');card.append(kicker,title,detail,amount);const next=node('button','feedback-next','Continue ›');next.type='button';next.hidden=settings.speed!=='manual';overlay.append(card,count,skip,next);stage.append(overlay);const form=root.querySelector('#game-actions');const alreadyBusy=form?.getAttribute('aria-busy');form?.setAttribute('aria-busy','true');root.classList.add('presenting-battle');
  let skipped=false,release=null;
  skip.onclick=()=>{skipped=true;release?.();};next.onclick=()=>release?.();
  const wait=ms=>new Promise(resolve=>{const timer=ms==='manual'?null:setTimeout(()=>{release=null;resolve();},Number(ms));release=()=>{if(timer!==null)clearTimeout(timer);release=null;resolve();};});
  try{
   for(let i=0;i<events.length&&!skipped;i++){
    const e=events[i];card.dataset.kind=e.kind;kicker.textContent=labels[e.kind]||'Adventure update';title.textContent=e.text;detail.textContent=e.hp!==undefined?`${e.hp} ${(e.resource||'hp').toUpperCase()} remaining`:'';amount.textContent=settings.damage&&e.amount!==undefined&&['hit','magic','enemy_hit','heal'].includes(e.kind)?`${e.kind==='heal'?'+':'−'}${e.amount} ${(e.resource||'hp').toUpperCase()}`:'';amount.dataset.kind=e.kind;updateMeter(root,e);count.textContent=events.length>1?`${i+1} / ${events.length}`:'';
    if(!reduced()){card.classList.remove('feedback-pop');void card.offsetWidth;card.classList.add('feedback-pop');}
    if(e.kind==='hit'||e.kind==='magic'||e.kind==='enemy_hit'){if(!reduced()){stage.classList.remove('feedback-impact');void stage.offsetWidth;stage.classList.add('feedback-impact');}window.LostShadowsAudio?.effect(e.kind==='magic'?'magic':'attack');}
    await wait(settings.speed);
   }
  }finally{overlay.remove();stage.classList.remove('feedback-impact');root.classList.remove('presenting-battle');if(!alreadyBusy)form?.removeAttribute('aria-busy');playing=false;}
 }
 window.LostShadowsPresentation={read,isPlaying:()=>playing,clearToast,
  async beforeSwap(root,feedback){if(feedback?.combat&&root.querySelector('.battle-stage'))await play(root,feedback.events.filter(e=>e.kind!=='hero_turn'));},
  async afterSwap(root,feedback,action=''){
   if(feedback?.encounter){await play(root,feedback.events.filter(e=>e.kind!=='hero_turn'));}
   else if(feedback&&!feedback.combat)sceneNotice(root,feedback.events);
   root.querySelectorAll('[data-gil-start]').forEach(animateGil);
   root.querySelectorAll('[data-xp-start]').forEach(bar=>{
      const start=Number(bar.dataset.xpStart.replace(',','.')),end=Number(bar.dataset.xpEnd.replace(',','.'));
      if(reduced()||!bar.animate){bar.style.width=end+'%';return;}
      const frames=bar.dataset.levelUp==='yes'?[{width:start+'%',offset:0},{width:'100%',offset:.48},{width:'0%',offset:.49},{width:end+'%',offset:1}]:[{width:start+'%'},{width:end+'%'}];
      bar.style.width=end+'%';bar.animate(frames,{duration:1200,easing:'ease-in-out'});
   });
   const event=turnEvent(root);if(event&&!action.startsWith('target:')&&(feedback?.combat||feedback?.encounter||!action))await play(root,[event]);
  }};
 // A native POST or a reload can display the server's one-shot feedback too.
 const root=document.querySelector('main.container');if(root?.querySelector('#game-actions')){const feedback=read(root);if(feedback?.combat){if(root.querySelector('.battle-stage'))play(root,feedback.events.filter(e=>e.kind!=='hero_turn')).then(()=>window.LostShadowsPresentation.afterSwap(root,feedback));else window.LostShadowsPresentation.afterSwap(root,feedback);}else window.LostShadowsPresentation.afterSwap(root,feedback);}
})();
