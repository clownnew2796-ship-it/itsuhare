"""After generating CP0037 CSVs, run python3 tests/check_audit37.py."""
import csv
from pathlib import Path
from collections import defaultdict

docs = Path(__file__).resolve().parents[1]/'docs'


def rows(path):
    with (docs/path).open() as f:
        return list(csv.DictReader(f))


strategies = rows('cp0037/strategies.csv')
assert len(strategies)==2*2*7*3*3
for x in strategies:
    assert int(x['seeds'])==20
    assert abs(sum(float(x[k+'_vp']) for k in ('producer','fixed','hybrid','count_character'))-float(x['vp'])) < .00001
    assert float(x['success'])<=float(x['R1'])
    assert float(x['wild'])<=float(x['converted'])
    assert float(x['lo'])<=float(x['win'])<=float(x['hi'])

cards = rows('cp0037/cards.csv')
assert len(cards)==260*2*7
assert len(rows('cp0037/focus.csv'))==8*2*2*7
for x in cards:
    assert int(x['joined'])+int(x['recycled'])<=int(x['picked'])
    assert 0<=float(x['acquisition'])<=1
    if int(x['picked']):
        assert 1<=float(x['pick_position'])<=7

baseline = defaultdict(list)
for x in rows('c2_audit.csv'):
    if x['variant']=='base' and x['style']=='growth':
        baseline[x['seed']].append(int(x['margin']))
matched = []
for x in rows('cp0037/seeds.csv'):
    if (x['deck'],x['split'],x['variant'],x['strategy'],x['opponent'])==('C2','old','B00','growth','fixed'):
        a,b = baseline[x['seed']]
        assert float(x['margin'])==(a+b)/2
        assert float(x['win'])==sum(1 if n>0 else .5 if n==0 else 0 for n in (a,b))/2
        matched.append(x['seed'])
assert len(set(matched))==20

coverage = defaultdict(list)
for x in cards:
    coverage[x['deck'],x['split'],x['variant']].append(x)
for group in coverage.values():
    assert sum(int(x['picked']) for x in group)==120*56
    assert round(sum(int(x['picked'])*float(x['first_rate'] or 0) for x in group))==120*8

for x in rows('cp0037/resources.csv'):
    assert abs(float(x['need'])-sum(float(x[k]) for k in ('paid','wild','gap')))<.00001
    assert abs(float(x['prod'])+float(x['scrap'])-float(x['paid'])-float(x['waste']))<.00001
print("OK: 20 archived seed pairs, 252 strategy rows, 3640 card rows, 224 focus rows, resource balances")
