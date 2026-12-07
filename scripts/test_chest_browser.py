#!/usr/bin/env python3
"""Chest-stage layout and action fixture, using production CSS/JS and real Chromium.
Uses mocked server HTML, not a live Django integration test.
"""
import base64, os
from pathlib import Path
from playwright.sync_api import sync_playwright
STATIC=Path(__file__).resolve().parents[1]/'game/static/game'
def art(filename):
    return 'data:image/webp;base64,'+base64.b64encode((STATIC/filename).read_bytes()).decode()
base='https://lost-shadows.test/adventures/1/'
head=f'<!doctype html><html><head><base href="{base}"><style>{(STATIC/"style.css").read_text()}</style></head><body class="rpg-page"><main class="container"><div class="game-shell"><audio id="soundtrack" data-track="crossing"></audio>'
start='<form id="game-actions" method="post" action="/adventures/1/action/"><input type="hidden" name="csrfmiddlewaretoken" value="test-token"><input type="hidden" name="revision" value="REVISION"><section class="scene panel art-landscape world-scene" data-scene="chest" data-art="chest"><div class="scene-top">The Crossing · Chest</div><div class="town-illustration scene-illustration chest-stage">'
bg=f'<img src="{art("scene-chest.webp")}" alt="The Crossing illustration">'
closed='<button class="treasure-discovery treasure-button" name="action" value="open_chest" type="submit"><img src="'+art('treasure-chest.webp')+'" alt="A closed treasure chest"><strong>Open treasure chest</strong><small>Click or press Enter to open</small></button>'
opened='<figure class="chest-result chest-panorama" role="status"><img src="'+art('reward-chest-potion.webp')+'" alt="Open chest with two potions"><figcaption><strong>Potion ×2</strong><span>You receive one potion for each hero.</span></figcaption></figure>'
def page_content(chest,choices):
    return head+start+bg+chest+'</div><div class="scene-copy world-copy"><h2>The Crossing · Chest</h2><p>You find a chest in one of the bushes.</p><div class="world-choices destination-menu">'+choices+'</div></div></section></form></div></main></body></html>'
initial=page_content(closed,'<button class="destination" name="action" value="open_chest">Open the chest</button><button class="destination" name="action" value="leave_chest">Leave it untouched</button>').replace('REVISION','0')
result=page_content(opened,'<button class="destination" name="action" value="explore">Explore the Crossing</button>').replace('REVISION','1')
with sync_playwright() as pw:
    options={'headless':True,'args':['--no-sandbox']}
    if os.getenv('CHROMIUM_PATH'):options['executable_path']=os.environ['CHROMIUM_PATH']
    browser=pw.chromium.launch(**options)
    for width,height in [(1440,900),(390,844)]:
        page=browser.new_page(viewport={'width':width,'height':height});page.set_content(initial)
        image=page.locator('.treasure-button img');image.evaluate('(img)=>img.decode()');box=image.bounding_box()
        assert box['height']>=220,box
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
        page.evaluate('''(html)=>{window.posts=[];window.LostShadowsAudio={bind(){},switchTrack(){},effect(){}};window.fetch=async (url,options)=>{window.posts.push({url,fields:Object.fromEntries(options.body)});return {ok:true,url:'https://lost-shadows.test/adventures/1/',text:async()=>html}}}''',result)
        page.add_script_tag(content="{const location={origin:'https://lost-shadows.test',href:'https://lost-shadows.test/adventures/1/',assign(){throw Error('Unexpected redirect')}};"+(STATIC/'navigation.js').read_text()+'}')
        if width==1440:page.locator('.scene').screenshot(path='/tmp/ls296-chest-desktop.png')
        if width==390:page.locator('.treasure-button').focus();page.keyboard.press('Enter')
        else:image.click()
        page.locator('.chest-result').wait_for();assert page.evaluate('posts.length')==1
        assert page.evaluate('posts[0].fields.action')=='open_chest'
        assert page.evaluate('posts[0].fields.revision')=='0'
        assert page.locator('.treasure-button').count()==0
        assert page.get_by_text('Potion ×2',exact=True).is_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
        if width==1440:page.locator('.scene').screenshot(path='/tmp/ls296-reward-desktop.png')
        print(f'PASS: {width}px chest, large image, valid action, single submission, result replaces button, no overflow')
        page.close()
    browser.close()
