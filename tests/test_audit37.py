import csv
from copy import deepcopy
import random
import unittest

from src.audit37 import (Board, DATA, Exclusive, Four, Planner, STYLES,
                         VARIANTS, game, mode, pool)
from src.engine import play
from src.report37 import interval, summarize


class Audit37(unittest.TestCase):
    def test_one_factor(self):
        for size in ('60','C2'):
            base = pool(size,'B00')
            for v in VARIANTS:
                trial = pool(size,v)
                for c,d in zip(base,trial,strict=True):
                    changed = {k for k in c if c[k]!=d[k]}
                    if v=='B02' and c['phase']=='late' and c['role']=='fixed':
                        self.assertEqual(changed,{'fixed_vp'})
                        self.assertEqual(d['fixed_vp'],c['fixed_vp']-1)
                    elif c['role']=='producer' and (v=='B04' or (v=='B03' and c['phase']=='mid')):
                        self.assertEqual(changed,{'fixed_vp'})
                        self.assertEqual(d['fixed_vp'],1)
                    elif v=='B06' and c['role']=='producer' and c['phase']=='mid':
                        self.assertEqual(changed,{'production'})
                        self.assertEqual(len(d['production']),2)
                        self.assertEqual(sum(c['production'].values()),sum(d['production'].values()))
                    else:
                        self.assertFalse(changed)
            self.assertEqual(base,pool(size,'B00'))

    def test_no_self_payment_or_double_spending(self):
        ai = Exclusive('fixed')
        c = dict(pool('60','B00')[0],cost={'REN':1},recycle='REN',production={},fixed_vp=8)
        b = Board()
        before = deepcopy(b)
        scrap,join = ai.branches(b,4,(),c)
        self.assertEqual(join[0],0)
        self.assertEqual(b,before)
        b.plan([dict(c,id='other')],['other'])
        before = deepcopy(b)
        scrap,join = ai.branches(b,4,(),c)
        self.assertEqual((scrap[0],join[0]),(8,0))
        self.assertEqual(before,b)
        x = dict(c,id='extra',recycle='MAT')
        # One REN can only satisfy one of two projects.
        self.assertEqual(ai.branches(b,4,(x,),c)[0][0],8)

    def test_step_order(self):
        a = dict(pool('60','B00')[0],cost={'MAT':1},production={'REN':2})
        b = dict(a,id='waiting',cost={'REN':2},production={},fixed_vp=9)
        ai = Exclusive('fixed')
        self.assertEqual(ai.branches(Board(),4,(a,),b)[1][0],9)
        late = dict(a,cost={'REL':1},production={'REN':2},recycle='MAT')
        # REL payment happens after REN production, which cannot restart.
        board = Board(joined=[dict(a,id='source',production={'REL':1})])
        self.assertEqual(ai.branches(board,4,(late,),b)[1][0],0)

    def test_conversion_and_switch(self):
        for cls,expected in ((Board,0),(Four,1)):
            board = cls()
            b = board.preview_round([],[],Planner.target)
            self.assertEqual(b.wild,expected)
            self.assertEqual(board.wasted,0)
        self.assertEqual(mode('dynamic',Board(),2),'growth')
        self.assertEqual(mode('dynamic',Board(joined=[dict(production={'MAT':3})]),2),'fixed')
        self.assertEqual(mode('dynamic',Board(),3),'fixed')

    def test_replay(self):
        for size,seed in (('60',36000),('C2',0)):
            cards = pool(size,'B00')
            random.Random(seed).shuffle(cards)
            boards,h,_ = play(cards,[Planner(s) for s in STYLES[:2]])
            stats,events = game(cards,'B00',STYLES[:2])
            for i,b in enumerate(boards):
                self.assertEqual(stats[i]['vp'],b.score())
                self.assertEqual(stats[i]['chain'],sum(t[i]['chain'] for t in h))
                self.assertEqual(stats[i]['wild'],b.wasted//5-b.wild)
                self.assertEqual(set(events[i]),{cid for t in h for cid in t[i]['picks']})
                self.assertEqual(stats[i]['producer_cost'],sum(sum(c['cost'].values())
                                 for c in b.joined if c['role']=='producer'))
        with (DATA.parent/'docs/c2_audit.csv').open() as f:
            row = next(csv.DictReader(f))
        self.assertEqual(stats[0]['vp'],int(row['score']))
        self.assertAlmostEqual(stats[0]['producer_used'],float(row['producer_used']),places=4)

    def test_cluster(self):
        mean,lo,hi = interval([0,1]*10)
        self.assertAlmostEqual(mean,.5)
        self.assertAlmostEqual(hi-.5,2.093*(.25/19)**.5)
        with self.assertRaises(ValueError):
            summarize([])
