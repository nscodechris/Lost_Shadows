"""Explicit visual identity and deterministic artwork mapping."""
from collections import Counter
import json
from pathlib import Path

SCENE_IMAGES = {
    'crossing':'crossing','chest':'chest','town':'town','umbrella':'town',
    'item_shop':'item-shop','weapon_shop':'weapon-shop','materia_shop':'materia-shop',
    'inn':'inn','reception':'inn','library':'library','room':'bedroom','sleeping':'bedroom',
    'alley':'alley','green_hat':'alley','wall':'alley','wall_offer':'alley','dark_alley':'dark-alley',
    'forest':'forest','mountains':'mountains','snow':'snow','round_room':'round-room',
    'basement':'basement','basement_trap':'basement','basement_chest':'basement','tic_tac_toe':'basement',
    'climb':'mountains','climb_left':'mountains','cave_entrance':'cave','cave':'cave',
    'tree_door':'cave','lion_door':'cave','snow_pass':'snow','forest_gate':'forest','forest_depths':'forest','castle_approach':'forest',
}
from engine.story421 import SCENES as STORY_SCENES, ART as STORY_ART
SCENE_IMAGES.update({scene:details[2] for scene,details in STORY_SCENES.items()})
MONSTERS = frozenset(('spider','snake','dragon','giant','lizard'))

BATTLE_SCENE_BASE = {
    'crossing':'battle-crossing',
    'chest':'battle-crossing',
    'forest':'forest',
    'snow':'snow',
    'round_room':'round-room',
    'basement':'basement',
    'basement_trap':'basement',
    'basement_chest':'basement',
    'tic_tac_toe':'basement',
    'cave_entrance':'cave',
}

SPELL_ART = {
    'fire':'fire-gem','fire2':'fire-gem','fire3':'fire-gem','fire master':'fire-gem',
    'ice':'ice-gem','ice2':'ice-gem','ice3':'ice-gem','ice master':'ice-gem',
    'storm':'storm-gem','storm2':'storm-gem','storm3':'storm-gem','storm master':'storm-gem',
    'quake':'quake-gem','quake2':'quake-gem','quake3':'quake-gem','quake master':'quake-gem',
    'heal':'heal-gem','heal2':'heal-gem','life':'life-gem',
}


def scene_image(scene, phase, state=None):
    if phase != 'battle':
        if state is not None:
            from engine.story421 import physical_trial
            story_variant={'mountains':'mountains-courier','snow_pass':'snow-pass-courier','forest_depths':'moonwell-courier','dark_alley':'dark-alley-road'}.get(scene)
            if scene=='dark_alley' and state.get('story_flags',{}).get('courier_arch_open'):story_variant='dark-alley-open'
            if physical_trial(state,scene):story_variant={'tree_door':'root-relief','forest_gate':'winter-gate-socket'}[scene]
            if story_variant and (_ASSET_DIR/f'scene-{story_variant}.webp').is_file():return story_variant
        if scene in STORY_ART and (_ASSET_DIR/f'scene-{STORY_ART[scene]}.webp').is_file():return STORY_ART[scene]
        enhanced={'snow_pass':'snow-pass-discovery','forest_depths':'moonwell-discovery'}.get(scene)
        if enhanced and (_ASSET_DIR/f'scene-{enhanced}.webp').is_file():return enhanced
        special={'climb':'mountain-cliff','climb_left':'mountain-ledge','cave_entrance':'mountain-cave-entrance','basement_trap':'basement-trap','basement_chest':'basement-treasure','tic_tac_toe':'basement-challenge','tree_door':'root-shrine','lion_door':'lion-sanctuary','snow_pass':'snow-pass','forest_gate':'winter-gate','forest_depths':'moonwell','castle_approach':'castle-approach'}.get(scene)
        if special and (_ASSET_DIR/f'scene-{special}.webp').is_file():return special
        # Optional approved replacements, originals remain on disk.
        if scene in ('town','umbrella') and (_ASSET_DIR/'scene-town-lisa.webp').is_file():
            return 'town-lisa'
        if scene in ('alley','green_hat','wall','wall_offer') and state is not None and state.get('story_flags',{}).get('rumor')=='Tall trees blooms in winter' and (_ASSET_DIR/'scene-alley-departed.webp').is_file():
            return 'alley-departed'
    if scene == 'library' and state is not None:
        flags=state.get('story_flags', {})
        return 'library' if flags.get('slept_at_inn') and flags.get('white_present') else 'library-absent'
    if phase == 'battle':
        return BATTLE_SCENE_BASE.get(scene, SCENE_IMAGES[scene])
    return SCENE_IMAGES[scene]


