"""Opt-in real Chromium + Django test: python manage.py test scripts.test_live_browser.
Requires playwright and a Chromium install. Uses Django's temporary test DB.
"""
import os
from django.contrib.auth import get_user_model
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.core.management import call_command
from django.urls import reverse
from engine.rules import act,create_adventure
from engine.test_v27 import Roll
from engine.world import move
from game.models import Adventure
from game.views import get_catalogue

class LiveBrowserAcceptance(StaticLiveServerTestCase):
    def test_real_navigation_purchases_map_and_combat(self):
        from playwright.sync_api import sync_playwright
        call_command('seed_game',verbosity=0)
        u=get_user_model().objects.create_user(username='browser-hero',password='Browser-test-password-2026')
        s=create_adventure();s['gil']=1000;move(s,'town')
        a=Adventure.objects.create(owner=u,name='Live browser test',state=s)
        b=create_adventure();act(b,'encounter',get_catalogue(),Roll(6));b['enemies'][0]['species']='Snake';b['enemies'][1]['species']='Dragon';b['enemies'][2]['species']='Lizard';b['enemy']=b['enemies'][0]
        battle=Adventure.objects.create(owner=u,name='Battle browser test',state=b)
        with sync_playwright() as pw:
            opts={'headless':True,'args':['--no-sandbox']}
            if os.environ.get('CHROMIUM_PATH'):opts['executable_path']=os.environ['CHROMIUM_PATH']
            browser=pw.chromium.launch(**opts);page=browser.new_page(viewport={'width':1366,'height':768});errors=[]
            page.on('pageerror',lambda error:errors.append(str(error)))
            page.goto(self.live_server_url+reverse('login'));page.locator('[name=username]').fill(u.username);page.locator('[name=password]').fill('Browser-test-password-2026');page.locator('form button[type=submit], form button').last.click();page.wait_for_url('**/adventures/')
            page.goto(self.live_server_url+reverse('play',args=[a.pk]));page.locator('.rpg-toolbar').wait_for();page.evaluate("window.testAudio=document.getElementById('soundtrack')")
            def action(selector):
                revision=int(page.locator('input[name=revision]').input_value());page.locator(selector).click();page.wait_for_function("n=>Number(document.querySelector('input[name=revision]').value)===n",arg=revision+1,timeout=10000)
                self.assertTrue(page.evaluate("window.testAudio===document.getElementById('soundtrack')"))
            def image_check():
                page.wait_for_function("[...document.querySelectorAll('.scene img,.mini-map img')].every(i=>i.complete&&i.naturalWidth>0)")
            image_check();action('[value="go:item_shop"]');page.locator('[data-open-panel=catalogue-panel]').click();self.assertTrue(page.locator('#catalogue-panel').evaluate('(d)=>d.open'));action('[value="buy:potion"]');self.assertTrue(page.locator('#catalogue-panel').evaluate('(d)=>d.open'));a.refresh_from_db();self.assertEqual(a.state['inventory']['potion'],4);self.assertEqual(a.state['gil'],950)
            page.locator('#catalogue-panel [data-close-panel]').click();action('[value="back_town"]');action('[value="go:weapon_shop"]');page.locator('[data-open-panel=catalogue-panel]').click();action('[value="buygear:0:blade storm"]');a.refresh_from_db();self.assertEqual(a.state['gil'],450);page.locator('#catalogue-panel [data-close-panel]').click();action('[value="back_town"]')
            page.locator('.rpg-nav [data-open-panel=map-panel]').click();action('#map-panel [value="crossing"]');self.assertFalse(page.locator('#map-panel').evaluate('(d)=>d.open'));self.assertEqual(page.locator('.scene').get_attribute('data-scene'),'crossing')
            page.locator('.hero-open').first.click();self.assertTrue(page.locator('#hero-sheet-0').evaluate('(d)=>d.open'));page.locator('#hero-sheet-0 [data-close-character]').click();page.goto(self.live_server_url+reverse('play',args=[battle.pk]));page.evaluate("window.testAudio=document.getElementById('soundtrack')");image_check();self.assertEqual(page.locator('.enemy-target').count(),3);action('[value="target:2"]');action('[value="attack"]');battle.refresh_from_db();self.assertEqual(battle.revision,2)
            page.set_viewport_size({'width':390,'height':844});self.assertTrue(page.evaluate('document.documentElement.scrollWidth<=window.innerWidth'));self.assertEqual(errors,[]);browser.close()
