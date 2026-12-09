"""Opt-in real game/browser regression using temporary Django DB.
Run: python manage.py test scripts.test_live_viewport402
"""
import os

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.urls import reverse
from engine.rules import create_adventure
from engine import puzzles, world
from game.models import Adventure


class LiveViewport402(StaticLiveServerTestCase):
    def test_forest_exit_at_every_viewport(self):
        from playwright.sync_api import sync_playwright

        call_command("seed_game", verbosity=0)
        username = "viewport-browser"
        password = "Viewport-test-402"
        u = get_user_model().objects.create_user(
            username=username, password=password
        )
        viewports = [
            (1920, 1080), (1366, 768), (1280, 800),
            (844, 390), (667, 375), (390, 844),
        ]

        # Playwright's sync facade still runs an asyncio event loop in
        # this thread. Complete all synchronous ORM work before entering it.
        fixtures = []
        for w, h in viewports:
            state = puzzles.enable(create_adventure())
            world.move(state, "forest")
            state.setdefault("story_flags", {})["rumor"] = "Tall trees blooms in winter"
            a = Adventure.objects.create(owner=u, name=f"Forest {w}", state=state)
            fixtures.append((w, h, a, self.live_server_url + reverse("play", args=[a.pk])))

        login_url = self.live_server_url + reverse("login")
        with sync_playwright() as pw:
            opts = {"headless": True, "args": ["--no-sandbox"]}
            if os.getenv("CHROMIUM_PATH"):
                opts["executable_path"] = os.environ["CHROMIUM_PATH"]
            browser = pw.chromium.launch(**opts)
            try:
                for w, h, a, play_url in fixtures:
                    with self.subTest(viewport=f"{w}x{h}"):
                        page = browser.new_page(
                            viewport={"width": w, "height": h}, has_touch=w < 1000
                        )
                        try:
                            page.goto(login_url)
                            page.locator("[name=username]").fill(username)
                            page.locator("[name=password]").fill(password)
                            page.locator("form").filter(
                                has=page.locator("[name=username]")
                            ).locator("button").click()
                            page.wait_for_url("**/adventures/")
                            page.goto(play_url)
                            exit_button = page.locator('.scene-exit-rail [value="crossing"]')
                            exit_button.wait_for()
                            box = exit_button.bounding_box()
                            self.assertTrue(box and box["y"] + box["height"] <= h, (w, h, box))
                            self.assertTrue(
                                page.locator(".scene-context")
                                .get_by_text("Share the rumour").is_visible()
                            )
                            if w >= 651:
                                self.assertTrue(page.evaluate(
                                    "document.documentElement.scrollHeight<=innerHeight+1"
                                ))
                            if page.locator("body").evaluate("(e)=>e.classList.contains('mobile-game')"):
                                page.locator('.mobile-explore-dock [data-open-panel="mobile-menu-panel"]').click()
                                page.locator('#mobile-menu-panel [data-open-panel="inventory-panel"]').click()
                            else:
                                page.locator('.rpg-toolbar [data-open-panel="inventory-panel"]').click()
                            page.locator('#inventory-panel [data-close-panel]').click()
                            exit_button.click()
                            page.wait_for_function(
                                "document.querySelector('[data-scene]')?.dataset.scene==='crossing'"
                            )
                            self.assertEqual(
                                page.locator("#soundtrack").get_attribute("data-track"),
                                "crossing",
                            )
                        finally:
                            page.close()
            finally:
                browser.close()

        # The Playwright event loop is closed. Verify the database state
        # now, with Django's normal synchronous safety checks intact.
        for w, h, a, _ in fixtures:
            with self.subTest(saved_state=f"{w}x{h}"):
                a.refresh_from_db()
                self.assertEqual(a.state["scene"], "crossing")
