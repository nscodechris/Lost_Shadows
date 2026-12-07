#!/usr/bin/env python3
"""Chromium navigation fixture (mocked HTTP, not live Django)."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
STATIC=Path(__file__).resolve().parents[1]/'game/static/game'
base='https://lost-shadows.test/adventures/1/'
head=f'<!doctype html><html><head><base href="{base}"><style>{(STATIC/"style.css").read_text()}</style></head><body class="rpg-page"><main class="container"><div class="game-shell">'
def fixture(track,revision,content):
    return head+f'<audio id="soundtrack" data-track="{track}" src="/music/{track}/"></audio><form id="game-actions" method="post" action="/adventures/1/action/"><input type="hidden" name="csrfmiddlewaretoken" value="test-token"><input type="hidden" name="revision" value="{revision}">'+content+'</form></div></main></body></html>'
initial=fixture('crossing',0,'<section class="scene world-scene"><button type="submit" class="treasure-button" name="action" value="open_chest">Open treasure chest</button></section>')
result=fixture('battle',1,'<section class="scene battle-scene"><div class="scene-caption" role="status">A sudden threat closes in! Cloud, choose your action…</div><div class="enemy-lineup"><button name="action" value="target:0">Giant</button></div><div class="battle-actions"><button name="action" value="attack">Attack</button></div></section>')
following=fixture('battle',2,'<section class="scene battle-scene"><div class="scene-caption">Elena, choose your action…</div><div class="battle-actions"><button name="action" value="attack">Attack</button></div></section>')
with sync_playwright() as pw:
    options={'headless':True,'args':['--no-sandbox']}
    if os.getenv('CHROMIUM_PATH'):options['executable_path']=os.environ['CHROMIUM_PATH']
    browser=pw.chromium.launch(**options)
    for width,height in [(1440,900),(390,844)]:
        page=browser.new_page(viewport={'width':width,'height':height});page.set_content(initial)
        page.evaluate('''(responses)=>{window.posts=[];window.tracks=[];window.LostShadowsAudio={bind(){},effect(){},switchTrack(t,s){window.tracks.push([t,s]);}};window.fetch=async (url,options)=>{window.posts.push(Object.fromEntries(options.body));return {ok:true,url:'https://lost-shadows.test/adventures/1/',text:async()=>responses[window.posts.length-1]}}}''',[result,following])
        page.add_script_tag(content="{const location={origin:'https://lost-shadows.test',href:'https://lost-shadows.test/adventures/1/',assign(){throw Error('Unexpected redirect')}};"+(STATIC/'navigation.js').read_text()+'}')
        page.locator('.treasure-button').click();page.locator('.battle-actions').wait_for()
        assert page.evaluate('posts.length')==1
        assert page.evaluate('posts[0].action')=='open_chest'
        assert page.evaluate('tracks[0][0]')=='battle'
        assert page.get_by_text('A sudden threat closes in!',exact=False).is_visible()
        assert page.locator('[value="continue_chest_battle"]').count()==0
        page.locator('[value="attack"]').click();page.get_by_text('Elena, choose your action…').wait_for()
        assert page.evaluate('posts.length')==2
        assert page.evaluate('posts[1].action')=='attack'
        assert page.evaluate('posts[1].revision')=='1'
        print(f'PASS: {width}px direct ambush, battle soundtrack, attack with current revision')
        page.close()
    browser.close()
