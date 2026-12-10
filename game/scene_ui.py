"""Scene navigation layout and victory reporting; no gameplay rules changed."""
from engine.rules import xp_threshold
POINTS = {
 'town': {'go:item_shop':(15,46),'go:weapon_shop':(35,42),'go:materia_shop':(61,35),'go:inn':(78,30),'go:umbrella':(79,66),'go:alley':(94,53),'crossing':(50,91)},
 'inn': {'go:reception':(46,45),'go:library':(12,46),'restaurant':(88,46),'back_town':(50,92)},
 'reception': {'go:inn':(50,91)},
 'library': {'talk:white':(80,60),'talk:journal':(25,57),'go:inn':(94,91)},
 'room': {'search:drawer':(37,54),'search:closet':(13,40),'search:window':(34,28),'go:inn':(50,93)},
 'alley': {'go:round_room':(40,54),'go:green_hat':(17,42),'go:wall':(40,54),'talk:couple':(86,57),'inspect:door':(51,48),'go:dark_alley':(68,39),'back_town':(50,93)},
 'green_hat': {'go:alley':(50,93)},
 'wall': {'go:alley':(50,93)},
 'wall_offer': {'go:alley':(50,93)},
 'umbrella': {'rumor:yes':(79,63),'back_town':(50,93)},
 'crossing': {'town':(8,67),'go:mountains':(56,44),'go:forest':(86,47),'go:snow':(50,92),'explore':(46,69)},
 'round_room': {'go:alley':(96,83)},
 'dark_alley': {'go:alley':(50,93),'alley:investigate':(70,49)},
 'item_shop': {'back_town':(50,93)},
 'weapon_shop': {'back_town':(50,93)},
 'materia_shop': {'back_town':(50,93)},
 'snow': {'snow:escape':(50,68)},
 'sleeping': {'wake_up':(50,60)},
 'forest': {'crossing':(50,93)},
 'mountains': {'crossing':(50,93)},
 'cave': {'crossing':(50,93)},
 'basement': {'go:round_room':(50,93),'basement:left':(20,48),'basement:right':(80,48)},
}
POINTS.update({
 'tree_door':{'chapter1:inspect':(50,38),'chapter1:rune:leaf':(73,59),'chapter1:rune:root':(27,59),'chapter1:rune:rain':(50,59),'chapter1:cave':(15,92),'crossing':(85,92)},
 'lion_door':{'chapter1:boss':(50,42),'chapter1:cave':(15,92),'crossing':(85,92)},
 'snow_pass':{'chapter1:inspect':(22,70),'chapter1:rune:chest':(22,79),'chapter1:rune:lantern':(43,72),'chapter1:rune:bridge':(65,72),'chapter1:boss':(55,43),'crossing':(50,92)},
 'forest_gate':{'chapter1:inspect':(50,33),'chapter1:rune:star':(73,60),'chapter1:rune:snow':(27,60),'chapter1:rune:tree':(50,60),'chapter1:depths':(50,42),'chapter1:forest':(50,92)},
 'forest_depths':{'chapter1:inspect':(27,52),'chapter1:rune:star':(67,74),'chapter1:rune:moon':(25,74),'chapter1:rune:water':(46,74),'chapter1:boss':(65,42),'chapter1:castle':(85,37),'chapter1:gate':(50,92)},
 'castle_approach':{'chapter1:depths':(20,92),'crossing':(80,92)},
})
POINTS['cave'].update({'chapter1:tree':(13,50),'chapter1:lion':(86,50)})
POINTS['mountains']['chapter1:cave']=(50,40)
POINTS['snow'].update({'chapter1:snow':(53,42),'crossing':(50,93)})
POINTS['forest']['chapter1:gate']=(86,38)
POINTS['climb']={'climb:left':(26,43),'climb:right':(75,45)}
POINTS['climb_left']={'climb:stone':(32,56),'climb:branch':(70,49)}
POINTS['cave_entrance']={'cave:fight':(52,47),'crossing':(50,93)}
POINTS['round_room']['chapter1:ward']=(48,29)
POINTS['crossing']['chapter1:camp']=(18,76)
for _scene in ('inn','crossing','mountains','snow','forest','castle_approach'):
    POINTS[_scene]['chapter1:talk:party']=(9,84)
