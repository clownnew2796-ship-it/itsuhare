"""Isolated CP-003.7 simulations. No files written to data/."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations, product
import json
import random
from .engine import Board, DATA, RES, draft
from .experiment import Planner
from .template_trial import profile

STYLES = ('growth','fixed','dynamic')
VARIANTS = tuple(f'B0{i}' for i in range(7))


class Four(Board):
    conversion = 4


def pool(size,v):
    if size not in ('60','C2') or v not in VARIANTS:
        raise ValueError((size,v))
    cards = profile('C2') if size=='C2' else json.loads((DATA/'cards.json').read_text())
    for c in cards:
        if v=='B02' and c['role']=='fixed' and c['phase']=='late':
            c['fixed_vp'] -= 1
        if c['role']!='producer':
            continue
        if v=='B04' or (v=='B03' and c['phase']=='mid'):
            c['fixed_vp'] += 1
        if v=='B06' and c['phase']=='mid':
            r,n = next(iter(c['production'].items()))
            if n>=2:
                c['production'] = {r:n-1,RES[(RES.index(r)+1)%5]:1}
    return cards


def mode(style,b,t):
    if style!='dynamic':
        return style
    capacity = sum(b.output(r) for r in RES)
    ripe = any(c['fixed_vp'] or c['count_character'] for c,_ in b.pending.values())
    return 'fixed' if t>=3 or capacity>=7 or (ripe and capacity>=5) else 'growth'


class Exclusive(Planner):
    def branches(self,b,t,own,candidate):
        hand = own+(candidate,)
        best = []
        for join in (False,True):
            plans = []
            for n in range(min(len(own),4-int(join))+1):
                for group in combinations(own,n):
                    selected = group+(candidate,) if join else group
                    trial = b.preview_round(hand,[c['id'] for c in selected],self.target)
                    if t==4:
                        value = trial.score()
                    else:
                        value = sum(self.value(b,t,c)*sum(c['cost'].values())
                                    for c in trial.joined[len(b.joined):])
                        for c,needs in trial.pending.values():
                            paid = sum(c['cost'].values())-sum(needs.values())
                            value += .45*self.value(b,t,c)*paid
                        value += .25*trial.wild
                    plans.append((value,-len(trial.pending)))
            best.append(max(plans))
        return best

    def pick(self,b,turn,hand,own,opp):
        if len(hand)==1:
            return 0
        return max(range(len(hand)),key=lambda i:max(self.branches(b,turn,own,hand[i])))


def seat_data(b,counts,events):
    for _,needs in b.pending.values():
        for r,n in needs.items():
            counts[r+'_gap'] += n
    counts['vp'] = b.score()
    counts['converted'] = b.wasted//b.conversion
    assert counts['converted']==counts['wild']+b.wild
    for r in RES:
        assert counts[r+'_need']==sum(counts[r+k] for k in ('_paid','_wild','_gap'))
        assert counts[r+'_prod']+counts[r+'_scrap']==counts[r+'_paid']+counts[r+'_waste']
    for c in b.joined:
        row = events[c['id']]
        row['vp'] = c['fixed_vp']+len(b.joined)*c['count_character']
        row['cost'] = sum(c['cost'].values())
        if c['role']=='producer':
            for k in ('cost','out','used'):
                counts['producer_'+k] += row[k]
    assert sum(x['vp'] for x in events.values())==b.score()


def game(deck,v,styles):
    boards = [(Four if v=='B05' else Board)() for _ in styles]
    stats = [Counter(),Counter()]
    events = [defaultdict(Counter),defaultdict(Counter)]
    policy = Planner if v=='B00' else Exclusive
    for t in range(1,5):
        bots = [policy(mode(s,b,t)) for s,b in zip(styles,boards)]
        hands = draft(deck[14*t-14:14*t],[
            lambda h,a,o,i=i:bots[i].pick(boards[i],t,h,a,o) for i in range(2)])
        # No between-seat effects. Resolve each board in production order.
        for b,bot,hand,s,ev in zip(boards,bots,hands,stats,events):
            keep = bot.keep(b,t,hand)
            for c in hand:
                row = ev[c['id']]
                row['picked'] += 1
                if c['id'] in keep:
                    for r,n in c['cost'].items():
                        s[r+'_need'] += n
                else:
                    row['recycled'] += 1
                    s[c['recycle']+'_scrap'] += 1
            tokens = b.plan(hand,keep)
            old = len(b.joined)
            initial = {}
            for step,r in enumerate([None]+RES):
                if step==1:
                    initial = {k:b.output(k) for k in RES}
                sources = b.joined.copy()
                if r:
                    total = b.output(r)
                    s[r+'_prod'] += total
                    s['chain'] += total-initial[r]
                    tokens = [r]*total

                def track(board,resource):
                    choice = bot.target(board,resource)
                    if resource is None:
                        if choice:
                            s['wild'] += 1
                            s[choice[1]+'_wild'] += 1
                    elif choice:
                        s[resource+'_paid'] += 1
                    else:
                        s[resource+'_waste'] += 1
                        if r:
                            s['mismatch' if board.pending else 'idle'] += 1
                    return choice

                start,loss = len(b.joined),b.wasted
                b.allocate(tokens,track)
                if r and total:
                    used = total-(b.wasted-loss)
                    for c in sources:
                        n = c['production'].get(r,0)
                        ev[c['id']]['out'] += n
                        ev[c['id']]['used'] += n*used/total
                for c in b.joined[start:]:
                    ev[c['id']].update(joined=1,turn=t,step=step)
            s[f'R{t}'] = len(b.joined)-old
            s['fixed_mode'] += bot.style=='fixed'
    for b,s,ev in zip(boards,stats,events):
        seat_data(b,s,ev)
        s['success'] = int(s['R1']>0)
        assert len(ev)==28
    return stats,events


def batch(args):
    size,period,seed = args
    order = list(range(int(size) if size=='60' else 200))
    random.Random(seed).shuffle(order)
    rows = []
    for v in VARIANTS:
        cards = pool(size,v)
        deck = [cards[i] for i in order]
        for a,b in combinations(STYLES,2):
            for seat,styles in enumerate(((a,b),(b,a))):
                stats,events = game(deck,v,styles)
                for i,s in enumerate(stats):
                    margin = s['vp']-stats[1-i]['vp']
                    s.update(margin=margin,win=(1 if margin>0 else .5 if not margin else 0))
                    rows.append(((size,period,seed,v,styles[i],styles[1-i],i),s,events[i]))
    return rows


def jobs():
    for size,period in product(('60','C2'),('old','new')):
        start = 737000 if period=='new' else (36000 if size=='60' else 0)
        for seed in range(start,start+20):
            yield size,period,seed


if __name__=='__main__':
    import sys
    with ProcessPoolExecutor(2) as executor:
        for result in executor.map(batch,jobs()):
            print(json.dumps(result,separators=(',',':')),flush=True)