def monster_image(enemy):
    species = str(enemy.get('species','')).lower()
    if species not in MONSTERS:
        name = str(enemy.get('name','')).lower().split()
        species = next((word for word in name if word in MONSTERS), 'spider')
    return species


# Current engine triggers and planned art-only locations are kept separate.
CROSSING_VARIANTS = ('crossing-bridge','crossing-waterfall','crossing-ruins','crossing-woodland')
ENVIRONMENTS = {
    'crossing': CROSSING_VARIANTS, 'chest': CROSSING_VARIANTS,
    'snow': ('snow',), 'round_room': ('round-room',),
    'basement': ('basement',), 'basement_trap': ('basement',),
    'tic_tac_toe': ('basement',), 'cave_entrance': ('cave',),
    'forest': ('forest',), 'mountains': ('mountains',), 'climb': ('mountains',),
    'lion_door':('cave',), 'snow_pass':('snow',), 'forest_depths':('forest',),
}
_ASSET_DIR=Path(__file__).parent/'static'/'game'
BATTLE_ART=json.loads((_ASSET_DIR/'battle-art-registry.json').read_text(encoding='utf-8'))


def resolve_battle(scene, enemies, visual_seed=0):
    """Use exact painted artwork only. Labels keep original engine indices.
    Recompute the living group after a kill; never show an unrelated monster.
    """
    living=[dict(e, target_index=i) for i,e in enumerate(enemies) if e.get('hp',0)>0]
    if len(living)==1 and living[0].get('boss_art') in ('lion-sentinel','frost-wyrm','heartwood-guardian'):
        art='battle-boss-'+living[0]['boss_art']+'.webp'
        if (_ASSET_DIR/art).is_file():return {'file':art,'painted':True,'enemies':living,'environment':scene}
    signature='-'.join(sorted(monster_image(e) for e in living))
    envs=ENVIRONMENTS.get(scene, (scene_image(scene,'battle'),))
    offset=int(visual_seed or 0)%len(envs)
    # All combatants remain in the engine roster, including defeated ones.
    # Choose the environment from the original encounter, not its survivors.
    original='-'.join(sorted(monster_image(e) for e in enemies))
    order=envs[offset:]+envs[:offset]
    env=next((candidate for candidate in order if
              (entry:=BATTLE_ART.get(candidate+'/'+original)) and
              (_ASSET_DIR/entry['file']).is_file()),order[0])
    for env in (env,):
        entry=BATTLE_ART.get(env+'/'+signature)
        if not entry or not (_ASSET_DIR/entry['file']).is_file(): continue
        remaining=list(living);ordered=[]
        for species in entry['slots']:
            match=next((e for e in remaining if monster_image(e)==species),None)
            if match is None:break
            ordered.append(match);remaining.remove(match)
        if not remaining and len(ordered)==len(living):
            return {'file':entry['file'],'painted':True,'enemies':ordered,'environment':env}
    fallback=f'scene-{env}.webp'
    if not (_ASSET_DIR/fallback).is_file():
        fallback=f'scene-{scene_image(scene,"battle")}.webp'
    return {'file':fallback,'painted':False,'enemies':living,'environment':env}


def battle_scene_file(scene, enemies, visual_seed=0):
    return resolve_battle(scene,enemies,visual_seed)['file']


def item_image(key):
    key = key.lower().replace('_',' ')
    if key in SPELL_ART:
        return SPELL_ART[key]
    return {
        'potion':'potion','ether':'ether','antidote':'antidote','phoenix down':'phoenix-down','silver dust':'silver-dust','tent':'tent'
    }.get(key,'supplies')