POINTS['castle_approach']['chapter1:finish']=(50,76)
SHOP_POINTS={'item_shop':(70,43),'weapon_shop':(25,44),'materia_shop':(37,43)}
EXITS={'back_town','crossing','go:inn','go:alley','go:round_room','leave_chest'}
EXITS.update({'chapter1:cave','chapter1:forest','chapter1:gate','chapter1:depths'})
from engine.story421 import NPCS
DIALOGUE_SCENES={'green_hat','wall','wall_offer','reception','umbrella',*NPCS}
POINTS['mountains']['story:visit:mountain_refuge']=(17,40)
POINTS['snow_pass']['story:visit:snow_shelter']=(24,32)
POINTS['forest_depths']['story:visit:forest_keeper']=(80,32)
POINTS['dark_alley']['story:visit:castle_passage']=(63,44)
def context(scene, phase, choices, puzzle, shop=False):
    if phase not in ('town','explore'): return [], list(choices)
    # Legal exit actions get their own protected rail; decline stays a response.
    points=[]; remaining=[]
    for action,label in choices:
        if shop and scene in ('item_shop','weapon_shop') and action=='chapter1:sell_relic':continue
        is_exit = (action in EXITS and label.lower().startswith(('leave','return','back'))) or action in ('snow:escape','wake_up') or label.lower().startswith(('leave ','return to ','back to ')) 
        if is_exit and scene != 'tic_tac_toe':
            x,y=POINTS.get(scene,{}).get(action,(50,93))
            points.append(dict(action=action,label=label,x=x,y=y,exit=True,chapter=action.startswith('chapter1:')))
            continue
        if action.startswith("puzzle:inspect:") and any(action=="puzzle:inspect:"+p["key"] for p in puzzle["hotspots"]):continue
        if scene in DIALOGUE_SCENES:
            remaining.append((action,label))
            continue
        xy=POINTS.get(scene,{}).get(action)
        if xy:
            exit=(action in EXITS and label.lower().startswith(('leave','return','back','decline'))) or action=='snow:escape' or action=='wake_up'
            points.append(dict(action=action,label=label,x=xy[0],y=xy[1],exit=exit,chapter=action.startswith('chapter1:'),rune=action.rsplit(':',1)[-1] if action.startswith('chapter1:rune:') else ''))
        elif not action.startswith('puzzle:inspect:') or not any(action=='puzzle:inspect:'+p['key'] for p in puzzle['hotspots']):
            remaining.append((action,label))
    if shop and scene in SHOP_POINTS:
        x,y=SHOP_POINTS[scene];points.append(dict(panel='catalogue-panel',label='Speak to merchant · Browse catalogue',x=x,y=y))
    if puzzle.get('boxes') or (scene=='round_room' and not puzzle.get('enabled')):
        points.append(dict(panel='puzzle-panel',label='Examine the locks',x=49,y=68))
    return points,remaining

def victory(before, after):
    """Report already-awarded values, including XP carried across level-ups."""
    heroes=[]
    for old,new in zip(before['party'],after['party']):
        levels=range(old['level'],new['level'])
        gained=new['xp']-old['xp']+sum(xp_threshold(l) for l in levels)
        maximum=xp_threshold(new['level']) if new['level']<20 else 0
        start=old['xp']/xp_threshold(old['level'])*100 if old['level']<20 else 100
        end=new['xp']/maximum*100 if maximum else 100
        heroes.append(dict(name=new['name'],portrait=new['portrait'],old_level=old['level'],level=new['level'],level_up=new['level']>old['level'],xp=new['xp'],xp_next=maximum,gained=max(0,gained),ap=round(new['ap']-old['ap'],2),start=min(100,max(0,start)),end=min(100,max(0,end))))
    loot=[dict(label=k.replace('_',' ').title(),quantity=v-before.get('inventory',{}).get(k,0)) for k,v in after.get('inventory',{}).items() if v>before.get('inventory',{}).get(k,0)]
    return dict(gil=after['gil']-before['gil'],gil_before=before['gil'],gil_after=after['gil'],heroes=heroes,loot=loot)
