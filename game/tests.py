from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase,Client
from django.urls import reverse
from .models import Adventure,Definition
from engine.rules import create_adventure

class GameIntegrationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_game',verbosity=0)
        U=get_user_model(); cls.user=U.objects.create_user(username='hero',password='Test-password-42'); cls.other=U.objects.create_user(username='other',password='Test-password-43'); cls.a=Adventure.objects.create(owner=cls.user,name='First save',state=create_adventure())
    def setUp(self): self.client.force_login(self.user)
    def test_seed_idempotent(self):
        n=Definition.objects.count(); call_command('seed_game',verbosity=0); self.assertEqual(n,113); self.assertEqual(Definition.objects.count(),n)
    def test_render_all_screens(self):
        for name in ('home','lobby'):
            self.assertEqual(self.client.get(reverse(name)).status_code,200)
        self.assertContains(self.client.get(reverse('play',args=[self.a.pk])),'Explore the Crossing')
        self.client.post(reverse('game_action',args=[self.a.pk]),{'revision':0,'action':'encounter'})
        self.a.refresh_from_db(); self.assertContains(self.client.get(reverse('play',args=[self.a.pk])),self.a.state['enemy']['name'])
    def test_saved_game_owner(self):
        self.client.force_login(self.other); self.assertEqual(self.client.get(reverse('play',args=[self.a.pk])).status_code,404); self.assertEqual(self.client.post(reverse('game_action',args=[self.a.pk]),{'revision':0,'action':'encounter'}).status_code,404)
    def test_action_and_replay_protection(self):
        url=reverse('game_action',args=[self.a.pk]); self.client.post(url,{'revision':0,'action':'encounter'}); self.a.refresh_from_db(); self.assertEqual(self.a.revision,1); self.assertEqual(self.a.state['phase'],'battle'); self.client.post(url,{'revision':0,'action':'magic'}); self.a.refresh_from_db(); self.assertEqual(self.a.revision,1)
    def test_new_save(self):
        response=self.client.post(reverse('new_game'),{'name':'Another','hero1':'Iris','hero2':'Elena'}); self.assertEqual(response.status_code,302); a=Adventure.objects.get(owner=self.user,name='Another'); self.assertEqual(a.state['party'][0]['name'],'Iris'); self.assertNotEqual(a.pk,self.a.pk)
    def test_csrf(self):
        c=Client(enforce_csrf_checks=True); c.force_login(self.user); self.assertEqual(c.post(reverse('game_action',args=[self.a.pk]),{'revision':0,'action':'encounter'}).status_code,403)
    def test_signup(self):
        self.client.logout(); self.assertContains(self.client.get(reverse('signup')),'Create account'); response=self.client.post(reverse('signup'),{'username':'newhero','password1':'Strong-unusual-Password-91','password2':'Strong-unusual-Password-91'}); self.assertRedirects(response,reverse('lobby')); self.assertTrue(get_user_model().objects.filter(username='newhero').exists())
    def test_music_auth_and_allowlist(self):
        self.client.logout(); self.assertEqual(self.client.get(reverse('music',args=['battle'])).status_code,302); self.client.force_login(self.user); self.assertEqual(self.client.get(reverse('music',args=['unknown'])).status_code,404)
    def test_action_get_rejected(self):
        self.assertEqual(self.client.get(reverse('game_action',args=[self.a.pk])).status_code,405)

    def test_new_save_prologue(self):
        self.client.post(reverse('new_game'),{'name':'Opening'}); a=Adventure.objects.get(owner=self.user,name='Opening'); self.assertEqual(a.state['phase'],'prologue'); url=reverse('play',args=[a.pk]); action=reverse('game_action',args=[a.pk]); self.assertContains(self.client.get(url),'Begin prologue'); self.assertContains(self.client.get(url),'Will you enter with your mind or heart?'); self.assertContains(self.client.get(url),'/music/intro/'); self.client.post(action,{'revision':0,'action':'encounter'}); a.refresh_from_db();self.assertEqual(a.revision,0); self.client.post(action,{'revision':0,'action':'destiny:mind'}); a.refresh_from_db(); self.assertEqual(a.state['phase'],'chapter_intro'); self.assertContains(self.client.get(url),'CHAPTER ONE'); self.assertContains(self.client.get(url),'/music/prologue/'); reward=a.state['gil'];self.client.post(action,{'revision':0,'action':'destiny:mind'});a.refresh_from_db();self.assertEqual(a.state['gil'],reward);self.client.post(action,{'revision':1,'action':'enter_chapter'});a.refresh_from_db();self.assertEqual(a.state['phase'],'explore');self.assertContains(self.client.get(url),'Explore the Crossing')
    def test_existing_save_and_character_sheet_read_only(self):
        before=self.a.state.copy();response=self.client.get(reverse('play',args=[self.a.pk]));self.assertContains(response,'View Cloud character sheet');self.assertContains(response,'View Elena character sheet');self.assertContains(response,'id="hero-sheet-0"',count=1);self.assertContains(response,'Wind Storm');self.assertContains(response,'Shared party inventory');self.assertContains(response,'Magic &amp; abilities');self.assertNotContains(response,'Begin prologue');self.a.refresh_from_db();self.assertEqual(self.a.revision,0);self.assertEqual(self.a.state,before)
    def test_prologue_owner_isolation(self):
        self.client.post(reverse('new_game'),{'name':'Private prologue'});a=Adventure.objects.get(owner=self.user,name='Private prologue');self.client.force_login(self.other);self.assertEqual(self.client.get(reverse('play',args=[a.pk])).status_code,404);self.assertEqual(self.client.post(reverse('game_action',args=[a.pk]),{'revision':0,'action':'destiny:heart'}).status_code,404);a.refresh_from_db();self.assertEqual(a.state['phase'],'prologue')

    def test_town_interiors_and_old_save(self):
        url=reverse('play',args=[self.a.pk]); action=reverse('game_action',args=[self.a.pk])
        def move(value):
            self.client.post(action,{'revision':self.a.revision,'action':value}); self.a.refresh_from_db()
        move('town');self.assertContains(self.client.get(url),'Enter the inn');self.assertNotContains(self.client.get(url),'Buy · 50 gil')
        move('go:item_shop');self.assertContains(self.client.get(url),'Lisa');self.assertContains(self.client.get(url),'/music/item-shop/');self.assertContains(self.client.get(url),'Buy · 50 gil');move('buy:potion');self.assertEqual(self.a.state['inventory']['potion'],4)
        move('back_town');move('go:inn');self.assertContains(self.client.get(url),'Speak to Michelle');move('go:reception');self.assertContains(self.client.get(url),'Small room · 100 gil');move('sleep:small');self.assertContains(self.client.get(url),'/music/sleep/');move('wake_up');self.assertContains(self.client.get(url),'Open the drawer');self.assertTrue(self.a.state['story_flags']['slept_at_inn'])
        self.assertEqual(self.a.state['scene'],'room');self.assertContains(self.client.get(url),'Open the drawer');self.assertEqual(self.client.get(url).context['scene_image'],'bedroom');move('go:inn');self.assertEqual(self.a.state['scene'],'inn');self.assertNotContains(self.client.get(url),'Visit your guest room')
    def test_chest_and_revision(self):
        url=reverse('play',args=[self.a.pk]); action=reverse('game_action',args=[self.a.pk]);self.client.post(action,{'revision':0,'action':'explore'});self.assertContains(self.client.get(url),'Open the chest');self.client.post(action,{'revision':1,'action':'open_chest'});self.a.refresh_from_db();gil=self.a.state['gil'];self.assertGreater(gil,200);self.client.post(action,{'revision':1,'action':'open_chest'});self.a.refresh_from_db();self.assertEqual(self.a.state['gil'],gil)
    def test_puzzle_form_and_state(self):
        url=reverse('play',args=[self.a.pk]); action=reverse('game_action',args=[self.a.pk]);
        for a in ('town','go:inn','go:library','puzzle:inspect:desk','go:inn','back_town','go:alley','go:wall','say:flag','go:round_room','puzzle:inspect:table','puzzle:inspect:paintings','puzzle:use:cloth:flag'):
            self.client.post(action,{'revision':self.a.revision,'action':a});self.a.refresh_from_db()
        self.assertContains(self.client.get(url),'Open rectangle box');self.client.post(action,{'revision':self.a.revision,'action':'rectangle_code','rectangle_code':self.a.state['story_flags']['rectangle_code']});self.a.refresh_from_db();self.assertTrue(self.a.state['story_flags']['rectangle_opened']);self.assertEqual(self.a.state['gil'],400)
    def test_new_music_files(self):
        for track in ('item-shop','weapon-shop','materia-shop','inn','sleep','wake','alley','dark-alley','forest','mountain','snow','round-room','basement'):
            response=self.client.get(reverse('music',args=[track])); self.assertEqual(response.status_code,200); self.assertEqual(response['Content-Type'],'audio/mpeg');response.close()

    def test_v27_scene_rendering(self):
        from engine.world import SCENES,move
        from engine.minigame import start
        for scene in SCENES:
            with self.subTest(scene=scene):
                state=create_adventure();move(state,scene)
                if scene=='tic_tac_toe':state['story_flags']={'ttt':start()}
                Adventure.objects.filter(pk=self.a.pk).update(state=state)
                response=self.client.get(reverse('play',args=[self.a.pk]));self.assertContains(response,SCENES[scene][0]);self.assertContains(response,'Character story')
    def test_v27_multi_enemy_target_persists(self):
        from engine.rules import act
        from engine.test_v27 import Roll
        from .views import get_catalogue
        state=create_adventure();act(state,'encounter',get_catalogue(),Roll(6));Adventure.objects.filter(pk=self.a.pk).update(state=state)
        url=reverse('play',args=[self.a.pk]);action=reverse('game_action',args=[self.a.pk]);self.assertContains(self.client.get(url),'value="target:2"');self.client.post(action,{'revision':0,'action':'target:2'});self.a.refresh_from_db();self.assertEqual(self.a.state['target'],2);self.assertEqual(self.a.state['turn'],0)
        self.client.post(action,{'revision':0,'action':'target:1'});self.a.refresh_from_db();self.assertEqual(self.a.state['target'],2)
    def test_v27_gear_shop_and_hero_bag(self):
        from engine.world import move
        state=create_adventure();state['gil']=1000;move(state,'weapon_shop');Adventure.objects.filter(pk=self.a.pk).update(state=state)
        url=reverse('play',args=[self.a.pk]);action=reverse('game_action',args=[self.a.pk]);self.assertContains(self.client.get(url),'Buy for Cloud');self.client.post(action,{'revision':0,'action':'buygear:0:blade storm'});self.a.refresh_from_db();self.assertEqual(self.a.state['gil'],500);self.assertContains(self.client.get(url),'value="equip:0:blade storm"');self.client.post(action,{'revision':1,'action':'equip:0:blade storm'});self.a.refresh_from_db();self.assertEqual(self.a.state['party'][0]['weapon'],'blade storm');self.assertEqual(self.a.state['party'][1]['weapon'],'sand storm')
    def test_v27_challenge_and_stale_move(self):
        from engine.world import move
        state=create_adventure();move(state,'basement');Adventure.objects.filter(pk=self.a.pk).update(state=state);url=reverse('play',args=[self.a.pk]);action=reverse('game_action',args=[self.a.pk]);self.client.post(action,{'revision':0,'action':'basement:left'});self.assertContains(self.client.get(url),'Tic-tac-toe');self.client.post(action,{'revision':1,'action':'ttt:cell:4'});self.a.refresh_from_db();board=self.a.state['story_flags']['ttt']['board'];self.assertEqual(board[4],'X');self.assertEqual(board.count('O'),1);self.client.post(action,{'revision':1,'action':'ttt:cell:0'});self.a.refresh_from_db();self.assertEqual(self.a.state['story_flags']['ttt']['board'],board)
    def test_v27_admin_csrf_fresh_form(self):
        user=self.user;user.is_staff=True;user.is_superuser=True;user.save();c=Client(enforce_csrf_checks=True);login_url=reverse('login');c.get(login_url);token=c.cookies['csrftoken'].value;response=c.post(login_url,{'username':user.username,'password':'Test-password-42','csrfmiddlewaretoken':token});self.assertEqual(response.status_code,302);self.assertNotEqual(c.cookies['csrftoken'].value,token);self.assertEqual(c.get(reverse('admin:index')).status_code,200);response=c.post(reverse('game_action',args=[self.a.pk]),{'revision':0,'action':'encounter','csrfmiddlewaretoken':token});self.assertContains(response,'This form has expired',status_code=403);self.a.refresh_from_db();self.assertEqual(self.a.revision,0)

    def test_v271_map_uses_available_actions_and_current_region(self):
        from engine.world import move
        state=create_adventure();url=reverse('play',args=[self.a.pk])
        for scene,enabled,current in [('crossing',{'town','go:forest','go:mountains','go:snow'},'center'),('town',{'crossing'},'west'),('item_shop',set(),'west'),('basement_chest',set(),'west'),('snow',{'crossing'},'south')]:
            with self.subTest(scene=scene):
                move(state,scene);Adventure.objects.filter(pk=self.a.pk).update(state=state)
                response=self.client.get(url);self.assertEqual(response.status_code,200)
                nodes=response.context['map_nodes'];self.assertEqual({n['action'] for n in nodes if n['enabled']},enabled)
                self.assertEqual([n['position'] for n in nodes if n['current']],[current]);from pathlib import Path;self.assertContains(response, 'region-map-castle.webp' if (Path(__file__).parent/'static'/'game'/'region-map-castle.webp').is_file() else 'region-map.webp')
        self.a.refresh_from_db();self.assertEqual(self.a.revision,0)

    def test_v420_snow_retreat_is_legal_with_and_without_boots(self):
        from engine.world import move, options
        url=reverse('play',args=[self.a.pk])
        action=reverse('game_action',args=[self.a.pk])
        for boots in (False,True):
            with self.subTest(boots=boots):
                state=create_adventure();move(state,'snow')
                if boots:state.setdefault('story_flags',{})['snow_boots']=True
                else:state.setdefault('story_flags',{}).pop('snow_boots',None)
                allowed=dict(options(state))
                self.assertIn('crossing',allowed)
                self.assertEqual('snow:escape' in allowed,not boots)
                Adventure.objects.filter(pk=self.a.pk).update(state=state,revision=0)
                response=self.client.get(url)
                self.assertEqual(response.status_code,200)
                self.assertEqual({n['action'] for n in response.context['map_nodes'] if n['enabled']},{'crossing'})
                response=self.client.post(action,{'revision':0,'action':'crossing'})
                self.assertEqual(response.status_code,302)
                self.a.refresh_from_db()
                self.assertEqual(self.a.state['scene'],'crossing')
                self.assertEqual(self.a.revision,1)

    def test_v271_village_art_and_explicit_action_endpoint(self):
        from engine.world import move
        state=create_adventure();move(state,'town');Adventure.objects.filter(pk=self.a.pk).update(state=state)
        response=self.client.get(reverse('play',args=[self.a.pk]));from pathlib import Path;self.assertRegex(response.content.decode(), r'/static/game/scene-town' + ('-lisa' if (Path(__file__).parent/'static'/'game'/'scene-town-lisa.webp').is_file() else '') + r'\.webp(?:\?v=\d+)?"');self.assertContains(response,'an umbrella girl and a misty alley');self.assertRegex(response.content.decode(), r'/static/game/navigation\.js(?:\?v=\d+)?"');self.assertContains(response,'action="'+reverse('game_action',args=[self.a.pk])+'"')
        self.assertContains(response,'value="go:umbrella"');self.assertContains(response,'aria-current="location"',count=1)

    def test_v28_scene_art_exists_and_get_is_read_only(self):
        from django.contrib.staticfiles import finders
        from engine.world import SCENES,move
        from engine.minigame import start
        url=reverse('play',args=[self.a.pk])
        for scene in SCENES:
            with self.subTest(scene=scene):
                state=create_adventure();move(state,scene)
                if scene=='tic_tac_toe':state['story_flags']={'ttt':start()}
                Adventure.objects.filter(pk=self.a.pk).update(state=state)
                response=self.client.get(url);self.assertEqual(response.status_code,200)
                name='game/scene-'+response.context['scene_image']+'.webp'
                self.assertTrue(finders.find(name),name);self.assertContains(response,name)
                self.assertContains(response,'data-open-panel="map-panel"')
                self.a.refresh_from_db();self.assertEqual(self.a.revision,0);self.assertEqual(self.a.state,state)

    def test_v28_catalogue_controls_and_item_art(self):
        from django.contrib.staticfiles import finders
        from engine.world import move
        state=create_adventure();state['gil']=1000;url=reverse('play',args=[self.a.pk])
        for scene in ('item_shop','weapon_shop','materia_shop'):
            with self.subTest(scene=scene):
                move(state,scene);Adventure.objects.filter(pk=self.a.pk).update(state=state)
                response=self.client.get(url);self.assertContains(response,'data-open-panel="catalogue-panel"');self.assertContains(response,'id="catalogue-panel"',count=1)
                self.assertContains(response,'Browse catalogue')
                for item in response.context['shop']+response.context['browse']:
                    self.assertTrue(finders.find('game/item-'+item['art']+'.webp'))
                self.assertContains(response,'form="game-actions" name="action"')
        self.a.refresh_from_db();self.assertEqual(self.a.revision,0)

    def test_v28_monster_art_follows_each_enemy(self):
        from django.contrib.staticfiles import finders
        from engine.rules import act
        from engine.test_v27 import Roll
        from .views import get_catalogue
        state=create_adventure();act(state,'encounter',get_catalogue(),Roll(6))
        for e,species in zip(state['enemies'],('Snake','Dragon','Lizard')):e['species']=species
        state['enemy']=state['enemies'][0]
        Adventure.objects.filter(pk=self.a.pk).update(state=state)
        response=self.client.get(reverse('play',args=[self.a.pk]))
        self.assertEqual(response.context['scene_image'],'battle-crossing')
        from .artwork import resolve_battle
        expected=resolve_battle('crossing',state['enemies'],state.get('battle_number',0))
        self.assertEqual(response.context['battle_scene_file'],expected['file']);self.assertEqual(response.context['battle_painted'],expected['painted'])
        self.assertEqual([x['target_index'] for x in response.context['enemies']],[x['target_index'] for x in expected['enemies']])
        if not expected['painted']:self.assertContains(response,'Illustrated encounter not yet available')
        self.assertTrue(finders.find('game/'+response.context['battle_scene_file']))
        self.assertContains(response,response.context['battle_scene_file'])
        self.assertNotContains(response,'game/monster-spider.webp')
        self.assertContains(response,'value="target:2"')

    def test_v281_copy_save_is_independent_and_owner_only(self):
        url=reverse('copy_save',args=[self.a.pk])
        self.assertEqual(self.client.get(url).status_code,405)
        self.assertEqual(self.client.post(url,{'name':'Checkpoint'}).status_code,302)
        clone=Adventure.objects.get(owner=self.user,name='Checkpoint')
        self.assertEqual(clone.state,self.a.state)
        self.assertNotEqual(clone.pk,self.a.pk)
        clone.state['gil']+=10; clone.save()
        self.a.refresh_from_db(); self.assertNotEqual(clone.state['gil'],self.a.state['gil'])
        self.client.force_login(self.other)
        self.assertEqual(self.client.post(url,{'name':'Forbidden'}).status_code,404)

    def test_v281_inventory_target_action(self):
        state=self.a.state; state['party'][0]['hp']=1
        Adventure.objects.filter(pk=self.a.pk).update(state=state)
        response=self.client.get(reverse('play',args=[self.a.pk]))
        self.assertContains(response,'value="use:0:potion"')
        self.client.post(reverse('game_action',args=[self.a.pk]),{'revision':0,'action':'use:0:potion'})
        self.a.refresh_from_db(); self.assertGreater(self.a.state['party'][0]['hp'],1)
        self.assertEqual(self.a.state['inventory']['potion'],state['inventory']['potion']-1)
        self.assertEqual(self.a.state['party'][1]['hp'],state['party'][1]['hp'])

    def test_v29_scene_registry_distinguishes_shops(self):
        from .artwork import SCENE_IMAGES, scene_image
        from engine.world import SCENES
        from django.contrib.staticfiles import finders
        self.assertEqual(set(SCENE_IMAGES), set(SCENES))
        for scene in SCENES:
            for phase in ('town','battle'):
                self.assertTrue(finders.find('game/scene-'+scene_image(scene,phase)+'.webp'))
        self.assertNotEqual(SCENE_IMAGES['materia_shop'],SCENE_IMAGES['library'])
        self.assertNotEqual(SCENE_IMAGES['weapon_shop'],SCENE_IMAGES['item_shop'])
        self.assertEqual(SCENE_IMAGES['chest'],'chest')

    def test_v29_overwrite_requires_confirmation_and_preserves_ownership(self):
        target=Adventure.objects.create(owner=self.user,name='Checkpoint',state=create_adventure())
        forbidden=Adventure.objects.create(owner=self.other,name='Private',state=create_adventure())
        state=self.a.state;state['gil']=777;Adventure.objects.filter(pk=self.a.pk).update(state=state)
        url=reverse('overwrite_save',args=[self.a.pk,target.pk]);data={'source_revision':0,'target_revision':0,'confirm':'yes'}
        self.assertEqual(self.client.post(url,{'source_revision':0,'target_revision':0}).status_code,400)
        self.assertEqual(self.client.post(reverse('overwrite_save',args=[self.a.pk,forbidden.pk]),data).status_code,404)
        self.assertEqual(self.client.post(url,data).status_code,302);target.refresh_from_db();self.assertEqual(target.state['gil'],777);self.assertEqual(target.revision,1);self.assertEqual(target.name,'Checkpoint')
        self.client.post(url,data);target.refresh_from_db();self.assertEqual(target.revision,1)

    def test_v29_item_effects_and_full_hp_rejection(self):
        state=self.a.state;state['party'][1]['hp']=1;Adventure.objects.filter(pk=self.a.pk).update(state=state)
        url=reverse('game_action',args=[self.a.pk]);self.client.post(url,{'revision':0,'action':'use:0:potion'});self.a.refresh_from_db();self.assertEqual(self.a.revision,0)
        self.client.post(url,{'revision':0,'action':'use:1:potion'});self.a.refresh_from_db();self.assertEqual(self.a.revision,1);self.assertGreater(self.a.state['party'][1]['hp'],1);self.assertIn('HP restored by',self.a.state['dialogue'])
        self.assertEqual(self.a.state['party'][0]['hp'],state['party'][0]['hp'])
        response=self.client.get(reverse('play',args=[self.a.pk]));self.assertContains(response,'data-item-target="use:1:potion"');self.assertContains(response,'Confirm use');self.assertContains(response,'Expand all');self.assertNotContains(response,'data-open-panel="materia-panel"')

    def test_v294_inn_art_is_not_guest_room_art(self):
        from pathlib import Path
        from django.contrib.staticfiles import finders
        from .artwork import scene_image
        lobby=Path(finders.find('game/scene-'+scene_image('inn','town')+'.webp'))
        room=Path(finders.find('game/scene-'+scene_image('room','town')+'.webp'))
        self.assertNotEqual(lobby.read_bytes(),room.read_bytes())
        self.assertEqual(scene_image('reception','town'),'inn')
        self.assertEqual(scene_image('sleeping','town'),'bedroom')

    def test_v294_basement_chest_art_button_uses_loot_action(self):
        from engine.world import move
        state=create_adventure();move(state,'basement_chest')
        Adventure.objects.filter(pk=self.a.pk).update(state=state)
        url=reverse('play',args=[self.a.pk]); action=reverse('game_action',args=[self.a.pk])
        self.assertContains(self.client.get(url),'class="treasure-discovery treasure-button" name="action" value="trap:loot"')
        self.client.post(action,{'revision':0,'action':'trap:loot'});self.a.refresh_from_db()
        self.assertEqual(self.a.state['scene'],'basement');self.assertGreater(self.a.state['gil'],200)

    def test_v295_painted_battle_targets_preserve_engine_index(self):
        from engine.rules import act
        from engine.test_v27 import Roll
        from .views import get_catalogue
        state=create_adventure();act(state,'encounter',get_catalogue(),Roll(3))
        state['enemies'][0]['species']='Giant';state['enemies'][1]['species']='Spider';state['enemy']=state['enemies'][0];state['battle_number']=0
        Adventure.objects.filter(pk=self.a.pk).update(state=state)
        response=self.client.get(reverse('play',args=[self.a.pk]))
        from .artwork import BATTLE_ART
        self.assertTrue(response.context['battle_painted']);self.assertEqual([x['target_index'] for x in response.context['enemies']],[{'giant':0,'spider':1}[sp] for sp in BATTLE_ART['crossing-bridge/giant-spider']['slots']])
        self.assertContains(response,'battle-painted-crossing-bridge-giant-spider.webp')
        self.assertContains(response,'value="target:1"');self.assertContains(response,'value="target:0"')

    def test_v295_chest_reveal_and_library_absence(self):
        from engine.world import move
        state=create_adventure();move(state,'library');state['story_flags']={'white_present':True}
        Adventure.objects.filter(pk=self.a.pk).update(state=state)
        url=reverse('play',args=[self.a.pk]);action=reverse('game_action',args=[self.a.pk])
        response=self.client.get(url);self.assertContains(response,'scene-library-absent.webp');self.assertNotContains(response,'value="talk:white"')
        state=create_adventure();move(state,'chest');state['story_flags']={'chest_count':3}
        Adventure.objects.filter(pk=self.a.pk).update(state=state)
        self.client.post(action,{'revision':0,'action':'open_chest'});response=self.client.get(url)
        self.assertContains(response,'reward-chest-potion.webp');self.assertContains(response,'Potion ×2')
        self.a.refresh_from_db();self.assertEqual(self.a.state['inventory']['potion'],5)

    def test_v296_large_chest_and_reward_inside_art_pane(self):
        from engine.world import move
        state=create_adventure();move(state,'chest');state['story_flags']={'chest_count':3}
        Adventure.objects.filter(pk=self.a.pk).update(state=state)
        url=reverse('play',args=[self.a.pk]);action=reverse('game_action',args=[self.a.pk])
        response=self.client.get(url)
        self.assertEqual(response.context['chest_open_action'],'open_chest')
        self.assertContains(response,'scene-illustration chest-stage')
        self.assertContains(response,'treasure-discovery treasure-button')
        self.client.post(action,{'revision':0,'action':'open_chest'})
        response=self.client.get(url)
        self.assertEqual(response.context['chest_open_action'],'')
        self.assertContains(response,'chest-result chest-panorama')
        self.assertContains(response,'Potion ×2')
        self.assertNotContains(response,'treasure-discovery treasure-button')
        self.a.refresh_from_db();self.assertEqual(self.a.state['inventory']['potion'],5)

    def test_v296_waterfall_art_keeps_original_enemy_ids(self):
        from engine.rules import act
        from engine.test_v27 import Roll
        from .views import get_catalogue
        state=create_adventure();act(state,'encounter',get_catalogue(),Roll(3))
        state['enemies'][0]['species']='Giant';state['enemies'][1]['species']='Spider';state['enemy']=state['enemies'][0];state['battle_number']=1
        Adventure.objects.filter(pk=self.a.pk).update(state=state)
        response=self.client.get(reverse('play',args=[self.a.pk]))
        self.assertTrue(response.context['battle_painted'])
        self.assertContains(response,'battle-painted-crossing-waterfall-giant-spider.webp')
        from .artwork import BATTLE_ART
        self.assertEqual([x['target_index'] for x in response.context['enemies']],[{'giant':0,'spider':1}[sp] for sp in BATTLE_ART['crossing-waterfall/giant-spider']['slots']])

    def test_chest_ambush_immediately_enters_battle(self):
        from engine.world import move
        state=create_adventure();move(state,'chest');state['story_flags']={'chest_count':2}
        Adventure.objects.filter(pk=self.a.pk).update(state=state)
        url=reverse('play',args=[self.a.pk]);action=reverse('game_action',args=[self.a.pk])
        response=self.client.post(action,{'revision':0,'action':'open_chest'},follow=True)
        self.a.refresh_from_db();before=self.a.state
        self.assertEqual(self.a.revision,1);self.assertEqual(before['phase'],'battle')
        self.assertTrue(response.context['battle_view']);self.assertEqual(response.context['track'],'battle')
        self.assertContains(response,'value="attack"');self.assertContains(response,'value="target:0"')
        self.assertContains(response,'A sudden threat closes in!')
        self.assertNotContains(response,'continue_chest_battle');self.assertNotContains(response,'treasure-discovery treasure-button')
        self.assertNotContains(response,'reward-chest-empty.webp')
        response=self.client.get(url);self.a.refresh_from_db()
        self.assertEqual(self.a.state,before);self.assertEqual(self.a.revision,1)
        self.client.post(action,{'revision':0,'action':'open_chest'})
        self.a.refresh_from_db();self.assertEqual(self.a.state,before);self.assertEqual(self.a.revision,1)
        self.client.post(action,{'revision':1,'action':'target:0'});self.a.refresh_from_db()
        self.assertEqual(self.a.revision,2);self.assertEqual(self.a.state['enemies'],before['enemies'])
        self.assertNotIn('chest_result',self.a.state)

    def test_saved_legacy_ambush_renders_combat_without_mutating_save(self):
        from engine.rules import act
        from engine.test_rules import FixedRandom
        from .views import get_catalogue
        state=create_adventure();act(state,'encounter',get_catalogue(),FixedRandom())
        state['chest_result']={'kind':'ambush','quantity':0,'message':'Ambush from an older save!'}
        Adventure.objects.filter(pk=self.a.pk).update(state=state,revision=8)
        response=self.client.get(reverse('play',args=[self.a.pk]))
        self.assertTrue(response.context['battle_view']);self.assertEqual(response.context['track'],'battle')
        self.assertContains(response,'Ambush from an older save!');self.assertContains(response,'value="attack"')
        self.assertNotContains(response,'continue_chest_battle')
        self.a.refresh_from_db();self.assertEqual(self.a.state,state);self.assertEqual(self.a.revision,8)
