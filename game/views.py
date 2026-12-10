import copy
from pathlib import Path
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.http import FileResponse,Http404,HttpResponseBadRequest
from django.shortcuts import render,redirect,get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST,require_safe
from .models import Adventure,Definition
from . import scene_ui, reward_ui, soundtrack
from engine.rules import act,create_adventure,xp_threshold,weapon_damage,balanced_strike
from engine.prologue import start_prologue,PASSAGES,CHAPTER_TEXT
from engine.world import current_scene, options, SCENES, TOWN_SCENES
from engine import gear, puzzles, presentation, chapter_one, balance
from engine.quest import SCENES as QUEST_SCENES
from .artwork import scene_image as get_scene_image, monster_image, item_image, resolve_battle

TRACKS={'intro':'main_intro/intro.mp3','prologue':'main_intro/prologue.mp3','crossing':'chapter_1/chapter_1_the_crossing.mp3','battle':'battle/battle_one.mp3','victory':'battle/battle_win.mp3','town':'chapter_1/chapter_1_town_abreheim.mp3'}

TRACKS.update({'item-shop':'chapter_1/chapter_1_item_shop.mp3','weapon-shop':'chapter_1/chapter_1_weapon_shop.mp3','materia-shop':'chapter_1/chapter_1_materia_shop.mp3','inn':'chapter_1/chapter_1_abreheim_inn.mp3','sleep':'For all/sleep_song.mp3','wake':'For all/sleeping_at_in.mp3','alley':'chapter_1/chapter_1_abrehiem_ally.mp3','dark-alley':'chapter_1/chapter_1_abrehiem_ally_dark.mp3','forest':'chapter_1/chapter_1_forest.mp3','mountain':'chapter_1/chapter_1_mountain.mp3','snow':'chapter_1/chapter_1_snow_area.mp3','round-room':'chapter_1/chapter_1_round_room.mp3','basement':'chapter_1/chapter_1_basement.mp3'})

def home(request):
    return render(request,'game/home.html')

def signup(request):
    if request.user.is_authenticated: return redirect('lobby')
    form=UserCreationForm(request.POST or None)
    if request.method=='POST' and form.is_valid():
        login(request,form.save()); return redirect('lobby')
    return render(request,'registration/signup.html',{'form':form})

@login_required
def lobby(request):
    if request.method == 'POST':
        if request.POST.get('operation') != 'delete_save' or request.POST.get('confirm') != 'yes':
            return HttpResponseBadRequest('Explicit deletion confirmation required.')
        try:
            pk=int(request.POST.get('slot',''))
            revision=int(request.POST.get('revision',''))
        except ValueError:
            return HttpResponseBadRequest('Missing save identifier or revision.')
        # Owner restriction and revision check apply to the delete itself.
        slot=get_object_or_404(Adventure,pk=pk,owner=request.user)
        deleted,_=Adventure.objects.filter(pk=pk,owner=request.user,revision=revision).delete()
        if deleted:
            request.session.pop(f'action_feedback:{pk}',None)
            messages.success(request,f'Deleted save slot: {slot.name}.')
        else:
            messages.warning(request,'The save changed. Review it before deleting.')
        return redirect(request.path+'?manage=1')
    if request.method != 'GET' and request.method != 'HEAD':
        return HttpResponseBadRequest('Unsupported request.')
    return render(request,'game/manage_saves.html' if request.GET.get('manage')=='1' else 'game/lobby.html',
                  {'adventures':request.user.adventures.all()})

@login_required
@require_POST
def new_game(request):
    name=request.POST.get('name','').strip()[:80] or 'The Crossing'
    cloud=request.POST.get('hero1','').strip()[:30] or 'Cloud'
    elena=request.POST.get('hero2','').strip()[:30] or 'Elena'
    a=Adventure.objects.create(owner=request.user,name=name,state=dict(start_prologue(puzzles.enable(create_adventure(cloud,elena))),chapter_route=421))
    return redirect('play',pk=a.pk)

def get_catalogue():
    from engine.economy import row
    return {(d.category,d.key):row(d.category,d.key,d.data['values']) for d in Definition.objects.all()}

