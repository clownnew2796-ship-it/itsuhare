import random
import re
import unittest
from src.c2_audit import scenario, game, TrialBoard
from src.engine import play
from src.experiment import Planner
from src.table import render


class C2(unittest.TestCase):
    def test_replay(self):
        moves = []
        for _ in range(150):
            html = render(12,moves)
            if '対戦終了' in html:
                break
            keys = re.findall('name="move" value="([^"]+)"',html)
            self.assertTrue(keys)
            if keys[0]=='plan':
                # Include a round with an empty plan and test replay serialization.
                ids = re.findall('name="keep" value="([^"]+)"',html)
                moves.append('' if '第 1 / 4' in html else ','.join(ids[:3]))
            else:
                moves.append(keys[0])
        self.assertIn('対戦終了',html)
        self.assertIn('第 4 / 4',html)
        self.assertTrue(any(m.startswith('C') and len(m)>4 and ',' not in m for m in moves))
        with self.assertRaises(ValueError):
            render(12,['C999'])

    def test_base(self):
        deck = scenario('base')
        random.Random(3).shuffle(deck)
        boards,_,_ = play(deck,[Planner('growth'),Planner('fixed')])
        for b,s in zip(boards,game(deck,0)):
            self.assertEqual(s['score'],b.score())
            self.assertEqual(s['recycle_waste']+s['mismatch']+s['empty'],b.wasted)
            self.assertLessEqual(s['producer_used'],s['producer_output'])

    def test_variants(self):
        original = scenario('base')
        for a,b in zip(original,scenario('split')):
            self.assertEqual(sum(a['production'].values()),sum(b['production'].values()))
        self.assertEqual(original,scenario('base'))
        c = next(c for c in scenario('attribute') if 'ref' in c)
        b = TrialBoard(joined=[c])
        self.assertEqual(b.score(),3)
        self.assertEqual(b.preview_round([],[],Planner.target).score(),3)
