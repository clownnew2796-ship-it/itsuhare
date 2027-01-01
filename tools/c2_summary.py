"""C2 trial margins and actual flow by matched seed."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

groups = defaultdict(dict)
with (Path(__file__).resolve().parents[1]/'docs/c2_audit.csv').open() as f:
    for r in csv.DictReader(f):
        groups[r['variant'],r['style']][int(r['seed']),int(r['growth_seat'])] = r
assert len(groups)==10
print('|条件|方策|勝率|平均点|平均点差|生産|直接配置|種類不一致|予定なし|万能使用|')
print('|---'*10+'|')
for (variant,style),rows in groups.items():
    assert len(rows)==120
    def avg(field):
        return mean(float(r[field]) for r in rows.values())
    share = mean((int(r['margin'])>0)+.5*(int(r['margin'])==0) for r in rows.values())
    fields = 'score margin produced used mismatch empty wild_used'.split()
    print(f'|{variant}|{style}|{share:.1%}|'+ '|'.join(f'{avg(k):.2f}' for k in fields)+'|')
print('\n|変更|成長側の点差改善 ± 標準誤差の2倍|\n|---|---|')
for (variant,style),rows in groups.items():
    if variant=='base' or style!='growth':
        continue
    base = groups['base',style]
    diffs = [mean(int(rows[i,j]['margin'])-int(base[i,j]['margin']) for j in (0,1))
             for i in range(60)]
    print(f'|{variant}|{mean(diffs):+.2f} ± {2*stdev(diffs)/60**.5:.2f}|')
