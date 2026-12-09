#!/usr/bin/env python3
"""Mobile screen fixtures using production CSS/JS and native touch controls.
Run the Django integration suite separately, and verify on physical Safari.
"""
import os
from playwright.sync_api import sync_playwright
from test_mobile410 import initialize, explore, IMG, hit, no_overflow
from test_touch411 import map_markup

def markup():
    box_cards = "".join(
        f'<article class="lock-box" data-box-shape="{shape}"><h3>{shape.title()} box</h3><details><summary><img src="{IMG}" alt="{shape} box"><span>Examine lock</span></summary><div class="lock-entry"><label>Enter four digits<input form="game-actions" name="{shape}_code" inputmode="numeric" pattern="[0-9]{{4}}" maxlength="4"></label><button form="game-actions" name="action" value="{shape}_code">Open {shape} box</button></div></details></article>'
        for shape in ("rectangle","triangle")
    )
    puzzle=f'''<dialog id="puzzle-panel" class="rpg-dialog panel"><header class="rpg-dialog-heading"><h2>Two boxes</h2><button type="button" data-close-panel>×</button></header><div class="rpg-dialog-content"><section class="panel padded"><h2>Two boxes on the table</h2><p>Each lock has four number wheels. Use the clues you have discovered; a wrong code may awaken the room.</p><div class="mobile-only box-tabs"><button type="button" data-box-tab="rectangle">Rectangle</button><button type="button" data-box-tab="triangle">Triangle</button><button type="button" data-box-clues>Clues</button></div><div class="box-gallery">{box_cards}</div><div class="box-clue-section"><h3>Discovered puzzle clues</h3><p>Previously discovered clue</p></div></section></div></dialog>'''
    world=map_markup().replace("<h2>World map</h2>",'<h2>World map</h2><button type="button" class="mobile-only map-details-toggle" data-map-details>Journey</button>')
    html=explore().replace('<div class="scene-exit-rail">','<button type="button" class="mobile-only mobile-scene-info" data-open-panel="scene-info-panel">ⓘ</button><div class="scene-exit-rail">')
    html=html.replace('class="world-scene"','class="world-scene"')
    html=html.replace('data-scene="forest"','data-scene="item_shop"')
    html=html.replace('<div class="scene-context">','<div class="scene-context" hidden>')
    html=html.replace('<div class="rpg-dialog-content">Saved items</div>', '<div class="rpg-dialog-content"><nav class="mobile-only inventory-tabs"><button type="button" data-inventory-tab="supplies">Supplies</button><button type="button" data-inventory-tab="clues">Clues</button></nav><div class="inventory-supplies">Saved items</div><div class="inventory-clues">Discovered clue</div></div>')
    html=html.replace('<div class="mobile-audio-slot"></div>','<button type="button" data-open-panel="puzzle-panel">Locks</button><button type="button" data-open-panel="settings-panel">Settings</button><div class="mobile-audio-slot"></div>')
    settings='<dialog id="settings-panel" class="rpg-dialog"><header class="rpg-dialog-heading"><h2>Settings</h2><button type="button" data-close-panel>×</button></header><div class="rpg-dialog-content adventure-settings"><fieldset><legend>Audio</legend><div class="settings-audio-slot mobile-only"></div></fieldset></div></dialog>'
    info='<dialog id="scene-info-panel" class="rpg-dialog"><header class="rpg-dialog-heading"><h2>Location</h2><button type="button" data-close-panel>×</button></header><div class="rpg-dialog-content">Location description</div></dialog>'
    return html.replace('</main>',world+puzzle+settings+info+'</main>')

