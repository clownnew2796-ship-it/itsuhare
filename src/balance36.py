"""Read-only V0.2 evaluation. Run python3 -m src.balance36."""
from collections import Counter
from itertools import permutations
import csv
import json
import random
from .engine import DATA, RES, START, ROUNDS, RULES, play, winners
from .simulate import Bot
from .experiment import Planner

CONFIG = json.loads((DATA/'profiles/cp0036.json').read_text())
W = CONFIG['weights']
DOCS = DATA.parent/'docs'


def deck(profile):
    profiles = CONFIG['profiles']
    if profile not in ('base','mix'):
        raise ValueError('Unsupported trial')
    cards = json.loads((DATA/profiles['base']['cards']).read_text())
    slots = json.loads((DATA/'slots_v0.2.json').read_text())
    for c,s in zip(cards,slots,strict=True):
        for field in ('id','art_id','gender','phase','role','recycle','count_character'):
            if c[field] != s[field]:
                raise ValueError((c['id'],field))
        if c['production'].keys()!=s['production'].keys():
            raise ValueError(c['id'])
    if profile=='mix':
        for cid in profiles[profile]['hybrid_to_producer']:
            c = next(c for c in cards if c['id']==cid)
            if c['role']!='hybrid':
                raise ValueError(cid)
            c.update(role='producer',fixed_vp=0)
    return cards


def weighted(values):
    return round(sum(W[r]*n for r,n in values.items()),2)


def remaining(c,turn,step):
    # 0 = before production. Steps 1..5 already froze their output.
    return {r:n*(ROUNDS-turn+int(RES.index(r)+1>step)) for r,n in c['production'].items()}


def deficit(c,supply):
    return sum(max(0,n-supply.get(r,0)) for r,n in c['cost'].items())


def possible(hand):
    # One target, all other cards recycled. Match first, then convert surplus.
    supply = Counter(START)
    supply.update(c['recycle'] for c in hand)
    for c in hand:
        r = c['recycle']
        supply[r] -= 1
        missing = deficit(c,supply)
        spare = sum(supply.values())-sum(c['cost'].values())+missing
        supply[r] += 1
        if missing <= spare//RULES['surplus_per_wild']:
            return True
    return False


def evaluation(c):
    row = dict(id=c['id'],role=c['role'],cost=weighted(c['cost']),
               recycle=W[c['recycle']],starter_gap=deficit(c,START),
               fixed=c['fixed_vp'],multiplier=c['count_character'])
    for turn in range(1,ROUNDS+1):
        for step,key in enumerate(['plan']+RES):
            row[f'R{turn}_{key}'] = weighted(remaining(c,turn,step))
    return row


def match(cards,seed,styles,bot=Bot):
    order = cards.copy()
    random.Random(seed).shuffle(order)
    boards,h,_ = play(order,[bot(s) for s in styles])
    by_id = {c['id']:c for c in cards}
    won = winners(boards)
    for i,b in enumerate(boards):
        fixed = sum(c['fixed_vp'] for c in b.joined)
        mult = b.score()-fixed
        yield Counter(seats=1,win=1/len(won) if i in won else 0,
                      impossible=int(not possible([by_id[k] for k in h[0][i]['picks']])),
                      empty=int(h[0][i]['joined']==0),chain=sum(t[i]['chain'] for t in h),
                      joined=len(b.joined),fixed=fixed,mult=mult,
                      major=int(mult>fixed),both=int(sum(c['count_character'] for c in b.joined)==2),
                      **{r:sum(needs.get(r,0) for _,needs in b.pending.values()) for r in RES})


def report(profile,bot=Bot):
    cards = deck(profile)
    totals = {s:Counter() for s in CONFIG['styles']}
    for seed in range(CONFIG['seed_start'],CONFIG['seed_start']+CONFIG['seeds']):
        for styles in permutations(totals,2):
            for s,row in zip(styles,match(cards,seed,styles,bot)):
                totals[s].update(row)
    for s,t in [*totals.items(),('all',sum(totals.values(),Counter()))]:
        yield dict(profile=profile,ai=bot.__name__,style=s,seats=t['seats'],
                   **{k:round(t[k]/t['seats'],5) for k in totals['growth'] if k!='seats'})


def write(name,rows):
    with (DOCS/name).open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__=='__main__':
    write('evaluation60.csv',list(map(evaluation,deck('base'))))
    write('balance36.csv',[row for p in ('base','mix') for bot in (Bot,Planner) for row in report(p,bot)])