USABLE_ITEMS = ('potion', 'ether', 'antidote', 'phoenix_down', 'silver_dust')

def _build_journal_groups(entries):
    groups = [
        {'title': 'Prologue', 'eyebrow': 'Before Chapter I', 'entries': ['Cloud and Elena crossed the portal and began their journey into the lost world.']},
        {'title': 'Chapter I · Journey', 'eyebrow': 'Exploration', 'entries': []},
        {'title': 'Chapter I · Battles & rewards', 'eyebrow': 'Combat log', 'entries': []},
        {'title': 'Chapter I · Clues & discoveries', 'eyebrow': 'Story notes', 'entries': []},
    ]
    for entry in entries:
        text = entry.lower()
        if any(word in text for word in ('encounter', 'victory', 'damage', 'casts', 'hits', 'strikes', 'misses', 'immune', 'poison', 'paraly', 'defend', 'steals', 'escapes', 'appears', 'gil', 'xp', 'level')):
            groups[2]['entries'].append(entry)
        elif any(word in text for word in ('clue', 'secret', 'key', 'door', 'library', 'statue', 'rumor', 'searched', 'rested', 'wake', 'room', 'drawer', 'window', 'closet', 'chest')):
            groups[3]['entries'].append(entry)
        else:
            groups[1]['entries'].append(entry)
    return [group for group in groups if group['entries']]