def main():
    with sync_playwright() as pw:
        opts={"headless":True,"args":["--no-sandbox"]}
        if os.getenv("CHROMIUM_PATH"):opts["executable_path"]=os.environ["CHROMIUM_PATH"]
        br=pw.chromium.launch(**opts)
        total=0
        for w,h in [(844,390),(667,375),(390,844)]:
            p=br.new_page(viewport={"width":w,"height":h},has_touch=True)
            p.set_default_timeout(5000)
            errors=[];p.on("pageerror",lambda e:errors.append(str(e)))
            initialize(p,markup())
            no_overflow(p)
            stage=p.locator(".scene-art-plane").bounding_box()
            assert stage["height"]>=h*.70,(w,h,stage)
            hit(p.locator(".scene-exit-rail button"),w,h)
            initial="fill" if w>h else "original"
            assert p.locator("body").get_attribute("data-scene-framing")==initial
            for expected in ("original" if initial=="fill" else "fill",initial):
                p.locator(".mobile-explore-dock [data-open-panel=mobile-menu-panel]").click()
                p.locator("#mobile-menu-panel [data-mobile-framing]").click()
                p.wait_for_timeout(120)
                assert p.locator("body").get_attribute("data-scene-framing")==expected
            p.locator(".mobile-scene-info").click()
            assert p.locator("#scene-info-panel").is_visible()
            p.locator("#scene-info-panel [data-close-panel]").click()
            total+=1
            p.locator(".mobile-explore-dock [data-open-panel=map-panel]").click()
            frame=p.locator("#map-panel .world-map").bounding_box()
            dialog=p.locator("#map-panel").bounding_box()
            assert dialog["height"]>=h-12,(w,h,dialog)
            assert abs(frame["width"]/frame["height"]-1672/941)<.07,frame
            for node in p.locator("#map-panel .map-node").all():
                hit(node,w,h)
                b=node.bounding_box()
                assert b["y"]>=frame["y"]-1 and b["y"]+b["height"]<=frame["y"]+frame["height"]+1,(w,h,b,frame)
            p.locator("[data-map-details]").click()
            assert not p.locator(".world-map").is_visible()
            assert p.locator(".map-story-start").is_visible()
            p.locator("[data-map-details]").click()
            hit(p.locator("#map-panel [value=south]"),w,h)
            p.locator("#map-panel [value=south]").click()
            assert p.evaluate("window.sent.at(-1)")=="south"
            p.locator("#map-panel [data-close-panel]").click()
            total+=1
            def menu(panel):
                p.locator(".mobile-explore-dock [data-open-panel=mobile-menu-panel]").click()
                p.locator(f"#mobile-menu-panel [data-open-panel={panel}]").click()
            menu("inventory-panel")
            assert p.locator(".inventory-supplies").is_visible() and not p.locator(".inventory-clues").is_visible()
            p.locator("[data-inventory-tab=clues]").click()
            assert p.locator(".inventory-clues").is_visible() and not p.locator(".inventory-supplies").is_visible()
            p.locator("#inventory-panel [data-close-panel]").click()
            total+=1
            menu("settings-panel")
            assert p.locator("#settings-panel #audio-toggle").count()==1
            p.locator("#settings-panel [data-close-panel]").click()
            p.wait_for_timeout(50)
            assert p.locator("#mobile-menu-panel #audio-toggle").count()==1
            total+=1
            menu("puzzle-panel")
            rect=p.locator("[data-box-shape=rectangle]")
            tri=p.locator("[data-box-shape=triangle]")
            assert rect.is_visible() and not tri.is_visible()
            assert tri.locator("input").is_disabled()
            rect.locator("[aria-label='Increase digit 1']").click()
            rect.locator("[aria-label='Decrease digit 4']").click()
            assert rect.locator("input").input_value()=="1009"
            rect.locator(".lock-keyboard").click()
            rect.locator("input").fill("12")
            p.locator("[data-box-tab=triangle]").click()
            assert not rect.is_visible() and tri.is_visible()
            assert rect.locator("input").is_disabled() and tri.locator("input").is_enabled()
            p.locator("[data-box-clues]").click()
            assert p.locator(".box-clue-section").is_visible() and not p.locator(".box-gallery").is_visible()
            p.locator("[data-box-clues]").click()
            tri.locator(".lock-keyboard").click()
            tri.locator("input").fill("4321")
            data=p.evaluate("Object.fromEntries(new FormData(document.getElementById('game-actions')))")
            assert data["triangle_code"]=="4321" and "rectangle_code" not in data,data
            tri.locator("[value=triangle_code]").click()
            assert p.evaluate("window.sent.at(-1)")=="triangle_code"
            p.locator("#puzzle-panel [data-close-panel]").click()
            p.wait_for_timeout(50)
            assert tri.locator("input").is_disabled()
            assert not errors,errors
            total+=1
            print(f"{w}x{h}: scene {stage['width']:.0f}x{stage['height']:.0f}; map {frame['width']:.0f}x{frame['height']:.0f}",flush=True)
            p.close()
        br.close()
        print(f"PASS: {total} mobile screen fixture cases.")
if __name__=="__main__":main()
