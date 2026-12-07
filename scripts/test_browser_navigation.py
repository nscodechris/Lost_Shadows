#!/usr/bin/env python3
"""Chromium regression for browser DOM form-name shadowing.
Run: python -m pip install playwright; python -m playwright install chromium;
     python scripts/test_browser_navigation.py
Fixture uses real browser DOM form submissions and production JS with mocked fetch responses; not a Django integration test.
"""
import os
import pathlib
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

ROOT=pathlib.Path(__file__).resolve().parents[1]
STATIC=ROOT/'game/static/game'
POSTS=[]
REV=0
HTML='''<!doctype html><html><head><link rel="stylesheet" href="/style.css"></head><body><main class="container"><div class="game-heading"><h1>Abreheim</h1></div><audio id="soundtrack" data-track="town"></audio><form id="game-actions" action="/adventures/1/action/" method="post"><input name="csrfmiddlewaretoken" value="test-token" type="hidden"><input name="revision" value="{rev}" type="hidden"><section class="scene panel art-town world-scene" data-scene="town"><div class="scene-top">Abreheim</div><div class="town-illustration"><img src="/town.webp" alt="Abreheim"></div><div class="scene-copy world-copy"><h2>Abreheim</h2><p>The small town reminds you of home. A girl holding an umbrella watches you.</p><div class="world-choices destination-menu"><button name="action" value="go:item_shop">Enter item shop · Lisa</button><button name="action" value="go:weapon_shop">Enter weapon shop · Ophelia</button><button name="action" value="go:materia_shop">Enter materia shop · Mystica</button><button name="action" value="go:inn">Enter the inn</button><button name="action" value="go:umbrella">Talk to umbrella girl</button><button name="action" value="go:alley">Enter the alley</button><button name="action" value="crossing">Leave town</button></div></div></section><button name="action" value="attack">Attack</button><button name="action" value="magic:fire">Fire</button><button name="action" value="target:1">Target</button><input name="rectangle_code" value="1234"><button name="action" value="rectangle_code">Open box</button><button name="action" value="ttt:cell:4">Play centre</button><button name="action" value="fail">Fail</button></form><section class="panel padded"><div class="map-frame"><div class="map-heading">THE ABREHEIM REGION</div><div class="world-map"><img class="map-terrain" src="/region-map.svg"><div class="map-compass">N<br>✥</div>{nodes}</div></div></section><dialog id="hero-sheet-0"><button type="button" data-close-character>Close</button><button form="game-actions" name="action" value="use:0:potion">Use potion</button></dialog><button data-character="hero-sheet-0" type="button">Cloud</button></main><script src="/characters.js"></script><script src="/navigation.js"></script></body></html>'''
NODES=''.join(f'<button form="game-actions" name="action" value="{a}" class="map-node {p} {"here" if p=="west" else ""}" {"disabled" if p=="west" else ""}><span class="map-pin">{icon}</span><span class="map-label">{name}<small>{"You are here" if p=="west" else "Travel here"}</small></span></button>' for a,p,name,icon in [('go:mountains','north','Northern Mountains','▲'),('town','west','Abreheim','⌂'),('crossing','center','The Crossing','✦'),('go:forest','east','Eastern Forest','♧'),('go:snow','south','Southern Snow','❄')])
def main():
 import base64
 with sync_playwright() as pw:
  kwargs={'headless':True,'args':['--no-sandbox']}
  if os.getenv('CHROMIUM_PATH'):kwargs['executable_path']=os.environ['CHROMIUM_PATH']
  browser=pw.chromium.launch(**kwargs);page=browser.new_page(viewport={'width':1366,'height':1000})
  # The execution environment prohibits browser network navigation. Use real
  # DOM and production event handler with a controlled fetch response.
  html=HTML.replace('<link rel="stylesheet" href="/style.css">','<base href="https://lost-shadows.test/adventures/1/"><style>'+ (STATIC/'style.css').read_text()+'</style>').replace('<script src="/characters.js"></script><script src="/navigation.js"></script>','')
  for file,mime in [('town.webp','image/webp'),('region-map.svg','image/svg+xml')]:
   html=html.replace('src="/'+file+'"','src="data:'+mime+';base64,'+base64.b64encode((STATIC/file).read_bytes()).decode()+'"')
  fixture=html.replace('{rev}','REVISION_PLACEHOLDER').replace('{nodes}',NODES)
  page.set_content(fixture.replace('REVISION_PLACEHOLDER','0'))
  page.add_script_tag(content=(STATIC/'characters.js').read_text())
  assert page.evaluate("document.querySelector('#game-actions').action instanceof RadioNodeList"), 'Fixture must reproduce original name collision'
  page.evaluate("""(html)=>{window.fixture=html;window.posts=[];window.rev=0;window.audioOriginal=document.querySelector('#soundtrack');document.body.append(window.audioOriginal);window.LostShadowsAudio={bind(){},switchTrack(){},effect(){}};window.fetch=async (url,options)=>{const fields=Object.fromEntries(options.body);window.posts.push({url,fields});if(fields.action==='fail')return {ok:false,status:404};if(url!=='https://lost-shadows.test/adventures/1/action/'||fields.revision!==String(window.rev))return {ok:false,status:409};window.rev++;return {ok:true,url:'https://lost-shadows.test/adventures/1/',text:async()=>window.fixture.replace('REVISION_PLACEHOLDER',String(window.rev))}}}""",fixture)
  # Inject location only as a lexical test double; the shipped code is unchanged.
  page.add_script_tag(content="{const location={origin:'https://lost-shadows.test',href:'https://lost-shadows.test/adventures/1/',reload(){window.reloadRequested=true},assign(){throw Error('Unexpected redirect')}};"+(STATIC/'navigation.js').read_text()+"}")
  def click(selector,action):
   n=page.evaluate('window.posts.length');page.locator(selector).click();page.wait_for_function('(rev)=>document.querySelector(\'input[name=revision]\').value===String(rev)',arg=n+1,timeout=5000)
   posts=page.evaluate('window.posts');assert len(posts)==n+1;post=posts[-1];assert post['url']=='https://lost-shadows.test/adventures/1/action/',post;assert post['fields']['action']==action,post;assert post['fields']['csrfmiddlewaretoken']=='test-token';assert page.evaluate("document.querySelector('#soundtrack')===window.audioOriginal")
   print('PASS:',action)
  for action in ('go:item_shop','go:inn','attack','magic:fire','target:1','rectangle_code','ttt:cell:4'):
   click(f'#game-actions button[value="{action}"]',action)
  assert page.evaluate('window.posts[5].fields.rectangle_code')=='1234'
  click('.world-map button[value="crossing"]','crossing')
  page.get_by_role('button',name='Cloud',exact=True).click();click('dialog button[value="use:0:potion"]','use:0:potion');assert page.locator('dialog').evaluate('(d)=>d.open');page.get_by_role('button',name='Close',exact=True).click()
  n=page.evaluate('window.posts.length');page.evaluate("let f=document.getElementById('game-actions'),b=f.querySelector('[value=attack]');f.requestSubmit(b);f.requestSubmit(b)");page.wait_for_function('(rev)=>document.querySelector(\'input[name=revision]\').value===String(rev)',arg=n+1);assert page.evaluate('window.posts.length')==n+1;print('PASS: double-submit blocked')
  n=page.evaluate('window.posts.length');page.locator('button[value=fail]').click();page.get_by_role('alert').wait_for();assert page.evaluate('window.posts.length')==n+1;page.get_by_role('button',name='Reload adventure').click();assert page.evaluate('window.reloadRequested');print('PASS: failed action visible, no automatic retry')
  page.locator('.world-map').screenshot(path=os.getenv('MAP_SCREENSHOT','/tmp/lost-shadows-map.png'));page.locator('.scene').screenshot(path=os.getenv('TOWN_SCREENSHOT','/tmp/lost-shadows-town.png'))
  page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth');page.locator('.world-map').screenshot(path='/tmp/lost-shadows-map-mobile.png');print('PASS: responsive map, no horizontal overflow')
  browser.close()
if __name__=='__main__':main()
