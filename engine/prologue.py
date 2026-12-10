"""The opening script from legacy new_hero_classes.py: intro, intro_2, story1."""
import random

PASSAGES = (
    'For decades humanity took more from the planet than it could give. Now rain falls in the deserts and snow buries the forests. Two travellers stand at the edge of a world they no longer recognise.', 
    'One carries a sword and a promise to protect the people left behind. The other searches for the truth beneath the old legends. Neither knows where the Portal of Time will lead, only that turning back will not save their home.', 
    'The portal opens. Beyond its light lie worlds whose histories are woven together. The first step belongs to you: will you enter with your mind or your heart?', 
)
CHAPTER_TEXT = 'You open your eyes......'
RING = 'the mark of the serpents'


def start_prologue(state):
    """Only called for brand-new saves. Never reset a v2.0 adventure."""
    state.update(chapter=0, phase='prologue', location='The Portal of Time', log=[])
    return state


def choose_destiny(state, choice, rng=None):
    if state['phase'] != 'prologue' or 'destiny' in state:
        raise ValueError('Destiny has already been chosen.')
    if choice not in ('mind', 'heart'):
        raise ValueError('Choose Mind or Heart.')
    rng = rng or random.Random()
    if choice == 'mind':
        amount = 200 if rng.randint(1, 2) == 1 else 500
        state['gil'] += amount * len(state['party'])
        reward = f'You receive {amount} gil each. +{amount * len(state["party"])} party gil.'
        outcome = 'gil'
    elif rng.randint(1, 5) <= 2:
        for hero in state['party']:
            hero['ring'] = RING
        reward = 'You each receive The Mark of the Serpents. The rings protect you from poison.'
        outcome = 'ring'
    else:
        for hero in state['party']:
            hero['poison_turns'] = 2
        reward = 'Bad luck, the evil from the words of times have poisoned you.'
        outcome = 'poison'
    state.update(destiny={'choice': choice, 'outcome': outcome, 'reward': reward}, phase='chapter_intro', chapter=1)
    state['log'].append(reward)


def enter_chapter(state):
    if state['phase'] != 'chapter_intro':
        raise ValueError('You are already beyond the portal.')
    state.update(phase='explore', location='The Crossing', chapter=1)
    state['log'].append('Beyond the portal of time, you arrive at the Crossing.')
