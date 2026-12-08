"""Chapter I tuning, version 1. Pure helpers; legacy encounters are not migrated."""
import math

VERSION = 1

def level_for_party(party, scene=None, boss=False):
    # Include fallen heroes; lowering a companion's HP cannot lower the encounter.
    level=max(1,min(20,math.ceil(sum(h['level'] for h in party)/len(party))))
    if boss:return level
    caps={'crossing':8,'chest':8,'round_room':8,'basement':8,'basement_trap':8,'tic_tac_toe':8,'alley':8,
          'mountains':12,'cave':12,'cave_entrance':12,'climb':12,'climb_left':12,
          'snow':14,'snow_pass':14,'forest':16,'forest_gate':16,'forest_depths':16}
    return min(level,caps.get(scene,20))

def enemy_profile(stats, hero_max_hp, xp_next):
    result=dict(stats)
    level=result['level']
    if level >= 3:
        # HP follows the same cap as heroes, avoiding a discontinuity near level 20.
        result['hp']=result['max_hp']=min(result['max_hp'],math.ceil(hero_max_hp*.91))
    if level>=4:
        # About 20 two-enemy victories per level before boss bonuses.
        result['xp']=max(result['xp'],math.ceil(xp_next/40))
    result['balance_version']=VERSION
    return result

def strike(hero, power, legacy, reference, peer_hp):
    if hero['level']<=2:return legacy
    # Stable peer-relative base, retaining the relative value of equipment.
    return max(1,round(peer_hp*.29*(power/6)*hero['attack']/max(1,reference['attack'])))

def spell_damage(hero,power,legacy,reference,peer_hp):
    if hero['level']<=2 and power<=9:return legacy
    # Diminishing returns across materia ranks; expensive spells remain strong.
    ratio=.22*(power/8)**.50
    return max(1,round(peer_hp*ratio*hero['magic_attack']/max(1,reference['magic_attack'])))

def healing(hero,power,legacy):
    if hero['level']<=2:return max(legacy,round(hero['max_hp']*.28*power/1.5))
    return max(1,round(hero['max_hp']*min(.65,.32*power/1.5)))

def enemy_hit(enemy,hero,armor,rng):
    # Normal attacks scale from level-appropriate HP, not inflated boss HP.
    level=enemy['level']
    reference_hp=enemy.get('combat_base_hp',enemy['max_hp'])
    raw=reference_hp*(.075 + .002*level)*enemy.get('attack_scale',1)
    # Defence matters, but it cannot eliminate an enemy's damage.
    mitigation=max(.65,1/(1+hero.get('defence',0)/max(1,reference_hp)*2))
    if hero.get('defending'):mitigation*=.55
    # Existing armour's flat reduction plus an explicit proportional bonus.
    armor_factor=.86 if hero.get('armor')=='heavy armor' else .94 if hero.get('armor')=='light armor' else 1
    return max(1,round(rng.uniform(raw,raw*1.15)*mitigation*armor_factor)-armor[7])

def poison_damage(hero):
    return max(1,math.ceil(hero['max_hp']*.07))

def species_profile(enemy):
    if enemy['level']<3:return enemy
    hp,attack={'Giant':(1.25,1.10),'Dragon':(1.15,1.12),'Spider':(.80,.90),
               'Snake':(.88,.90),'Lizard':(1.0,1.0)}.get(enemy.get('species'),(1,1))
    enemy['combat_base_hp']=enemy['max_hp']
    enemy['hp']=enemy['max_hp']=math.ceil(enemy['max_hp']*hp)
    enemy['attack_scale']=attack
    return enemy

def mana_cost(hero, rank, base):
    if hero['level']<=2:return base
    ratio=(.18 if rank.endswith('3') else .09 if rank.endswith('2') else .035)
    if rank.startswith('heal'):ratio=.22 if rank.endswith('2') else .12
    return max(base,math.ceil(hero['max_mp']*ratio))
