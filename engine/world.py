"""Chapter One locations. Adapted from legacy story1_* functions.
Persisted per adventure; no I/O, recursion, or Excel. Shop and puzzle actions
are checked here, independently of what the browser chooses to display.
"""
from .prologue import RING
from . import quest,gear,puzzles,chapter_one,story421

# id: (display title, soundtrack, scene artwork, introductory narrative)
SCENES = {
    'crossing': ('The Crossing','crossing','landscape','Mountains rise to the north, a forest lies to the east, Abreheim to the west, and deep snow to the south. You can stay and explore the area.'),
    'chest': ('The Crossing · Chest','crossing','landscape','You find a chest in one of the bushes. Do you want to open it?'),
    'town': ('Abreheim','town','town','The small town reminds you of home. Cobblestones lead through the town, past shops, an inn and a girl holding an umbrella. A strange alley disappears into the mist.'),
    'item_shop': ("Abreheim’s item shop",'item-shop','shop','You open the solid wooden door. Warm light falls across hardwood floors, paintings and a tall bookshelf. Lisa greets you at the counter.'),
    'weapon_shop': ("Abreheim’s weapon shop",'weapon-shop','weapon-shop','Ophelia welcomes you to Abreheim’s weapons and armour shop.'),
    'materia_shop': ("Abreheim’s materia shop",'materia-shop','materia-shop','Mystica welcomes you to Abreheim’s materia shop.'),
    'inn': ('Abreheim Inn','inn','inn','The inn takes you in like a warm hug. A smiling woman stands at the counter. To the left is the library, to the right the restaurant.'),
    'reception': ('Inn · Reception','inn','inn','“Welcome to Abreheim Inn. My name is Michelle. How can I help you?”'),
    'library': ('Inn · Library','inn','library','A grand room, handmade bookshelves, comfortable armchairs and a beautiful chandelier. Warm candlelight embraces the room.'),
    'sleeping': ('Inn · Sleeping','sleep','inn','The candlelight fades. For a moment, the worries of the journey drift away. Zzzz....'),
    'room': ('Inn · Guest room','wake','inn','You wake in one of the cozy beds. Two beds, a drawer, a closet and a window. A wooden door leads back to the lobby.'),
    'umbrella': ('Abreheim · Umbrella girl','town','town','A young woman beneath a rose-coloured umbrella watches the road. “You are not from Abreheim, are you? I know someone who might help.”'),
    'alley': ('The Alley','alley','alley','Your heart starts to beat hard. Daylight disappears. In the mist you see shadowed figures, a small door and deeper mist.'),
    'green_hat': ('The Alley · Green hat','alley','alley','“Hello stranger, haven’t seen you around before. You are seeking for something.”'),
    'wall': ('The Alley · Mysterious woman','alley','alley','“One with a flag, one with a broken wing.....” She repeats the words without turning around.'),
    'wall_offer': ('The Alley · Mysterious woman','alley','alley','She turns around. “I have something that may interest you..... Do you want to try to find it?”'),
    'dark_alley': ('The Dark Alley','dark-alley','alley','The mist swallows the daylight. A weathered lantern illuminates a narrow passage. A faded inscription is carved into the wall.'),
    'forest': ('Forest in east','forest','forest','The forest has tall trees reaching all the way to the sky. There is a rumour about this forest. Have you heard about it?'),
    'mountains': ('Mountains in north','mountain','mountain','The cliffs are sharp and steep. There is no way to climb without Iron Gloves.'),
    'snow': ('Snow in south','snow','snow','Without Snow Boots it is impossible to walk. You fall into the deep snow and something is moving beneath it!'),
    'round_room': ('The Round Room','round-room','library','A mysterious room with dark-green walls, paintings of a dystopian landscape, a dark-mahogany table, a door, an iron statue holding an axe and a burning chandelier.'),
    'basement': ('The Basement','basement','alley','The hatch closes behind you. You feel that you are not alone. Two tunnels lead into the darkness.'),
}
SCENES.update(quest.SCENES)
SCENES.update(chapter_one.SCENES)
SCENES.update(story421.SCENES)
TOWN_SCENES={'town','item_shop','weapon_shop','materia_shop','inn','reception','library','sleeping','room','umbrella','alley','green_hat','wall','wall_offer','dark_alley'}


