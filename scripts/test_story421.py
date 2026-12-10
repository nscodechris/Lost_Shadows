"""Mobile portrait regression: production styles, representative rendered markup."""
import os
from playwright.sync_api import sync_playwright
from test_mobile410 import initialize, explore, IMG, hit, no_overflow

def main():
    with sync_playwright() as pw:
        opts={"headless":True,"args":["--no-sandbox"]}
        if os.getenv("CHROMIUM_PATH"):opts["executable_path"]=os.environ["CHROMIUM_PATH"]
        br=pw.chromium.launch(**opts)
        total=0
        for w,h in [(844,390),(667,375),(390,844)]:
            for scene in ("umbrella","reception","mountain_refuge"):
                page=br.new_page(viewport={"width":w,"height":h},has_touch=True)
                initialize(page,explore().replace('data-scene="forest"',f'data-scene="{scene}"'))
                page.locator(".scene-context").evaluate("""(e,img)=>{e.hidden=false;e.innerHTML=`<section class="scene-conversation story-conversation"><div class="story-conversation-line"><img class="npc-dialogue-portrait" src="${img}" alt=""><div class="story-conversation-copy"><p class="eyebrow">The old road</p><p>I measured the old road before the winter. The couriers stopped returning.</p></div></div><div class="conversation-options"><button name="action" value="story:talk:past">Ask about the past</button><button name="action" value="story:talk:road">Ask about the road</button></div></section>`}""",IMG)
                p=page.locator(".npc-dialogue-portrait").bounding_box()
                assert p and p["width"]<=65 and p["height"]<=65,(scene,w,h,p)
                hit(page.locator('[value="story:talk:past"]'),w,h)
                no_overflow(page)
                page.close()
                total+=1
        br.close()
        print(f"PASS: {total} portrait and dialogue touch fixture checks.")
if __name__=="__main__":main()
