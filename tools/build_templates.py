"""Offline profile construction. Requires scipy. Saved JSON is the experiment input."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint, linear_sum_assignment

data = Path(__file__).resolve().parents[1]/'data'
pool = json.loads((data/'pool200.json').read_text())
proposal = json.loads((data/'character-performance-template-proposal.json').read_text())
groups = proposal['profile_c_phase_role_allocations']
resources = ['MAT','MANA','KNOW','REN','REL']
fields = ['cost','production','recycle','fixed_vp','count_character']


def group(c):
    return next(i for i,g in enumerate(groups) if (g['phase'],g['role'])==(c['phase'],c['role']))


def quotas(key,i):
    g = groups[i]
    q = {'A':{}, 'B':{2:[30,3,12,5,0,0,0,0][i]},
         'C':{k:g['copies'+str(k)] for k in (3,4)},
         'D':{4:[16,1,8,3,0,0,2,0][i],3:[1,3,0,5,4,2,5,0][i]}}[key]
    q[1] = g['cards']-sum(k*v for k,v in q.items())
    return {k:v for k,v in q.items() if v}


def features(c):
    return ([int(c['recycle']==r) for r in resources] +
            [int(r in c['production']) for r in resources] +
            [c['cost'].get(r,0) for r in resources] +
            [c['production'].get(r,0) for r in resources] +
            [c['fixed_vp'],int(all(n<=dict(MAT=2,MANA=1,KNOW=1).get(r,0)
                                   for r,n in c['cost'].items()))])


def select(key, locked):
    opts = [(i,k) for i,c in enumerate(pool) for k in quotas(key,group(c))]
    rows,lo,hi = [],[],[]
    for i in range(len(pool)):
        rows.append([int(i==j) for j,k in opts])
        lo.append(int(pool[i]["id"] in locked))
        hi.append(1)
    for i in range(len(groups)):
        for k,v in quotas(key,i).items():
            rows.append([int(group(pool[j])==i and k==size) for j,size in opts])
            lo.append(v)
            hi.append(v)
    f = np.array([features(c) for c in pool])
    metrics = np.array([k*f[i] for i,k in opts]).T
    target = f.sum(axis=0)
    rows.extend(metrics[:10])
    lo.extend(target[:10])
    hi.extend(target[:10])
    n = len(opts)
    # Absolute deviations for remaining resource totals, fixed VP and R1 starters.
    a = np.vstack([np.pad(rows,((0,0),(0,12))),
                   np.hstack([metrics[10:],-np.eye(12)]),
                   np.hstack([-metrics[10:],-np.eye(12)])])
    result = milp(np.r_[np.zeros(n),np.ones(12)], integrality=np.r_[np.ones(n),np.zeros(12)],
                  bounds=Bounds(0,np.r_[np.ones(n),np.full(12,np.inf)]),
                  constraints=LinearConstraint(a,np.r_[lo,np.full(24,-np.inf)],
                                               np.r_[hi,target[10:],-target[10:]]),
                  options={'time_limit':25})
    print(key,result.message,result.fun,flush=True)
    if result.x is None:
        raise RuntimeError(result.message)
    return {i:k for (i,k),v in zip(opts,result.x) if v>.5}


def build(key, locked=()):
    selected = select(key, locked) if key!='A' else dict.fromkeys(range(200),1)
    sources = [i for i,k in selected.items() for _ in range(k)]
    f = np.array([features(c) for c in pool])
    dist = abs(f[:,None,:]-f[sources]).sum(axis=2)
    for i,c in enumerate(pool):
        for j,s in enumerate(sources):
            if group(c)!=group(pool[s]):
                dist[i,j] += 10000
            elif i==s:
                dist[i,j] -= 100
    ids = {s:f'PT{i:03}' for i,s in enumerate(selected,1)}
    templates = {ids[s]:{k:pool[s][k] for k in fields} for s in selected}
    members = {pool[i]['id']:ids[sources[j]] for i,j in zip(*linear_sum_assignment(dist))}
    if locked:
        key += '2'
        assert all(pool[i]['id'] not in locked or members[pool[i]['id']]==ids[i]
                   for i in range(200))
    payload = dict(profile=key,status='experiment',templates=templates,assignment=members)
    (data/'profiles'/f'{key}.json').write_text(json.dumps(payload,indent=2)+'\n')


if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--protect-candidates', action='store_true')
    if parser.parse_args().protect_candidates:
        locked = {r['id'] for r in json.loads((data/'characters.json').read_text())['characters']}
        for key in 'BC':
            build(key,locked)
    else:
        for key in 'ABCD':
            build(key)
