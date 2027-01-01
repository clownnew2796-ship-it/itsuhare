import json
import unittest
from src.balance36 import DATA, deck, evaluation, possible, remaining, match


class Balance36(unittest.TestCase):
    def test_grid(self):
        from jsonschema import Draft202012Validator
        schema = json.loads((DATA/'evaluation.schema.json').read_text())
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        for c in deck('base'):
            row = evaluation(c)
            validator.validate(row)
            self.assertEqual(row['R4_REL'],0)
            del row['R1_plan']
            self.assertFalse(validator.is_valid(row))

    def test_step(self):
        c = dict(production=dict(MAT=1,KNOW=2))
        self.assertEqual(remaining(c,1,1),dict(MAT=3,KNOW=8))
        self.assertEqual(remaining(c,4,3),dict(MAT=0,KNOW=0))

    def test_recycle_and_wild(self):
        hand = [dict(cost=dict(REL=3),recycle='MAT') for _ in range(7)]
        self.assertFalse(possible(hand))
        hand[0]['cost']['REL'] = 2
        self.assertTrue(possible(hand))
        hand[0].update(cost=dict(REL=3),recycle='REL')
        self.assertFalse(possible(hand))

    def test_profiles(self):
        before = deck('base')
        self.assertEqual([x['id'] for x,y in zip(before,deck('mix')) if x!=y],['C021','C022'])
        self.assertEqual(before,deck('base'))
        with self.assertRaises(ValueError):
            deck('advanced')
        args = before,36000,('count','fixed')
        self.assertEqual(list(match(*args)),list(match(*args)))
