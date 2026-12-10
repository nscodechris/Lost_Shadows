(() => {
  const opening=document.getElementById('story-opening'), scene=document.getElementById('story-scene'), choice=document.getElementById('destiny-choice');
  const reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let timer, text='', offset=0;
  function typeInto(target, value, done=()=>{}) {
    clearInterval(timer); text=value; offset=0; target.textContent='';
    if(reduced){target.textContent=value;offset=value.length;done();return;}
    timer=setInterval(()=>{target.textContent=value.slice(0,++offset);if(offset>=value.length){clearInterval(timer);done();}},38);
  }
  if(!opening){const chapter=document.getElementById('chapter-text');if(chapter)typeInto(chapter,chapter.textContent);return;}
  const passages=JSON.parse(document.getElementById('story-passages').textContent), next=document.getElementById('story-next'), skip=document.getElementById('skip-story'), target=document.getElementById('typewriter');
  let index=0;
  opening.hidden=false; choice.hidden=true; skip.hidden=false;
  function showChoice(){clearInterval(timer);opening.hidden=true;scene.hidden=true;skip.hidden=true;choice.hidden=false;choice.querySelector('button').focus();}
  function showScene(){document.querySelectorAll('[data-prologue-frame]').forEach((frame,i)=>frame.hidden=i!==index);opening.hidden=true;scene.hidden=false;document.getElementById('story-number').textContent=`Prologue · ${index+1} / ${passages.length}`;next.textContent='Reveal text';typeInto(target,passages[index],()=>{next.textContent='Continue →';});next.focus();}
  document.getElementById('begin-story').addEventListener('click',()=>{const audio=document.getElementById('soundtrack');if(audio&&audio.paused)document.getElementById('audio-toggle').click();showScene();});
  next.addEventListener('click',()=>{if(offset<text.length){clearInterval(timer);target.textContent=text;offset=text.length;next.textContent='Continue →';return;}index++;if(index>=passages.length)showChoice();else showScene();});
  skip.addEventListener('click',showChoice);
})();
