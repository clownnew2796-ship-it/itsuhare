import json
import unittest
from collections import Counter
from src.template_trial import profile, POOL
from src.engine import DATA, RES, draft, play
from src.simulate import Bot


class Templates(unittest.TestCase):
    def test_profiles(self):
        proposal = json.loads((DATA/'character-performance-template-proposal.json').read_text())
        for key in ('A','B','C','D','B2','C2'):
            spec = next(s for s in proposal['comparison_profiles'] if s['id']==key[0])
            cards = profile(key)
            group = {}
            for base,c in zip(POOL,cards):
                sig = json.dumps([c[k] for k in ('cost','recycle','production','fixed_vp',
                                                 'count_character')],sort_keys=True)
                self.assertEqual(group.setdefault(c['template'],sig),sig)
                for k in ('id','art_id','name','phase','role','species','occupation'):
                    self.assertEqual(c[k],base[k])
                if key=='A' or base['count_character']:
                    self.assertEqual(c,dict(base,template=c['template']))
            self.assertEqual(len(set(group.values())),spec['templates'])
            counts = Counter(c['template'] for c in cards)
            self.assertEqual(Counter(counts.values()),{int(k):v for k,v in spec['multiplicity'].items()})
            for r in RES:
                for pred in (lambda c:c['recycle']==r, lambda c:r in c['production']):
                    self.assertEqual(sum(map(pred,cards)),sum(map(pred,POOL)))
            if key[0]=='C':
                for g in proposal['profile_c_phase_role_allocations']:
                    sizes = Counter(c['template'] for c in cards
                                    if c['phase']==g['phase'] and c['role']==g['role'])
                    for k in (1,3,4):
                        self.assertEqual(list(sizes.values()).count(k),g[f'copies{k}'])

    def test_candidate_performance(self):
        from src.retest import Timing
        from src.engine import Board
        protected = {c['id'] for c in json.loads((DATA/'characters.json').read_text())['characters']}
        for key in ('B2','C2'):
            for c,base in zip(profile(key),POOL):
                if base['id'] in protected:
                    self.assertEqual(c,dict(base,template=c['template']))
        for turn in range(1,5):
            expected = Bot('growth' if turn < 3 else 'fixed')
            bot = Timing(3)
            for card in POOL:
                self.assertEqual(bot.value(Board(),turn,card),expected.value(Board(),turn,card))

    def test_pass_and_conservation(self):
        for n in range(2,6):
            hands = draft(POOL[:7*n],[lambda *_:0]*n)
            self.assertEqual(hands[0][1],POOL[7*(n-1)+1])
            boards,log,left = play(profile('C'),[Bot('fixed') for _ in range(n)])
            self.assertEqual(len(left),200-28*n)
            self.assertEqual(len(log),4)
            self.assertEqual([len(b.ids()) for b in boards],[28]*n)
        with self.assertRaises(ValueError):
            play(POOL[:60],[Bot('fixed')]*3)
