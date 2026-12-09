#!/usr/bin/env python3
"""Chromium fixture regression tests for mobile CSS and real event handlers.

No Django or live production database needed. For the actual rendered game use
python manage.py test scripts.test_live_mobile410
"""
import os
from test_viewport402 import CSS, ROOT, IMG, fixture as world_fixture
from test_battle_art405 import fixture as battle_fixture
from playwright.sync_api import sync_playwright

MOBILE=(ROOT/"game/static/game/mobile.css").read_text()
SCRIPTS=("adventure.js","navigation.js","panels.js","mobile.js")
DOCK="""<nav class="mobile-only mobile-explore-dock"><button type="button" data-mobile-pouch aria-expanded="false">◇ <span>Pouch</span><small>8</small></button><button type="button" data-mobile-reveal>✧ <span>Hints</span></button><button type="button" data-open-panel="party-panel">Party</button><button type="button" data-open-panel="journal-panel">Journal</button><button type="button" data-open-panel="map-panel">Map</button><button type="button" data-open-panel="mobile-menu-panel">Menu</button></nav>"""
MENU="""<dialog id="mobile-menu-panel" class="rpg-dialog"><header class="rpg-dialog-heading"><h2>Game menu</h2><button type="button" data-close-panel>Close</button></header><div class="rpg-dialog-content mobile-menu-grid"><button type="button" data-open-panel="inventory-panel">Inventory</button><button type="button" data-mobile-framing>Full painting</button><div class="mobile-audio-slot"></div></div></dialog><dialog id="inventory-panel" class="rpg-dialog"><header class="rpg-dialog-heading"><h2>Inventory</h2><button type="button" data-close-panel>Close</button></header><div class="rpg-dialog-content">Saved items</div></dialog>"""
SUBMIT="""document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();window.sent.push(e.submitter?.value)});window.sent=[];"""
def explore(kind="forest"):
    html=world_fixture(kind).replace("</style>",MOBILE+"</style>")
    html=html.replace('<div class="scene-exit-rail">','<button type="button" class="scene-framing-toggle" data-scene-framing-toggle>Full painting</button><div class="scene-exit-rail">')
    html=html.replace('class="adventure-pouch"','class="adventure-pouch" id="scene-pouch"')
    html=html.replace('<button type="button">Show hotspots</button>', '<button type="button" data-puzzle-reveal>Show hotspots</button><div class="mobile-only pouch-drawer-actions"><button type="button" data-pouch-prev>‹</button><button type="button" data-pouch-next>›</button><button type="button" data-mobile-pouch-close>×</button></div>')
    html=html.replace('<button type="button" class="puzzle-hotspot scene-nav-point"','<button type="submit" name="action" value="puzzle:inspect:stone" data-puzzle-target="stone" class="puzzle-hotspot scene-nav-point"')
    for i in range(8):
        html=html.replace('<button type="button" class="pouch-object"><img',f'<button type="button" class="pouch-object" data-pouch-item="item{i}" data-label="Item {i}" aria-pressed="false"><img',1)
        html=html.replace('<button type="button" class="pouch-info">',f'<button type="button" class="pouch-info" data-pouch-info="Details {i}">',1)
    html=html.replace('</div></section></section></form>', '</div><div class="pouch-controls"><button type="button" class="mobile-only" data-mobile-pouch-close data-pouch-mobile-use hidden>Use on scene</button><button type="button" data-pouch-clear hidden>Put item away</button></div><output class="pouch-status"></output></section></section></form>')
    html=html.replace('</form><div class="compact-hud">','</form>'+DOCK+'<div class="compact-hud">')
    return html.replace('</main>',MENU+'</main>')
def battle(count,ratio=(1600,900)):
    html=battle_fixture(ratio,count).replace("</style>",MOBILE+"</style>")
    start=html.index('<button class="action" name="action" value="Attack">')
    end=html.index('<div class="battle-party">',start)
    commands="""<div class="battle-command-row"><button class="action gold" name="action" value="attack">Attack</button><button type="button" class="mobile-only mobile-command" data-combat-menu="magic" aria-expanded="false">Magic</button><div class="combat-options magic-options" id="mobile-magic-options"><div class="mobile-only combat-options-heading"><strong>Choose magic</strong><button type="button" data-combat-close>×</button></div><button name="action" value="magic:cast:fire">Fire · 5 MP</button><button name="action" value="magic:cast:fire2">Fire2 · 22 MP</button><button name="action" value="magic:cast:fire3" disabled>Fire3 · 52 MP</button></div><button type="button" class="mobile-only mobile-command" data-combat-menu="items">Items</button><div class="combat-options item-options" id="mobile-item-options"><div class="mobile-only combat-options-heading"><strong>Choose an item</strong><button type="button" data-combat-close>×</button></div><button name="action" value="potion">Potion</button><button name="action" value="ether" disabled>Ether</button></div><button name="action" value="defend">Defend</button><button name="action" value="steal">Steal</button><button name="action" value="escape">Escape</button><button type="button" class="mobile-only mobile-command" data-open-panel="mobile-menu-panel">Menu</button></div>"""
    html=html[:start]+commands+html[end:]
    return html.replace("</main>",MENU+"</main>")