@login_required
def play(request,pk):
    a=get_object_or_404(Adventure,pk=pk,owner=request.user)
    s=puzzles.enable(copy.deepcopy(a.state))
    feedback=request.session.pop(f"action_feedback:{pk}", None)
    if not feedback or feedback.get("revision")!=a.revision: feedback=None
    if s['phase'] in ('prologue','chapter_intro'):
        intro_shots=[name if (Path(__file__).parent/'static'/'game'/name).is_file() else fallback for name,fallback in [('cinematic-intro-world.webp','portal.webp'),('cinematic-intro-heroes.webp','scene-crossing.webp'),('cinematic-intro-portal.webp','portal.webp')]]
        return render(request,'game/prologue.html',{'intro_movie':(Path(__file__).parent/'static'/'game'/'chapter-intro.mp4').is_file(),'intro_shots':intro_shots,'adventure':a,'s':s,'passages':PASSAGES,'chapter_text':CHAPTER_TEXT,'track':'intro' if s['phase']=='prologue' else 'prologue'})
    phase=s['phase']; scene=current_scene(s); title,scene_track,art,description=SCENES[scene]; track=soundtrack.select_track(settings.BASE_DIR,scene,phase,scene_track,s.get('chapter1_boss'))
    if scene=='snow' and s.get('story_flags',{}).get('snow_boots'):description='With Snow Boots, the southern snow can now be crossed. Follow the frozen pass.'
    chest_result=s.get('chest_result')
    battle_view=phase=='battle'
    # Old saves may still contain an ambush presentation event. Combat was
    # already created by the original action; render it without another POST.
    ambush_message=(chest_result.get('message','') or 'The empty chest was an ambush!') if battle_view and chest_result and chest_result.get('kind')=='ambush' else ''
    scene_image = get_scene_image(scene, phase, s)
    if battle_view:
        chest_result=None
    elif chest_result:
        chest_result=dict(chest_result, art={'potion':'reward-chest-potion.webp','empty':'reward-chest-empty.webp','gil':'reward-chest-gil.webp'}.get(chest_result.get('kind'),'treasure-chest.webp'))
    catalogue=get_catalogue()
    shop=[]; browse=[]
    if phase=='town' and scene=='item_shop':
        for d in Definition.objects.filter(category='abreheim'):
            name,price,initial=catalogue[('abreheim',d.key)]; shop.append({'key':name,'label':name.replace('_',' ').title(),'price':price,'stock':s['shop_stock'].get(name,initial)})
    if scene=='weapon_shop' and phase=='town':
        browse=[{'key':d.key,'label':d.key.title(),'price':catalogue[('shop_buy',d.key)][2], 'verb':'buygear'} for d in Definition.objects.filter(category='shop_buy')]
    if scene=='materia_shop' and phase=='town':
        browse=[{'key':d.key,'label':d.key.title(),'price':catalogue[('magic',d.key)][3], 'verb':'buyspell'} for d in Definition.objects.filter(category='magic') if isinstance(d.data['values'][3],int)]
    for item in shop+browse:
        key=item['key'].lower().replace('_',' ')
        item['art']=({'blade storm':'blade-storm','excalibur':'excalibur','sand storm':'sand-storm','wind storm':'wind-storm','light armor':'light-armor','heavy armor':'armor','silver ring':'ring','the mark of the serpents':'serpent-ring'}.get(key,'sword') if item.get('verb')=='buygear' else item_image(key))
    party=[]
    for idx,h in enumerate(s['party']):
        weapon=catalogue.get(('weapon_powers',h['weapon']))
        spell=catalogue.get(('magic','fire'),['fire',8,4])
        equipped=[{'key':k,'label':gear.spell_name(k,v,catalogue).title(),'ap':v,'cost':(balance.mana_cost(h,gear.spell_name(k,v,catalogue),catalogue['magic',gear.spell_name(k,v,catalogue)][2]) if not battle_view or (s.get('enemy') or {}).get('balance_version') else catalogue['magic',gear.spell_name(k,v,catalogue)][2])} for k,v in gear.spells(h).items()]
        cast_options=[{'key':'cast:'+rank,'label':rank.title(),'cost':(balance.mana_cost(h,rank,catalogue['magic',rank][2]) if not battle_view or (s.get('enemy') or {}).get('balance_version') else catalogue['magic',rank][2])} for _,rank in gear.available_casts(h,catalogue)]
        bag=[{'key':k,'label':k.title(),'qty':v} for k,v in h.get('gear_bag',{}).items() if v>0]
        reserve=[{'key':k,'label':k.title(),'ap':v} for k,v in h.get('materia_bag',{}).items()]
        biography=('A swordsman who remembers the warmth of a small home before the planet changed. He enters the portal to protect what remains, but must learn that courage is not simply strength.' if h['portrait']=='cloud' else 'A traveller drawn to the mysteries of the changing world. She sees connections that others overlook and hopes the journey through time will reveal how their home can heal.')
        party.append(dict(h, index=idx, biography=biography, cast_options=cast_options, equipped=equipped, bag=bag, reserve=reserve, slots=gear.slots(h,catalogue), xp_next=xp_threshold(h['level']) if h['level']<20 else None, weapon_power=weapon[1] if weapon else None, weapon_slots=weapon[3] if weapon else None, physical_damage=(weapon_damage(h,weapon[1]) if battle_view and not (s.get('enemy') or {}).get('balance_version') else balanced_strike(h,weapon[1])) if weapon else h['attack'], spell_power=spell[1], spell_cost=spell[2]))
    inventory_entries = []
    for key, qty in s['inventory'].items():
        if qty <= 0:
            continue
        label = key.replace('_', ' ').title()
        art = item_image(key)
        if key==chapter_one.RELIC:
            label='Travellers’ relic'
        special_art={'travellers_relic':'clue-aligned-seal.webp','snow_boots':'clue-snow-boots.webp'}.get(key,'')
        targets = []
        for hero in party:
            enabled = False
            if key == 'potion':
                enabled = hero['hp'] > 0 and hero['hp'] < hero['max_hp']
            elif key == 'ether':
                enabled = hero['mp'] < hero['max_mp']
            elif key == 'antidote':
                enabled = hero.get('poison_turns', 0) > 0
            elif key == 'phoenix_down':
                enabled = hero['hp'] <= 0
            elif key == 'silver_dust':
                enabled = hero.get('paralyzed', False)
            if key != 'phoenix_down' and hero['hp'] <= 0: enabled = False
            targets.append({'index': hero['index'], 'name': hero['name'], 'enabled': enabled, 'hp': hero['hp'], 'mp':hero['mp'], 'max_hp':hero['max_hp'], 'max_mp':hero['max_mp'], 'portrait':hero['portrait']})
        inventory_entries.append({
            'key': key,
            'label': label,
            'qty': qty,
            'art': art,
            'relic': key==chapter_one.RELIC,
            'special': key in (chapter_one.RELIC,'snow_boots'),
            'boots': key=='snow_boots',
            'art_file': (special_art if special_art and (Path(__file__).parent/'static'/'game'/special_art).is_file() else ''),
            'usable': key in USABLE_ITEMS and phase in ('explore', 'town', 'victory', 'escaped') and scene != 'sleeping',
            'targets': targets,
        })

    log_entries=list(reversed(s.get('log', [])))
    journal_groups=_build_journal_groups(log_entries)
    journal_groups[0]['entries'] = list(PASSAGES) + ([s['destiny']['reward']] if s.get('destiny',{}).get('reward') else [])
    choices=options(s) if phase!='battle' else []
    allowed={action for action,_ in choices}
    # The map mirrors legal actions, rather than inventing travel shortcuts.
    if scene in TOWN_SCENES or scene in ('castle_passage','round_room','basement','tic_tac_toe','basement_trap','basement_chest'):
        region='town'
    elif scene in ('crossing','chest'): region='crossing'
    elif scene in ('forest','forest_gate','forest_depths','forest_keeper'): region='forest'
    elif scene in ('snow','snow_pass','snow_shelter'): region='snow'
    elif scene=='castle_approach': region='castle'
    else: region='mountains'
    map_nodes=[dict(position=position,label=label,action=action,icon=icon,region=subtitle,
                    current=region==key,enabled=action in allowed and region!=key)
               for key,position,label,action,icon,subtitle in [
                    ('mountains','north','Northern Mountains','go:mountains','▲','High cliffs'),
                    ('town','west','Abreheim','town','⌂','Mountain village'),
                    ('crossing','center','The Crossing','crossing','✦','Crossroads'),
                    ('forest','east','Eastern Forest','go:forest','♧','Ancient woodland'),
                    ('snow','south','Southern Snow','go:snow','❄','Deep snow')]]
    enemies=[dict(e, art=monster_image(e)) for e in (s.get('enemies') or ([s['enemy']] if s.get('enemy') else []))]
    battle=resolve_battle(scene,enemies,s.get('battle_number',0)) if battle_view else None
    chest_open_action = next((action for action, _ in choices if action in ('open_chest', 'trap:loot')), '') if not chest_result else ''
    if battle: enemies=battle['enemies']
    battle_scene=battle['file'] if battle else ''
    puzzle=puzzles.context(s,scene)
    from engine import story421
    if story421.physical_trial(s,scene):
        description={'tree_door':'The shrine’s ancient relief hides survey markings. Compare it with the history of the old courier road.','forest_gate':'A silver crescent socket lies in the living gate. Investigate the courier’s lost belongings.'}[scene]
        f=s.get('story_flags',{})
        if scene=='tree_door' and f.get('root_trial'):description='The relief has awakened. Return to the chamber and investigate the lion sanctuary.'
        if scene=='forest_gate' and f.get('winter_gate'):description='The gate is open. Enter the enchanted forest through the living arch.'
    story_art_missing=scene in story421.ART and scene_image!=story421.ART[scene]
    if story_art_missing:
        # The same action/target buttons are available until new art is approved.
        puzzle['hotspots']=[dict(point,x=18+(i%3)*32,y=35+(i//3)*25) for i,point in enumerate(puzzle['hotspots'])]
    for item in puzzle['items']:
        filename='clue-'+item['key'].replace('_','-')+'.webp'
        if (Path(__file__).parent/'static'/'game'/filename).is_file(): item['art']=filename
    map_art='region-map-castle.webp' if (Path(__file__).parent/'static'/'game'/'region-map-castle.webp').is_file() else 'region-map.webp'
    discoveries=copy.deepcopy(feedback.get('discoveries',[])) if feedback else []
    for reward in discoveries:
        if reward.get('item'):
            reward['art']={'travellers_relic':'clue-aligned-seal.webp','snow_boots':'clue-snow-boots.webp'}.get(reward['key'],'item-'+item_image(reward['key'])+'.webp')
        if reward.get('art') and not (Path(__file__).parent/'static'/'game'/reward['art']).is_file():
            reward.pop('art',None)
    navigation_points, remaining_choices=scene_ui.context(scene,phase,choices,puzzle,bool(shop or browse))
    if scene in ('climb','climb_left','cave_entrance') and scene_image in ('mountains','cave'):
        # Until approved new art is installed, do not pretend the generic image contains these objects.
        fallback_actions={action for action,_ in choices if action.startswith(('climb:','cave:fight'))}
        remaining_choices += [(action,label) for action,label in choices if action in fallback_actions and (action,label) not in remaining_choices]
        navigation_points=[point for point in navigation_points if point.get('action') not in fallback_actions]
    from engine.journey import objective
    journey_objective=objective(s)
    chapter_trial=None
    if scene in chapter_one.SEQUENCES and phase=='explore' and not story421.physical_trial(s,scene):
        f=s.get('story_flags',{}); done=f.get({'tree_door':'root_trial','forest_gate':'winter_gate','snow_pass':'snow_cache','forest_depths':'moonwell'}[scene]); key=scene+'_sequence'
        current_note=s.get('dialogue','') if feedback and not (feedback.get('interaction') or {}).get('moved') else ''
        chapter_trial=dict(note=current_note,actions=[(action,label) for action,label in choices if action.startswith('chapter1:rune:')],title=title,hint=puzzles.data(s).get('clues',{}).get(scene,description),progress=len(chapter_one.SEQUENCES[scene]) if done else f.get(key,0),total=len(chapter_one.SEQUENCES[scene]),status='Complete' if done else (s.get('dialogue') if s.get('dialogue','').startswith(('A carving glows.','The carvings fade.')) else 'Examine the inscription.'))
    if chapter_trial and done:
        next_steps={'tree_door':'Return to the chamber and investigate the lion sanctuary.','snow_pass':('The bridge is safe. Visit Asta’s shelter or return to the Crossing.' if f.get('snow_trial') else 'The chest is open. Challenge the Frost Wyrm to secure the bridge.'),'forest_gate':'Enter the enchanted forest through the living arch.','forest_depths':('The guardian has fallen. Visit Ilyra’s glade or continue your journey.' if f.get('forest_trial') else 'The moonwell has restored the party. Challenge the guardian when ready.')}
        chapter_trial['hint']=next_steps[scene]
    from engine.minigame import LINES
    board=s.get('story_flags',{}).get('ttt',{}).get('board',[])
    ttt_line=next((line for line in LINES if len(board)==9 and board[line[0]] and len({board[i] for i in line})==1),())
    def cinematic_art(preferred,fallback):
        return preferred if (Path(__file__).parent/'static'/'game'/preferred).is_file() else fallback
    ending_shots=[
        dict(art=cinematic_art('cinematic-ending-heroes.webp','scene-crossing.webp'),title='A world worth saving',text=f'{s["party"][0]["name"]}: We thought the portal would give us an answer. Instead, it gave us a world to understand.'),
        dict(art=cinematic_art('cinematic-ending-valley.webp','scene-'+scene_image+'.webp'),title='The forgotten road' if s.get('story_flags',{}).get('courier_arch_open') else 'Beyond the winter gate',text=(f'{s["party"][1]["name"]}: Rowan, Asta and Ilyra showed us the way. That star above the gate is the same one we saw at the portal. Perhaps our two worlds were never truly separate.' if s.get('story_flags',{}).get('courier_arch_open') else f'{s["party"][1]["name"]}: The people of Abreheim are part of our story now. Whatever waits beyond the castle, we face it together.')),
        dict(art=cinematic_art('cinematic-ending-castle.webp','scene-'+scene_image+'.webp'),title='Chapter I complete',text='The castle awaits. Chapter II is a new road. Continue exploring, training and gathering supplies at your own pace.'),
    ]
    npc_key={'umbrella':'umbrella-girl','green_hat':'green-hat','wall':'wall','wall_offer':'wall','reception':'michelle','tic_tac_toe':'rival',**story421.NPCS}.get(scene)
    npc_portrait=f'npc-{npc_key}.webp' if npc_key and (Path(__file__).parent/'static'/'game'/f'npc-{npc_key}.webp').is_file() else ''
    box_cards=[]
    if scene=='round_room':
        for shape in ('rectangle','triangle'):
            opened=bool(s.get('story_flags',{}).get(shape+'_opened'))
            filename=f'lock-{shape}-'+('open' if opened else 'closed')+'.webp'
            box_cards.append(dict(shape=shape,opened=opened,art=filename if (Path(__file__).parent/'static'/'game'/filename).is_file() else '',field=shape+'_code'))
    return render(request,'game/play.html',{'adventure':a,'s':s,'journey_objective':journey_objective,'ending_shots':ending_shots,'ending_movie':(Path(__file__).parent/'static'/'game'/'chapter-ending.mp4').is_file(),'ttt_line':ttt_line,'npc_portrait':npc_portrait,'story_art_missing':story_art_missing,'physical_trial':story421.physical_trial(s,scene),'box_cards':box_cards,'chapter_trial':chapter_trial,'feedback':feedback,'discoveries':discoveries,'clue_cards':reward_ui.clue_cards(s),'puzzle':puzzle,'map_art':map_art,'navigation_points':navigation_points,'remaining_choices':remaining_choices,'conversation_scene':scene in scene_ui.DIALOGUE_SCENES,'victory_report':s.get('victory_report') if phase=='victory' else None,'party':party,'active':party[s['turn']], 'shop':shop,'browse':browse,'track':track,'music_version':soundtrack.track_version(settings.BASE_DIR,track),'scene':scene,'scene_title':title,'scene_art':art,'scene_image':scene_image,'battle_scene_file':battle_scene,'battle_view':battle_view,'battle_painted':bool(battle and battle['painted']),'chest_result':chest_result,'chest_open_action':chest_open_action,'ambush_message':ambush_message,'scene_description':description,'npc':{'item_shop':'lisa','weapon_shop':'ophelia','materia_shop':'mystica','inn':'michelle','reception':'michelle'}.get(scene,''),'choices':choices,'map_nodes':map_nodes,'enemies':enemies,'target':s.get('target',0),'ttt':s.get('story_flags',{}).get('ttt',{}),'can_manage':phase in ('town','explore') and scene not in ('sleeping','chest','tic_tac_toe'),'story':s.get('story_flags',{}),'inventory_entries':inventory_entries,'log_entries':log_entries,'journal_groups':journal_groups,'save_slots':request.user.adventures.all(),'inventory':[(k.replace('_',' ').title(),v) for k,v in s['inventory'].items() if v>0]})

@login_required
@require_POST
def game_action(request,pk):
    a=get_object_or_404(Adventure,pk=pk,owner=request.user)
    try: revision=int(request.POST.get('revision',''))
    except ValueError: return HttpResponseBadRequest('Missing revision.')
    if revision!=a.revision:
        messages.warning(request,'The game has changed. Your action was not repeated.'); return redirect('play',pk=pk)
    state=puzzles.enable(copy.deepcopy(a.state))
    action=request.POST.get('action','')
    if action in ('rectangle_code','triangle_code'):
        code=request.POST.get(action,'').strip()
        if len(code)!=4 or not code.isascii() or not code.isdigit():
            messages.warning(request,'Enter four digits.'); return redirect('play',pk=pk)
        action=action.removesuffix('_code')+':'+code
    if action in ('puzzle_use','puzzle_combine'):
        names=('puzzle_item','puzzle_target') if action=='puzzle_use' else ('combine_first','combine_second')
        values=[request.POST.get(name,'') for name in names]
        if any(not value or not value.isascii() or not value.replace('_','').isalnum() or len(value)>40 for value in values):
            messages.warning(request,'Select two objects first.');return redirect('play',pk=pk)
        action='puzzle:'+('use' if action=='puzzle_use' else 'combine')+':'+':'.join(values)
    before_interaction=copy.deepcopy(state)
    try:
        with presentation.capture() as events:
            act(state,action,get_catalogue())
    except ValueError as exc:
        messages.warning(request,str(exc)); return redirect('play',pk=pk)
    if a.state.get('phase')=='battle' and events:
        state['combat_history']=(state.get('combat_history',[])+[event['text'] for event in events])[-250:]
    if state['phase']=='victory' and a.state.get('phase')=='battle':
        state['victory_report']=scene_ui.victory(a.state,state)
    elif state['phase']!='victory':
        state.pop('victory_report',None)
    # Single atomic compare-and-swap prevents double submissions and stale tabs.
    changed=Adventure.objects.filter(pk=pk,owner=request.user,revision=revision).update(state=state,revision=revision+1,updated=timezone.now())
    if not changed: messages.warning(request,'Another action was saved first. Please try again.')
    elif not action.startswith('target:'):
        before=a.state
        old_scene=current_scene(before); new_scene=current_scene(state)
        if not events and old_scene!=new_scene:
            events.append({'kind':'travel','text':f'Arrived at {SCENES[new_scene][0]}','actor':'','target':''})
        elif not events and action.startswith('ttt:'):
            result=state.get('story_flags',{}).get('ttt',{}).get('result')
            events.append({'kind':'info','text':result or 'Your opponent considers the board.','actor':'','target':''})
        discoveries=reward_ui.discoveries(before,state,action)
        interaction=reward_ui.interaction_feedback(before_interaction,state,action,discoveries)
        if events or discoveries or interaction:
            request.session[f'action_feedback:{pk}']={'revision':revision+1,'discoveries':discoveries,'events':events,'combat':before['phase']=='battle','encounter':state['phase']=='battle' and before['phase']!='battle','interaction':interaction}
    return redirect('play',pk=pk)

@login_required
@require_POST
def copy_save(request, pk):
    adventure = get_object_or_404(Adventure, pk=pk, owner=request.user)
    name = request.POST.get('name', '').strip()[:80] or f'{adventure.name} copy'
    clone = Adventure.objects.create(owner=request.user, name=name, state=copy.deepcopy(adventure.state), revision=adventure.revision)
    messages.success(request, f'Created a new save slot: {clone.name}.')
    return redirect('play', pk=clone.pk)



@login_required
@require_POST
def overwrite_save(request, pk, target_pk):
    source = get_object_or_404(Adventure, pk=pk, owner=request.user)
    target = get_object_or_404(Adventure, pk=target_pk, owner=request.user)
    if source.pk == target.pk or request.POST.get('confirm') != 'yes':
        return HttpResponseBadRequest('Explicit overwrite confirmation required.')
    try:
        source_revision = int(request.POST.get('source_revision', ''))
        target_revision = int(request.POST.get('target_revision', ''))
    except ValueError:
        return HttpResponseBadRequest('Missing revision.')
    if source.revision != source_revision or target.revision != target_revision:
        messages.warning(request, 'A save changed. Review it before overwriting.')
        return redirect('play', pk=pk)
    changed = Adventure.objects.filter(pk=target.pk, owner=request.user, revision=target_revision).update(state=copy.deepcopy(source.state), revision=target_revision+1, updated=timezone.now())
    if changed:
        messages.success(request, f'Updated save slot: {target.name}.')
    else:
        messages.warning(request, 'The target save changed. Nothing was overwritten.')
    return redirect('play', pk=pk)

@login_required
@require_safe
def music(request,track):
    path=soundtrack.generated_path(settings.BASE_DIR,track)
    if path is None:
        rel=TRACKS.get(track)
        if not rel: raise Http404
        path=Path(settings.BASE_DIR)/'private_assets'/'music'/rel
    if not path.is_file(): raise Http404
    response=FileResponse(path.open('rb'),content_type='audio/mpeg')
    response['Cache-Control']='private, no-cache'
    return response

def csrf_failure(request, reason=''):
    return render(request,'game/csrf_failure.html',status=403)
