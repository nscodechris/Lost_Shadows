"""Pure Python first encounter rules, adapted from legacy YourHero and Enemy.
No database, terminal, Excel, Windows, or audio dependencies.
"""
import math
import random
from .prologue import choose_destiny, enter_chapter, RING
from . import world, gear, presentation, balance

STRENGTH=[2.5,3.14,3.82,4.54,5.3,6.1,6.94,7.82,8.74,9.7,10.62,11.5,12.34,13.14,13.9,14.62,15.3,15.94,16.62,17.34]
MAGIC=[2.0,2.06,2.12,2.19,2.26,2.34,2.42,2.5,2.59,2.68,2.77,2.85,2.93,3.01,3.08,3.15,3.21,3.27,3.33,3.4]
HP_MOD=[250,314,382,454,530,610,694,782,874,970,1062,1150,1234,1314,1390,1462,1530,1594,1662,1734]
MP_MOD=[200,206,212,219,226,234,242,250,259,268,277,285,293,301,308,315,321,327,333,340]

def xp_threshold(level):
    f=level+1
    return math.floor(.1*f**4+4.2*f**3+6.1*f**2+1.4*f-11.4)

def hero_stats(level):
    if not 1<=level<=20: raise ValueError('Level must be 1–20')
    i=level-1; bonus=i*3
    strength=round(STRENGTH[i]+level*3/10+bonus/32,1)
    magic=round(MAGIC[i]+level*3/10+bonus/32,1)
    spirit=round(STRENGTH[i]+level*3/10*bonus/32,1)
    hp=min(9999,math.ceil(strength*HP_MOD[i]*level/50))
    mp=min(999,math.floor(magic*MP_MOD[i]*level/50))
    attack=math.floor(hp*strength/level/4)
    return dict(max_hp=hp,max_mp=mp,strength=strength,magic=magic,spirit=spirit,attack=attack,defence=math.ceil(strength+level*3/10+attack/2),magic_attack=math.ceil(mp*spirit/level/2))

def weapon_damage(hero,power):
    return math.floor(power/16*(hero['level']+hero['attack']+hero['strength'])*2)

def magic_damage(hero,power):
    return power/16*(hero['level']+hero['magic_attack']+hero['spirit'])*2

def enemy_stats(level):
    i=level-1; strength=round(STRENGTH[i]+level*3/10+i*3/32,1)
    hp=math.ceil(strength*HP_MOD[i]*level/55)
    return dict(level=level,strength=strength,hp=hp,max_hp=hp,xp=math.floor(xp_threshold(level)/(level+1)**2),gil=math.floor(10*(level+1)**1.5))

def balanced_enemy(level):
    legacy=enemy_stats(level)
    result=balance.enemy_profile(legacy,hero_stats(level)['max_hp'],xp_threshold(level))
    result['ap_reward']=legacy['xp']/2
    return result

def balanced_strike(hero,power):
    return balance.strike(hero,power,weapon_damage(hero,power),hero_stats(hero['level']),balanced_enemy(hero['level'])['max_hp'])

def balanced_magic(hero,power):
    return balance.spell_damage(hero,power,magic_damage(hero,power),hero_stats(hero['level']),balanced_enemy(hero['level'])['max_hp'])

def create_adventure(hero1='Cloud',hero2='Elena'):
    party=[]
    for name,portrait,weapon in [(hero1,'cloud','wind storm'),(hero2,'elena','sand storm')]:
        stats=hero_stats(1)
        party.append(dict(name=name,portrait=portrait,weapon=weapon,level=1,xp=0,ap=0,hp=stats['max_hp'],mp=stats['max_mp'],defending=False,**stats))
    # Playable vertical-slice loadout, not the original prologue reward path.
    return dict(schema=1,chapter=1,location='The Crossing',party=party,gil=200,inventory={'potion':3,'ether':1},phase='explore',enemy=None,turn=0,stolen=False,log=['Beyond the portal of time, you arrive at the Crossing.'],victories=0,shop_stock={})

def add_log(s,msg,kind="info",**details):
    s['log']=(s['log']+[msg])[-250:]
    presentation.emit(msg,kind,**details)

def clamp(value,maximum): return round(max(0,min(maximum,value)),2)

