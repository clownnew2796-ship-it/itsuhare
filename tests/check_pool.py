"""Run with Python 3 and jsonschema >= 4.18."""
import json
from collections import Counter
from math import comb
from pathlib import Path
from jsonschema import Draft202012Validator

DATA = Path(__file__).resolve().parents[1] / 'data'


def read(name):
    return json.loads((DATA / (name+'.json')).read_text())


def reaches(cards, starter):
    available = {r for r, count in starter.items() if count}
    while True:
        added = {r for c in cards if set(c['cost']) <= available for r in c['production']}
        if added <= available:
            return available
        available |= added


rules = read('rules_v0.2')
res = rules['resource_order']
starter = rules['starter']['production']
schema = read('card.schema')
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema)
pool = read('pool200')
tags = read('candidate_attributes')
assert len(pool) == len(tags) == len({c['name'] for c in pool}) == 200
assert pool[:60] == read('cards')
for a,b in zip(pool, read('slots_v0.2')):
    assert all(a[k] == b[k] for k in ('id','art_id','phase','role','recycle','count_character'))
    assert a['production'].keys() == b['production'].keys()

for i,c in enumerate(pool,1):
    validator.validate(c)
    assert (c['id'],c['art_id']) == (f'C{i:03}',f'A{i:03}')
    p = ['early','mid','late'].index(c['phase'])
    assert 2+3*p <= sum(c['cost'].values()) <= 4+3*p
    assert bool(c['production']) == (c['role'] in ('producer','hybrid'))
    for qty in c['production'].values():
        assert 1+(p==1) <= qty <= 2+(p==1)
    assert (c['fixed_vp'] > 0) == (c['role'] in ('hybrid','fixed'))
    assert c['fixed_vp'] <= [2,6,12][p]
    assert c['count_character'] == int(c['role']=='count_character')
    if c['count_character']:
        assert p == 2


def dominates(a,b):
    if a['recycle'] != b['recycle'] or a['count_character'] != b['count_character']:
        return False
    def vector(c):
        return ([-c['cost'].get(r,0) for r in res] +
                [c['production'].get(r,0) for r in res] + [c['fixed_vp']])
    x,y = vector(a),vector(b)
    return a["id"] != b["id"] and all(i>=j for i,j in zip(x,y))


for n, phases, roles, prod, rec in [
    (60,[24,22,14],[30,14,14,2],[12,11,9,7,5],[16,14,12,10,8]),
    (150,[60,55,35],[75,35,35,5],[30,28,22,18,12],[40,35,30,25,20]),
    (200,[80,73,47],[100,47,46,7],[40,37,30,23,17],[53,47,40,33,27])]:
    deck = pool[:n]
    assert [sum(c['phase']==p for c in deck) for p in ('early','mid','late')] == phases
    assert [sum(c['role']==k for c in deck) for k in ('producer','hybrid','fixed','count_character')] == roles
    assert [sum(r in c['production'] for c in deck) for r in res] == prod
    assert [sum(r==c['recycle'] for c in deck) for r in res] == rec
    assert Counter(tags[c['id']] for c in deck) == dict.fromkeys('産業 魔導 学術 経済 社会'.split(),n//5)
    assert reaches(deck,starter) == set(res)
    direct = [c for c in deck if all(v<=starter[r] for r,v in c['cost'].items())]
    pairs = [(a['id'],b['id']) for a in deck for b in deck if dominates(a,b)]
    assert not pairs, pairs
    m = roles[-1]
    prob = 1-sum(comb(m,k)*comb(n-m,56-k) for k in (0,1))/comb(n,56)
    print(n, 'starter only', len(direct), 'REN/REL', [sum(r in c['production'] for c in direct)
          for r in res[3:]], 'P(>=2 multipliers)', f'{prob:.2%}', 'dominance', pairs)

# A closed REN/REL dependency should not bootstrap itself.
cycle = [{'cost': {'REN':1}, 'production': {'REL':1}},
         {'cost': {'REL':1}, 'production': {'REN':1}}]
assert reaches(cycle,starter) == set(res[:3])
assert not validator.is_valid(dict(pool[0],cost={'MAT':0}))
assert dominates(dict(pool[0], cost={'MAT':1}), dict(pool[0],id='C999',cost={'MAT':2}))
for n,counts in [(60,[18,8,8,5,5,4,4,4,4]), (150,[45,20,20,13,13,10,10,10,9]),
                 (200,[60,27,27,17,17,13,13,13,13])]:
    species = '人間 エルフ 獣人 竜人 悪魔 天使 吸血鬼 人工生命体 その他'.split()
    assert Counter(c['species'] for c in pool[:n]) == dict(zip(species,counts))
