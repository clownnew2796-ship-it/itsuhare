import json
import shutil
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from src.characters import display_rows
from src.engine import Board, DATA, produce
from src.experiment import Planner


class Ledger(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in ('pool200.json','candidate_attributes.json'):
            shutil.copy(DATA/name,self.root)
        self.doc = json.loads((DATA/'characters.json').read_text())
        self.row = self.doc['characters'][0]
        self.cid = self.row['id']

    def load(self):
        (self.root/'characters.json').write_text(json.dumps(self.doc))
        return display_rows(self.root)

    def test_unapproved(self):
        original = display_rows(self.root)
        self.doc['status'] = 'draft'
        for row in self.doc['characters']:
            row['approval'].update(name='draft',character='draft')
        self.assertEqual(self.load(),original)

    def test_split(self):
        old = display_rows(self.root)[self.cid]
        self.doc['status'] = 'mixed'
        self.row['approval'].update(name='approved',name_ref='TEST',character='draft')
        result = self.load()[self.cid]
        self.assertEqual(result['name'],self.row['card_name'])
        self.assertEqual(result['occupation'],old['occupation'])
        self.assertFalse(result['approved'])
        self.row['approval'].update(name='draft',character='approved',character_ref='TEST')
        result = self.load()[self.cid]
        self.assertEqual(result['name'],old['name'])
        self.assertEqual(result['occupation'],self.row['occupation'])
        self.assertNotIn('cost',result)

    def test_conflict(self):
        self.doc['status'] = 'draft'
        self.row['approval'].update(name='approved',name_ref='TEST')
        with self.assertRaises(ValueError):
            self.load()
        self.doc['status'] = 'mixed'
        del self.row['approval']['name_ref']
        with self.assertRaises(ValueError):
            self.load()

    def test_csv(self):
        shutil.copy(DATA/'characters.csv',self.root)
        self.load()
        self.row['card_name'] += 'TEST'
        with self.assertRaises(ValueError):
            self.load()

    def test_reference(self):
        self.row['performance_reference']['role'] = 'invalid'
        with self.assertRaises(ValueError):
            self.load()


class Preview(unittest.TestCase):
    def test_preview(self):
        cards = json.loads((DATA/'pool200.json').read_text())
        b = Board(wild=1)
        b.plan(cards[:1],[cards[0]['id']])
        before = deepcopy(b)
        bot = Planner('growth')
        hand = cards[1:8]
        keep = bot.keep(b,1,hand)
        trial = b.preview_round(hand,keep,bot.target)
        self.assertEqual(b,before)
        b.allocate(b.plan(hand,keep),bot.target)
        produce([b],[bot.target])
        self.assertEqual(b,trial)
