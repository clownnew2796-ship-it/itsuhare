"""Independent C2 one-factor trials and production accounting."""
import csv
import json
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from .engine import Board, DATA, RES, draft
from .experiment import Planner
from .template_trial import profile

ATTR = json.loads((DATA/'candidate_attributes.json').read_text())
VARIANTS = ('base','discount_vp','split','reward','attribute')


def scenario(variant):
    cards = profile('C2')
    for c in cards:
        if variant=='discount_vp' and c['role']=='fixed':
            c['fixed_vp'] = max(1,c['fixed_vp']-2)
        if variant=='reward' and c['role']=='producer':
            c['fixed_vp'] = 1
        if variant=='split' and sum(c['production'].values()) >= 2:
            r,n = next(iter(c['production'].items()))
            c['production'] = {r:n-1, RES[(RES.index(r)+1)%5]:1}
        if variant=='attribute':
            c['attr'] = ATTR[c['id']]
            if c['count_character']:
                c['ref'] = c['attr']
                c['count_character'] = 0
    return cards


class TrialBoard(Board):
    def score(self):
        counts = Counter(c.get('attr') for c in self.joined)
        return super().score()+sum(3*counts[c['ref']] for c in self.joined if 'ref' in c)


class TrialBot(Planner):
    def value(self,b,turn,c):
        if 'ref' in c:
            count = 1+sum(x['attr']==c['ref'] for x in b.joined)
            c = dict(c,fixed_vp=3*(count+.4*(4-turn)))
        return super().value(b,turn,c)


def game(deck,seat):
    bots = [TrialBot('fixed'),TrialBot('fixed')]
    bots[seat] = TrialBot('growth')
    boards = [TrialBoard(),TrialBoard()]
    stats = [Counter(),Counter()]
    for turn in range(1,5):
        picks = draft(deck[(turn-1)*14:turn*14], [
            lambda h,a,o,i=i: bots[i].pick(boards[i],turn,h,a,o) for i in range(2)])
        for b,bot,hand,s in zip(boards,bots,picks,stats):
            old = b.wasted
            tokens = b.plan(hand,bot.keep(b,turn,hand))
            b.allocate(tokens,bot.target)
            s['recycle_waste'] += b.wasted-old
        def track(i):
            def target(b,r):
                chosen = bots[i].target(b,r)
                if r is not None and chosen is None:
                    stats[i]['mismatch' if b.pending else 'empty'] += 1
                    stats[i]['lost_'+r] += 1
                return chosen
            return target
        # Production is frozen for both seats at each step. Track actual eligibility.
        for r in RES:
            amounts = [b.output(r) for b in boards]
            for i,(b,s,total) in enumerate(zip(boards,stats,amounts)):
                source = sum(c['production'].get(r,0) for c in b.joined if c['role']=='producer')
                old = b.wasted
                b.allocate([r]*total,track(i))
                used = total-(b.wasted-old)
                s['produced'] += total
                s['used'] += used
                s['producer_output'] += source
                s['producer_used'] += source*used/total if total else 0
    for b,s in zip(boards,stats):
        s['score'] = b.score()
        s['wild_used'] = b.wasted//5-b.wild
        for role in ('producer','fixed','hybrid','count_character'):
            subset = [c for c in b.joined if c['role']==role]
            s[role+'_cost'] = sum(sum(c['cost'].values()) for c in subset)
            s[role+'_vp'] = sum(c['fixed_vp'] for c in subset)
        assert s['empty']+s['mismatch']+s['used']==s['produced']
        assert len(b.ids())==28
    return stats


FIELDS = ('score produced used mismatch empty recycle_waste wild_used producer_cost producer_output '
          'producer_used fixed_cost fixed_vp hybrid_cost hybrid_vp count_character_cost').split()
FIELDS += ['lost_'+r for r in RES]


def run(seed):
    rows = []
    for variant in VARIANTS:
        deck = scenario(variant)
        random.Random(seed).shuffle(deck)
        for seat in range(2):
            stats = game(deck,seat)
            for i,s in enumerate(stats):
                rows.append([seed,variant,seat,'growth' if i==seat else 'fixed',
                             s['score']-stats[1-i]['score'],*[round(s[k],5) for k in FIELDS]])
    return rows


if __name__=='__main__':
    out = csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['seed','variant','growth_seat','style','margin',*FIELDS])
    with ProcessPoolExecutor(2) as workers:
        for batch in workers.map(run,range(60)):
            out.writerows(batch)