def start_battle(s,catalogue,rng, boss=None):
    s.pop('chapter1_boss',None)
    party=s['party']
    if not any(h['hp']>0 for h in party): raise ValueError('Recover at the inn first.')
    rows=[row for (category,key),row in catalogue.items() if category=='enemy_name']
    if not rows: raise ValueError('Enemy catalogue missing. Run seed_game.')
    # The original generator selected adjectives and species independently.
    rows.sort(key=lambda row: row[1]!='Spider')
    roll=rng.randint(0,6); count=1 if roll<=2 else 2 if roll<=5 else 3
    enemies=[]
    for _ in range(count):
        species=rng.choice(rows); adjective=rng.choice([row[0] for row in rows])
        level=balance.level_for_party(party,world.current_scene(s)); enemy=balanced_enemy(level)
        enemy.update(name=f'{adjective} {species[1]}',species=species[1],status=species[2],immune=species[3],loot=species[4],loot_quantity=species[5],stolen=False)
        enemies.append(balance.species_profile(enemy))
    if boss is not None:
        name,species,art,hp_scale,reward_scale=boss
        e=balanced_enemy(balance.level_for_party(party,boss=True))
        e.update(name=name,species=species,status='',immune='',loot='potion',loot_quantity=2,stolen=False,boss_art=art)
        e['combat_base_hp']=e['max_hp'];e['attack_scale']=1.20 if art=='lion-sentinel' else 1.35 if art=='frost-wyrm' else 1.50
        e['hp']=e['max_hp']=round(e['hp']*hp_scale,2)
        e['xp']*=reward_scale;e['gil']*=reward_scale;e['ap_reward']*=reward_scale
        enemies=[e]
    s['battle_number']=int(s.get('battle_number',0))+1
    s.update(scene=world.current_scene(s),enemies=enemies,enemy=enemies[0],target=0,phase='battle',turn=next(i for i,h in enumerate(party) if h['hp']>0),stolen=False)
    for h in party: h['defending']=False
    add_log(s,"Encounter: "+", ".join(e["name"] for e in enemies)+"!", "encounter")

def act(s,action,catalogue,rng=None):
    """Consume the presentation event after a successful action, not after a refresh."""
    old=s.get('chest_result')
    # Legacy clients may still submit the old reveal action. New clients
    # render combat immediately and clear the event on their first real action.
    if action=='continue_chest_battle':
        if s['phase']!='battle' or not old or old.get('kind')!='ambush':
            raise ValueError('There is no pending chest encounter.')
        s.pop('chest_result',None)
        return
    _act(s,action,catalogue,rng)
    if old is not None and s.get('chest_result') is old:
        s.pop('chest_result',None)


