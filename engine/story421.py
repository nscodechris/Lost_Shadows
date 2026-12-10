"""Original Chapter I quest arc. New adventures use the alley route; old saves
retain their original route and may explore this arc without losing progress."""
SCENES={
 'mountain_refuge':('Northern Mountains · Surveyor’s refuge','mountain','mountains','A retired surveyor, Rowan, tends the embers of an abandoned watch station. His broken signal lantern lies beside his charts.'),
 'snow_shelter':('Southern Snow · Courier shelter','snow','snow','Asta, a courier stranded by the winter, watches the frozen river. A lost dispatch case hangs beyond the bridge railing.'),
 'forest_keeper':('Eastern Forest · Keeper’s glade','forest','forest','Ilyra guards a young tree whose water channel has split. The moonwell feeds this grove, but its water no longer reaches the roots.'),
 'castle_passage':('Abreheim · Old castle road','dark-alley','dark-alley','Beyond the opened arch, an ancient paved road leads beneath the mountain toward the castle. A familiar emblem is carved into every milestone.'),
}
ART={'mountain_refuge':'mountain-refuge','snow_shelter':'snow-shelter','forest_keeper':'forest-keeper','castle_passage':'castle-passage'}
ITEMS={
 'lantern_shell':('Signal lantern shell','An empty brass lantern with a missing glass lens.'),
 'lantern_lens':('Signal lens','A round amber lens that fits a brass lantern.'),
 'signal_lantern':('Repaired signal lantern','The restored lantern needs a flame from Rowan’s hearth.'),
 'lit_lantern':('Lit signal lantern','A warm signal light, proof that the old watch station is working again.'),
 'mountain_chart':('Surveyor’s chart','Rowan’s section of the old courier road. The torn edge suggests a larger map.'),
 'courier_rope':('Courier rope','A strong length of rope recovered from the shelter.'),
 'courier_hook':('Iron hook','A hook with an eye for a rope.'),
 'retrieval_line':('Hook and line','A sturdy rope tied to an iron hook. It can reach objects beyond the bridge.'),
 'dispatch_case':('Courier dispatch case','A sealed leather dispatch case bearing Asta’s mark.'),
 'snow_chart':('Courier’s chart','Asta’s section of the old road. It traces the underground river.'),
 'hollow_reed':('Hollow reed','A straight reed with an open centre, suitable for carrying water.'),
 'tree_resin':('Tree resin','Sticky natural resin, useful for sealing a joint.'),
 'channel_patch':('Sealed reed conduit','A hollow reed sealed with resin, shaped to bridge the cracked channel.'),
 'forest_chart':('Keeper’s chart','Ilyra’s chart marks the roots above the old road.'),
 'joined_chart':('Joined road chart','Two connected sections of the ancient road. One section is missing.'),
 'castle_chart':('Complete courier chart','Three charts form the old road and show a hidden entrance in Abreheim’s misty alley.'),
}
OBJECTS={
 'mountain_refuge':{'rowan':'Rowan the surveyor','lantern_box':'Broken lantern','lens_shelf':'Lens on shelf','refuge_hearth':'Glowing hearth'},
 'snow_shelter':{'asta':'Asta the courier','rope_rack':'Rope rack','hook_crate':'Iron hook'},
 'snow_pass':{'dispatch_ledge':'Lost dispatch case'},
 'tree_door':{'root_panel':'Surveyor’s root relief'},
 'forest_gate':{'gate_socket':'Crescent-shaped gate socket'},
 'forest_keeper':{'ilyra':'Ilyra the keeper','reed_bank':'Reeds by the stream','resin_bark':'Resin on bark','broken_channel':'Cracked water channel'},
 'dark_alley':{'road_arch':'Sealed courier arch'},
}
POINTS={
 'mountain_refuge':[('rowan',56,39),('lantern_box',20,49),('lens_shelf',77,34),('refuge_hearth',86,53)],
 'snow_shelter':[('asta',51,38),('rope_rack',19,43),('hook_crate',79,51)],
 'snow_pass':[('dispatch_ledge',72,39)],
 'tree_door':[('root_panel',50,34)],
 'forest_gate':[('gate_socket',50,34)],
 'forest_keeper':[('ilyra',54,32),('reed_bank',18,54),('resin_bark',83,35),('broken_channel',50,56)],
 'dark_alley':[('road_arch',63,44)],
}
NPCS={'mountain_refuge':'rowan','snow_shelter':'asta','forest_keeper':'ilyra'}
TOPICS={
 'umbrella':[
 ('name','Ask her name','“Mira. My mother used to carry letters to the castle. I keep her umbrella because it reminds me of the road she walked.”'),
 ('winter','Ask about the winter','“The snow arrived before its season. The old couriers stopped returning. Look for their signs if you travel north.”')],
 'reception':[
 ('town','Ask about Abreheim','Michelle: “We were a stopping place for couriers. The castle paid for the bridges and the library. Then the road went silent.”'),
 ('couriers','Ask about the old road','Michelle: “Rowan surveyed it. He still keeps a refuge in the northern mountains. Please tell him the inn remembers him.”')],
 'green_hat':[('legend','Ask where the legend came from','“The forest keeps what winter cannot destroy. The words are a promise, not merely a password.”')],
 'wall':[('statue','Ask about the statue','“The guardian was built to keep the courier archives safe. Its clay hand was made to hide a message.”')],
 'library':[('history','Read about the couriers','The folio describes three keepers who surveyed the road: a surveyor, a courier and a forest guardian. Each held a different section of the route.')],
 'alley':[('women','Ask about the missing couriers','One woman lowers her voice. “The old arch leads toward the castle, but no one can read the complete route anymore.”')],
 'item_shop':[('supplies','Ask Lisa about supplies','Lisa: “A potion is cheap enough for the road. Ether is harder to make. Keep some money for the inn and do not spend it all on a single weapon.”')],
 'weapon_shop':[('equipment','Ask Ophelia about equipment','Ophelia: “A better blade is useful, but a second materia slot may be worth more. Rare armour takes time and money to forge.”')],
 'materia_shop':[('magic','Ask Mystica about magic','Mystica: “Spells become stronger through practice. The most powerful rank is not always the best choice; remember how much energy it costs.”')],
 'mountain_refuge':[
 ('past','Ask Rowan about his past','Rowan: “I measured the old road before the winter. I stayed when my daughter left with the last courier. I still light the beacon for her.”'),
 ('lantern','Ask how to help','Rowan: “The lantern’s lens fell onto the shelf when the wind broke its frame. If the light returns, I can trust the old signal again.”'),
 ('road','Ask about the castle road','Rowan: “I have one part of the survey. Asta carried the next. Find her shelter beyond the southern drifts.”')],
 'snow_shelter':[
 ('past','Ask Asta about her journey','Asta: “My last dispatch never reached the castle. The ice took my bridge and my courage, not my promise to deliver it.”'),
 ('case','Ask about the lost dispatch','Asta: “My case caught on a ledge across the bridge. A rope alone slips; something that catches the strap could bring it back.”'),
 ('forest','Ask about the forest','Asta: “The keeper beyond the winter gate knows where the buried road passes under the roots. She will need proof that we still care for the living world.”')],
 'forest_keeper':[
 ('past','Ask Ilyra about the guardian','Ilyra: “It was once a protector of travellers. The silence of the road turned its watch into fear. I tend the last young tree it planted.”'),
 ('water','Ask about the dry channel','Ilyra: “The water leaks through a broken joint. Something hollow could carry it, if the seams were sealed.”'),
 ('road','Ask about the third chart','Ilyra: “The three charts were separated so that no one could open the route alone. When the tree drinks again, I will share mine.”')],
 'crossing':[('emblem','Examine the courier emblem','The star woven into the banner resembles the pattern around the Portal of Time. Someone in this world knew about the crossing long before your arrival.')],
 'mountains':[('watch','Study the watch station','A lantern on the distant ridge burns low. Its light once told travellers that the mountain road was safe.')],
 'cave':[('builders','Study the chamber’s history','The tree and lion doors represent two duties of the old couriers: preserving life and protecting those who travelled the road.')],
 'snow_pass':[('river','Study the frozen river','Beneath the ice you can see an old milestone. The winter buried a road that once continued underground toward the castle.')],
 'forest_depths':[('guardian','Consider the guardian’s purpose','The old guardian was entrusted with protecting a route, not a treasure. Its anger grew as the couriers vanished.')],
 'castle_passage':[('history','Read the milestones','The names of the couriers are etched into the stone. Rowan’s daughter is named among the last group to enter the castle. A star beside her name matches the emblem of the Portal of Time.')],
 'castle_approach':[('emblem','Examine the castle emblem','The same star appears above the castle gate and on the Portal of Time. Someone built both paths for the same purpose. Why has the road fallen silent? The answer lies beyond these walls.')],
}
def data(s):
 return s.setdefault('puzzle_data',{'items':[],'seen':{},'clues':{}})
