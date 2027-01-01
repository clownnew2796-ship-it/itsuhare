import json
import unittest
from src.engine import Board, DATA, draft, play, produce, winners
from src.simulate import Bot

POOL = json.loads((DATA/'pool200.json').read_text())
TARGET = Bot.target


def card(i, cost='MAT', output='MAT', vp=0, mult=0):
    return dict(id=str(i), cost={cost:1}, production={output:1} if output else {},
                fixed_vp=vp, count_character=mult, recycle='MAT')


def step(*cards):
    board = Board()
    board.plan(cards,[c['id'] for c in cards])
    return board,produce([board],[TARGET])


class Rules(unittest.TestCase):
    def test_R01(self):
        boards,log,rest = play(POOL[:60],[Bot('count'),Bot('fixed')])
        self.assertEqual([len(b.ids()) for b in boards],[28,28])
        self.assertEqual(len(log),4)
        self.assertEqual(rest,POOL[56:60])
        self.assertEqual(len(set(boards[0].ids()+boards[1].ids())),56)

    def test_R02(self):
        pick = lambda *args: 0
        picks = draft(POOL[:14],[pick,pick])
        self.assertEqual([POOL.index(c) for c in picks[0]],[0,8,2,10,4,12,6])
        self.assertEqual(len({c['id'] for h in picks for c in h}),14)

    def test_R03(self):
        b = Board()
        b.allocate(b.plan([card(1),card(2)],['1']),TARGET)
        self.assertEqual(produce([b],[TARGET])[0],(3,))

    def test_R04(self):
        _,s = step(card(1,output='MANA'),card(2,'MANA','KNOW'))
        self.assertEqual(s[1:3],[(2,),(2,)])

    def test_R05(self):
        b,s = step(card(1))
        self.assertEqual((s[0],produce([b],[TARGET])[0]),((2,),(3,)))

    def test_R06(self):
        b,s = step(card(1,'KNOW'))
        self.assertEqual((s[0],b.output('MAT')),((2,),3))

    def test_R07(self):
        b = Board(surplus=4)
        b.allocate(['MAT','MAT'],TARGET)
        self.assertEqual((b.wild,b.surplus),(1,1))

    def test_R08(self):
        b = Board(wild=1)
        b.plan([card(1,'REL')],['1'])
        b.allocate([],TARGET)
        self.assertEqual((len(b.joined),b.wild),(1,0))

    def test_R09(self):
        c = dict(card(1),cost={'MAT':1,'REL':1})
        b,_ = step(c)
        self.assertEqual(b.pending['1'][1],{'MAT':0,'REL':1})
        b.plan([card(2)],['2'])
        self.assertEqual(b.pending['1'][1]['MAT'],0)
        self.assertEqual(c['cost']['MAT'],1)

    def test_R10(self):
        b = Board()
        b.plan([dict(card(1),cost={'MAT':1,'REL':1}),card(2)],['1','2'])
        b.allocate(['MAT'],TARGET)
        with self.assertRaises(ValueError):
            b.allocate(['MAT'],lambda *_: ('1','MAT'))
        self.assertEqual(b.pending['2'][1]['MAT'],1)
        self.assertEqual(b.joined,[])

    def test_R11(self):
        b = Board()
        b.plan([card(1)],['1'])
        with self.assertRaises(ValueError):
            b.plan([card(1)],[])
        self.assertEqual(b.discarded,[])

    def test_R12(self):
        self.assertEqual(Board(joined=[card(1,vp=6),card(2),card(3,mult=1)]).score(),9)

    def test_R13(self):
        class Script(Bot):
            def pick(self,*args):
                return 0

            def keep(self,b,turn,hand):
                return [c['id'] for c in hand]

            @staticmethod
            def target(b,r):
                return TARGET(b,r) if r else None
        deck = [card(i,'REL',None,7) for i in range(60)]
        deck[42] = card(42,'MAT','REL')
        boards,log,_ = play(deck,[Script('fixed'),Script('fixed')])
        self.assertEqual([t[0]['score'] for t in log],[0,0,0,7])
        self.assertTrue(boards[0].wild and boards[0].pending)

    def test_R14(self):
        self.assertEqual(winners([Board(),Board()]),(0,1))

    def test_R15(self):
        b,s = step(card(1),card(2))
        self.assertEqual((s[0],b.output('MAT')),((2,),4))

    def test_R16(self):
        self.assertEqual(Board(joined=[card(i,mult=int(i<2)) for i in range(5)]).score(),10)
