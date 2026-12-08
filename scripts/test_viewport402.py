#!/usr/bin/env python3
"""Real Chromium CSS/DOM fixture, no Django DB or real artwork required."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
CSS=(ROOT/"game/static/game/style.css").read_text()
IMG="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='1600' height='900'%3E%3Crect width='1600' height='900' fill='%233c6254'/%3E%3C/svg%3E"
def fixture(kind):
    overlay=""
    context=""
    if kind=="forest":
        context='<section class="scene-conversation scene-action-overlay"><p>Forest in east</p><div class="conversation-options"><button name="action" value="rumor">Share the rumour</button></div></section>'
    elif kind=="victory":
        heroes=''.join(f'<article class="victory-hero"><img src="{IMG}"><div><strong>{name} · Lv 6</strong><span class="level-up">LEVEL UP!</span><p>+80 XP · +40 AP</p><div class="victory-xp"><span style="width:60%"></span></div><small>418 / 1978 XP</small></div></article>' for name in ["Cloud","Elena"])
        overlay=f'<section class="victory-overlay"><div class="victory-card"><p class="eyebrow">Encounter complete</p><h2>Victory!</h2><div class="victory-body"><div class="victory-wallet"><small>Party gil</small><div class="gil-equation"><span>1200 gil</span><strong>+300</strong></div><strong class="gil-total">1500 gil</strong></div><div class="victory-heroes">{heroes}</div><p>Loot: Potion ×2</p></div><button name="action" value="resume" class="gold">Continue exploring</button></div></section>'
    elif kind=="chest":
        overlay=f'<figure class="chest-result chest-panorama"><img src="{IMG}"><figcaption><strong>Potion ×2</strong><span>You found two potions in the chest.</span><button type="button" data-dismiss-chest>Put in party inventory</button><small>Already saved to your adventure.</small></figcaption></figure>'
    elif kind=="discovery":
        overlay=f'<section class="discovery-reward"><p class="eyebrow">Discovery</p><h2>Travellers’ seal</h2><div class="discovery-body"><div class="reward-items"><article class="reward-item"><img src="{IMG}"><strong>Travellers’ seal</strong></article></div><p>The seal is yours.</p></div><button type="button" data-dismiss-reward>Put in adventure pouch</button><small>Already saved.</small></section>'
    cards=''.join(f'<div class="pouch-card"><button type="button" class="pouch-object"><img class="pouch-art" src="{IMG}"><strong>Item {i}</strong></button><button type="button" class="pouch-info">ⓘ</button></div>' for i in range(8))
    return f"""<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1"><style>{CSS}</style><body class="rpg-page"><main class="container"><div class="game-shell"><header class="rpg-toolbar"><a class="rpg-brand">Lost Shadows<small>Reborn</small></a><nav class="rpg-nav">{''.join(f'<button type="button">{name}</button>' for name in ['Party','Inventory','Journal','Map','Settings','Save'])}</nav><div class="meta"><span>15496 gil</span><button id="audio-toggle">Mute music</button></div></header><div class="game-heading"><p class="eyebrow">Chapter I</p></div><form id="game-actions"><section class="scene panel world-scene" data-scene="forest"><div class="scene-top"><span>FOREST IN EAST</span><span class="eyebrow">Explore</span><div class="scene-exit-rail"><button type="submit" class="scene-exit" name="action" value="crossing">Return to the Crossing</button></div></div><div class="town-illustration scene-illustration {'chest-stage' if kind=='chest' else ''}"><div class="scene-art-plane"><div class="puzzle-map"><img src="{IMG}"><button type="button" class="puzzle-hotspot scene-nav-point" style="--x:85%;--y:40%"><span>◇</span><small>Winter gate</small></button></div>{overlay}</div><div class="scene-context">{context}</div></div><section class="adventure-pouch"><div class="puzzle-title"><span>ADVENTURE POUCH</span><button type="button">Show hotspots</button></div><p class="pouch-instruction">Select an item.</p><div class="pouch-cards">{cards}</div></section></section></form><div class="compact-hud"><article class="hero panel">Cloud</article><article class="hero panel">Elena</article><article class="log panel">Journal</article><button class="mini-map panel">Map</button></div></div><dialog class="rpg-dialog" id="test-panel"><header class="rpg-dialog-heading"><h2>Inventory</h2><button type="button">Close</button></header><div class="rpg-dialog-content">{'<p>Inventory item</p>'*70}</div></dialog></main></body>"""
def main():
    with sync_playwright() as pw:
        opts={"headless":True,"args":["--no-sandbox"]}
        if os.getenv("CHROMIUM_PATH"):opts["executable_path"]=os.environ["CHROMIUM_PATH"]
        browser=pw.chromium.launch(**opts)
        total=0
        for w,h in [(1920,1080),(1366,768),(1280,800),(844,390),(667,375),(390,844)]:
            page=browser.new_page(viewport={"width":w,"height":h},has_touch=w<1000)
            for kind,selector in [("forest",".scene-exit-rail button"),("victory",".victory-card>button"),("chest","[data-dismiss-chest]"),("discovery","[data-dismiss-reward]")]:
                page.set_content(fixture(kind))
                locator=page.locator(selector)
                box=locator.bounding_box()
                assert box, (w,h,kind,"missing control")
                assert box["x"]>=-1 and box["y"]>=-1 and box["x"]+box["width"]<=w+1 and box["y"]+box["height"]<=h+1,(w,h,kind,box)
                assert locator.evaluate("(e)=>{const r=e.getBoundingClientRect();return e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));}"),(w,h,kind,"covered")
                if w>=651:
                    assert page.evaluate("document.documentElement.scrollHeight<=innerHeight+1"),(w,h,kind,"page overflow")
                if kind=="forest":
                    assert page.locator(".scene-context button").evaluate("(e)=>{const r=e.getBoundingClientRect();return e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));}")
                page.evaluate("document.getElementById('test-panel').showModal()")
                close=page.locator("#test-panel header button")
                assert close.evaluate("(e)=>{const r=e.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight&&e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));}")
                total+=1
            page.close()
        browser.close()
        print(f"PASS: {total} responsive Chromium fixture checks (exit, victory, chest, discovery, modal close).")
if __name__=="__main__":main()
