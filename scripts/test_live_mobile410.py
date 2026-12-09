"""Opt-in live Django/browser acceptance, using disposable database.
python manage.py test scripts.test_live_mobile410
"""
import os
from django.contrib.auth import get_user_model
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.core.management import call_command
from django.urls import reverse
from engine.rules import create_adventure
from engine import puzzles, world
from game.models import Adventure

class LiveMobile410(StaticLiveServerTestCase):
    def test_mobile_navigation_and_battle_actions(self):
        from playwright.sync_api import sync_playwright
        call_command("seed_game", verbosity=0)
        user = get_user_model().objects.create_user(username="mobile-410", password="Mobile-test-410")
        state = puzzles.enable(create_adventure())
        world.move(state, "forest")
        state.setdefault("story_flags", {})["rumor"] = "Tall trees blooms in winter"
        save = Adventure.objects.create(owner=user, name="Mobile forest", state=state)
        url = self.live_server_url + reverse("play", args=[save.pk])
        opts={"headless":True,"args":["--no-sandbox"]}
        if os.getenv("CHROMIUM_PATH"):opts["executable_path"]=os.environ["CHROMIUM_PATH"]
        with sync_playwright() as pw:
            browser = pw.chromium.launch(**opts)
            try:
                page = browser.new_page(viewport={"width":844,"height":390}, has_touch=True)
                page.goto(self.live_server_url + reverse("login"))
                page.locator("[name=username]").fill("mobile-410")
                page.locator("[name=password]").fill("Mobile-test-410")
                page.locator("form").filter(has=page.locator("[name=username]")).locator("button").click()
                page.wait_for_url("**/adventures/")
                page.goto(url)
                page.wait_for_function("document.body.classList.contains('mobile-game')")
                self.assertFalse(page.locator(".rpg-toolbar").is_visible())
                self.assertTrue(page.locator(".scene-context").get_by_text("Share the rumour").is_visible())
                self.assertFalse(page.locator("#scene-pouch").is_visible())
                page.locator("[data-mobile-pouch]").click()
                self.assertTrue(page.locator("#scene-pouch").is_visible())
                page.locator("#scene-pouch [data-mobile-pouch-close]").first.click()
                page.locator("[data-mobile-reveal]").click()
                self.assertTrue(page.locator("body").evaluate("(e)=>e.classList.contains('show-puzzle-hotspots')"))
                page.locator(".mobile-explore-dock [data-open-panel=mobile-menu-panel]").click()
                self.assertTrue(page.locator("#mobile-menu-panel #audio-toggle").is_visible())
                page.locator("#mobile-menu-panel [data-open-panel=inventory-panel]").click()
                self.assertTrue(page.locator("#inventory-panel").is_visible())
                page.locator("#inventory-panel [data-close-panel]").click()
                page.locator('.scene-exit-rail [value="crossing"]').click()
                page.wait_for_function("document.querySelector('[data-scene]')?.dataset.scene==='crossing'")
                page.wait_for_function("!document.querySelector('#game-actions[aria-busy=true]')")
                self.assertTrue(page.locator(".mobile-explore-dock").is_visible())
                # Disable long feedback sequences only in the temporary browser.
                page.evaluate("""()=>{const p=JSON.parse(localStorage.getItem('lost-shadows:preferences:'+document.body.dataset.player)||'{}');p.feedback=false;localStorage.setItem('lost-shadows:preferences:'+document.body.dataset.player,JSON.stringify(p))}""")
                page.reload()
                # Submit the real server-supported encounter action, without
                # depending on randomized chest/travel results.
                page.evaluate("""()=>{const form=document.querySelector('#game-actions');const button=document.createElement('button');button.name='action';button.value='encounter';button.type='submit';form.append(button);form.requestSubmit(button)}""")
                page.wait_for_selector(".battle-stage")
                page.wait_for_function("!document.querySelector('#game-actions[aria-busy=true]')")
                self.assertTrue(page.locator("[data-combat-menu=items]").is_visible())
                self.assertFalse(page.locator("#mobile-item-options").is_visible())
                page.locator("[data-combat-menu=items]").click()
                self.assertTrue(page.locator("#mobile-item-options").is_visible())
                page.locator("#mobile-item-options [data-combat-close]").click()
                magic=page.locator("[data-combat-menu=magic]")
                if magic.is_enabled():
                    magic.click()
                    self.assertTrue(page.locator("#mobile-magic-options").is_visible())
                    page.locator("#mobile-magic-options [data-combat-close]").click()
                self.assertEqual(page.locator(".battle-terrain").evaluate("(e)=>getComputedStyle(e).objectFit"),"contain")
                self.assertTrue(page.evaluate("document.documentElement.scrollHeight<=innerHeight+1&&document.documentElement.scrollWidth<=innerWidth+1"))
                self.assertTrue(page.locator("[value=attack]").is_visible())
                page.locator(".battle-command-row [data-open-panel=mobile-menu-panel]").click()
                page.locator("#mobile-menu-panel [data-open-panel=settings-panel]").click()
                self.assertTrue(page.locator("#settings-panel").is_visible())
                page.locator("#settings-panel [data-close-panel]").click()
                page.close()
            finally:
                browser.close()
        save.refresh_from_db()
        self.assertEqual(save.state["phase"], "battle")
        self.assertEqual(save.revision, 2)