def initialize(page,html):
    page.set_content(html)
    page.evaluate(SUBMIT)
    for name in SCRIPTS:
        page.add_script_tag(path=str(ROOT/"game/static/game"/name))
    page.wait_for_timeout(120)

def hit(locator,w,h):
    b=locator.bounding_box()
    assert b and b["x"]>=-1 and b["y"]>=-1 and b["x"]+b["width"]<=w+1 and b["y"]+b["height"]<=h+1,b
    assert locator.evaluate("(e)=>{const r=e.getBoundingClientRect();return e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}"), (locator,b)
    return b

def no_overflow(page):
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1&&document.documentElement.scrollHeight<=innerHeight+1")

def main():
    with sync_playwright() as pw:
        opts={"headless":True,"args":["--no-sandbox"]}
        if os.getenv("CHROMIUM_PATH"):opts["executable_path"]=os.environ["CHROMIUM_PATH"]
        browser=pw.chromium.launch(**opts)
        total=0
        for w,h in [(844,390),(852,393),(667,375),(390,844),(360,640)]:
            p=browser.new_page(viewport={"width":w,"height":h},has_touch=True)
            errors=[];p.on("pageerror",lambda err:errors.append(str(err)))
            initialize(p,explore())
            assert p.locator("body").evaluate("(e)=>e.classList.contains('mobile-game')")
            assert not p.locator(".rpg-toolbar").is_visible()
            assert not p.locator("#scene-pouch").is_visible()
            for b in p.locator(".mobile-explore-dock button").all():
                box=hit(b,w,h);assert box["width"]>=44 and box["height"]>=44
            hit(p.locator(".scene-exit-rail button"),w,h);no_overflow(p)
            p.locator("[data-mobile-reveal]").click()
            assert p.locator("body").evaluate("(e)=>e.classList.contains('show-puzzle-hotspots')")
            p.locator("[data-mobile-reveal]").click()
            p.locator("[data-mobile-pouch]").click()
            assert p.locator("#scene-pouch").is_visible()
            cards=p.locator("#scene-pouch .pouch-cards")
            p.locator("[data-pouch-next]").click();p.wait_for_timeout(450)
            assert cards.evaluate("(e)=>e.scrollLeft")>0
            p.locator("[data-pouch-prev]").click();p.wait_for_timeout(450)
            p.locator("#scene-pouch [data-pouch-info]").first.click()
            assert "Details 0" in p.locator("#scene-pouch .pouch-status").inner_text()
            p.locator("#scene-pouch [data-pouch-item]").first.click()
            assert p.locator("#scene-pouch [data-pouch-item]").first.get_attribute("aria-pressed")=="true"
            p.locator("[data-pouch-mobile-use]").click()
            assert not p.locator("#scene-pouch").is_visible()
            assert p.locator("[data-mobile-pouch]").get_attribute("aria-label")=="Adventure pouch: Item 0 selected"
            p.locator(".scene-dialogue-toggle").count() # fixture has dialogue; hide to reach hotspot
            p.locator(".scene-context").evaluate("(e)=>e.hidden=true")
            p.locator("[data-puzzle-target]").click()
            assert p.evaluate("window.sent.at(-1)")=="puzzle:use:item0:stone"
            p.locator("[data-mobile-pouch]").click()
            p.locator("#scene-pouch [data-pouch-item]").nth(0).click()
            p.locator("#scene-pouch [data-pouch-item]").nth(1).click()
            assert p.evaluate("window.sent.at(-1)")=="puzzle:combine:item0:item1"
            p.locator("[data-mobile-pouch-close]").first.click()
            p.locator(".mobile-explore-dock [data-open-panel=mobile-menu-panel]").click()
            assert p.locator("#mobile-menu-panel").is_visible()
            assert p.locator("#mobile-menu-panel #audio-toggle").count()==1
            p.locator("#mobile-menu-panel [data-open-panel=inventory-panel]").click()
            assert p.locator("#inventory-panel").is_visible()
            assert not p.locator("#mobile-menu-panel").is_visible()
            p.locator("#inventory-panel [data-close-panel]").click()
            p.locator(".mobile-explore-dock [data-open-panel=mobile-menu-panel]").click()
            before=p.locator("[data-mobile-framing]").inner_text()
            p.locator("[data-mobile-framing]").click()
            p.wait_for_timeout(120)
            assert p.locator("[data-mobile-framing]").inner_text()!=before
            assert not p.locator("#mobile-menu-panel").is_visible()
            no_overflow(p)
            total+=1
            for kind,selector in [("victory",".victory-card>button"),("chest","[data-dismiss-chest]"),("discovery","[data-dismiss-reward]")]:
                initialize(p,explore(kind));hit(p.locator(selector),w,h);no_overflow(p);total+=1
            for count,ratio in [(1,(1600,900)),(3,(1600,900)),(2,(1024,1024))]:
                initialize(p,battle(count,ratio))
                no_overflow(p)
                for target in p.locator(".enemy-target").all():hit(target,w,h)
                for cmd in p.locator(".battle-command-row>button").all():
                    b=hit(cmd,w,h);assert b["width"]>=44 and b["height"]>=44,b
                image=p.locator(".battle-terrain")
                g=image.evaluate("""e=>{const r=e.getBoundingClientRect(),s=Math.min(r.width/e.naturalWidth,r.height/e.naturalHeight);return {fit:getComputedStyle(e).objectFit,w:e.naturalWidth*s,h:e.naturalHeight*s,stage:r.height}}""")
                assert g["fit"]=="contain"
                if w>h and ratio==(1600,900):
                    assert g["h"]>=h*.65,(w,h,g)
                p.locator("[data-combat-menu=magic]").click()
                assert p.locator("#mobile-magic-options").is_visible()
                assert not p.locator("#mobile-item-options").is_visible()
                assert p.locator("[value='magic:cast:fire3']").is_disabled()
                assert p.evaluate("window.sent.length")==0
                hit(p.locator("[value='magic:cast:fire2']"),w,h)
                p.locator("[value='magic:cast:fire2']").click()
                assert p.evaluate("window.sent.at(-1)")=="magic:cast:fire2"
                p.locator("[data-combat-menu=items]").click()
                assert not p.locator("#mobile-magic-options").is_visible()
                assert p.locator("[value=ether]").is_disabled()
                p.locator("[value=potion]").click()
                assert p.evaluate("window.sent.at(-1)")=="potion"
                p.locator("[value=escape]").click()
                assert p.evaluate("window.sent.at(-1)")=="escape"
                print(f"{w}x{h} / {count} enemies / {ratio}: complete art {g['w']:.0f}x{g['h']:.0f}")
                total+=1
            assert not errors,errors
            p.close()
        p=browser.new_page(viewport={"width":844,"height":390},has_touch=True)
        for kind in ("explore","battle"):
            initialize(p,explore() if kind=="explore" else battle(3))
            p.add_style_tag(content="body.rpg-page.mobile-game .container:has(.game-shell){padding:2px 46px 21px!important}")
            p.wait_for_timeout(150)
            no_overflow(p)
            buttons=p.locator(".mobile-explore-dock button" if kind=="explore" else ".battle-command-row>button")
            for cmd in buttons.all():hit(cmd,844,390)
            if kind=="battle":
                for target in p.locator(".enemy-target").all():hit(target,844,390)
                g=p.locator(".battle-terrain").evaluate("e=>{const r=e.getBoundingClientRect(),s=Math.min(r.width/e.naturalWidth,r.height/e.naturalHeight);return [e.naturalWidth*s,e.naturalHeight*s]}")
                assert g[1]>=280,g
                print(f"844x390 simulated safe area: complete art {g[0]:.0f}x{g[1]:.0f}")
            total+=1
        p.close()
        p=browser.new_page(viewport={"width":844,"height":390},has_touch=True)
        p.set_content(f"""<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1"><style>{CSS}{MOBILE}</style><body class="prologue-page"><header class="top">Lost Shadows</header><main class="container"><div class="game-heading"><a class="button prologue-return" href="#">↩</a><div><h1>The Portal of Time</h1></div><div class="meta"><button id="audio-toggle">Enable music</button></div></div><section class="panel cinematic"><div class="cinematic-content"><div id="story-scene"><p class="story-text">A long story. {'The portal awaits. '*55}</p><button id="story-next">Continue</button></div><button class="story-skip">Skip introduction</button></div></section></main></body>""")
        hit(p.locator("#story-next"),844,390)
        hit(p.locator(".story-skip"),844,390)
        no_overflow(p);p.close();total+=1
        p=browser.new_page(viewport={"width":1366,"height":768})
        initialize(p,battle(3))
        assert not p.locator("body").evaluate("(e)=>e.classList.contains('mobile-game')")
        assert p.locator(".rpg-toolbar").is_visible()
        assert p.locator("[value='magic:cast:fire2']").is_visible()
        assert not p.locator("[data-combat-menu=magic]").is_visible()
        total+=1
        p.set_viewport_size({"width":844,"height":390})
        p.wait_for_timeout(200)
        assert p.locator("[data-combat-menu=magic]").is_visible()
        p.set_viewport_size({"width":1366,"height":768})
        p.wait_for_timeout(200)
        assert p.locator(".rpg-toolbar").is_visible()
        assert p.locator("[value='magic:cast:fire2']").is_visible()
        total+=1
        p.close();browser.close()
        print(f"PASS: {total} mobile interaction and composition fixture cases.")
if __name__=="__main__":main()
