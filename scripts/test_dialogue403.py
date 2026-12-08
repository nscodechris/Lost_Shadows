#!/usr/bin/env python3
"""Real Chromium CSS/DOM regression for on-art dialogue; no DB needed."""
from test_viewport402 import fixture, ROOT
import os
from playwright.sync_api import sync_playwright
def main():
    with sync_playwright() as pw:
        opts={"headless":True,"args":["--no-sandbox"]}
        if os.getenv("CHROMIUM_PATH"):opts["executable_path"]=os.environ["CHROMIUM_PATH"]
        browser=pw.chromium.launch(**opts)
        total=0
        for w,h in [(1920,1080),(1660,830),(1366,768),(1280,800),(844,390),(667,375),(390,844)]:
            page=browser.new_page(viewport={"width":w,"height":h},has_touch=w<1000)
            for mode in ('forest','reception'):
                html=fixture('forest').replace('<div class="scene-context">','<div class="scene-context" id="scene-dialogue-content">')
                html=html.replace('<div class="scene-exit-rail"','<button type="button" data-toggle-scene-dialogue class="scene-dialogue-toggle" aria-expanded="true">Hide dialogue</button><div class="scene-exit-rail"')
                if mode=='reception':
                    html=html.replace('Forest in east','Welcome to Abreheim Inn. My name is Michelle. How can I help you?').replace('<button name="action" value="rumor">Share the rumour</button>',''.join(f'<button name="action" value="choice{i}">{name}</button>' for i,name in enumerate(['Small room · 100 gil','Grand room · 300 gil','Lasagne · 20 gil','Fish & rice · 40 gil'])))
                page.set_content(html)
                page.add_script_tag(path=str(ROOT/'game/static/game/navigation.js'))
                dialog=page.locator('.scene-conversation')
                art=page.locator('.scene-art-plane')
                d=dialog.bounding_box();a=art.bounding_box()
                assert d and a and d['y']>=a['y']-1 and d['y']+d['height']<=a['y']+a['height']+1,(w,h,mode,d,a)
                for btn in page.locator('.scene-conversation button,.scene-exit-rail button').all():
                    assert btn.evaluate("(e)=>{const r=e.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight+1&&e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));}"),(w,h,mode,btn.text_content())
                toggle=page.locator('[data-toggle-scene-dialogue]')
                toggle.click();assert not dialog.is_visible()
                assert page.locator('.scene-exit-rail button').is_visible()
                toggle.click();assert dialog.is_visible()
                if w>=651:assert page.evaluate("document.documentElement.scrollHeight<=innerHeight+1")
                total+=1
            page.close()
        browser.close()
        print(f"PASS: {total} responsive on-art dialogue checks (forest and reception, all choices, hide/show, protected exit).")
if __name__=='__main__':main()
