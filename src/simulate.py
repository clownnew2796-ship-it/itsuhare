"""Run python3 -m src.simulate > docs/matches.csv from repository root."""
import csv
import itertools
import json
import random
import sys
from .engine import DATA, RES, play, winners


class Bot:
    def __init__(self, style):
        self.style = style

    def value(self, b, turn, c):
        style = ('growth' if turn <= 2 else 'fixed') if self.style == 'switch' else self.style
        growth = {'growth': 1.7, 'fixed': .65, 'count': 1.0}[style]
        mult = {'growth': 1, 'fixed': .5, 'count': 2}[style]
        vp = c['fixed_vp'] + mult*c['count_character']*(len(b.joined)+2*(5-turn))
        income = sum(c['production'].values())*(4-turn)*growth
        return (vp+income+.2)/sum(c['cost'].values())

    def pick(self, b, turn, hand, own, opp):
        return max(range(len(hand)), key=lambda i: self.value(b,turn,hand[i]))

    def keep(self, b, turn, hand):
        ranked = sorted(hand, key=lambda c: -self.value(b,turn,c))
        budget = sum(b.output(r) for r in RES)+len(hand)+b.wild
        budget -= sum(sum(needs.values()) for _,needs in b.pending.values())
        keep = []
        for c in ranked:
            if turn == 4 and not (c['fixed_vp'] or c['count_character']):
                continue
            price = sum(c['cost'].values())+1
            if price <= budget+2*(turn < 4):
                budget -= price
                keep.append(c['id'])
        return keep

    @staticmethod
    def target(b, r):
        for cid, (_,needs) in b.pending.items():
            if r is None:
                slot = max((k for k,v in needs.items() if v),
                           key=lambda k: (needs[k]-b.output(k), RES.index(k)))
                return cid,slot
            if needs.get(r):
                return cid,r
        return None


def run():
    pool = json.loads((DATA/'pool200.json').read_text())
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow('size,variant,seed,seat,style,opponent,points,result,multipliers,joined,pending,chain_units,unused_basic'.split(','))
    for size in (60,150,200):
        for variant in ('base','fixed10','switch'):
            for seed in range(100):
                deck = pool[:size]
                if variant == 'fixed10':
                    deck = [dict(c,fixed_vp=10,count_character=0,role='fixed')
                            if c['count_character'] else c for c in deck]
                random.Random(seed).shuffle(deck)
                for styles in itertools.permutations(('growth','fixed','count'),2):
                    boards, log, _ = play(deck, [Bot('switch' if variant == 'switch' and s == 'growth' else s) for s in styles])
                    win = winners(boards)
                    for i,b in enumerate(boards):
                        result = 'tie' if len(win)==2 else 'win' if i in win else 'loss'
                        out.writerow([size,variant,seed,i,styles[i],styles[1-i],b.score(),result,
                                      sum(c['count_character'] for c in b.joined),len(b.joined),
                                      len(b.pending),sum(t[i]['chain'] for t in log),b.wasted])


if __name__ == '__main__':
    run()
