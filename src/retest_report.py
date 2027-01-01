"""Produce Markdown tables from the CP-006 second comparison."""
import csv
from collections import defaultdict
from statistics import mean, stdev
from .template_report import load, paired, summarize, DATA


def report():
    groups = load()
    groups.update(load('protected.csv',('B2','C2')))
    print('# 20件の候補性能を維持した再試験\n')
    print('|人数|案|初回加入ゼロ|初回1人以下|連鎖増産|選択肢|同居|実質一択|倍率2枚以上加入|得点平均 ± 標準偏差|勝率 成長 / 固定 / 倍率|')
    print('|---'*11+'|')
    for n in range(2,6):
        for key in ('B','B2','C','C2'):
            print(f'|{n}|{key}|{summarize(groups[key,n])}|')
    print('\n## 各人数でのC2 − B2（60山の平均差 ± 標準誤差の2倍）\n')
    print('|人数|初回ゼロ差 pt|連鎖増産差|倍率集中差 pt|平均点差|\n|---|---|---|---|---|')
    for n in range(2,6):
        print(f'|{n}|'+ '|'.join(paired(groups['C2',n],groups['B2',n],m)
                                 for m in ('stall','chain','multi','score'))+'|')
    print('\n## 固定点優先との2人戦（各120戦、同点折半）\n')
    print('|案|得点切替|勝率|平均点差|連鎖増産|切替なしからの点差改善 ± 標準誤差の2倍|')
    print('|---'*6+'|')
    data = defaultdict(dict)
    with (DATA.parent/'docs/timing.csv').open() as f:
        for r in csv.DictReader(f):
            data[r['profile'],int(r['start'])][int(r['seed']),int(r['seat'])] = r

    def margin(row):
        return int(row['score'])-int(row['opponent'])

    for key in ('B','B2','C','C2'):
        for start in (5,2,3):
            rows = data[key,start]
            assert len(rows)==120
            diff = [mean(margin(rows[i,j])-margin(data[key,5][i,j]) for j in (0,1))
                    for i in range(60)]
            share = mean(float(r['share']) for r in rows.values())
            chain = mean(int(r['chain']) for r in rows.values())
            label = 'なし' if start==5 else f'R{start}'
            print(f'|{key}|{label}|{share:.1%}|{mean(map(margin,rows.values())):+.2f}|'
                  f'{chain:.2f}|{mean(diff):+.2f} ± {2*stdev(diff)/60**.5:.2f}|')


if __name__ == '__main__':
    report()
