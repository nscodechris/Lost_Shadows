"""Presentation-only rewards and journal entries; never change saved state."""
from engine import puzzles

def discoveries(before, after, action):
    if (before.get('phase') not in ('town','explore') and not (action=='resume' and before.get('chapter1_boss'))) or after.get('phase') not in ('town','explore'):
        return []
    if action.startswith(('buy:', 'buygear:', 'buyspell:', 'use:', 'chapter1:sell_relic')):
        return []
    old=set(puzzles.bag(before))
    result=[dict(label=puzzles.ITEMS[k][0], description=puzzles.ITEMS[k][1],
                 art='clue-'+k.replace('_','-')+'.webp', key=k, quantity=1, pouch=True)
            for k in puzzles.bag(after) if k not in old and k in puzzles.ITEMS]
    # The chest has its own large reward illustration, so do not duplicate it.
    if after.get('chest_result'):
        return result
    for key, quantity in after.get('inventory',{}).items():
        gain=quantity-before.get('inventory',{}).get(key,0)
        if gain>0:
            result.append(dict(label='Travellers’ relic' if key=='travellers_relic' else key.replace('_',' ').title(), key=key, quantity=gain,
                               item=True, pouch=False,description={'snow_boots':'Cross the southern drifts safely.','travellers_relic':'Sell to Lisa or Ophelia for 450 gil.'}.get(key,'')))
    if after.get('gil',0)>before.get('gil',0):
        result.append(dict(label='Gil', quantity=after['gil']-before['gil'], pouch=False))
    if after.get('story_flags',{}).get('iron_gloves') and not before.get('story_flags',{}).get('iron_gloves'):
        result.append(dict(label='Iron Gloves', quantity=1, pouch=False,art='clue-iron-gloves.webp',
                           description='You can now attempt the northern cliffs.'))
    if after.get('story_flags',{}).get('snow_boots') and not before.get('story_flags',{}).get('snow_boots') and not after.get('inventory',{}).get('snow_boots'):
        result.append(dict(label='Snow Boots',quantity=1,pouch=False,art='clue-snow-boots.webp',description='Cross the southern drifts safely.'))
    return result

CLUE_META={
    'travellers':('The travellers’ folio','Inn · Library'),
    'arch':('Weathered star','Abreheim · Alley'),
    'banner':('Roadside emblem','The Crossing'),
    'cache':('Travellers’ cache','The Round Room'),
    'flag':('The dusty flag','The Round Room'),
    'left_wing':('Left wing','The Round Room'),
    'right_wing':('Right wing','The Round Room'),
    'note':('Folded note','The Round Room'),
    'burned_note':('Hidden message','The Round Room'),
    'old_hatch':('Awakened mechanism','The Round Room'),
    'alley_history':('A forgotten age','Abreheim · Dark alley'),
    'winter_traveller':('Lost traveller’s pendant','Southern Snow'),
    'winter_memory':('A traveller’s memory','Eastern Forest'),
    'tree_door':('Root shrine riddle','Northern Mountains'),
    'snow_pass':('Frozen chest engraving','Southern Snow'),
    'forest_gate':('Winter gate inscription','Eastern Forest'),
    'forest_depths':('Moonwell inscription','Eastern Forest'),
}
def clue_cards(state):
    flags=state.get('story_flags',{})
    cards=[]
    if flags.get('rumor'):
        resolved=flags['rumor']!='rumor'
        cards.append(dict(title='The winter-tree legend' if resolved else 'The umbrella girl’s tip',
                          source='Abreheim · Alley' if resolved else 'Abreheim · Town',
                          text=flags['rumor'] if resolved else 'Seek the woman in a green hat in the alley.',
                          lead='Eastern Forest' if resolved else 'The Alley'))
    if flags.get('statue_hint'):
        cards.append(dict(title='The statue’s arm',source='Inn · Lady in white',
                          text='The arm of the statue will lead the way down.',lead='The Alley / Round Room'))
    recorded=puzzles.data(state).get('clues',{})
    if flags.get('secret_words') and not any(k in recorded for k in ('note','burned_note')):
        cards.append(dict(title='Secret words',source='The Round Room',
                          text='When fire burns I will vanish.'))
    if state.get('legacy_round_puzzle'):
        for shape in ('rectangle','triangle'):
            if flags.get(shape+'_opened'):
                cards.append(dict(title=shape.title()+' box',source='The Round Room',
                                  text='Opened; a key fragment was discovered.'))
    from engine.story421 import TOPICS, SCENES as STORY_SCENES
    from engine.world import SCENES
    topic_meta={'story_'+scene+'_'+key:(label,SCENES[scene][0]) for scene,topics in TOPICS.items() for key,label,_ in topics}
    courier_meta={'courier_mountain':('Rowan’s survey','Northern Mountains · Refuge'),
                  'courier_snow':('Asta’s dispatch','Southern Snow · Shelter'),
                  'courier_forest':('Ilyra’s chart','Eastern Forest · Glade'),
                  'courier_root':('Root relief','Northern Mountains · Root shrine'),
                  'courier_gate':('Winter gate','Eastern Forest'),
                  'courier_arch':('The old castle road','Abreheim · Dark alley')}
    for k,text in recorded.items():
        title,source=topic_meta.get(k,courier_meta.get(k,CLUE_META.get(k,(k.replace('_',' ').title(),'Adventure journal'))))
        cards.append(dict(title=title,source=source,text=text))
    return cards