def flags(s):return s.get('story_flags',{})
def route_required(s):return s.get('chapter_route')==421 and not flags(s).get('chapter_one_complete')
def physical_trial(s,scene):return route_required(s) and scene in ('tree_door','forest_gate')
def extras(s,scene):
 f=flags(s); out=[]
 for key,label,_ in TOPICS.get(scene,[]):out.append(('story:talk:'+key,label))
 if scene=='mountains' and f.get('iron_gloves'):out.append(('story:visit:mountain_refuge','Visit the surveyor’s refuge'))
 if scene=='snow_pass':out.append(('story:visit:snow_shelter','Visit the courier shelter'))
 if scene=='forest_depths':out.append(('story:visit:forest_keeper','Visit the keeper’s glade'))
 if scene=='dark_alley' and f.get('courier_arch_open'):out.append(('story:visit:castle_passage','Enter the old castle road'))
 if scene=='forest_depths' and f.get('forest_trial'):out.append(('crossing','Return to the Crossing'))
 if scene=='castle_approach' and f.get('courier_arch_open'):out.append(('story:visit:castle_passage','Return to the old castle road'))
 return out
def options(s,scene):
 return {
 'mountain_refuge':[('story:visit:mountains','Return to the mountain path'),('crossing','Return to the Crossing')],
 'snow_shelter':[('story:visit:snow_pass','Return to the frozen bridge'),('crossing','Return to the Crossing')],
 'forest_keeper':[('story:visit:forest_depths','Return to the moonwell'),('crossing','Return to the Crossing')],
 'castle_passage':[('story:visit:castle_approach','Follow the road to the castle'),('story:visit:dark_alley','Return to the alley')],
 }.get(scene)
