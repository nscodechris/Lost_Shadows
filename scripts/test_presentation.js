/* Dependency-free DOM contract test for the actual presentation script. */
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
class Element {
 constructor(tag='div'){this.tag=tag;this.children=[];this.dataset={};this.attributes={};this.classes=new Set();this.classList={add:(...v)=>v.forEach(x=>this.classes.add(x)),remove:(...v)=>v.forEach(x=>this.classes.delete(x))};this._text='';this.parent=null;}
 set textContent(v){this._text=v;if(this.className==='feedback-title')titles.push(v);}
 get textContent(){return this._text;}
 append(...nodes){for(const node of nodes){node.parent=this;this.children.push(node);}}
 remove(){if(this.parent)this.parent.children=this.parent.children.filter(x=>x!==this);this.parent=null;}
 setAttribute(k,v){this.attributes[k]=v;}getAttribute(k){return this.attributes[k]??null;}removeAttribute(k){delete this.attributes[k];}
 querySelector(){return null;}querySelectorAll(){return [];}
}
const titles=[],effects=[];const stage=new Element(),form=new Element(),hero=new Element(),meter=new Element(),label=new Element(),main=new Element(),body=new Element();
const actor=new Element();actor.dataset.activeHero='Elena';meter.max=14;meter.value=14;meter.previousElementSibling={querySelector:()=>label};hero.querySelector=selector=>selector==='progress.hp'?meter:null;
main.querySelector=selector=>({'#game-actions':form,'.battle-stage':stage,'[data-active-hero]':actor}[selector]||null);main.querySelectorAll=selector=>selector==='[data-hero-index="0"]'?[hero]:[];
const document={createElement:tag=>new Element(tag),querySelector:()=>null,querySelectorAll:()=>[],body};
const window={matchMedia:()=>({matches:true}),LostShadowsAudio:{effect:a=>effects.push(a)}};
let timers=[];const context={document,window,setTimeout:fn=>{timers.push(fn);return timers.length;},clearTimeout:()=>{}};
vm.runInNewContext(fs.readFileSync(require('node:path').join(__dirname,'../game/static/game/presentation.js'),'utf8'),context);
const ui=window.LostShadowsPresentation;
async function advance(promise){let done=false;promise.then(()=>done=true);for(let n=0;n<100&&!done;n++){if(timers.length)timers.shift()();await Promise.resolve();await Promise.resolve();}await promise;assert.equal(done,true);}
(async()=>{
 const events=[{kind:'hero_turn',text:'Cloud’s turn'},{kind:'hit',text:'Cloud strikes a Spider'},{kind:'enemy_turn',text:'Spider’s turn'},{kind:'enemy_hit',text:'Spider hits Cloud for 4 damage',side:'hero',index:0,hp:10},{kind:'status',text:'Cloud is poisoned'}];
 const playing=ui.beforeSwap(main,{combat:true,events});assert.equal(ui.isPlaying(),true);assert.equal(form.getAttribute('aria-busy'),'true');await advance(playing);
 assert.deepEqual(titles,events.filter(e=>e.kind!=='hero_turn').map(e=>e.text));assert.equal(meter.value,10);assert.equal(label.textContent,'10 / 14');assert.deepEqual(effects,['attack','attack']);assert.equal(stage.children.length,0);assert.equal(ui.isPlaying(),false);assert.equal(form.getAttribute('aria-busy'),null);
 await advance(ui.afterSwap(main,{combat:true},'attack'));assert.equal(titles.at(-1),'Elena’s turn');
 const count=titles.length;await ui.afterSwap(main,null,'target:0');assert.equal(titles.length,count);
 const skip=ui.beforeSwap(main,{combat:true,events});const skipButton=stage.children[0].children[2];skipButton.onclick();await advance(skip);assert.equal(titles.at(-1),'Cloud strikes a Spider');assert.equal(stage.children.length,0);
 const readRoot={querySelector:()=>({textContent:'{"revision":7,"events":[]}'})};assert.equal(ui.read(readRoot).revision,7);
 const manualPrefs={feedback:true,turns:false,damage:true,animations:false,speed:'manual'};
 window.LostShadowsPreferences={get:()=>manualPrefs};
 const manual=ui.beforeSwap(main,{combat:true,events:[{kind:'hero_turn',text:'Hidden turn'},{kind:'hit',text:'Manual first',amount:3},{kind:'heal',text:'Manual second',amount:2}]});
 assert.equal(titles.at(-1),'Manual first');
 const nextButton=stage.children[0].children[3];
 assert.equal(nextButton.hidden,false);
 nextButton.onclick();await Promise.resolve();await Promise.resolve();
 assert.equal(titles.at(-1),'Manual second');
 nextButton.onclick();await manual;
 assert.equal(stage.children.length,0);
 manualPrefs.feedback=false;
 const before=titles.length;
 await ui.beforeSwap(main,{combat:true,events});
 assert.equal(titles.length,before);
 console.log('PASS: sequence order, actual HP meter, next turn, targeting, skip, JSON parsing, manual advance and feedback preferences');
})().catch(err=>{console.error(err);process.exitCode=1;});
