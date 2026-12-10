"""Adventure object puzzles. Knowledge, objects and solutions are separate.
Legacy discoveries migrate into real objects without losing unlocked progress.
"""
from . import story421
ITEMS = {
    'brass_disc': ('Brass disc', 'A worn disc with a shallow groove across its face.'),
    'banner_rubbing': ('Banner rubbing', 'A tracing of the old roadside emblem.'),
    'aligned_seal': ('Travellers’ seal', 'The disc and tracing reveal a matching star pattern. An iron guardian may conceal a cache.'),
    'cloth': ('Soft cloth', 'A clean cloth borrowed from the library desk.'),
    'note': ('Folded note', 'The writing mentions fire. The paper feels unusually thick.'),
    'rectangle_half': ('Serpent fragment · head', 'A curved piece of metal from the rectangular box.'),
    'triangle_half': ('Serpent fragment · tail', 'A metal fragment with a small matching notch.'),
    'serpent_key': ('Key of the Serpent', 'Two fragments joined to form a serpent-shaped key.'),
    'knife': ('Small utility knife', 'A short blade borrowed from Ophelia. Not a combat weapon.'),
    'tree_key': ('Key of the Tree', 'A key with the outline of a tree.'),
    'lion_rod': ('Iron Rod of Lions', 'An iron rod bearing the symbol of a lion.'),
    'winter_pendant': ('Winter pendant', 'A silver pendant from a lost traveller. Its engraved reflection resembles a moon above water.'),
}
OBJECTS = {
    'round_room': {'table':'Mahogany table', 'paintings':'Paintings', 'statue':'Iron statue', 'door':'Wooden door', 'chandelier':'Chandelier', 'flag':'Dusty flag', 'left_wing':'Left wing', 'right_wing':'Right wing', 'hand':'Clay hand', 'plinth':'Statue plinth'},
    'cave': {'skeleton':'Skeleton', 'rope':'Rod and rope', 'tree':'Tree door', 'lion':'Lion door'},
    'snow_pass': {'satchel':'Frozen traveller’s satchel'},
    'forest_depths': {'reflection':'Moonwell reflection'},
    'library': {'desk':'Reading desk', 'folio':'Open folio'},
    'room': {'traveller_chest':'Travellers’ chest'},
    'crossing': {'banner':'Weathered banner'},
    'alley': {'wall_emblem':'Old stone arch'},
    'weapon_shop': {'workbench':'Workbench'},
}
# Coordinates measured against the supplied scene paintings.
HOTSPOTS = {
    'round_room': [('statue',12,34),('paintings',50,47),('chandelier',52,17),('table',52,76),('door',92,50),('flag',55,80),('left_wing',27,46),('right_wing',73,46),('hand',13,27),('plinth',14,72)],
    'library': [('desk',25,73),('folio',31,65)],
    'room': [('traveller_chest',91,87)],
    'crossing': [('banner',10,33)],
    'alley': [('wall_emblem',48,43)],
    'weapon_shop': [('workbench',23,64)],
    'cave': [('skeleton',56,36),('rope',34,76),('tree',13,50),('lion',86,50)],
    'snow_pass': [('satchel',13,58)],
    'forest_depths': [('reflection',49,85)],
}
ITEMS.update(story421.ITEMS)
for _scene,_objects in story421.OBJECTS.items():
    OBJECTS.setdefault(_scene,{}).update(_objects)
    HOTSPOTS.setdefault(_scene,[]).extend(story421.POINTS[_scene])

def hotspot_positions(s,scene):
    f=s.get('story_flags',{})
    if scene=='library' and not (f.get('slept_at_inn') and f.get('white_present')):
        return [('desk',17,87),('folio',14,80)]
    return HOTSPOTS.get(scene,[])

# Upgrade old saves without taking away objects or a previously unlocked hatch.
def enable(s):
    from .chapter_one import migrate
    if 'puzzle_version' in s:return migrate(s)
    f=s.get('story_flags',{})
    s['puzzle_version']=2
    s['legacy_round_puzzle']=bool(f.get('iron_gloves') or f.get('round_room_completed'))
    s['legacy_cave_puzzle']=False
    if not s['legacy_round_puzzle']:
        d={'items':[],'seen':{},'clues':{}}
        if f.get('rectangle_opened') or f.get('triangle_opened'):
            d['seen']['round_room']=['table']
            if f.get('rectangle_opened') and f.get('triangle_opened'):d['items'].append('serpent_key')
            else:d['items'].append('rectangle_half' if f.get('rectangle_opened') else 'triangle_half')
        if f.get('secret_words') and not f.get('burned_paper'):
            d['items'].append('note');d['seen'].setdefault('round_room',[]).extend(['statue','hand'])
            d['clues']['note']='Folded note: when fire burns I will vanish.'
        if f.get('burned_paper'):
            d['legacy_hatch_ready']=True;d['seen'].setdefault('round_room',[]).extend(['statue','plinth'])
            d['clues']['old_hatch']='The statue mechanism was awakened by the burning paper. Its arm leads down.'
        if d['items'] or d['seen'] or d['clues']:s['puzzle_data']=d
    for item,used in (('tree_key','tree_used'),('lion_rod','lion_used')):
        if f.get(item) and not f.get(used):s.setdefault('puzzle_data',{'items':[],'seen':{},'clues':{}})['items'].append(item)
    return s

