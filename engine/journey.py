"""Spoiler-light Chapter I guidance derived solely from saved progress."""
def objective(s):
    f=s.get('story_flags',{}); d=s.get('puzzle_data',{}); items=d.get('items',[])
    from .story421 import objective as story_objective
    if (new:=story_objective(s)):return new
    if f.get('chapter_one_complete'): return 'Chapter I complete. Return to the Crossing to explore, train and prepare for the castle.'
    if f.get('forest_trial'): return 'Follow the castle road from the moonwell.'
    if f.get('snow_trial'):
        if f.get('rumor')!='Tall trees blooms in winter': return 'The frozen pass is safe. Seek the winter-tree legend from the women in Abreheim.'
        if not f.get('winter_gate'): return 'Follow the forest legend to the winter gate. Examine the standing stones.'
        return 'Explore the moonwell and face its guardian. The inscription may help you.'
    if f.get('snow_boots'): return 'Cross the southern snow. Explore the frozen bridge and its chest.'
    if f.get('iron_gloves'):
        if f.get('root_trial') and not f.get('lion_trial'): return 'The root rite is complete. Investigate the lion door in the hidden mountain chamber.'
        if f.get('lion_trial') and not f.get('root_trial'): return 'The Lion Sentinel has fallen. Return to the tree door and investigate its shrine.'
        if f.get('tree_used') or f.get('lion_used'): return 'Investigate both doors in the hidden mountain chamber. Their trials unlock the southern route.'
        return 'Climb the northern cliffs with the Iron Gloves. Examine the chamber beyond.'
    if s.get('scene') in ('basement','tic_tac_toe','basement_trap','basement_chest'): return 'Explore the basement. The mysterious woman’s challenge may earn the climbing equipment you need.'
    if f.get('burned_paper'): return 'The note revealed a hidden mechanism beneath the statue. Investigate the serpent-shaped recess.'
    if f.get('rectangle_opened') and f.get('triangle_opened'): return 'Examine the fragments and the statue. Search the clay hand for another clue.'
    if f.get('rectangle_code'): return 'The Round Room contains two locked boxes. Study the paintings and statue; keep the discovered clues in your journal.'
    if f.get('statue_hint'): return 'Speak to the woman facing the wall in the alley. She knows about the statue.'
    if f.get('slept_at_inn'): return 'Return to the library after your rest. Speak to the lady in white.'
    if f.get('rumor')=='rumor': return 'Follow the umbrella girl’s tip to the woman in a green hat. Rest at the inn to investigate the library.'
    return 'Explore Abreheim. Speak to its residents and rest at the inn when you can.'
