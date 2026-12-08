const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
function element(tag="button") {
  return {tag, dataset:{}, children:[], attrs:{}, listeners:{},
    append(e){this.children.push(e)},after(e){this.afterElement=e},
    setAttribute(k,v){this.attrs[k]=String(v)},getAttribute(k){return this.attrs[k]??null},
    addEventListener(k,f){(this.listeners[k]??=[]).push(f)},
    dispatch(k){for(const f of this.listeners[k]||[]) f()},
    textContent:"",value:""};
}
const audio=Object.assign(element("audio"),{dataset:{track:"town"},loop:true,volume:.3,
  paused:true,ended:false,currentTime:0,loads:0,plays:0,
  play(){this.paused=false;this.plays++;return Promise.resolve()},
  pause(){this.paused=true;this.dispatch("pause")},load(){this.loads++}});
Object.defineProperty(audio,"src",{get(){return this.attrs.src},set(v){this.attrs.src=v}});
audio.src="/music/town/?v=1";
const toggle=element(), output=element("output");
const doc={body:element("body"),getElementById(id){return {soundtrack:audio,"audio-toggle":toggle,"music-now-playing":output}[id]??null},createElement:element};
const store={};
const window={addEventListener(){}};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,"../game/static/game/audio.js"),"utf8"),{
  document:doc,window,sessionStorage:{getItem:k=>store[k],setItem:(k,v)=>store[k]=v},JSON,Math,Number
});
const controller=window.LostShadowsAudio;
toggle.dispatch("click");
assert.equal(audio.paused,false);
controller.switchTrack("town","/music/town/?v=1");
assert.equal(audio.loads,0);
controller.switchTrack("forest","/music/forest/?v=1");
assert.equal(audio.loads,1);
assert.equal(audio.dataset.track,"forest");
assert.match(output.textContent,/forest/);
controller.switchTrack("forest","/music/forest/?v=2");
assert.equal(audio.loads,2);
controller.switchTrack("victory","/music/victory/?v=1");
assert.equal(audio.loop,false);
controller.switchTrack("town","/music/town/?v=1");
assert.equal(audio.loop,true);
toggle.dispatch("click");
assert.equal(audio.paused,true);
let plays=audio.plays;
controller.switchTrack("forest","/music/forest/?v=1");
assert.equal(audio.plays,plays);
assert.equal(JSON.parse(store["lost-shadows-audio"]).on,false);
console.log("PASS: track routing, cache revisions, same-track continuity, victory one-shot and mute persistence");