def objective(s):
 f=flags(s);d=s.get('puzzle_data',{});bag=d.get('items',[])
 if not route_required(s):return None
 if f.get('iron_gloves') and not d.get('mountain_chart_earned'):return 'Visit Rowan’s refuge on the northern mountain path. Restore his beacon to learn the root shrine’s history.'
 if f.get('forest_trial'):
  if f.get('courier_arch_open'):return 'Return to the misty alley and follow the old courier road to the castle.'
  if not d.get('mountain_chart_earned'):return 'Find Rowan at the northern refuge. Help restore his signal lantern.'
  if not d.get('snow_chart_earned'):return 'Find Asta at the frozen bridge shelter and recover her lost dispatch.'
  if not d.get('forest_chart_earned'):return 'Visit Ilyra near the moonwell. Help restore the water channel.'
  return 'The three couriers shared their charts. Examine and join them, then revisit the faded arch in the dark alley.'
 if f.get('snow_boots') and not d.get('mountain_chart_earned'):return 'Before leaving the mountains, visit Rowan’s refuge and learn about the old courier road.'
 if f.get('snow_trial') and not d.get('snow_chart_earned'):return 'Visit the courier shelter by the frozen bridge; Asta has lost something important.'
 if f.get('snow_trial') and f.get('rumor')!='Tall trees blooms in winter':return 'Ask the women in Abreheim about the winter-tree legend before entering the forest.'
 if f.get('snow_trial') and not f.get('winter_gate'):return 'Search the frozen satchel beside the bridge. A crescent-shaped object may fit the winter gate.'
 return None
