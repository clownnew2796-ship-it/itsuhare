"""python3 -m src.template_trial > docs/template_trials.csv"""
import csv
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from .engine import DATA, play, winners
from .experiment import Planner

POOL = json.loads((DATA/'pool200.json').read_text())
STYLES = ('growth','fixed','count')


def profile(key):
    doc = json.loads((DATA/'profiles'/f'{key}.json').read_text())
    templates = doc['templates']
    if set(doc['assignment']) != {c['id'] for c in POOL}:
        raise ValueError('Invalid assignment')
    if any(set(t) != {'cost','recycle','production','fixed_vp','count_character'}
           for t in templates.values()):
        raise ValueError('Invalid template')
    result = []
    for c in POOL:
        tid = doc['assignment'][c['id']]
        result.append(dict(c, template=tid, **templates[tid]))
    return result


class Observer(Planner):
    def __init__(self,style):
        super().__init__(style)
        self.options = self.collisions = self.forced = 0

    def pick(self,b,turn,hand,own,opp):
        if len(hand)>1:
            distinct = len({c['template'] for c in hand})
            self.options += distinct
            self.collisions += distinct<len(hand)
            self.forced += distinct==1
        return super().pick(b,turn,hand,own,opp)


def trial(params, keys='ABCD'):
    size,seed = params
    order = list(range(200))
    random.Random(seed).shuffle(order)
    styles = [STYLES[(seed+i)%3] for i in range(size)]
    if (seed//3)%2:
        styles.reverse()
    rows = []
    for key in keys:
        pool = profile(key)
        deck = [pool[i] for i in order]
        for shift in range(size):
            bots = [Observer(styles[(i+shift)%size]) for i in range(size)]
            boards,log,_ = play(deck,bots)
            win = winners(boards)
            for i,(b,bot) in enumerate(zip(boards,bots)):
                rows.append([key,size,seed,shift,i,bot.style,b.score(),
                             int(i in win),len(win),log[0][i]['joined'],
                             sum(t[i]['chain'] for t in log),bot.options,
                             bot.collisions,bot.forced,
                             sum(c['count_character'] for c in b.joined),len(b.joined)])
    return rows


if __name__ == '__main__':
    out = csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('profile,size,seed,shift,seat,style,score,win,winners,r1,chain,options,collisions,forced,mult,joined'.split(','))
    with ProcessPoolExecutor(2) as workers:
        for rows in workers.map(trial,[(n,s) for s in range(60) for n in range(2,6)]):
            out.writerows(rows)
