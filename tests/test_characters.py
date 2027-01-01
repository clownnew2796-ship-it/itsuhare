import csv
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from src.characters import DATA, FIELDS, display_rows


class Profiles(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        shutil.copy(DATA/'pool200.json',self.root)
        self.row = dict(zip(FIELDS,['C001','A001','approved','test-only','TEST','JOB','SPECIES']))

    def write(self,*rows):
        (self.root/'characters.json').write_text(json.dumps(rows))

    def test_fallback(self):
        before = display_rows(self.root)
        self.write(dict(self.row,status='pending'))
        self.assertEqual(display_rows(self.root),before)

    def test_partial_approval(self):
        before = display_rows(self.root)
        self.write(dict(self.row,cost={'REL':99},fixed_vp=99))
        after = display_rows(self.root)
        self.assertEqual(after['C001']['name'],'TEST')
        self.assertTrue(after['C001']['approved'])
        self.assertNotIn('cost',after['C001'])
        self.assertNotIn('fixed_vp',after['C001'])
        self.assertEqual(after['C002'],before['C002'])
        self.assertEqual((self.root/'pool200.json').read_bytes(),(DATA/'pool200.json').read_bytes())

    def test_invalid(self):
        for change in [dict(card_id='C201'),dict(art_id='A002'),dict(approval_ref=''),
                       dict(status='yes'),dict(name='')]:
            self.write(dict(self.row,**change))
            with self.assertRaises(ValueError):
                display_rows(self.root)
        self.write(self.row,self.row)
        with self.assertRaises(ValueError):
            display_rows(self.root)

    def test_mirror(self):
        self.write(self.row)
        with (self.root/'characters.csv').open('w',newline='') as f:
            writer = csv.DictWriter(f,FIELDS)
            writer.writeheader()
            writer.writerow(self.row)
        self.assertEqual(display_rows(self.root)['C001']['name'],'TEST')
        self.write(dict(self.row,name='different'))
        with self.assertRaises(ValueError):
            display_rows(self.root)

    def test_regeneration_preserves_profiles(self):
        import subprocess
        import sys
        data = self.root/'data'
        tools = self.root/'tools'
        data.mkdir()
        tools.mkdir()
        shutil.copy(DATA/'slots_v0.2.json', data)
        script = shutil.copy(DATA.parent/'tools/build_pool.py',tools)
        self.write(self.row)
        shutil.copy(self.root/'characters.json',data)
        with (data/'characters.csv').open('w',newline='') as f:
            writer = csv.DictWriter(f,FIELDS)
            writer.writeheader()
            writer.writerow(self.row)
        originals = {p:p.read_bytes() for p in data.glob('characters.*')}
        subprocess.run([sys.executable,script],cwd=self.root,check=True)
        self.assertTrue(all(p.read_bytes()==v for p,v in originals.items()))
        self.assertEqual(display_rows(data)['C001']['name'],'TEST')
