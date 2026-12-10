"""The remaining implemented legacy Chapter One branches, ending at original stubs."""
from . import minigame
SCENES={
 'tic_tac_toe':('The Basement · Challenge','basement','basement','“I have something you want, but you need to earn it.” First to three wins.'),
 'basement_trap':('The Basement · Dark tunnel','basement','basement','You slip. Shadows approach. Will you try to escape?'),
 'basement_chest':('The Basement · Treasure','basement','basement','Your opponents have left a chest.'),
 'climb':('Northern Mountains · Cliff','mountain','mountain','Your Iron Gloves bite into the rock. A lantern glimmers to the left; loose shale and shadows lie to the right.'),
 'climb_left':('Northern Mountains · Ledge','mountain','mountain','You reach a narrow ledge. A loose stone offers an uncertain handhold; a weathered branch stretches towards a dark opening.'),
 'cave_entrance':('Northern Mountains · Cave entrance','mountain','cave','Two torches burn at the mouth of a dark cave.'),
 'cave':('Hidden mountain chamber','mountain','cave','A strange skeleton, a rod tied with rope, and two hardwood doors: tree and lion.'),
 'tree_door':('Beyond the Tree door','mountain','cave','The door closes behind you. This is the boundary of the original written branch.'),
 'lion_door':('Beyond the Lion door','mountain','cave','You walk into the unknown. The original cave shop was only planned.'),
}
def options(s,scene):
    f=s.get('story_flags',{});g=f.get('ttt',{})
    if scene=='tic_tac_toe':
        if g.get('finished'):return [('ttt:finish','Accept the result')]
        return ([('ttt:next','Next round')] if g.get('result') else [])+[('ttt:leave','Leave challenge')]
    return {
      'basement_trap':[('trap:escape','Try to escape'),('trap:fight','Stand and fight')],
      'basement_chest':[('trap:loot','Open the chest'),('trap:leave','Leave it')],
      'climb':[('climb:left','Climb left'),('climb:right','Climb right')],
      'climb_left':[('climb:stone','Grab the small stone'),('climb:branch','Grab the old branch')],
      'cave_entrance':[('cave:fight','Walk into the darkness'),('crossing','Return to the Crossing')],
      'cave':[('cave:skeleton','Inspect skeleton'),('cave:key','Investigate the shiny object'),('cave:rod','Take iron rod'),('cave:tree','Use Key of the Tree'),('cave:lion','Use Iron Rod of Lions'),('crossing','Return to the Crossing (checkpoint)')],
      'tree_door':[('crossing','Return to the Crossing (checkpoint)')],
      'lion_door':[('crossing','Return to the Crossing (checkpoint)')],
    }.get(scene)
def handle(s,action,scene,c,rng,battle,move,log):
    if scene not in SCENES and scene not in ('basement','mountains'):return False
    f=s.setdefault('story_flags',{})
    def say(t):s['dialogue']=t;log(s,t)
    def go(t):move(s,t)
    if action=='basement:left' and scene=='basement':
        if f.get('iron_gloves'):say('The young woman has already given you the Iron Gloves.');return True
        f['ttt']=minigame.start();go('tic_tac_toe');say('The young woman welcomes you to her tic-tac-toe challenge.');return True
    if action=='basement:right' and scene=='basement':go('basement_trap');return True
    if action=='resume' and scene=='cave_entrance' and s['phase']=='victory':go('cave');s['enemy']=None;s.pop('enemies',None);say('The shadows retreat. Beyond the torches, you discover a hidden chamber.');return True
    if action=='resume' and scene=='basement_trap' and s['phase']=='victory':go('basement_chest');s['enemy']=None;s.pop('enemies',None);return True
    if action=='resume' and scene=='tic_tac_toe' and s['phase'] in ('victory','escaped'):go('basement');s['enemy']=None;s.pop('enemies',None);return True
    if action=='climb:start' and scene=='mountains':
        if not f.get('iron_gloves'):raise ValueError('You need Iron Gloves.')
        go('climb');return True
    if scene not in SCENES:return False
    if action.startswith('ttt:cell:') and scene=='tic_tac_toe' and s['phase']=='explore':
        try:i=int(action.split(':')[2])
        except ValueError:raise ValueError('Invalid square.')
        minigame.move(f['ttt'],i,rng);return True
    if action not in dict(options(s,scene) or []):return False
    if action=='ttt:next':
        g=f['ttt'];g.update(board=['']*9,result='',round=g['round']+1);return True
    if action=='ttt:leave':go('basement');return True
    if action=='ttt:finish':
        g=f['ttt']
        if g['wins']>=3:
            f['iron_gloves']=True;f['round_room_completed']=True;go('alley');say('You are good! You receive the Iron Gloves. The mist returns you to the alley.')
        else:say('No good. They will come. Return to me if you wish to play again.');battle(s,c,rng)
        return True
    if action=='trap:escape':
        if rng.randint(0,5)>=3:go('basement');say('You escape to the entrance.')
        else:battle(s,c,rng)
        return True
    if action=='trap:fight':battle(s,c,rng);return True
    if action=='trap:loot':
        amount=rng.randint(10,150)*2;s['gil']+=amount;go('basement');say(f'You receive {amount} party gil.');s['chest_result']={'kind':'gil','quantity':amount,'message':s['dialogue']};return True
    if action=='trap:leave':go('basement');return True
    if action=='climb:left':go('climb_left');say(f'{s["party"][1]["name"]}: There is a ledge above us. Test the handholds before you climb.');return True
    if action=='climb:right':go('crossing');say('The shale gives way. The companions steady each other and retreat to the Crossing. The lantern on the left may mark a safer route.');return True
    if action=='climb:stone':
        n=min(s['inventory'].get('potion',0),rng.randint(1,2)*2);s['inventory']['potion']=s['inventory'].get('potion',0)-n;go('cave_entrance');say(f'The stone slips. You lose {n} potions.');return True
    if action=='climb:branch':go('cave');say('The branch lowers and a hidden door opens. You slide down into a chamber.');return True
    if action=='cave:fight':battle(s,c,rng);return True
    if action=='cave:skeleton':f['seen_skeleton']=True;say('A human head, a horse-like body. Could it be a centaur? Something shines in its chest.');return True
    if action=='cave:key':
        if not f.get('seen_skeleton'):raise ValueError('Inspect the skeleton first.')
        if not f.get('tree_used'):f['tree_key']=True;say('You receive the Key of the Tree.')
        return True
    if action=='cave:rod':
        if not f.get('lion_used'):f['lion_rod']=True;say('You take the Iron Rod of Lions.')
        return True
    if action=='cave:tree':
        if not f.get('tree_key'):raise ValueError('The Tree door is locked.')
        f.update(tree_key=False,tree_used=True);go('tree_door');return True
    if action=='cave:lion':
        if not f.get('lion_rod'):raise ValueError('The Lion door is locked.')
        f.update(lion_rod=False,lion_used=True);go('lion_door');return True
    return False