def active(s,scene):
    if s.get('puzzle_version')!=2:return False
    if scene in ('round_room','library','room','crossing','alley'):return not s.get('legacy_round_puzzle')
    if scene in story421.OBJECTS or scene in ('snow_pass','forest_depths'):return True
    if scene in ('cave','weapon_shop'):return not s.get('legacy_cave_puzzle')
    return False

def data(s):return s.get('puzzle_data',{})
def bag(s):return data(s).get('items',[])
def seen(s,scene):return data(s).get('seen',{}).get(scene,[])
def targets(s,scene):
    if scene=='round_room':
        result=['table','paintings','statue','door','chandelier']
        if 'paintings' in seen(s,scene):result+=['flag','left_wing','right_wing']
        if 'statue' in seen(s,scene):result+=['hand','plinth']
        return result
    if scene in ('tree_door','forest_gate') and not story421.physical_trial(s,scene):return []
    if scene=='dark_alley' and s.get('story_flags',{}).get('courier_arch_open'):return []
    return list(OBJECTS.get(scene,{}))

def choices(s,scene):
    if not active(s,scene):return None
    if scene in ('round_room','cave'):
        result=[('puzzle:inspect:'+k, OBJECTS[scene][k]) for k in targets(s,scene)]
        if scene=='round_room' and data(s).get('legacy_hatch_ready') and 'plinth' in seen(s,scene):result.append(('puzzle:operate:plinth','Operate the awakened mechanism'))
        result += [('go:alley','Return to the alley')] if scene=='round_room' else [('crossing','Return to the Crossing (checkpoint)')]
        return result
    return None

def extras(s,scene):
    if not active(s,scene):return []
    if scene in story421.OBJECTS or scene in ('library','room','crossing','alley','snow_pass','forest_depths'):return [('puzzle:inspect:'+k, 'Examine '+OBJECTS[scene][k].lower()) for k in targets(s,scene)]
    if scene=='weapon_shop':return [('puzzle:inspect:workbench','Examine workbench')]
    return []

def context(s,scene):
    enabled=active(s,scene) and s['phase'] in ('town','explore')
    return {'enabled':enabled,'legacy_round':s.get('puzzle_version')!=2 or s.get('legacy_round_puzzle',False),'object_scene':s['phase'] in ('town','explore'),
            'items':[dict(key=k,label=ITEMS[k][0],description=ITEMS[k][1]) for k in bag(s) if k in ITEMS],
            'targets':[dict(key=k,label=OBJECTS[scene][k]) for k in targets(s,scene)] if enabled else [],
            'clues':list(data(s).get('clues',{}).values()),
            'hotspots':[dict(key=k,label=OBJECTS[scene][k],x=x,y=y) for k,x,y in hotspot_positions(s,scene) if k in targets(s,scene)] if enabled else [],
            'boxes':enabled and scene=='round_room' and 'table' in seen(s,scene)}

