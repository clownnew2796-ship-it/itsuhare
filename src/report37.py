"""Aggregate CP-003.7 JSON lines, retaining seed as the sampling unit."""
import csv
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from .audit37 import DATA, RES, STYLES, VARIANTS, jobs, pool

OUT = DATA.parent/'docs/cp0037'
FOCUS = {'C004','C018','C022','C041','C053','C057','C059','C060'}
FIELDS = ('success R1 R2 R3 R4 vp fixed_mode chain converted wild mismatch idle '
          'producer_cost producer_out producer_used producer_vp hybrid_vp fixed_vp count_character_vp').split()
RESOURCE = 'need prod scrap paid wild gap waste'.split()


def ratio(a,b):
    return a/b if b else None


def interval(values):
    # 20 independent deck seeds, seats and opponents already averaged.
    assert len(values)==20
    avg = statistics.mean(values)
    radius = 2.093*statistics.stdev(values)/math.sqrt(len(values))
    return [avg,avg-radius,avg+radius]


def save(name,header,rows):
    with (OUT/(name+'.csv')).open('w') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        for row in rows:
            assert len(row)==len(header.split())
            out.writerow([round(x,6) if isinstance(x,float) else x for x in row])


def summarize(stream):
    by_seed = defaultdict(Counter)
    by_card = defaultdict(Counter)
    timing = defaultdict(Counter)
    roles = {size:{c['id']:c['role'] for c in pool(size,'B00')} for size in ('60','C2')}
    seen = set()
    for line in stream:
        for (size,part,seed,v,style,opp,seat),s,events in json.loads(line):
            key = size,part,v
            identity = (*key,seed,style,opp,seat)
            if identity in seen or len(events)!=28:
                raise ValueError(identity)
            seen.add(identity)
            # Events are inserted in pick order before the first plan of each round.
            for index,(cid,e) in enumerate(events.items()):
                e['pick_position'] = index%7+1
                e['first'] = int(index%7==0)
                field = roles[size][cid]+'_vp'
                s[field] = s.get(field,0)+e.get('vp',0)
            for opponent in (opp,'all'):
                target = by_seed[(*key,style,opponent,seed)]
                target.update(s)
                target['n'] += 1
            for cid,e in events.items():
                by_card[(*key,cid)].update(e)
                if e.get('joined'):
                    timing[(*key,roles[size][cid],e['turn'],e['step'])].update(e)
    expected = { (size,part,v,seed,a,b,i) for size,part,seed in jobs()
                 for v in VARIANTS for a in STYLES for b in STYLES if a!=b for i in range(2)}
    if seen!=expected:
        raise ValueError('Incomplete seed/seat grid')

    results,resources,cards,seeds = [],[],[],[]
    for size,part in sorted({(a,b) for a,b,_ in jobs()}):
        ids = [i for a,b,i in jobs() if (a,b)==(size,part)]
        for v in VARIANTS:
            key = size,part,v
            for style in STYLES:
                for opp in (*STYLES,'all'):
                    if opp==style:
                        continue
                    group = (*key,style,opp)
                    ref = 'B00' if v=='B01' else 'B01'
                    current = [by_seed[(*group,i)] for i in ids]
                    control = [by_seed[size,part,ref,style,opp,i] for i in ids]
                    total = sum(current,Counter())
                    n = total['n']
                    metrics = []
                    for metric in ('win','margin'):
                        values = [x[metric]/x['n'] for x in current]
                        mean,lo,hi = interval(values)
                        if metric=='win':
                            lo,hi = max(0,lo),min(1,hi)
                        metrics.extend([mean,lo,hi])
                        delta = [a-b[metric]/b['n'] for a,b in zip(values,control)]
                        metrics.extend(interval(delta) if v!='B00' else [None]*3)
                    for i,x in zip(ids,current):
                        seeds.append((*group,i,x['win']/x['n'],x['margin']/x['n']))
                    results.append((*group,len(ids),*metrics,*(total[k]/n for k in FIELDS),
                                    ratio(total['producer_used'],total['producer_cost']),
                                    ratio(total['wild'],sum(total[r+'_'+k] for r in RES for k in ('wild','paid')))))
                    for r in RES:
                        resources.append((*group,r,*(total[r+'_'+k]/n for k in RESOURCE),
                                          ratio(total[r+'_wild'],total[r+'_paid']+total[r+'_wild'])))
            for cid,role in roles[size].items():
                x = by_card[(*key,cid)]
                picked = x['picked']
                assert x['joined']+x['recycled']<=picked
                cards.append((*key,cid,role,picked,picked/(len(ids)*6),ratio(x['first'],picked),ratio(x['pick_position'],picked),x['joined'],x['recycled'],
                              ratio(x['joined'],picked),ratio(x['recycled'],picked),
                              ratio(x['turn'],x['joined']),ratio(x['vp'],x['joined']),
                              ratio(x['used'],x['cost'])))
    OUT.mkdir(exist_ok=True)
    group = 'deck split variant strategy opponent '
    save('strategies',group+'seeds win lo hi dwin dlo dhi margin mlo mhi dmargin dmlo dmhi '
         +' '.join(FIELDS)+' recovery substitute',results)
    save('seeds',group+'seed win margin',seeds)
    save('resources',group+'resource '+' '.join(RESOURCE)+' substitute',resources)
    header = 'deck split variant id role picked acquisition first_rate pick_position joined recycled join_rate recycle_rate turn vp recovery'
    save('cards',header,cards)
    save('focus',header,[x for x in cards if x[3] in FOCUS])
    save('timing','deck split variant role round step joined vp output directly_used recovery',
         [(*k,x['joined'],x['vp']/x['joined'],x['out']/x['joined'],
           x['used']/x['joined'],x['used']/x['cost']) for k,x in sorted(timing.items())])


if __name__=='__main__':
    summarize(sys.stdin)
