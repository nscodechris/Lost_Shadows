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
        result.append(dict(label='Iron Gloves', quantity=1, pouch=False,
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
    for k,text in recorded.items():
        title,source=CLUE_META.get(k,(k.replace('_',' ').title(),'Adventure journal'))
        cards.append(dict(title=title,source=source,text=text))
    return cards