def handle(s,action,scene,rng,battle,move,log,catalogue):
    if not action.startswith('puzzle:') and not (active(s,scene) and scene=='round_room' and action.startswith(('rectangle:','triangle:'))):return False
    if s['phase'] not in ('town','explore') or (not active(s,scene) and not action.startswith('puzzle:combine:')):raise ValueError('That puzzle action is not available here.')
    parts=action.split(':'); f=s.get('story_flags',{}); items=bag(s); known=targets(s,scene)
    def say(message):s['dialogue']=message;log(s,message)
    def init():return s.setdefault('puzzle_data',{'items':[],'seen':{},'clues':{}})
    def give(item):
        b=init()['items'];
        if item not in b:b.append(item)
    def remove(item):init()['items'].remove(item)
    def clue(key,text):init()['clues'][key]=text
    def mark(k):
        a=init()['seen'].setdefault(scene,[])
        if k not in a:a.append(k)
    if parts[0] in ('rectangle','triangle'):
        shape=parts[0]
        if len(parts)!=2 or len(parts[1])!=4 or not parts[1].isascii() or not parts[1].isdigit() or 'table' not in seen(s,scene):raise ValueError('Inspect the table before entering four digits.')
        if f.get(shape+'_opened'):say('The box is already open.');return True
        if parts[1]!=f.get(shape+'_code'):say('The lock clicks. A shadow moves in the room!');battle(s,catalogue,rng);return True
        f[shape+'_opened']=True;s['gil']+=200 if shape=='rectangle' else 300
        give(shape+'_half');say('The box opens. You find a metal fragment and '+('200' if shape=='rectangle' else '300')+' gil.');return True
    if parts==['puzzle','operate','plinth'] and scene=='round_room' and data(s).get('legacy_hatch_ready') and 'plinth' in seen(s,scene):
        move(s,'basement');say('The awakened statue arm swings aside. You descend through the hidden hatch.');return True
    if len(parts)==3 and parts[1]=='inspect':
        k=parts[2]
        if k not in known:raise ValueError('You have not discovered that object.')
        if story421.puzzle(s,parts,scene,known,say,give,remove,clue,mark):return True
        mark(k)
        if scene=='room' and k=='traveller_chest':
            if not init().get('disc_found'):
                give('brass_disc');init()['disc_found']=True
                say('Under the straps of an old travelling chest, you find a worn brass disc. Michelle has left a sign allowing guests to take forgotten trinkets.');return True
            say('The travelling chest contains nothing else of interest.');return True
        if scene=='library' and k=='folio':
            clue('travellers','An old folio describes a roadside banner, a brass disc and a seal used by travellers who sought shelter beneath an iron guardian.')
            say(init()['clues']['travellers']);return True
        if scene=='crossing' and k=='banner':
            say('The banner is faded. A raised emblem remains beneath the cloth; a soft material might capture its outline.');return True
        if scene=='alley' and k=='wall_emblem':
            clue('arch','A tiny weathered star is scratched into the masonry beside the arch.')
            say(init()['clues']['arch']);return True
        if k=='desk' and scene=='library':give('cloth');say('A spare soft cloth lies beside the books, next to a sign inviting visitors to use it.');return True
        if k=='workbench' and scene=='weapon_shop':give('knife');say('Ophelia lends you a small utility knife for your journey.');return True
        if scene=='round_room':
            descriptions={'table':'Two locked boxes, one rectangular and one triangular. Each has four number wheels.', 'paintings':'A hero carries a flag. An eagle spreads its wings above a polluted world. You can examine their details.', 'statue':'An iron figure holds an axe. Its other hand is clay. The base has a carved serpent.', 'door':'The lock is shaped like a serpent.', 'chandelier':'The candles burn steadily.', 'flag':'The flag is covered with thick dust; something might be written underneath.', 'hand':'Inside a crack in the clay you discover a folded note.', 'plinth':'The statue base has a serpent-shaped recess and a stiff mechanism.'}
            if k=='flag' and data(s).get('clues',{}).get('flag'):say(data(s)['clues']['flag']);return True
            if k in ('left_wing','right_wing'):
                code=f.get('triangle_code','0000');digits=code[:2] if k=='left_wing' else code[2:];text=f'{OBJECTS[scene][k]}: the painted feathers are marked {digits[0]} and {digits[1]}, in that order.';clue(k,text);say(text);return True
            if k=='hand' and not f.get('burned_paper'):give('note');f['secret_words']=True;clue('note','Folded note: when fire burns I will vanish.')
            say(descriptions[k] if k!='hand' or not f.get('burned_paper') else 'The clay hand is empty.');return True
        if scene=='snow_pass' and k=='satchel':
            say('A frozen satchel lies beside the bridge. Its leather strap has hardened around a silver object.' if not init().get('winter_pendant_found') else 'The satchel is empty. The traveller’s pendant is safe.');return True
        if scene=='forest_depths' and k=='reflection':
            say('The moonwell reflects a silver crescent which is not in the sky. A matching object might reveal a memory.' if not init().get('winter_memory') else 'The moonwell rests quietly. The traveller’s memory has been recorded.');return True
        if scene=='cave':
            if k=='skeleton':
                f['seen_skeleton']=True
                if not f.get('tree_used'):give('tree_key');f['tree_key']=True;say('Something shines in the centaur-like skeleton. You retrieve the Key of the Tree.')
                else:say('The skeleton lies silent.')
            elif k=='rope':say('An iron rod is bound tightly with old rope.' if not f.get('lion_rod') and not f.get('lion_used') else 'The cut rope hangs loose.')
            else:say('A symbol of a '+k+' is carved into the hardwood door. A matching object may open it.')
            return True
    if len(parts)==4 and parts[1]=='combine':
        a,b=parts[2:]
        if a==b or a not in items or b not in items:raise ValueError('Select two different items you possess.')
        if story421.puzzle(s,parts,scene,known,say,give,remove,clue,mark):return True
        if {a,b}=={'rectangle_half','triangle_half'}:
            remove(a);remove(b);give('serpent_key');say('The fragments click together. You have assembled the Key of the Serpent!')
        elif {a,b}=={'brass_disc','banner_rubbing'}:
            remove(a);remove(b);give('aligned_seal');say('The traced lines align with the grooves on the disc. A star-shaped seal emerges.')
        else:say('Those two objects do not fit together.')
        return True
    if len(parts)==4 and parts[1]=='use':
        item,target=parts[2:]
        if scene=='round_room' and (item,target)==('aligned_seal','plinth') and data(s).get('travellers_cache') and target in known:
            say('The hidden drawer is empty. The relic can be sold to Lisa or Ophelia.');return True
        if item not in items or target not in known:raise ValueError('Choose an item you possess and a discovered object.')
        if story421.puzzle(s,parts,scene,known,say,give,remove,clue,mark):return True
        if scene=='crossing' and (item,target)==('cloth','banner'):
            if not init().get('rubbing_found'):
                give('banner_rubbing');init()['rubbing_found']=True
                clue('banner','The roadside emblem is a star with a curved border.')
                say('You press the cloth against the raised emblem and trace its outline.');return True
            say('You have already recorded the emblem.');return True
        if scene=='round_room' and (item,target)==('aligned_seal','plinth'):
            if not init().get('travellers_cache'):
                init()['travellers_cache']=True;s['gil']+=150
                clue('cache','The travellers’ seal revealed a concealed cache beneath the statue.')
                say('The seal opens a concealed drawer: 150 gil. The spent seal is now a collectible relic; Lisa or Ophelia will pay 450 gil for it.');
                from .chapter_one import migrate
                migrate(s);return True
            say('The hidden drawer is empty.');return True
        if scene=='round_room' and (item,target)==('cloth','flag'):
            text='Dust removed. The flag bears the digits '+f['rectangle_code']+'.';clue('flag',text);say(text);return True
        if scene=='round_room' and (item,target)==('note','chandelier'):
            remove(item);f['burned_paper']=True;text='The note burns away, revealing a hidden message: the serpent wakes the statue. The arm leads down.';clue('burned_note',text);say(text);return True
        if scene=='round_room' and item=='serpent_key' and target=='door':move(s,'alley');say('The Key of the Serpent opens the door. You return to the alley.');return True
        if scene=='round_room' and item=='serpent_key' and target=='plinth':
            if not f.get('burned_paper'):say('The key fits, but the mechanism remains cold and motionless.');return True
            move(s,'basement');say('The key turns. The statue arm swings aside and a hidden hatch opens. You descend into darkness.');return True
        if scene=='snow_pass' and (item,target)==('knife','satchel'):
            if not init().get('winter_pendant_found'):
                init()['winter_pendant_found']=True;give('winter_pendant')
                clue('winter_traveller','A silver pendant was left by a traveller at the frozen bridge. The engraving shows the moon reflected in water.')
                say('The frozen strap parts. Inside is a winter pendant.');return True
            say('The satchel is already empty.');return True
        if scene=='forest_depths' and (item,target)==('winter_pendant','reflection'):
            if not init().get('winter_memory'):
                init()['winter_memory']=True;s['gil']+=150
                clue('winter_memory','The moonwell remembers travellers who carried news between the forest and castle. Its guardian was once a protector, not a conqueror.')
                say('The pendant catches the reflected moonlight. A lost traveller’s memory appears, and the well reveals 150 gil.');return True
            say('The memory has already been recorded.');return True
        if scene=='cave' and (item,target)==('knife','rope'):
            if not f.get('lion_used') and not f.get('lion_rod'):give('lion_rod');f['lion_rod']=True;say('The rope parts. You retrieve the Iron Rod of Lions.')
            else:say('The rope is already cut.')
            return True
        if scene=='cave' and (item,target) in (('tree_key','tree'),('lion_rod','lion')):
            remove(item);f[item]=False;f[target+'_used']=True;move(s,target+'_door');say('The lock yields and the door opens.');return True
        say('Nothing happens. That object does not seem to fit here.');return True
    raise ValueError('Unknown puzzle action.')
