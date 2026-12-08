"""Server-authoritative, first-to-three tic-tac-toe. The original opponent is adapted to a beatable AI."""
LINES=((0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6))
def winner(b):
    return next((b[a] for a,c,d in LINES if b[a] and b[a]==b[c]==b[d]),None)
def computer(b,rng,assist=False):
    free=[i for i,v in enumerate(b) if not v]
    for mark in ('O','X'):
        for i in free:
            trial=b.copy();trial[i]=mark
            if winner(trial)==mark:
                if mark=='X' and len(free)>1 and (assist or rng.randint(0,9)<5):
                    # A human-style missed block. Never ignore an immediate own win.
                    safe=[j for j in free if j!=i]
                    if safe:return rng.choice(safe)
                return i
    return rng.choice(free)
def start():return {'board':['']*9,'wins':0,'losses':0,'round':1,'result':'','finished':False}
def move(g,i,rng):
    if g['finished'] or g['result'] or not 0<=i<9 or g['board'][i]:raise ValueError('Choose an empty square in an active round.')
    b=g['board'];b[i]='X'
    if not winner(b) and '' in b:b[computer(b,rng,assist=(g['round']-1-g['wins']>=2))]='O'
    w=winner(b)
    if w or '' not in b:
        g['result']={'X':'You win the round','O':'Your rival wins the round',None:'Draw'}[w]
        g['wins']+=int(w=='X');g['losses']+=int(w=='O');g['finished']=max(g['wins'],g['losses'])>=3
    return g