def interaction_feedback(before, after, action, discoveries=()):
    """Describe only a committed action. Never disclose hidden puzzle answers.

    State changes, not English message matching, determine whether a mechanism
    reacted. Repeated or ineffective attempts have neutral feedback.
    """
    from engine.world import current_scene

    old_scene, new_scene = current_scene(before), current_scene(after)
    moved = old_scene != new_scene
    puzzle_action = action.startswith(("puzzle:use:", "puzzle:combine:", "puzzle:operate:"))
    lock_action = action.startswith(("rectangle:", "triangle:"))
    fields = ("puzzle_data", "inventory", "story_flags", "gil")
    changed = moved or any(before.get(k) != after.get(k) for k in fields)
    target = ""
    if action.startswith(("puzzle:use:", "puzzle:inspect:", "puzzle:operate:")):
        target = action.rsplit(":", 1)[-1]
    if lock_action:
        shape = action.split(":", 1)[0]
        opened = bool(after.get("story_flags", {}).get(shape + "_opened")) and not before.get("story_flags", {}).get(shape + "_opened")
        kind = "mechanism" if opened else "no-change"
    elif action.startswith("chapter1:rune:"):
        old_flags, new_flags = before.get("story_flags", {}), after.get("story_flags", {})
        sequence = old_scene + "_sequence"
        complete_flag = {"tree_door":"root_trial", "snow_pass":"snow_cache",
                         "forest_gate":"winter_gate", "forest_depths":"moonwell"}.get(old_scene)
        awakened = (new_flags.get(sequence, 0) > old_flags.get(sequence, 0)
                    or bool(complete_flag and new_flags.get(complete_flag) and not old_flags.get(complete_flag)))
        kind = "mechanism" if awakened else "no-change"
        target = "rune:" + action.rsplit(":", 1)[-1]
    elif puzzle_action:
        kind = ("combine" if action.startswith("puzzle:combine:") else "mechanism") if changed else "no-change"
    elif action == "open_chest":
        kind = "chest"
    elif discoveries:
        kind = "pickup"
    elif moved:
        kind = "travel"
    elif action.startswith("puzzle:inspect:"):
        kind = "inspect"
    else:
        return None
    return {"kind": kind, "target": target, "moved": moved,
            "pickup": bool(discoveries), "scene": new_scene}
