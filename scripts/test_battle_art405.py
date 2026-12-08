#!/usr/bin/env python3
"""Composition-safe battle layout regression checks, using actual stylesheet and navigation."""
import os
from test_viewport402 import CSS, ROOT, IMG
from playwright.sync_api import sync_playwright

def fixture(ratio, count):
    w,h=ratio
    image=f"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}'%3E%3Crect width='{w}' height='{h}' fill='%233c6254'/%3E%3Ccircle cx='{w//2}' cy='20' r='18' fill='gold'/%3E%3C/svg%3E"
    targets=''.join(f'<button class="enemy-target" name="action" value="target:{i}"><span class="enemy-label"><small>LEVEL 6 · Select target</small><strong>Demon Giant {i+1}</strong><progress class="enemy-bar" value="699" max="699"></progress><small>699 / 699 HP</small></span></button>' for i in range(count))
    commands=''.join(f'<button class="action" name="action" value="{s}">{s}</button>' for s in ["Attack","Fire · 5 MP","Fire2 · 22 MP","Fire3 · 52 MP","Potion","Ether","Defend","Steal","Escape"])
    return f"""<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1"><style>{CSS}</style><body class="rpg-page" data-battle-art="cinematic"><main class="container"><div class="game-shell"><header class="rpg-toolbar"><a class="rpg-brand">Lost Shadows<small>Reborn</small></a><nav class="rpg-nav"><button>Party</button><button>Inventory</button><button>Journal</button><button>Map</button><button>Settings</button><button>Save</button></nav><div class="meta"><span>17211 gil</span><button>Music</button></div></header><div class="game-heading"><p class="eyebrow">Chapter I</p></div><form id="game-actions"><section class="scene panel battle-scene" data-scene="crossing"><div class="scene-top"><span>THE CROSSING</span><span class="eyebrow">Battle encounter</span></div><div class="battle-stage"><img class="battle-backdrop" src="{image}"><img class="battle-terrain" src="{image}"></div><div class="enemy-hud enemy-lineup cinematic-lineup">{targets}</div><div class="battle-actions"><div class="turn-card"><img src="{IMG}"><div><small>YOUR TURN</small><strong>Cloud</strong><span>615 HP · 129 MP</span></div></div>{commands}<div class="battle-party"><article class="battle-party-member">Cloud<progress class="hp" value="615" max="615"></progress></article><article class="battle-party-member">Elena<progress class="hp" value="615" max="615"></progress></article></div></div><div class="scene-caption">Cloud, choose your action…</div></section></form></div></main></body>"""

def main():
    with sync_playwright() as pw:
        opts={"headless":True,"args":["--no-sandbox"]}
        if os.getenv("CHROMIUM_PATH"):opts["executable_path"]=os.environ["CHROMIUM_PATH"]
        browser=pw.chromium.launch(**opts)
        total=0
        for w,h in [(1877,992),(1657,835),(1366,768),(844,390),(667,375),(390,844)]:
            page=browser.new_page(viewport={"width":w,"height":h},has_touch=w<1000)
            for ratio,count in [((1600,900),1),((1600,900),3),((1024,1024),1)]:
                page.set_content(fixture(ratio,count))
                page.add_script_tag(path=str(ROOT/'game/static/game/navigation.js'))
                page.wait_for_timeout(150)
                g=page.evaluate("""()=>{const i=document.querySelector('.battle-terrain'),p=i.parentElement,s=p.getBoundingClientRect(),r=i.getBoundingClientRect(),scale=Math.min(r.width/i.naturalWidth,r.height/i.naturalHeight);return {fit:getComputedStyle(i).objectFit,w:s.width,h:s.height,aw:i.naturalWidth*scale,ah:i.naturalHeight*scale,targets:[...document.querySelectorAll('.enemy-target')].map(e=>{let b=e.getBoundingClientRect();return e.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))}),overflow:document.documentElement.scrollHeight>innerHeight+1}}""")
                assert g['fit']=='contain' and g['aw']<=g['w']+.1 and g['ah']<=g['h']+.1,(w,h,ratio,g)
                if w>=1000:
                    assert abs(g['w']-g['aw'])<=2 or abs(g['h']-g['ah'])<=2,(w,h,ratio,g)
                    assert all(g['targets']) and not g['overflow'],(w,h,ratio,g)
                    if ratio==(1600,900):
                        assert g['aw']/g['w']>.97,(w,h,g)
                if w>=651:
                    assert all(g['targets']) and not g['overflow'],(w,h,ratio,g)
                for mode in ['original','immersive','cinematic']:
                    page.evaluate("(mode)=>document.body.dataset.battleArt=mode",mode)
                    page.wait_for_timeout(60)
                    assert page.locator('.battle-terrain').evaluate('(e)=>getComputedStyle(e).objectFit')=='contain'
                total+=1
                print(f"{w}x{h}, {ratio}, {count} enemies: artwork {g['aw']:.0f}x{g['ah']:.0f} / stage {g['w']:.0f}x{g['h']:.0f}")
            page.close()
        browser.close()
        print(f"PASS: {total} composition-safe combat fixture cases.")
if __name__=="__main__":main()
