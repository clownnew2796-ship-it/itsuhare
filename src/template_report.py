"""python3 -m src.template_report > docs/template_metrics.md"""
import csv
from collections import defaultdict
from math import comb
from statistics import mean, pstdev, stdev
from .engine import DATA
from .template_trial import profile, STYLES


def distinct_probability(key):
    counts = defaultdict(int)
    for c in profile(key):
        counts[c['template']] += 1
    ways = [1]+[0]*7
    for k in counts.values():
        for i in range(7,0,-1):
            ways[i] += ways[i-1]*k
    return ways[7]/comb(200,7)


def load(filename='template_trials.csv', keys='ABCD'):
    groups = defaultdict(list)
    with (DATA.parent/'docs'/filename).open() as f:
        for row in csv.DictReader(f):
            values = {k:int(v) if k not in ('profile','style') else v for k,v in row.items()}
            values['share'] = values['win']/values['winners']
            values['stall'] = int(values['r1']==0)
            values['multi'] = int(values['mult']>=2)
            groups[row['profile'],values['size']].append(values)
    for n in range(2,6):
        for key in keys:
            rows = groups[key,n]
            assert len(rows)==60*n*n
            assert len({(r['seed'],r['shift'],r['seat']) for r in rows})==len(rows)
            assert abs(sum(r['share'] for r in rows)-60*n)<1e-6
    return groups


def summarize(rows):
    def avg(key):
        return mean(r[key] for r in rows)
    scores = [r['score'] for r in rows]
    rates = [mean(r['share'] for r in rows if r['style']==s) for s in STYLES]
    return (f"{avg('stall'):.2%}|{mean(r['r1']<=1 for r in rows):.1%}|{avg('chain'):.2f}|{avg('options')/24:.3f}|"
            f"{avg('collisions')/24:.2%}|{avg('forced')/24:.3%}|{avg('multi'):.2%}|"
            f"{mean(scores):.2f} ± {pstdev(scores):.2f}|"
            + ' / '.join(f'{v:.1%}' for v in rates))


def paired(a,b,metric):
    def means(rows):
        batches = defaultdict(list)
        for r in rows:
            batches[r['seed']].append(r[metric])
        return [mean(batches[i]) for i in range(60)]
    diffs = [x-y for x,y in zip(means(a),means(b))]
    factor = 100 if metric in ('stall','multi') else 1
    return f'{mean(diffs)*factor:+.2f} ± {2*stdev(diffs)*factor/60**.5:.2f}'


if __name__ == '__main__':
    groups = load()
    print('# 性能共有試験の集計\n')
    print('|案|初手7枚の同一性能同居率（厳密値）|\n|---|---|')
    for key in 'ABCD':
        print(f'|{key}|{1-distinct_probability(key):.2%}|')
    print('\n|人数|案|初回加入ゼロ|初回1人以下|連鎖増産|選択肢|同居|実質一択|倍率2枚以上加入|得点平均 ± 標準偏差|勝率 成長 / 固定 / 倍率|')
    print('|---'*11+'|')
    for n in range(2,6):
        for key in 'ABCD':
            print(f'|{n}|{key}|{summarize(groups[key,n])}|')
    print('\n## 同じ山順の差（各案 − A、平均差 ± 標準誤差の2倍）\n')
    print('|人数|案|初回ゼロ差 pt|連鎖増産差|倍率集中差 pt|平均点差|\n|---|---|---|---|---|---|')
    for n in range(2,6):
        for key in 'BCD':
            print(f'|{n}|{key}|'+ '|'.join(paired(groups[key,n],groups['A',n],m)
                                           for m in ('stall','chain','multi','score'))+'|')
