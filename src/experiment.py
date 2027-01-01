"""Two-seat CP-006 planning experiment, reusing the engine for previews."""
import csv
import itertools
import json
import random
import sys
from .engine import DATA, RES, play
from .simulate import Bot


class Planner(Bot):
    def pick(self, b, turn, hand, own, opp):
        supply = {r:b.output(r) + sum(c['recycle']==r for c in own)
                  - sum(needs.get(r,0) for _,needs in b.pending.values()) for r in RES}

        def utility(c):
            missing = sum(max(0, n-max(0,supply[r])) for r,n in c['cost'].items())
            shortage = max(0, missing-b.wild)
            bonus = .3 if supply[c['recycle']] < 0 else 0
            return self.value(b,turn,c)/(1+.18*shortage) + bonus
        return max(range(len(hand)), key=lambda i: utility(hand[i]))

    @staticmethod
    def target(b, r):
        # Prefer completing a card, then the least remaining cost.
        eligible = [(sum(needs.values()),cid,needs) for cid,(_,needs) in b.pending.items()
                    if r is None or needs.get(r)]
        if not eligible:
            return None
        _,cid,needs = min(eligible)
        if r is None:
            r = max((k for k,v in needs.items() if v),
                    key=lambda k: (needs[k]-b.output(k),RES.index(k)))
        return cid,r

    def keep(self, b, turn, hand):
        # Look ahead only through this production round. No hidden cards.
        def evaluate(ids):
            trial = b.preview_round(hand,ids,self.target)
            if turn == 4:
                return trial.score(), -len(trial.pending)
            value = sum(self.value(b,turn,c)*sum(c['cost'].values())
                        for c in trial.joined[len(b.joined):])
            for c,needs in trial.pending.values():
                value += .45*self.value(b,turn,c)*(sum(c['cost'].values())-sum(needs.values()))
            return value + .25*trial.wild, -len(trial.pending)

        # Beam search over plans up to four new projects, including recycling all.
        beam = [()]
        best = ()
        score = evaluate(best)
        for _ in range(4):
            options = {tuple(sorted(ids+(c['id'],))) for ids in beam for c in hand
                       if c['id'] not in ids}
            ranked = sorted((evaluate(ids),ids) for ids in options)
            beam = [ids for _,ids in ranked[-3:]]
            if ranked[-1][0] > score:
                score,best = ranked[-1]
        return best


def run():
    pool = json.loads((DATA/'pool200.json').read_text())
    out = csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['seed','mode','seat','style','opponent','points','margin','joined',
                  'pending','chain_units','unused_basic','multipliers'])
    for seed in range(100):
        deck = pool.copy()
        random.Random(seed).shuffle(deck)
        for mode,bot in [('base',Bot),('plan',Planner)]:
            for pair in itertools.permutations(('growth','fixed','count'),2):
                boards,log,_ = play(deck,[bot(s) for s in pair])
                for i,b in enumerate(boards):
                    out.writerow([seed,mode,i,pair[i],pair[1-i],b.score(),
                                  b.score()-boards[1-i].score(),len(b.joined),len(b.pending),
                                  sum(t[i]['chain'] for t in log),b.wasted,
                                  sum(c['count_character'] for c in b.joined)])


if __name__ == '__main__':
    run()
