"""Exact V0.2 deal diagnostics. No strategy or completion assumptions."""
import json
from math import comb
from pathlib import Path

data = Path(__file__).resolve().parents[1] / 'data'
cards = json.loads((data / 'slots_v0.2.json').read_text())
rules = json.loads((data / 'rules_v0.2.json').read_text())
n = len(cards)
h = rules['hand_size']
pool = h * rules['players']
dealt = pool * rules['rounds']
assert (n, h, pool, dealt) == (60, 7, 14, 56)


def probability(k, sample, hits):
    return comb(k, hits) * comb(n-k, sample-hits) / comb(n, sample)


def report(label, k):
    assert sum(comb(k, j)*comb(n-k, pool-j) for j in range(pool+1)) == comb(n, pool)
    print(f'{label:18} {k:2}  {probability(k,h,0):7.2%}  '
          f'{probability(k,pool,0):7.2%}  {probability(k,pool,1):7.2%}')


print('category            N   zero/7   zero/14  one/14')
report('early', sum(c['phase'] == 'early' for c in cards))
report('positive fixed VP', sum(c['role'] in ('fixed','hybrid') for c in cards))
for resource in rules['resource_order']:
    report(resource+' production', sum(resource in c['production'] for c in cards))
    report(resource+' recycle', sum(resource == c['recycle'] for c in cards))
    report(resource+' either', sum(resource in c['production'] or c['recycle'] == resource
                                  for c in cards))
assert sum(c['count_character'] for c in cards) == 2
print('multipliers dealt 0/1/2:', *[f'{probability(2,dealt,j):.2%}' for j in range(3)])
print('both same round:', f'{rules["rounds"]*comb(pool,2)/comb(n,2):.2%}')
print('both in opposing opening hands same round:', f'{rules["rounds"]*h*h/comb(n,2):.2%}')
print('both in one opening hand same round:', f'{2*rules["rounds"]*comb(h,2)/comb(n,2):.2%}')
print('early production by resource:', {r:sum(c['phase']=='early' and r in c['production']
                                              for c in cards) for r in rules['resource_order']})