def current_scene(s):
    return s.get('scene') or ('town' if s['phase']=='town' or s.get('location')=='Abreheim' else 'crossing')


def move(s,scene):
    s.update(scene=scene, location=SCENES[scene][0], phase='town' if scene in TOWN_SCENES else 'explore')
    s['dialogue']=''


def options(s):
    scene=current_scene(s)
    if s['phase'] in ('town','explore'):
        replacement=puzzles.choices(s,scene)
        if replacement is not None:return replacement+chapter_one.extras(s,scene)+story421.extras(s,scene)
        return puzzles.extras(s,scene)+chapter_one.extras(s,scene)+story421.extras(s,scene)+_options(s)
    return _options(s)

def _options(s):
    scene=current_scene(s); f=s.get('story_flags',{}); alive=any(h['hp']>0 for h in s['party'])
    if s['phase']=='defeat': return [('town','Return to Abreheim'),('recover','Emergency recovery')]
    if s['phase'] in ('victory','escaped'): return [('resume','Continue exploring')]
    story=story421.options(s,scene)
    if story is not None:return story
    chapter=chapter_one.options(s,scene)
    if chapter is not None:return chapter
    extra=quest.options(s,scene)
    if extra is not None:return extra
    if scene=='crossing': return [('explore','Explore the Crossing'),('town','West · Abreheim'),('go:forest','East · Forest'),('go:mountains','North · Mountains'),('go:snow','South · Deep snow')]
    if scene=='chest': return [('open_chest','Open the chest'),('leave_chest','Leave it untouched')]
    if scene=='town': return ([('recover','Emergency recovery')] if not alive else [])+[('go:item_shop','Enter item shop · Lisa'),('go:weapon_shop','Enter weapon shop · Ophelia'),('go:materia_shop','Enter materia shop · Mystica'),('go:inn','Enter the inn'),('go:umbrella','Talk to the umbrella girl'),('go:alley','Enter the alley'),('crossing','Leave town')]
    if scene in ('item_shop','weapon_shop','materia_shop'): return [('back_town','Leave the shop')]
    if scene=='inn': return [('go:reception','Speak to Michelle'),('go:library','Enter the library')]+[('restaurant','Visit the restaurant'),('back_town','Leave the inn')]
    if scene=='reception': return ([('recover','Emergency recovery')] if not alive else [])+[('sleep:small','Small room · 100 gil'),('sleep:grand','Grand room · 300 gil'),('meal:lasagne','Lasagne · 20 gil'),('meal:fish','Fish & rice · 40 gil'),('go:inn','Back to the lobby')]
    if scene=='library': return ([('talk:white','Talk to the lady in white')] if f.get('slept_at_inn') and f.get('white_present') else [])+([('talk:journal','Talk to the woman writing')] if f.get('slept_at_inn') and f.get('white_present') else [])+[('go:inn','Back to the lobby')]
    if scene=='sleeping': return [('wake_up','Wake up')]
    if scene=='room': return [('search:drawer','Open the drawer'),('search:closet','Open the closet'),('search:window','Look out the window'),('go:inn','Return to the lobby')]
    if scene=='umbrella': return [('rumor:yes','Yes, tell me'),('back_town','Leave')]
    if scene=='alley': return ([] if f.get('rumor')=='Tall trees blooms in winter' else [('go:green_hat','Woman in a green hat')])+([('go:round_room','Revisit the Round Room')] if f.get('iron_gloves') else [('go:wall','Woman facing the wall')])+[('talk:couple','Talk to the two women'),('inspect:door','Inspect the small door'),('go:dark_alley','Walk deeper into the mist'),('back_town','Return to town')]
    if scene=='green_hat' and f.get('rumor')=='Tall trees blooms in winter': return [('go:alley','Back to the alley')]
    if scene=='green_hat': return ([('rumor:answer','Ask about the rumour')] if f.get('rumor')=='rumor' else [])+[('talk:items','Ask about items'),('talk:weapons','Ask about weapons'),('talk:sleep','Ask about sleep'),('go:alley','Back to the alley')]
    if scene=='wall': return [('say:flag','Say “flag”'),('say:wing','Say “wing”'),('go:alley','Back to the alley')]
    if scene=='wall_offer': return [('go:round_room','Accept her challenge'),('go:alley','Decline')]
    if scene=='dark_alley': return [('alley:investigate','Read the faded inscription'),('go:alley','Return to the alley')]
    if scene=='forest': return ([] if f.get('snow_trial') and f.get('rumor')=='Tall trees blooms in winter' else [('forest:rumor','Share the rumour')])+[('crossing','Return to the Crossing')]
    if scene=='mountains': return ([('climb:start','Climb with the Iron Gloves')] if f.get('iron_gloves') else [])+[('crossing','Return to the Crossing')]
    if scene=='snow': return [('crossing','Return to the Crossing')] if f.get('snow_boots') else [('snow:escape','Try to escape the snow'),('crossing','Retreat to the Crossing')]
    if scene=='round_room': return [('inspect:paintings','Inspect paintings'),('inspect:flag','Clean the flag'),('inspect:left_wing','Inspect left wing'),('inspect:right_wing','Inspect right wing'),('inspect:statue','Inspect statue'),('touch:axe','Touch the axe'),('inspect:paper','Search the clay hand'),('burn:paper','Burn the paper'),('move:arm','Move the left arm'),('open:serpent','Open the door'),('go:alley','Return to the alley')]
    if scene=='basement': return [('basement:left','Explore the left tunnel'),('basement:right','Explore the right tunnel'),('go:round_room','Return to the Round Room')]
    return []


