"""Summarize the generated two-seat experiment, including draws."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean

groups = defaultdict(list)
with (Path(__file__).resolve().parents[1]/'docs/matches.csv').open() as f:
    for row in csv.DictReader(f):
        groups[row['size'],row['variant'],row['style']].append(row)
assert len(groups)==27
print('|枚数|条件|方策|勝/分/敗|平均点|平均倍率札完成|平均加入|平均未完成|連鎖増産|余剰累計|')
print('|---|---|---|---|---|---|---|---|---|---|')
for key,rows in groups.items():
    assert len(rows)==400
    results = [r['result'] for r in rows]
    record = '/'.join(str(results.count(k)) for k in ['win','tie','loss'])
    stats = [f'{mean(int(r[k]) for r in rows):.2f}' for k in
             ['points','multipliers','joined','pending','chain_units','unused_basic']]
    print('|'+'|'.join([*key,record,*stats])+'|')