def _act(s,action,catalogue,rng=None):
    """Modify a private copy of state; ValueError rejects illegal actions."""
    rng=rng or random.Random()
    party=s['party']; phase=s['phase']
    if phase == 'prologue':
        if not action.startswith('destiny:'): raise ValueError('Choose your destiny first.')
        choose_destiny(s, action.removeprefix('destiny:'), rng)
        return
    if phase == 'chapter_intro':
        if action != 'enter_chapter': raise ValueError('Enter Chapter One first.')
        enter_chapter(s); return
    if world.handle(s,action,catalogue,rng,start_battle,add_log): return
    if action.startswith('buy:') and phase=='town':
        item=action[4:]; row=catalogue.get(('abreheim',item))
        if not row: raise ValueError('Unknown item.')
        price,initial=row[1:3]; stock=s['shop_stock'].get(item,initial)
        if stock<=0: raise ValueError('Sold out.')
        if s['gil']<price: raise ValueError('Not enough gil.')
        s['gil']-=price; s['shop_stock'][item]=stock-1
        s['inventory'][item]=s['inventory'].get(item,0)+1
        add_log(s,f'Purchased {item.replace("_"," ")} for {price} gil.'); return
    if phase!='battle': raise ValueError('That action requires an active battle.')
    enemies=s.get('enemies') or [s['enemy']]
    target=s.get('target',0)
    if action.startswith('target:'):
        try: idx=int(action.split(':')[1])
        except ValueError:raise ValueError('Invalid target.')
        if not 0<=idx<len(enemies) or enemies[idx]['hp']<=0:raise ValueError('Select a living enemy.')
        s.update(enemies=enemies,target=idx,enemy=enemies[idx],stolen=enemies[idx].get('stolen',False));return
    if not 0<=target<len(enemies) or enemies[target]['hp']<=0: target=next(i for i,e in enumerate(enemies) if e['hp']>0)
    e=enemies[target]
    # Old JSON saves have a single enemy. Keep the compatibility field synced.
    if 'enemies' not in s:e['stolen']=s.get('stolen',False)
    s.update(enemies=enemies,target=target,enemy=e,stolen=e.get('stolen',False))
    spell='fire' if action=='magic' else action[6:] if action.startswith('magic:') else None
    spell_id=None
    if spell is not None:
        spell,spell_id=gear.resolve_cast(party[s['turn']],spell,catalogue)
    if action not in ('attack','magic','potion','ether','defend','steal','escape','antidote','silver_dust') and spell is None: raise ValueError('Unknown action.')
    h=party[s['turn']]; name=h['name']
    if h['hp']<=0: raise ValueError('This hero cannot act.')
    presentation.emit(f"{name}’s turn", 'hero_turn', actor=name)
    h['defending']=False
    if h.get('paralyzed') and action!='silver_dust':
        h['paralyzed']=False;add_log(s,f'{name} loses a turn to paralysis.', 'status', actor=name)
    elif action=='attack':
        row=catalogue.get(('weapon_powers',h['weapon']))
        dmg=(balanced_strike(h,row[1]) if e.get('balance_version') else weapon_damage(h,row[1])) if row else h['attack']
        if rng.randint(0,10)>=2:
            previous=e['hp']; e['hp']=clamp(previous-dmg,e['max_hp']); lost=round(previous-e['hp'],2); add_log(s,f'{name} strikes {e["name"]} for {lost:g} damage.', 'hit', actor=name, target=e['name'], amount=lost, hp=e['hp'], side='enemy', index=target)
        else: add_log(s,f'{name} attacks {e["name"]} but misses.', 'miss', actor=name, target=e['name'])
    elif spell is not None:
        row=catalogue.get(('magic',spell_id))
        if not row:raise ValueError('Unknown spell.')
        power,cost=row[1:3]
        if e.get('balance_version'):cost=balance.mana_cost(h,spell_id,cost)
        if h['mp']<cost:raise ValueError('Not enough MP.')
        h['mp']-=cost
        if spell=='heal':
            previous=h['hp']; healing=balance.healing(h,power,magic_damage(h,power)) if e.get('balance_version') and h['level']>=3 else magic_damage(h,power); h['hp']=clamp(previous+healing,h['max_hp']); gain=round(h['hp']-previous,2); add_log(s,f'{name} casts {spell_id.title()} and restores {gain:g} HP.', 'heal', actor=name, amount=gain, hp=h['hp'], side='hero', index=s['turn'])
        elif rng.randint(0,10)>=2:
            dmg=balanced_magic(h,power) if e.get('balance_version') else magic_damage(h,power)
            if e.get('immune')==spell:add_log(s,f'{name} casts {spell_id.title()} at {e["name"]}, but it is immune.', 'miss', actor=name, target=e['name'])
            else:
                previous=e['hp']; e['hp']=clamp(previous-dmg,e['max_hp']); lost=round(previous-e['hp'],2); add_log(s,f'{name} casts {spell_id.title()} at {e["name"]} for {lost:g} damage.', 'magic', actor=name, target=e['name'], amount=lost, hp=e['hp'], side='enemy', index=target)
        else:add_log(s,f'{name} casts {spell_id.title()} at {e["name"]} but misses.', 'miss', actor=name, target=e['name'])
    elif action in ('potion','ether'):
        if s['inventory'].get(action,0)<=0: raise ValueError(f'No {action} remaining.')
        key='hp' if action=='potion' else 'mp'; maximum=h['max_'+key]
        if h[key]>=maximum: raise ValueError(f'{key.upper()} is already full.')
        previous=h[key]; h[key]=clamp(previous+maximum*.3,maximum); s['inventory'][action]-=1
        gain=round(h[key]-previous,2); add_log(s,f'{name} uses {action}, restoring {gain:g} {key.upper()}.', 'heal', actor=name, amount=gain, hp=h[key], side='hero', index=s['turn'], resource=key)
    elif action=='antidote':
        if not h.get('poison_turns',0): raise ValueError('This hero is not poisoned.')
        if s['inventory'].get('antidote',0)<=0: raise ValueError('No antidote remaining.')
        h['poison_turns']=0; s['inventory']['antidote']-=1
        add_log(s,f'{name} uses an antidote. Poison cured.')
    elif action=='silver_dust':
        if not h.get('paralyzed') or not s['inventory'].get('silver_dust',0):raise ValueError('No paralysis to cure or no Silver Dust.')
        h['paralyzed']=False;s['inventory']['silver_dust']-=1;add_log(s,f'{name} recovers from paralysis.')
    elif action=='defend':
        h['defending']=True; add_log(s,f'{name} prepares to defend.')
    elif action=='steal':
        if s['stolen']: raise ValueError('Nothing more to steal.')
        if rng.randint(0,10)>=5:
            s['stolen']=True; e['stolen']=True; s['inventory'][e['loot']]=s['inventory'].get(e['loot'],0)+e['loot_quantity']; add_log(s,f'{name} steals {e["loot"]}.')
        else: add_log(s,f'{name} fails to steal.')
    elif action=='escape':
        if rng.randint(0,10)>=5:
            s['phase']='escaped'; add_log(s,'The party escapes.', 'escape'); return
        add_log(s,f'{name} tries to escape, but fails.', 'miss', actor=name)
    if not any(x['hp']>0 for x in enemies):
        presentation.emit(f'{e["name"]} falls.', 'defeated', target=e['name'])
        xp=sum(x['xp'] for x in enemies);gil=sum(x['gil'] for x in enemies)
        ap=sum(x.get('ap_reward',x['xp']/2) for x in enemies)
        s['phase']='victory';s['victories']+=1;s['gil']+=gil
        for x in enemies:s['inventory'][x['loot']]=s['inventory'].get(x['loot'],0)+x['loot_quantity']
        add_log(s,f'Victory! +{gil} gil, +{xp} XP.', 'victory')
        for hero in party:
            if hero['hp']<=0:continue
            hero['xp']+=xp;hero['ap']+=ap
            hero['materia']={k:v+ap for k,v in gear.spells(hero).items()}
            while hero['level']<20 and hero['xp']>=xp_threshold(hero['level']):
                hero['xp']-=xp_threshold(hero['level']);hero['level']+=1;old_hp,old_mp=hero['max_hp'],hero['max_mp'];hero.update(hero_stats(hero['level']));hero['hp']=clamp(hero['hp']+hero['max_hp']-old_hp,hero['max_hp']);hero['mp']=clamp(hero['mp']+hero['max_mp']-old_mp,hero['max_mp']);add_log(s,f'{hero["name"]} reached level {hero["level"]}!', 'reward', actor=hero['name'])
        return
    if e['hp']<=0:
        add_log(s,f'{e["name"]} falls.', 'defeated', target=e['name']);s['target']=next(i for i,x in enumerate(enemies) if x['hp']>0);s['enemy']=enemies[s['target']];s['stolen']=s['enemy'].get('stolen',False)
    next_turn=next((i for i in range(s['turn']+1,len(party)) if party[i]['hp']>0),None)
    if next_turn is not None: s['turn']=next_turn; return
    modern_round=any(x.get('balance_version') and x['level']>=3 for x in enemies)
    for e in enemies:
        if e['hp']<=0:continue
        living=[hero for hero in party if hero['hp']>0]
        if not living:break
        target=rng.choice(living)
        presentation.emit(f'{e["name"]}’s turn', 'enemy_turn', actor=e['name'])
        if rng.randint(0,10)>=3:
            base=(math.ceil(e['max_hp']*e['strength']/e['level']/40) if target['defending'] else math.floor(e['max_hp']*e['strength']/e['level']/25))
            armor=catalogue.get(('weapon_powers',target.get('armor')), [0]*11)
            damage=balance.enemy_hit(e,target,armor,rng) if e.get('balance_version') and e['level']>=3 else max(1,round(rng.uniform(base,base*1.2))-armor[7]); previous=target['hp']; target['hp']=clamp(previous-damage,target['max_hp']); lost=round(previous-target['hp'],2); add_log(s,f'{e["name"]} hits {target["name"]} for {lost:g} damage.', 'enemy_hit', actor=e['name'], target=target['name'], amount=lost, hp=target['hp'], side='hero', index=next(i for i, member in enumerate(party) if member is target))
            if target['hp']==0: presentation.emit(f'{target["name"]} has fallen.', 'defeated', target=target['name'])
        else:add_log(s,f'{e["name"]} attacks {target["name"]} but misses.', 'miss', actor=e['name'], target=target['name'])
        if e.get('status')=='poison' and target['hp']>0 and not target.get('poison_turns') and target.get('ring')!=RING and rng.randint(0,10)>=6:
            target['poison_turns']=2;add_log(s,f'{target["name"]} is poisoned.', 'status', actor=target['name'])
        if e.get('status')=='paralyzed' and target['hp']>0 and target.get('ring')!='silver ring' and rng.randint(0,10)>=6:
            target['paralyzed']=True;add_log(s,f'{target["name"]} is paralyzed.', 'status', actor=target['name'])
    for hero in party:
        hero['defending']=False
        if hero['hp']>0 and hero.get('poison_turns',0)>0:
            if hero.get('ring')==RING:
                hero['poison_turns']=0
                add_log(s,f'{hero["name"]} is protected from poison.')
            else:
                damage=balance.poison_damage(hero) if modern_round else math.ceil(e['max_hp']*e['strength']/60)
                previous=hero['hp']; hero['hp']=clamp(previous-damage,hero['max_hp']); hero['poison_turns']-=1
                lost=round(previous-hero['hp'],2); add_log(s,f'{hero["name"]} loses {lost:g} HP to poison.', 'status', actor=hero['name'], amount=lost, hp=hero['hp'], side='hero', index=next(i for i, member in enumerate(party) if member is hero))
                if hero['hp']==0: presentation.emit(f'{hero["name"]} has fallen.', 'defeated', target=hero['name'])
                if not hero['poison_turns']: add_log(s,f'{hero["name"]} has recovered from poison.')
    living=[i for i,hero in enumerate(party) if hero['hp']>0]
    if not living: s['phase']='defeat'; add_log(s,'The party has fallen. Return to Abreheim to recover.', 'defeat')
    else: s['turn']=living[0]
