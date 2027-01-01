"""Repeat all seat rotations with protected candidates, then paired 2-seat timing tests."""
import csv
import random
from concurrent.futures import ProcessPoolExecutor
from .template_trial import trial, profile, Observer, DATA, play, winners


def protected(params):
    return trial(params, ('B2','C2'))


class Timing(Observer):
    def __init__(self, start):
        super().__init__('growth')
        self.start = start

    def value(self,b,turn,c):
        self.style = 'fixed' if turn >= self.start else 'growth'
        return super().value(b,turn,c)


def timing(seed):
    order = list(range(200))
    random.Random(seed).shuffle(order)
    rows = []
    for key in ('B','B2','C','C2'):
        pool = profile(key)
        deck = [pool[i] for i in order]
        for seat in (0,1):
            for start in (2,3,5):
                bots = [Observer('fixed'),Observer('fixed')]
                bots[seat] = Timing(start)
                boards,log,_ = play(deck,bots)
                win = winners(boards)
                rows.append([key,seed,seat,start,boards[seat].score(),boards[1-seat].score(),
                             int(seat in win)/len(win),sum(t[seat]['chain'] for t in log)])
    return rows


if __name__=='__main__':
    docs = DATA.parent/'docs'
    with ProcessPoolExecutor(2) as workers:
        with (docs/'protected.csv').open('w',newline='') as f:
            out = csv.writer(f,lineterminator='\n')
            out.writerow((docs/'template_trials.csv').read_text().splitlines()[0].split(','))
            for rows in workers.map(protected,[(n,s) for s in range(60) for n in range(2,6)]):
                out.writerows(rows)
        with (docs/'timing.csv').open('w',newline='') as f:
            out = csv.writer(f,lineterminator='\n')
            out.writerow('profile,seed,seat,start,score,opponent,share,chain'.split(','))
            for rows in workers.map(timing,range(60)):
                out.writerows(rows)
