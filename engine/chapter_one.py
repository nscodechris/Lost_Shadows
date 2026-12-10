"""Chapter I continuation. Original combat calculations remain in rules.py."""
from .story421 import route_required, physical_trial
SCENES={
 'tree_door':('Mountain · Root shrine','mountain','cave','Three ancient carvings surround a root-covered altar.'),
 'lion_door':('Mountain · Lion sanctuary','mountain','cave','An iron guardian watches the sanctuary.'),
 'snow_pass':('Southern Snow · Frozen bridge','snow','snow','Snow Boots keep you above the drifts. A frozen bridge leads to a sealed woodland route.'),
 'forest_gate':('Eastern Forest · Winter gate','forest','forest','Three stones stand beside the living arch. Their symbols tell a story.'),
 'forest_depths':('Eastern Forest · Moonwell','forest','forest','The trees open around a silent moonwell. A guardian sleeps beside the path.'),
 'castle_approach':('The Castle · Outer gate','forest','forest','Beyond the trees, the castle rises above the valley. The road continues in Chapter II.'),
}
BOSSES={
 'lion_door':('Lion Sentinel','Giant','lion-sentinel',2.4,2),
 'snow_pass':('Frost Wyrm','Dragon','frost-wyrm',3.0,3),
 'forest_depths':('Heartwood Guardian','Giant','heartwood-guardian',3.6,4),
}
SEQUENCES={'tree_door':('root','rain','leaf'),'forest_gate':('snow','tree','star'),
           'snow_pass':('lantern','bridge','chest'),'forest_depths':('moon','water','star')}
CLUES={'tree_door':'Below the earth I sleep. From heaven I drink. Above the earth I greet the sun.',
        'forest_gate':'Winter shelters the seed; the tree rises, then reaches the heavens.',
        'snow_pass':'A light guides the traveller across the river to the prize.',
        'forest_depths':'The moon kisses the water; only then do the stars answer.'}
RELIC='travellers_relic'
RELIC_PRICE=450

def flags(s): return s.get('story_flags',{})

def migrate(s):
    # Old cache awards remain paid. The spent seal becomes an ordinary trade relic.
    d=s.get('puzzle_data',{})
    if d.get('travellers_cache') and 'aligned_seal' in d.get('items',[]):
        d['items'].remove('aligned_seal')
        if not d.get('relic_issued'):
            inv=s.setdefault('inventory',{});inv[RELIC]=inv.get(RELIC,0)+1
            d['relic_issued']=True
    return s

def options(s,scene):
    f=flags(s)
    if scene=='tree_door':
        return ([('chapter1:inspect','Read the root shrine')]+[('chapter1:rune:'+k,k.title()) for k in ('leaf','root','rain')] if not f.get('root_trial') and not physical_trial(s,scene) else [])+[('chapter1:cave','Return to the chamber'),('crossing','Return to the Crossing')]
    if scene=='lion_door':
        return ([] if f.get('lion_trial') else [('chapter1:boss','Challenge the Lion Sentinel')])+[('chapter1:cave','Return to the chamber'),('crossing','Return to the Crossing')]
    if scene=='snow_pass':
        return ([('chapter1:inspect','Read the frozen chest engraving')]+[('chapter1:rune:'+k,k.title()) for k in ('chest','lantern','bridge')] if not f.get('snow_cache') else [])+([] if f.get('snow_trial') else [('chapter1:boss','Cross the bridge · Frost Wyrm')])+[('crossing','Return to the Crossing')]
    if scene=='forest_gate':
        if physical_trial(s,scene) and not f.get('winter_gate'):return [('chapter1:forest','Return to the forest entrance')]
        return ([('chapter1:inspect','Read the winter stones')]+[('chapter1:rune:'+k,k.title()) for k in ('star','snow','tree')] if not f.get('winter_gate') else [('chapter1:depths','Enter the enchanted forest')])+[('chapter1:forest','Return to the forest entrance')]
    if scene=='forest_depths':
        return ([('chapter1:inspect','Read the moonwell inscription')]+[('chapter1:rune:'+k,k.title()) for k in ('star','moon','water')] if not f.get('moonwell') else [])+([] if f.get('forest_trial') else [('chapter1:boss','Challenge the Heartwood Guardian')])+([('chapter1:castle','Follow the castle road')] if f.get('forest_trial') and not route_required(s) else [])+[('chapter1:gate','Return to the winter gate')]
    if scene=='castle_approach':return ([('chapter1:finish','Continue your adventure')] if f.get('chapter_one_complete') and not f.get('ending_seen') else [])+[('chapter1:depths','Return to the moonwell'),('crossing','Return to the Crossing')]
    return None