def handle(s,action,catalogue,rng,start_battle,log):
    """Return False for combat/legacy actions not handled here."""
    phase=s['phase']; scene=current_scene(s)
    if phase=='battle': return False
    if phase in ('prologue','chapter_intro'): return False
    chapter_one.migrate(s)
    if story421.handle(s,action,scene,move,log):return True
    if chapter_one.handle(s,action,scene,catalogue,rng,start_battle,move,log):return True
    if puzzles.handle(s,action,scene,rng,start_battle,move,log,catalogue):return True
    if puzzles.active(s,scene) and scene=='cave' and action.startswith('cave:'):raise ValueError('Inspect the chamber and use your items.')
    if gear.handle(s,action,catalogue,scene,log):return True
    if phase in ('town','explore') or (action=='resume' and phase in ('victory','escaped')):
        if quest.handle(s,action,scene,catalogue,rng,start_battle,move,log):return True
    if action=='encounter':
        # Old engine entrypoint kept for compatibility; no bypass of interiors.
        if scene!='crossing' or phase not in ('explore','victory','escaped'): raise ValueError('Explore the Crossing first.')
        start_battle(s,catalogue,rng); return True
    if action.startswith('buy:'):
        if scene!='item_shop' or phase!='town': raise ValueError('Enter Lisa’s item shop first.')
        return False
    if action=='rest': raise ValueError('Speak to Michelle at the inn to book a room.')
    allowed={a for a,_ in options(s)}
    if action.startswith(('rectangle:','triangle:')) and phase=='explore' and scene=='round_room': pass
    elif action.startswith('use:') and phase in ('explore','town','victory','escaped') and scene!='sleeping': pass
    elif action not in allowed: raise ValueError('That action is not available here.')
    # Validate recovery/payment before touching state; the view also uses a private copy.
    if action.startswith('sleep:'):
        price=100 if action=='sleep:small' else 300
        if s['gil']<price: raise ValueError(f'This room costs {price} gil.')
    if action.startswith('meal:'):
        price=20 if action=='meal:lasagne' else 40
        if s['gil']<price: raise ValueError('Not enough gil.')
    f=s.setdefault('story_flags',{})
    def say(message): s['dialogue']=message; log(s,message)
    def travel(dest): move(s,dest)
    if action=='resume': travel(scene); s['enemy']=None; s.pop('enemies',None); return True
    if action=='town' or action=='back_town': travel('town'); return True
    if action=='crossing':
        if not any(h['hp']>0 for h in s['party']): raise ValueError('Recover at the inn first.')
        travel('crossing'); return True
    if action=='recover':
        if any(h['hp']>0 for h in s['party']): raise ValueError('Emergency recovery is for a defeated party.')
        # Compatibility recovery for a defeated party, not a legacy story event.
        travel('inn')
        for h in s['party']: h.update(hp=h['max_hp'],mp=h['max_mp'],defending=False,poison_turns=0,paralyzed=False)
        say('Michelle helps the defeated party recover.'); return True
    if action.startswith('go:'):
        dest=action[3:]; travel(dest)
        if dest=='library': f['white_present']=bool(f.get('slept_at_inn'))
        if dest=='wall' and f.get('iron_gloves'):
            travel('alley');say('You have earned the Iron Gloves. The mysterious woman smiles and disappears into the mist.');return True
        if dest=='round_room': f['room_actions']=0
        if dest=='round_room' and 'rectangle_code' not in f:
            f['rectangle_code']=str(rng.randint(1001,9898)); f['triangle_code']=''.join(str(rng.randint(0,9)) for _ in range(4))
        if dest=='green_hat' and f.get('rumor')=='Tall trees blooms in winter': say('The woman has vanished into the mist. Only her silhouette remains.')
        return True
    if action=='alley:investigate':
        text='Before the winter, the couriers used this arch to reach the castle. Three survey marks are carved into the stone, but part of the route is missing. The oldest records may tell you who carried the charts.'
        s.setdefault('puzzle_data',{'items':[],'seen':{},'clues':{}})['clues']['alley_history']=text
        say(text);return True
    if action=='explore':
        if not any(h['hp']>0 for h in s['party']): raise ValueError('Recover at the inn first.')
        f['chest_count']=f.get('chest_count',0)%6+1; travel('chest'); return True
    if action=='leave_chest': travel('crossing'); say('You decide to leave the chest untouched for now.'); return True
    if action=='open_chest':
        n=f.get('chest_count',1); travel('crossing')
        if n==1:
            amount=rng.randint(50,200)*2; s['gil']+=amount; say(f'You open the chest and find {amount//2} gil for each hero!'); s['chest_result']={'kind':'gil','quantity':amount,'message':s['dialogue']}
        elif n==3:
            s['inventory']['potion']=s['inventory'].get('potion',0)+2; say('Inside the chest you find one potion for each hero!'); s['chest_result']={'kind':'potion','quantity':2,'message':s['dialogue']}
        elif n in (2,4,5):
            say('The chest creaks open, but it is empty. A sudden threat closes in!'); result={'kind':'ambush','quantity':0,'message':s['dialogue']}; start_battle(s,catalogue,rng); s['chest_result']=result
        else:
            say('Nothing inside.'); s['chest_result']={'kind':'empty','quantity':0,'message':s['dialogue']}
        return True
    if action.startswith('sleep:'):
        s['gil']-=price; f['slept_at_inn']=True; s['shop_stock']={}
        for h in s['party']: h.update(hp=h['max_hp'],mp=h['max_mp'],defending=False,poison_turns=0,paralyzed=False)
        f['room_type']='small' if action=='sleep:small' else 'grand'; travel('sleeping'); say('You spend the night at Abreheim Inn. HP and MP are fully restored.'); return True
    if action=='wake_up':
        travel('room'); say('You wake after a good night’s sleep. Morning light fills your guest room. You can look around before returning to the lobby.'); return True
    if action.startswith('meal:'):
        s['gil']-=price; travel('town'); say('You enjoy your meal and return to town.'); return True
    if action=='restaurant': say('Excuse me, you need to book a table at reception.'); return True
    if action=='talk:white':
        if f.get('slept_at_inn'): f['statue_hint']=True; say('How was your night? Walk to the alley, talk to the lady facing the wall, and then... The arm of the statue will lead the way down....')
        else: say('The lady that just passed you had something interesting to tell. But you look tired. Maybe you should sleep here for a night, and we can talk.')
        return True
    if action=='talk:journal': say('Sorry, I’m busy at the moment.' if f.get('slept_at_inn') and f.get('white_present') else 'Good day stranger, come back another time when the lady in white is here.'); return True
    if action.startswith('search:'):
        key=action[7:]
        if key=='window': say('You look out the window. Abreheim stretches below you, calm and beautiful in the mountain light.'); return True
        if f.get('room_'+key):
            again = {'drawer': 'You open the drawer again, but it is empty now.', 'closet': 'You check the closet again. Only spare blankets remain.', 'window': 'You return to the window and take in the peaceful view once more.'}
            say(again.get(key, 'You have already searched here.')); return True
        roll=rng.randint(0,10)
        if key=='drawer' and roll>=6: s['gil']+=100; f['room_drawer']=True; say('Inside the drawer you discover a hidden purse. Received 50 gil for each hero!')
        elif key=='closet' and roll>=5: s['inventory']['potion']=s['inventory'].get('potion',0)+4; f['room_closet']=True; say('You search the closet and uncover a traveller stash. Received two potions for each hero!')
        else:
            if roll==0: f['room_'+key]=True
            miss = {'drawer': 'You search the drawer carefully, but there is nothing inside.', 'closet': 'The closet holds nothing useful.', 'window': 'The window gives you a lovely view, but nothing else catches your attention.'}
            say(miss.get(key, 'Nothing inside.'))
        return True
    if action=='rumor:yes':
        if not f.get('rumor'): f['rumor']='rumor'; say('Talk with the woman in a green hat in the alley! You received Key world item 3: rumor.')
        else: say('Remember the woman in the green hat.')
        return True
    if action=='rumor:answer': f['rumor']='Tall trees blooms in winter'; travel('town'); say('The legend says, listen carefully: Tall trees blooms in winter. The woman walks away.'); return True
    if action in ('talk:items','talk:weapons','talk:sleep'): say('There is a good store in the town...' if action!='talk:sleep' else 'Visit the inn in town.'); return True
    if action=='talk:couple': say('The two women look at you for a second and push you away.'); return True
    if action=='inspect:door': say('The small door has no keyhole or handle. It seems you can leave but not enter.'); return True
    if action in ('say:flag','say:wing'):
        travel('wall_offer'); say('Dirt can be clean, secrets will reveal.' if action=='say:flag' else 'Pay attention to how many there is from left to right, it should then be four.'); return True
    if action=='forest:rumor':
        if f.get('rumor')!='Tall trees blooms in winter': travel('crossing'); say('That is not what I have heard. Come back later.'); return True
        if f.get('forest_visits',0)>=6: say('The trees fall silent.'); return True
        f['forest_visits']=f.get('forest_visits',0)+1
        if rng.randint(0,6)>=3:
            amount=rng.randint(2,30)*2; s['gil']+=amount; say(f'The trees give you {amount//2} gil each.')
        else:
            amount=min(s['gil'],rng.randint(1,5)*2); s['gil']-=amount; say(f'The forest takes {amount} party gil.')
        return True
    if action=='snow:escape':
        if rng.randint(0,5)>=3: travel('crossing'); say('You crawl back before they come.')
        else: say('The shadows are getting closer!'); start_battle(s,catalogue,rng)
        return True
    if scene=='round_room' and phase=='explore' and (action.startswith(('inspect:','rectangle:','triangle:','burn:','move:','open:','touch:'))):
        f['room_actions']=f.get('room_actions',0)+1
        if f['room_actions']>25:
            f['room_actions']=0
            if not f.get('rectangle_opened'):f['rectangle_code']=str(rng.randint(1001,9898))
            if not f.get('triangle_opened'):f['triangle_code']=''.join(str(rng.randint(0,9)) for _ in range(4))
            say('A cold wind extinguishes the chandelier. The remaining codes have changed. They are coming!');start_battle(s,catalogue,rng);return True
    if action=='touch:axe':
        for h in s['party']:h['hp']=max(0,h['hp']-1)
        say('The sharp blade cuts both heroes. Each loses 1 HP.')
        if not any(h['hp']>0 for h in s['party']):s['phase']='defeat'
        return True
    if action=='inspect:paintings': say('One hero holds a flag. An eagle flies away from the polluted planet.'); return True
    if action=='inspect:flag': say('Beneath the dust on the flag you see '+f['rectangle_code']+'.'); return True
    if action=='inspect:left_wing': say('The left wing is missing '+f['triangle_code'][:2][0]+' or '+f['triangle_code'][1]+' feathers. You hear a sound...'); start_battle(s,catalogue,rng); return True
    if action=='inspect:right_wing': say('The right wing is missing '+f['triangle_code'][2]+' or '+f['triangle_code'][3]+' feathers.'); return True
    if action.startswith(('rectangle:','triangle:')):
        shape,code=action.split(':',1)
        if f.get(shape+'_opened'): say('The box is already open.'); return True
        if code!=f[shape+'_code']: say('The code is wrong. A mysterious voice calls your name.'); start_battle(s,catalogue,rng); return True
        f[shape+'_opened']=True; s['gil']+=200 if shape=='rectangle' else 300
        say('The box opens. You find half of a key and gil.'+(' The two pieces form the Key of the Serpent.' if f.get('rectangle_opened') and f.get('triangle_opened') else '')); return True
    if action=='open:serpent':
        if f.get('rectangle_opened') and f.get('triangle_opened'): travel('alley'); say('The Key of the Serpent opens the door. You return to the alley.')
        else: say('Only the snake can open the door. A strange fog fills the room...'); start_battle(s,catalogue,rng)
        return True
    if action=='inspect:statue': say('An old iron statue holds an axe in its left hand. Its right hand is made of clay.'); return True
    if action=='inspect:paper': f['secret_words']=True; say('A note hidden in the clay reads: when fire burns I will vanish.'); return True
    if action=='burn:paper':
        if not f.get('secret_words'): raise ValueError('Find the secret words first.')
        f['burned_paper']=True; say('Follow me down, I have something for you, but don’t cut yourself on my axe.'); return True
    if action=='move:arm':
        if not f.get('burned_paper'): say('The arm will not move. Smoke has not yet been seen.'); return True
        travel('basement'); say('A hidden hatch opens in the floor. You climb down into darkness.'); return True
    if action=='basement:left': say('A young lady is waiting for you. “I have something you want, but you need to earn it.” Her original tic-tac-toe challenge is not yet available in this edition.'); return True
    if action=='basement:right': say('You slip in the tunnel. Something is coming!'); start_battle(s,catalogue,rng); return True
    if action.startswith('use:'):
        _,idx,item=action.split(':',2) if action.count(':')==2 else ('','','')
        if idx not in ('0','1') or item not in ('potion','ether','antidote','silver_dust','phoenix_down'): raise ValueError('Unknown item or hero.')
        h=s['party'][int(idx)]
        if h['hp']<=0 and item!='phoenix_down': raise ValueError('This hero needs revival.')
        if s['inventory'].get(item,0)<=0: raise ValueError('No item remaining.')
        effect = ''
        if item=='phoenix_down':
            if h['hp']>0:raise ValueError('This hero is not fallen.')
            h['hp']=max(1,round(h['max_hp']*.25,2));h['poison_turns']=0;h['paralyzed']=False; effect=f'Revived with {h["hp"]:g} HP.'
        elif item=='silver_dust':
            if not h.get('paralyzed'):raise ValueError('This hero is not paralyzed.')
            h['paralyzed']=False; effect='Paralysis cured.'
        elif item=='antidote':
            if not h.get('poison_turns'): raise ValueError('This hero is not poisoned.')
            h['poison_turns']=0; effect='Poison cured.'
        else:
            key='hp' if item=='potion' else 'mp'; maximum=h['max_'+key]
            if h[key]>=maximum: raise ValueError('Already full.')
            previous=h[key]; h[key]=round(min(maximum,h[key]+maximum*.3),2)
            effect=f'{key.upper()} restored by {h[key]-previous:.2f}'.rstrip('0').rstrip('.')+'.'
        s['inventory'][item]-=1; say(f'{h["name"]} uses {item.replace(chr(95),chr(32)).title()}. {effect}'); return True
    raise ValueError('Unknown world action.')
