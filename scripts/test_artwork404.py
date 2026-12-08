#!/usr/bin/env python3
"""Chromium fixture checks for art fill, original mode and pouch sizes."""
import os
from test_viewport402 import fixture, ROOT, IMG
from playwright.sync_api import sync_playwright

def main():
    with sync_playwright() as pw:
        opts={"headless":True,"args":["--no-sandbox"]}
        if os.getenv("CHROMIUM_PATH"):opts["executable_path"]=os.environ["CHROMIUM_PATH"]
        browser=pw.chromium.launch(**opts)
        total=0
        for w,h in [(1920,1080),(1657,835),(1639,900),(1366,768),(1280,800),(844,390),(667,375),(390,844)]:
            page=browser.new_page(viewport={"width":w,"height":h},has_touch=w<1000)
            markup=fixture('forest').replace('<div class="scene-exit-rail"','<button type="button" class="scene-framing-toggle" data-scene-framing-toggle>Full painting</button><div class="scene-exit-rail"')
            markup=markup.replace('<div class="scene-context">','<div class="scene-context" hidden>')
            edge='<button type="button" class="puzzle-hotspot scene-nav-point" style="--x:10%;--y:3%" title="High object"><span>◇</span><small>High object</small></button>'
            markup=markup.replace('</small></button></div></div><div class="scene-context"', '</small></button>'+edge+'</div></div><div class="scene-context"',1)
            page.set_content(markup)
            page.add_script_tag(path=str(ROOT/'game/static/game/navigation.js'))
            page.wait_for_timeout(120)
            def geometry():
                return page.evaluate("""()=>{const p=document.querySelector('.scene-art-plane').getBoundingClientRect(),m=document.querySelector('.puzzle-map').getBoundingClientRect(),i=document.querySelector('.puzzle-map>img').getBoundingClientRect();return {pw:p.width,ph:p.height,mw:m.width,mh:m.height,iw:i.width,ih:i.height,art:document.querySelector('.pouch-art').getBoundingClientRect().width,markers:[...document.querySelectorAll('.puzzle-hotspot')].map(e=>{let r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2,visible:e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)),edge:e.classList.contains('framing-edge')}})}}""")
            g=geometry()
            if w<=650:
                page.locator('[data-scene-framing-toggle]').click()
                page.wait_for_timeout(100)
                g=geometry()
            assert g['mw']>=g['pw']-1 and g['mh']>=g['ph']-1,(w,h,g)
            assert abs(g['iw']/g['ih']-16/9)<.02,(w,h,g)
            assert len(g['markers'])==2 and all(m['visible'] for m in g['markers']),(w,h,g)
            assert g['art']>=(98 if w>=1000 else 70),(w,h,g)
            page.locator('[data-scene-framing-toggle]').click()
            page.wait_for_timeout(100)
            g2=geometry()
            assert g2['mw']<=g2['pw']+1 and g2['mh']<=g2['ph']+1,(w,h,g2)
            assert all(not m['edge'] for m in g2['markers']),(w,h,g2)
            if w>=651:assert page.evaluate("document.documentElement.scrollHeight<=innerHeight+1"),(w,h)
            print(f'{w}x{h}: painting fills {g["pw"]:.0f}x{g["ph"]:.0f}; pouch {g["art"]:.0f}px; original mode OK')
            total+=1
            page.close()
        # Verify the original vs cinematic battle preference in a very wide stage.
        page=browser.new_page(viewport={'width':1660,'height':830})
        css=(ROOT/'game/static/game/style.css').read_text()
        page.set_content(f'<style>{css}</style><body class="rpg-page" data-battle-art="cinematic"><div class="battle-stage" style="width:1300px;height:400px"><img class="battle-terrain" src="{IMG}"></div></body>')
        assert page.locator('.battle-terrain').evaluate('(e)=>getComputedStyle(e).objectFit')=='contain'
        page.evaluate("document.body.dataset.battleArt='original'")
        assert page.locator('.battle-terrain').evaluate('(e)=>getComputedStyle(e).objectFit')=='contain'
        browser.close()
        print(f"PASS: {total} responsive artwork/pouch checks and composition-safe cinematic/original battle mode.")
if __name__=='__main__':main()
