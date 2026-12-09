#!/usr/bin/env python3
"""Browser fixtures: real touch wheels, automatic framing, confirmed effects,
and actual WebAudio decoding of the bundled WAV assets. No live server needed.
"""
import os
from playwright.sync_api import sync_playwright
from test_mobile410 import initialize, hit, no_overflow, ROOT
from test_mobile412 import markup
from test_touch411 import center, touch

def main():
    with sync_playwright() as pw:
        opts={"headless":True,"args":["--no-sandbox"]}
        if os.getenv("CHROMIUM_PATH"):opts["executable_path"]=os.environ["CHROMIUM_PATH"]
        browser=pw.chromium.launch(**opts)
        total=0
        for w,h in [(844,390),(667,375),(390,844)]:
            p=browser.new_page(viewport={"width":w,"height":h},has_touch=True)
            p.set_default_timeout(5000)
            errors=[];p.on("pageerror",lambda e:errors.append(str(e)))
            # No network or running Django server is required: serve the
            # actual bundled WAV bytes through a fixture fetch adapter.
            wav_files={path.name:__import__("base64").b64encode(path.read_bytes()).decode("ascii")
                       for path in (ROOT/"game/static/game/sfx").glob("*.wav")}
            html=markup().replace('<fieldset><legend>Audio</legend>','<fieldset><legend>Audio</legend><label><input type="checkbox" data-game-pref="effects">Effects</label><label><input type="checkbox" data-game-pref="ambience">Ambience</label>')
            initialize(p,html)
            p.evaluate("""(files) => {
              document.body.dataset.sfxAnchor='https://fixture.invalid/static/game/sfx/select.wav';
              window.wavRequests=[];
              window.fetch=async (url)=>{const name=String(url).split("/").at(-1);window.wavRequests.push(name);if(!files[name])return new Response("",{status:404});return new Response(Uint8Array.from(atob(files[name]),c=>c.charCodeAt(0)),{headers:{"Content-Type":"audio/wav"}})};
              window.audioStarts=[];window.audioStops=0;
              const start=AudioBufferSourceNode.prototype.start,stop=AudioBufferSourceNode.prototype.stop;
              AudioBufferSourceNode.prototype.start=function(...args){window.audioStarts.push({loop:this.loop,duration:this.buffer?.duration});return start.apply(this,args)};
              AudioBufferSourceNode.prototype.stop=function(...args){window.audioStops++;return stop.apply(this,args)};
            }""",wav_files)
            p.add_script_tag(path=str(ROOT/"game/static/game/experience.js"))
            p.evaluate("window.LostShadowsPreferences.sync()")
            assert p.locator("body").get_attribute("data-scene-framing")==("fill" if w>h else "original")
            assert not p.locator(".mobile-frame-icon").count()
            stage=p.locator(".scene-art-plane").bounding_box()
            assert stage["width"]>=w-8 and stage["height"]>=h-52,(w,h,stage)
            no_overflow(p)
            assert not p.evaluate("window.wavRequests")
            p.locator(".mobile-scene-info").click()
            p.wait_for_function("window.audioStarts.some(x=>x.loop&&x.duration>7)")
            info=p.locator("#scene-info-panel").bounding_box()
            assert info["height"]<h*.8,info
            p.locator("#scene-info-panel [data-close-panel]").click()
            total+=1
            def menu(panel):
                p.locator(".mobile-explore-dock [data-open-panel=mobile-menu-panel]").click()
                p.locator(f"#mobile-menu-panel [data-open-panel={panel}]").click()
            menu("puzzle-panel")
            rect=p.locator("[data-box-shape=rectangle]")
            assert rect.locator("details").get_attribute("open") is not None
            assert not rect.locator("input").is_visible()
            # Native touchscreen swipes change only the existing form field.
            ss=p.context.new_cdp_session(p)
            wheel=rect.locator("output").first
            wheel.scroll_into_view_if_needed()
            x,y=center(wheel)
            touch(ss,"touchStart",(x,y))
            for i in range(1,7):
                touch(ss,"touchMove",(x,y-i*6))
                p.wait_for_timeout(15)
            touch(ss,"touchEnd")
            assert rect.locator("input").input_value()=="2000",rect.locator("input").input_value()
            rect.locator("summary").click()
            assert rect.locator("details").get_attribute("data-lock-closeup") is not None
            assert rect.locator("details").get_attribute("open") is not None
            rect.locator("summary").click()
            if w>h:
                hit(rect.locator("[value=rectangle_code]"),w,h)
            rect.locator("[value=rectangle_code]").click()
            assert p.evaluate("window.sent.at(-1)")=="rectangle_code"
            assert p.evaluate("new FormData(document.getElementById('game-actions')).get('rectangle_code')")=="2000"
            p.locator("#puzzle-panel [data-close-panel]").click()
            total+=1
            p.evaluate("""() => {
              const root=document.querySelector('main.container');
              const target=root.querySelector('[data-puzzle-target]').dataset.puzzleTarget;
              window.LostShadowsExperience.confirmed(root,{interaction:{kind:'no-change',target,moved:false,pickup:false}});
            }""")
            p.wait_for_function("document.querySelector('.interaction-neutral')")
            assert not p.locator(".interaction-success").count()
            p.wait_for_function("window.audioStarts.some(x=>!x.loop)")
            p.evaluate("""() => {
              const root=document.querySelector('main.container');
              const target=root.querySelector('[data-puzzle-target]').dataset.puzzleTarget;
              window.LostShadowsExperience.confirmed(root,{interaction:{kind:'mechanism',target,moved:false,pickup:false}});
            }""")
            p.wait_for_function("document.querySelector('.interaction-success')")
            p.wait_for_timeout(150)
            requests=p.evaluate("window.wavRequests")
            assert "no-change.wav" in requests and "mechanism.wav" in requests,requests
            total+=1
            menu("settings-panel")
            p.locator("[data-game-pref=effects]").uncheck()
            p.locator("[data-game-pref=ambience]").uncheck()
            p.wait_for_timeout(100)
            assert p.evaluate("window.audioStops")>0
            before=p.evaluate("window.wavRequests.length")
            p.evaluate("window.LostShadowsExperience.effect('chest')")
            p.wait_for_timeout(150)
            assert p.evaluate("window.wavRequests.length")==before
            p.locator("#settings-panel [data-close-panel]").click()
            total+=1
            p.locator(".mobile-explore-dock [data-open-panel=map-panel]").click()
            for node in p.locator("#map-panel .map-node").all():
                hit(node,w,h)
            hit(p.locator("[data-map-details]"),w,h)
            p.locator("[data-map-details]").click()
            assert p.locator(".map-story-start").is_visible()
            p.locator("[data-map-details]").click()
            hit(p.locator("[data-map-details]"),w,h)
            assert not errors,errors
            total+=1
            print(f"{w}x{h}: auto stage {stage['width']:.0f}x{stage['height']:.0f}; lock swipe, cues, WAV playback and map passed.",flush=True)
            p.close()
        browser.close()
        print(f"PASS: {total} experience fixture checks.")
if __name__=="__main__":main()