def extras(s,scene):
    f=flags(s)
    result=[]
    if scene in ('inn','crossing','mountains','snow','forest','castle_approach'):
        result.append(('chapter1:talk:party','Talk with your companion'))
    if scene=='cave':
        result+=([('chapter1:tree','Re-enter Tree door')] if f.get('tree_used') else [])+([('chapter1:lion','Re-enter Lion door')] if f.get('lion_used') else [])
    if scene=='mountains' and f.get('iron_gloves') and (f.get('tree_used') or f.get('lion_used')):
        result.append(('chapter1:cave','Return to hidden chamber'))
    if scene=='snow' and f.get('snow_boots'):result.append(('chapter1:snow','Walk onto the frozen pass'))
    if scene=='forest' and f.get('snow_trial') and f.get('rumor')=='Tall trees blooms in winter':
        result.append(('chapter1:gate','Approach the winter gate'))
    if scene in ('item_shop','weapon_shop') and s.get('inventory',{}).get(RELIC,0):
        result.append(('chapter1:sell_relic','Sell travellers’ relic · 450 gil'))
    if scene=='crossing' and s.get('inventory',{}).get('tent',0):result.append(('chapter1:camp','Set up a tent · rest party'))
    if scene=='round_room' and s.get('puzzle_version')==2 and not s.get('legacy_round_puzzle'):
        result.append(('chapter1:ward','Challenge the restless shadows'))
    return result

def boots(s,log):
    f=flags(s)
    if f.get('root_trial') and f.get('lion_trial') and not f.get('snow_boots'):
        f['snow_boots']=True
        s.setdefault('inventory',{})['snow_boots']=1
        log(s,'The root shrine and lion sanctuary release the Snow Boots. You can now cross the southern drifts.')

