#!/usr/bin/env python3
"""Responsive chapter fixture; no database or provider calls."""
import os
from playwright.sync_api import sync_playwright
from test_mobile410 import initialize, hit, no_overflow, ROOT, IMG
from test_mobile412 import markup

def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--no-sandbox'],executable_path=os.getenv('CHROMIUM_PATH') or None)
        count=0
        for w,h in [(844,390),(667,375),(390,844)]:
            p=browser.new_page(viewport={'width':w,'height':h},has_touch=True)
            errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
            initialize(p,markup())
            p.evaluate("""() => {
              const art=document.querySelector('.scene-art-plane');
              art.insertAdjacentHTML('beforeend',`<section class="panel padded challenge scene-challenge chapter-challenge">
              <div class="challenge-board"><div class="ttt-board">${Array.from({length:9},(_,i)=>'<button class="cell" type="button">'+(i%3===0?'X':'·')+'</button>').join('')}</div></div>
              <div class="challenge-story"><p class="eyebrow">The mysterious woman</p><h2>Three in a row</h2><p class="challenge-score">You 1 · Rival 0 <small>Round 1 · First to 3</small></p><p>You win the round</p><small>Draws do not count as losses. Start in the centre or a corner.</small><div class="conversation-options"><button name="action" value="ttt:next">Next round</button><button name="action" value="ttt:leave">Leave challenge</button></div></div></section>`);
            }""")
            for value in ('ttt:next','ttt:leave'):hit(p.locator(f'[value="{value}"]'),w,h)
            for cell in p.locator('.ttt-board .cell').all():hit(cell,w,h)
            no_overflow(p);count+=1
            p.evaluate("""() => {
              document.querySelector('.chapter-challenge').remove();
              document.querySelector('.scene-art-plane').insertAdjacentHTML('beforeend',`<div class="mobile-only trial-controls"><span>0/3</span><button name="action" value="chapter1:rune:root">Root</button><button name="action" value="chapter1:rune:rain">Rain</button><button name="action" value="chapter1:rune:leaf">Leaf</button><button name="action" value="chapter1:inspect">Inscription</button></div>`);
            }""")
            for b in p.locator('.trial-controls button').all():hit(b,w,h)
            p.locator('.trial-controls [value="chapter1:rune:root"]').click()
            assert p.evaluate("window.sent.at(-1)")=='chapter1:rune:root'
            count+=1
            p.evaluate("""() => {
              document.querySelector('.trial-controls').remove();
              document.querySelector('.scene-art-plane').insertAdjacentHTML('beforeend',`<section class="chapter-ending chapter-cinematic-ending" data-chapter-ending><div class="ending-shot"><div>First shot</div></div><div class="ending-shot" hidden><div>Second shot</div></div><div class="ending-shot" hidden><div>Third shot</div></div><div class="ending-controls"><button type="button" data-ending-next>Next</button><button name="action" value="chapter1:finish">Continue</button></div></section>`);
            }""")
            p.add_script_tag(path=str(ROOT/'game/static/game/chapter420.js'))
            assert p.locator('.ending-shot:visible').count()==1
            p.locator('[data-ending-next]').click()
            assert p.locator('.ending-shot:visible').inner_text()=='Second shot'
            p.locator('[data-ending-next]').click()
            assert p.locator('.ending-shot:visible').inner_text()=='Third shot'
            assert not p.locator('[data-ending-next]').is_visible()
            hit(p.locator('[value="chapter1:finish"]'),w,h)
            assert not errors,errors
            count+=1;p.close()
        browser.close();print(f'PASS: {count} chapter interaction fixtures.')
if __name__=='__main__':main()
