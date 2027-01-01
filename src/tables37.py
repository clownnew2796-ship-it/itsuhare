"""Compact comparison tables generated from the CP-003.7 CSVs."""
import csv
from .report37 import interval
from .report37 import OUT, VARIANTS, FOCUS


def index(name,fields):
    with (OUT/(name+'.csv')).open() as f:
        return {tuple(row[k] for k in fields.split()):row for row in csv.DictReader(f)}


def render():
    results = index('strategies','deck split variant strategy opponent')
    seeds = index('seeds','deck split variant strategy opponent seed')
    focus = index('focus','deck split variant id')
    print('# CP-003.7 条件別成績\n')
    print('各行は対固定、20山で席を交換。点差は行側の得点から固定側を引いた値。'
          '勝率と点差の括弧内は山単位の近似95%区間。差分はB01のみB00比、B02〜06はB01比。'
          '回収は純生産札の直接配置数推計÷加入費用。\n')
    for size in ('60','C2'):
        for split,label in [('old','既存'),('new','新規')]:
            print(f'## {size}　{label}山\n')
            for style,title in [('growth','成長'),('dynamic','動的切替')]:
                print(f'### {title} 対 固定\n')
                print('|案|勝率 %|平均点差|点差の変化|初回加入 %|連鎖増産|直接回収 %|')
                print('|---|---:|---:|---:|---:|---:|---:|')
                for v in VARIANTS:
                    row = results[size,split,v,style,'fixed']

                    def ci(a,l,h,factor=1):
                        x,y,z = [float(row[k])*factor for k in (a,l,h)]
                        return f'{x:.1f} ({y:.1f}, {z:.1f})'

                    win = ci('win','lo','hi',100)
                    margin = ci('margin','mlo','mhi')
                    diff = ci('dmargin','dmlo','dmhi') if v!='B00' else '—'
                    success,recovery,chain = (float(row[k]) for k in ('success','recovery','chain'))
                    print(f'|{v}|{win}|{margin}|{diff}|{100*success:.1f}|{chain:.2f}|{100*recovery:.1f}|')
                print()
            ids = sorted({k[-1] for k in seeds if k[:2]==(size,split)})
            print('### B01で動的切替と成長継続を比較（同じ固定AIが相手）\n')
            for metric,title,factor in [('margin','点差の変化',1),('win','勝率の変化（ポイント）',100)]:
                changes = []
                for seed in ids:
                    def value(style):
                        return float(seeds[size,split,'B01',style,'fixed',seed][metric])
                    changes.append(factor*(value('dynamic')-value('growth')))
                avg,lo,hi = interval(changes)
                print(f'- {title} {avg:+.2f}（{lo:+.2f} 〜 {hi:+.2f}）')
            print()
            print('### 重点札　B01・全戦略合算\n')
            print('|ID|配札件数|初手選択 %|加入 %|資源化 %|平均加入R|平均得点|')
            print('|---|---:|---:|---:|---:|---:|---:|')
            for cid in sorted(FOCUS):
                row = focus[size,split,'B01',cid]
                fields = [row['picked']]
                for k in ('first_rate','join_rate','recycle_rate','turn','vp'):
                    factor = 100 if k.endswith('rate') else 1
                    fields.append(f'{factor*float(row[k]):.2f}' if row[k] else '—')
                print('|'+cid+'|'+'|'.join(fields)+'|')
            if (size,split)!=('C2','new'):
                print()




if __name__=='__main__':
    render()
