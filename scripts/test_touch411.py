#!/usr/bin/env python3
"""Real Chromium touch events and geometry, against the existing UI fixtures.
Does not exercise Django or the production server. Run on a real iPhone too.
"""
import os
from playwright.sync_api import sync_playwright
from test_mobile410 import initialize, explore, battle, IMG, hit, no_overflow

def center(loc):
    r=loc.bounding_box()
    assert r,r
    return (r["x"]+r["width"]/2,r["y"]+r["height"]/2)

def touch(session,kind,p=None):
    session.send("Input.dispatchTouchEvent",{"type":kind,"touchPoints":[] if p is None else [{"x":p[0],"y":p[1]}]})

def drag(page,session,start,end,cancel=False):
    touch(session,"touchStart",start)
    for i in range(1,9):
        touch(session,"touchMove",tuple(a+(b-a)*i/8 for a,b in zip(start,end)))
        page.wait_for_timeout(20)
    assert page.locator(".pouch-drag-ghost").count()==1
    touch(session,"touchCancel" if cancel else "touchEnd")
    page.wait_for_timeout(450)
    assert page.locator(".pouch-drag-ghost").count()==0
    assert page.locator(".touch-drop-target").count()==0

def setup(page,small=False):
    initialize(page,explore())
    page.locator(".scene-context").evaluate("(e)=>e.hidden=true")
    page.locator(".world-scene").evaluate("(e)=>e.dataset.scene='round_room'")
    page.evaluate("window.dispatchEvent(new Event('resize'))")
    if small:
        page.locator("#scene-pouch .pouch-card").evaluate_all("es=>es.slice(1).forEach(e=>e.remove())")
    page.locator("[data-mobile-pouch]").click()
    page.wait_for_timeout(80)

def map_markup():
    nodes="".join(f'<button form="game-actions" type="submit" name="action" value="{pos}" class="map-node {pos}"><span class="map-pin">◇</span><span class="map-label">{label}<small>Available route</small></span></button>' for pos,label in [("north","Northern Mountains"),("west","Abreheim"),("center","The Crossing"),("east","Eastern Forest"),("south","Southern Snow")])
    return f'<dialog id="map-panel" class="rpg-dialog panel map-dialog"><header class="rpg-dialog-heading"><h2>World map</h2><button type="button" data-close-panel>×</button></header><div class="rpg-dialog-content"><section class="world-discoveries"><div class="map-story-start"><p class="eyebrow">Adventure objective</p><p>The library clue points towards the woman in the alley.</p></div><div class="map-frame"><div class="map-heading">THE ABREHEIM REGION</div><div class="world-map"><img class="map-terrain" src="{IMG}"><span class="castle-landmark castle-painted">♜ Distant castle<small>Uncharted landmark</small></span>{nodes}</div><div class="map-legend">Current region · Available route</div></div><div class="map-story-end"><p>Map respects story locks.</p><div class="map-milestones">Journey milestones</div>{"<p>Clue text</p>"*20}</div></section></div></dialog>'

def main():
    with sync_playwright() as pw:
        opts={"headless":True,"args":["--no-sandbox"]}
        if os.getenv("CHROMIUM_PATH"):opts["executable_path"]=os.environ["CHROMIUM_PATH"]
        br=pw.chromium.launch(**opts)
        total=0
        for w,h in [(844,390),(667,375),(390,844)]:
            p=br.new_page(viewport={"width":w,"height":h},has_touch=True)
            p.set_default_timeout(3000)
            ss=p.context.new_cdp_session(p)
            setup(p,True)
            tray=p.locator("#scene-pouch").bounding_box()
            assert tray["width"]<=270.5,tray
            source=center(p.locator(".pouch-art").first)
            dest=center(p.locator("[data-puzzle-target]"))
            # Retract even when the object starts beneath the floating tray.
            drag(p,ss,source,dest)
            assert p.evaluate("window.sent")==["puzzle:use:item0:stone"],(w,h,p.evaluate("window.sent"))
            total+=1
            setup(p)
            source=center(p.locator(".pouch-art").first)
            dest=center(p.locator(".pouch-art").nth(1))
            drag(p,ss,source,dest)
            assert p.evaluate("window.sent")==["puzzle:combine:item0:item1"],p.evaluate("window.sent")
            total+=1
            setup(p,True)
            source=center(p.locator(".pouch-art").first)
            dest=center(p.locator("[data-puzzle-target]"))
            drag(p,ss,source,dest,True)
            assert p.evaluate("window.sent")==[]
            assert p.locator("#scene-pouch").is_visible()
            assert p.locator("[data-pouch-item]").first.get_attribute("aria-pressed")=="false"
            total+=1
            setup(p,True)
            source=center(p.locator(".pouch-art").first)
            # Blank upper corner is not a legal puzzle target.
            drag(p,ss,source,(w/2,80))
            assert p.evaluate("window.sent")==[]
            assert p.locator("#scene-pouch").is_visible()
            total+=1
            # Closely spaced scene targets remain individually accessible.
            initialize(p,explore())
            p.locator(".scene-context").evaluate("(e)=>e.hidden=true")
            p.locator(".puzzle-map").evaluate("""e=>{const b=e.querySelector('.puzzle-hotspot').cloneNode(true);b.dataset.puzzleTarget='nearby';b.value='puzzle:inspect:nearby';b.style.setProperty('--x','86%');b.querySelector('small').textContent='Nearby clue';e.append(b)}""")
            p.evaluate("window.dispatchEvent(new Event('resize'))")
            p.wait_for_timeout(100)
            pts=p.locator(".puzzle-hotspot").all()
            r1,r2=[x.bounding_box() for x in pts]
            assert abs((r1["x"])-(r2["x"]))>=43 or abs(r1["y"]-r2["y"])>=43,(w,h,r1,r2)
            p.locator("[data-mobile-reveal]").click()
            assert p.locator(".mobile-hotspot-list button").count()==2
            p.locator(".mobile-hotspot-list button").last.click()
            assert p.evaluate("window.sent")==["puzzle:inspect:nearby"]
            total+=1
            initialize(p,explore().replace("</main>",map_markup()+"</main>"))
            p.locator(".mobile-explore-dock [data-open-panel=map-panel]").click()
            frame=p.locator("#map-panel .world-map").bounding_box()
            dialog=p.locator("#map-panel").bounding_box()
            assert frame["y"]+frame["height"]<=dialog["y"]+dialog["height"]+1,(w,h,frame,dialog)
            assert abs(frame["width"]/frame["height"]-1672/941)<.07,frame
            for node in p.locator("#map-panel .map-node").all():
                hit(node,w,h)
                b=node.bounding_box()
                assert b["y"]>=frame["y"]-1 and b["y"]+b["height"]<=frame["y"]+frame["height"]+1,(w,h,b,frame)
            p.locator("#map-panel [value=south]").click()
            assert p.evaluate("window.sent")==["south"]
            print(f"{w}x{h}: compact pouch {tray['width']:.0f} px; map {frame['width']:.0f}x{frame['height']:.0f}")
            total+=1;p.close()
        br.close()
        print(f"PASS: {total} mobile touch and map fixture cases.")
if __name__=="__main__":main()