def handle(s,action,scene,c,rng,battle,move,log):
    f=s.get('story_flags',{})
    if action=='resume' and scene in BOSSES and s['phase'] in ('victory','escaped'):
        if s['phase']=='victory' and s.get('chapter1_boss')==scene:
            f[{'lion_door':'lion_trial','snow_pass':'snow_trial','forest_depths':'forest_trial'}[scene]]=True
            log(s,{'lion_door':'The Lion Sentinel yields.','snow_pass':'The Frost Wyrm falls; the winter route to the forest awakens.','forest_depths':'The Heartwood Guardian yields. The castle road is open.'}[scene])
            boots(s,log)
        s.pop('chapter1_boss',None);move(s,scene);s['enemy']=None;s.pop('enemies',None);return True
    if not action.startswith('chapter1:'):return False
    if s['phase'] not in ('town','explore') or action not in dict((options(s,scene) or [])+extras(s,scene)):
        raise ValueError('That chapter action is not available here.')
    f=s.setdefault('story_flags',{})
    def say(text):s['dialogue']=text;log(s,text)
    if action=='chapter1:talk:party':
        a,b=[h['name'] for h in s['party']]
        lines={
            'inn':f'{a}: I used to know what home meant. Now even the weather is a stranger. {b}: We can still make a place feel like home, one kindness at a time.',
            'crossing':f'{a}: Four roads and no sign of our own world. {b}: The castle is a landmark, not an answer. Let us listen to the people here first.',
            'mountains':f'{b}: The old stones look as though someone built them to survive centuries. {a}: Then we should learn from them, not fight every shadow.',
            'snow':f'{a}: Snow in a place that should be green. Just like home. {b}: Perhaps the old stories explain how winter came here.',
            'forest':f'{b}: Listen. The trees sound almost like voices. {a}: We should remember the legend from Abreheim before going deeper.',
            'castle_approach':f'{a}: We crossed the portal to save our home, and found another world in need. {b}: Whatever lies beyond those walls, we will face it together.',
        }
        say(lines[scene]);return True
    if action=='chapter1:camp':
        if not any(h['hp']>0 for h in s['party']):raise ValueError('Recover at the inn first.')
        if all(h['hp']==h['max_hp'] and h['mp']==h['max_mp'] and not h.get('poison_turns') and not h.get('paralyzed') for h in s['party']):raise ValueError('Your party is already rested.')
        s['inventory']['tent']-=1
        for h in s['party']:
            if h['hp']>0:h.update(hp=h['max_hp'],mp=h['max_mp'],poison_turns=0,paralyzed=False)
        say('You camp at the Crossing. The living party is restored.');return True
    if action=='chapter1:ward':
        say('The shadows gather around the iron guardian. You stand ready to fight.');battle(s,c,rng);return True
    if action=='chapter1:finish':
        f['ending_seen']=True;say('Your adventure continues. You can train, explore and return to the castle whenever you wish.');return True
    if action=='chapter1:sell_relic':
        s['inventory'][RELIC]-=1;s['gil']+=RELIC_PRICE;say('The merchant pays 450 gil for the travellers’ relic.');return True
    if action=='chapter1:inspect':
        d=s.setdefault('puzzle_data',{'items':[],'seen':{},'clues':{}})
        d['clues'][scene]=CLUES[scene];say(CLUES[scene]);return True
    if action.startswith('chapter1:rune:'):
        seq=SEQUENCES[scene];key=scene+'_sequence';progress=f.get(key,0)
        if action.rsplit(':',1)[1]!=seq[progress]:
            f[key]=0;say('The carvings fade. The sequence resets; you can try again.');return True
        progress+=1;f[key]=progress
        if progress==len(seq):
            f.pop(key,None)
            if scene=='snow_pass':
                f['snow_cache']=True;s['inventory']['ether']=s['inventory'].get('ether',0)+2;say('The frozen chest opens. Inside are two ethers.')
            elif scene=='forest_depths':
                f['moonwell']=True
                for h in s['party']:
                    if h['hp']>0:h.update(hp=h['max_hp'],mp=h['max_mp'])
                say('The moonwell restores the living party. Its light fades.')
            else:
                f['root_trial' if scene=='tree_door' else 'winter_gate']=True
                say('The root shrine accepts the ancient rite. Its carving shows travellers crossing the snow.' if scene=='tree_door' else 'The winter stones recognize the old legend. The living arch opens a road to the castle.');boots(s,log)
        else:say(f'A carving glows. {progress} of {len(seq)} symbols awakened.')
        return True
    if action=='chapter1:boss':
        from .rules import start_battle
        start_battle(s,c,rng,boss=BOSSES[scene])
        s['chapter1_boss']=scene
        return True
    routes={'cave':'cave','tree':'tree_door','lion':'lion_door','snow':'snow_pass','gate':'forest_gate','forest':'forest','depths':'forest_depths','castle':'castle_approach'}
    dest=routes[action.split(':')[1]];move(s,dest)
    if dest=='castle_approach':
        if not f.get('chapter_one_complete'):
            f['chapter_one_complete']=True
            say('Chapter I complete — The castle awaits. The two travellers realize the portal brought them to a land with a history intertwined with their own. Chapter II begins at the castle, in a future release.')
    return True
