#!/usr/bin/env python3
"""Offline tuning report and seeded simulation. No Django, API, or saved game access."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import random, statistics
from engine import world, chapter_one, balance, gear, minigame
from engine.rules import (create_adventure, hero_stats, enemy_stats, balanced_enemy,
    magic_damage, balanced_magic, balanced_strike, start_battle, act, xp_threshold)
from game.catalogue import records
C={(a,b):d['values'] for a,b,d in records()}

def party(level, prepared=True):
    s=create_adventure()
    for h in s['party']:
        h.update(hero_stats(level),level=level,materia={'fire':1500,'ice':1500},
                 weapon='excalibur' if prepared else h['weapon'],armor='heavy armor' if prepared else '')
        h.update(hp=h['max_hp'],mp=h['max_mp'])
    s['inventory'].update(potion=8 if prepared else 3,ether=4 if prepared else 1)
    return s

def choose(s):
    h=s['party'][s['turn']];e=s['enemy']
    if h['hp']<.35*h['max_hp'] and s['inventory']['potion']:return 'potion'
    for name in ('fire','ice'):
        if e.get('immune')==name:continue
        for _,rank in reversed(list(gear.available_casts(h,C))):
            if not rank.startswith(name):continue
            power,cost=C['magic',rank][1:3]
            if h['mp']>=balance.mana_cost(h,rank,cost):
                dmg=balanced_magic(h,power)
                physical=balanced_strike(h,C['weapon_powers',h['weapon']][1])
                if dmg>physical and (dmg>=e['hp'] or rank.endswith('3')):
                    return 'magic:cast:'+rank
    return 'attack'

def encounter(level,scene,boss,seed,prepared=True):
    s=party(level,prepared);world.move(s,scene);r=random.Random(seed)
    start_battle(s,C,r,boss)
    actions=0
    while s['phase']=='battle' and actions<200:
        act(s,choose(s),C,r);actions+=1
    return s['phase'],actions

def casual_move(b,r):
    free=[i for i,v in enumerate(b) if not v]
    for mark in ('X','O'):
        for i in free:
            trial=b.copy();trial[i]=mark
            if minigame.winner(trial)==mark:return i
    if not b[4]:return 4
    corners=[i for i in (0,2,6,8) if not b[i]]
    return r.choice(corners or free)

def match(seed):
    r=random.Random(seed);g=minigame.start()
    for _ in range(160):
        if g['finished']:return g['wins']>=3
        if g['result']:g.update(board=['']*9,result='',round=g['round']+1)
        else:minigame.move(g,casual_move(g['board'],r),r)
    return False

def main():
    print('LEVEL  HERO HP  PEER HP OLD FIRE3 NEW FIRE3  NEW STRIKE  FIRE3 MP  XP/PEER')
    for l in (1,2,3,4,5,6,8,10,12,15,18,20):
        h=party(l)['party'][0];e=balanced_enemy(l)
        print(f'{l:5d} {h["max_hp"]:8d} {e["hp"]:8d} {magic_damage(h,64):9.0f} {balanced_magic(h,64):9.0f} {balanced_strike(h,6):11.0f} {balance.mana_cost(h,"fire3",52):9d} {e["xp"]:8d}')
    print('\nSeeded simulations: full HP/MP, Excalibur, heavy armour, 8 potions, 4 ethers, both heroes know Fire3 and Ice3. 100 seeds each.')
    for l in (3,6,10,15,20):
        for scene,boss in [('crossing',None),('lion_door',chapter_one.BOSSES['lion_door']),('snow_pass',chapter_one.BOSSES['snow_pass']),('forest_depths',chapter_one.BOSSES['forest_depths'])]:
            outcomes=[encounter(l,scene,boss,i) for i in range(100)]
            wins=[n for result,n in outcomes if result=='victory']
            print(f'Lv{l:2d} {scene:14s} wins {len(wins):3d}/100 | median hero actions on wins {statistics.median(wins) if wins else "-"}')
    print('\\nLevel 6, starting weapons, no armour, 3 potions, 1 ether, learned Fire3 and Ice3:')
    for scene,boss in chapter_one.BOSSES.items():
        outcomes=[encounter(6,scene,boss,i,False) for i in range(100)]
        wins=[n for result,n in outcomes if result=='victory']
        print(f'{scene:14s} wins {len(wins):3d}/100 | median hero actions on wins {statistics.median(wins) if wins else "-"}')
    print(f'Tic-tac-toe: {sum(match(i) for i in range(200))}/200 won by a simple win/block/centre/corner policy.')
if __name__=='__main__':main()