def handle(s,action,scene,move,log):
 if not action.startswith('story:'):return False
 if s['phase'] not in ('town','explore') or action not in dict(extras(s,scene)+(options(s,scene) or [])):
  raise ValueError('That story action is not available here.')
 def say(t):s['dialogue']=t;log(s,t)
 if action.startswith('story:talk:'):
  key=action.split(':')[-1];_,label,text=next(t for t in TOPICS[scene] if t[0]==key)
  d=data(s)
  if scene=='snow_shelter' and key=='case' and 'knife' not in d['items']:
   d['items'].append('knife');text+=' “Take my spare utility knife, too. The frozen straps can be cut.”'
  if scene=='mountain_refuge' and d.get('mountain_chart_earned') and key=='lantern':text='Rowan: “The light has returned. You have done more than repair a lantern; you have given me a reason to watch the road again.”'
  if scene=='snow_shelter' and d.get('snow_chart_earned') and key=='case':text='Asta: “Now that my dispatch is safe, I can return when the road opens. I had begun to think nobody remembered us.”'
  if scene=='forest_keeper' and d.get('forest_chart_earned') and key=='water':text='Ilyra: “The roots drink again. The guardian has forgotten what it means to care for something. Perhaps the road will teach it.”'
  d['clues']['story_'+scene+'_'+key]=text;say(text);return True
 dest=action.split(':')[-1]
 if dest=='castle_approach':
  f=s.setdefault('story_flags',{})
  if not all(f.get(k) for k in ('root_trial','lion_trial','snow_trial','forest_trial','courier_arch_open')):raise ValueError('The old road is not yet safe.')
  move(s,dest)
  if not f.get('chapter_one_complete'):
   f['chapter_one_complete']=True
   say('The couriers’ road opens onto the castle. The people you helped made this journey possible. Chapter I complete — the castle awaits.')
  return True
 if dest in NPCS and not flags(s).get('chapter_one_complete'):
  # Existing players choose the new arc by visiting a story character.
  s['chapter_route']=421
 move(s,dest);say(SCENES[dest][3] if dest in SCENES else 'You return to the familiar path.');return True

