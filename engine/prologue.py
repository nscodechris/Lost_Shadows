"""The opening script from legacy new_hero_classes.py: intro, intro_2, story1."""
import random

PASSAGES = (
    'After many decades of miss using the planet.\nOur planet has now become hard to live on\nThe wind is uneven, the rain falls like waterfalls in the desserts\nand snow are covering the rain forest.',
    'There is one way to stop this madness\nbut it will take a lot of courage to do it.\nHopefully you two can give the planet\nthe humanity\na new place to live on......',
    'Cause you have been chosen!!\nStanding in front of the portal of time\nthe portal that will lead you to the worlds of times\nand will be able to change the destiny of our planet!!\nWill you enter with your mind or heart?',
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