PICKUPS={
 ('mountain_refuge','lantern_box'):'lantern_shell',('mountain_refuge','lens_shelf'):'lantern_lens',
 ('snow_shelter','rope_rack'):'courier_rope',('snow_shelter','hook_crate'):'courier_hook',
 ('forest_keeper','reed_bank'):'hollow_reed',('forest_keeper','resin_bark'):'tree_resin',
}
COMBINES={
 frozenset(('lantern_shell','lantern_lens')):'signal_lantern',
 frozenset(('courier_rope','courier_hook')):'retrieval_line',
 frozenset(('hollow_reed','tree_resin')):'channel_patch',
 frozenset(('mountain_chart','snow_chart')):'joined_chart',
 frozenset(('joined_chart','forest_chart')):'castle_chart',
}
def puzzle(s,parts,scene,known,say,give,remove,clue,mark):
 """Called only after the common puzzle phase / ownership validation."""
 d=data(s);f=flags(s)
 if len(parts)==3 and parts[1]=='inspect' and parts[2] in OBJECTS.get(scene,{}):
  k=parts[2];mark(k); item=PICKUPS.get((scene,k))
  if item:
   if not d.get('found_'+item):
    d['found_'+item]=True;give(item);say('You recover '+ITEMS[item][0].lower()+'. '+ITEMS[item][1])
   else:say('You have already collected the useful object here.')
  else:
   descriptions={'rowan':'Rowan looks at the unlit beacon. Ask him about his past or the lantern.',
   'refuge_hearth':'Embers glow beneath the ash; a lantern could be lit here.',
   'asta':'Asta watches the bridge. Ask her about the lost case.',
   'dispatch_ledge':'A leather case hangs from a narrow ledge beyond the rail. Its strap is out of reach.',
   'ilyra':'Ilyra kneels beside a wilting tree. Ask her about the water.',
   'broken_channel':'The wooden channel has a gap. Water spills away before reaching the young tree.',
   'road_arch':'Three sections of a courier map would reveal the hidden entrance.',
   'root_panel':'The roots on the relief surround three survey marks. Rowan’s chart may show how the paths connect.',
   'gate_socket':'A crescent-shaped socket has no keyhole. Something silver with a matching engraving might fit.'}
   say(descriptions[k])
  return True
 if len(parts)==4 and parts[1]=='combine':
  a,b=parts[2:];result=COMBINES.get(frozenset((a,b)))
  if result:
   remove(a);remove(b);give(result);say('The pieces fit together. You create '+ITEMS[result][0]+'. '+ITEMS[result][1]);return True
 if len(parts)==4 and parts[1]=='use':
  item,target=parts[2:]; pair=(scene,item,target)
  if pair==('mountain_refuge','signal_lantern','refuge_hearth'):
   remove(item);give('lit_lantern');say('The lantern catches a flame. The old beacon shines again.');return True
  if pair==('mountain_refuge','lit_lantern','rowan'):
   if not d.get('mountain_chart_earned'):
    d['mountain_chart_earned']=True;remove(item);give('mountain_chart');clue('courier_mountain','Rowan’s chart marks the mountain watch and names Asta as the next courier.');say('Rowan: “You brought the light back. Take my chart, and tell Asta the beacon is burning.”')
   else:say('Rowan has already entrusted his chart to you.')
   return True
  if pair==('snow_pass','retrieval_line','dispatch_ledge'):
   if not d.get('dispatch_recovered'):
    d['dispatch_recovered']=True;remove(item);give('dispatch_case');say('The hook catches the strap. You pull the dispatch case up to the bridge.')
   else:say('The ledge is empty.')
   return True
  if pair==('snow_shelter','dispatch_case','asta'):
   if not d.get('snow_chart_earned'):
    d['snow_chart_earned']=True;remove(item);give('snow_chart');clue('courier_snow','Asta’s dispatch names Ilyra, keeper of the forest waterway.');say('Asta: “My letters are safe! Take my chart. Tell Ilyra the couriers have not forgotten her.”')
   else:say('Asta has already given you the chart.')
   return True
  if pair==('forest_keeper','channel_patch','broken_channel'):
   if not d.get('forest_chart_earned'):
    d['forest_chart_earned']=True;remove(item);give('forest_chart');clue('courier_forest','Ilyra’s chart completes the old courier road. Its entrance lies in Abreheim’s dark alley.');say('Water reaches the roots. Ilyra: “The guardian planted this tree. Thank you. Here is the last chart.”')
   else:say('The water flows steadily.')
   return True
  if scene=='tree_door' and target=='root_panel' and item in ('mountain_chart','joined_chart','castle_chart'):
   if not f.get('root_trial'):
    if 'root_panel' not in d.get('seen',{}).get(scene,[]):say('Examine the relief before comparing the chart.');return True
    s.setdefault('story_flags',{})['root_trial']=True;f.pop('tree_door_sequence',None)
    clue('courier_root','Rowan’s survey marks reveal where the roots meet the old southern road.')
    from .chapter_one import boots
    boots(s,lambda state,text: say(text))
    say('The survey marks align with the relief. The root shrine awakens.')
   else:say('The root shrine is already awake.')
   return True
  if pair==('forest_gate','winter_pendant','gate_socket'):
   if not f.get('snow_trial') or not d.get('snow_chart_earned'):say('The pendant fits, but Asta’s dispatch must be recovered before the gate recognizes the courier route.');return True
   if not f.get('winter_gate'):
    if 'gate_socket' not in d.get('seen',{}).get(scene,[]):say('Examine the socket first.');return True
    s.setdefault('story_flags',{})['winter_gate']=True;f.pop('forest_gate_sequence',None)
    clue('courier_gate','The winter pendant awakens the living gate. The guardian waits beyond it.')
    say('The pendant shines against the ancient socket. The living gate opens.')
   else:say('The living gate is already open.')
   return True
  if pair==('dark_alley','castle_chart','road_arch'):
   if not all(f.get(k) for k in ('root_trial','lion_trial','snow_trial','forest_trial')):
    say('The chart identifies the arch, but the road is still unsafe. Complete the regional trials first.');return True
   if not f.get('courier_arch_open'):
    s.setdefault('story_flags',{})['courier_arch_open']=True;clue('courier_arch','The old road has opened. Enter it from the dark alley.');say('The chart reveals the recessed catch. The ancient arch opens onto the old castle road.')
   else:say('The old road is already open.')
   return True
 return False
