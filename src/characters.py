"""Read-only display projection. Never merge presentation data into engine cards."""
import csv
import json
from pathlib import Path
from .engine import DATA

FIELDS = ('card_id','art_id','status','approval_ref','name','occupation','species')


def display_rows(directory=DATA):
    directory = Path(directory)
    pool = json.loads((directory/'pool200.json').read_text(encoding='utf8'))
    index = {c['id']: c for c in pool}
    if len(pool) != 200 or any(index.get(f'C{i:03}',{}).get('art_id') != f'A{i:03}'
                               for i in range(1,201)):
        raise ValueError('Invalid pool identifiers')
    source = directory/'characters.json'
    rows = json.loads(source.read_text(encoding='utf-8-sig')) if source.exists() else []
    if not isinstance(rows,list):
        raise ValueError('Expected a JSON array')
    profiles = {}
    for row in rows:
        if not isinstance(row,dict) or not all(isinstance(row.get(k),str) for k in FIELDS):
            raise ValueError('Missing or invalid profile fields')
        cid = row['card_id']
        if cid in profiles or cid not in index or row['art_id'] != index[cid]['art_id']:
            raise ValueError(f'Duplicate or mismatched ID: {cid}')
        if row['status'] not in ('draft','pending','approved','rejected'):
            raise ValueError(f'Unknown status: {cid}')
        if row['status']=='approved' and not all(row[k].strip() for k in FIELDS):
            raise ValueError(f'Incomplete approval: {cid}')
        profiles[cid] = {k:row[k] for k in FIELDS}
    mirror = directory/'characters.csv'
    if mirror.exists():
        with mirror.open(encoding='utf-8-sig', newline='') as f:
            reader = csv.DictReader(f)
            if not source.exists() or not set(FIELDS) <= set(reader.fieldnames or []):
                raise ValueError('CSV requires matching JSON and headers')
            flat = [{k:r[k] for k in FIELDS} for r in reader]
        if len(flat)!=len(rows) or {r['card_id']:r for r in flat} != profiles:
            raise ValueError('CSV and JSON disagree')
    result = {}
    for cid,card in index.items():
        profile = profiles.get(cid,{})
        approved = profile.get('status') == 'approved'
        selected = profile if approved else card
        result[cid] = dict(card_id=cid, art_id=card['art_id'], approved=approved,
                           **{k:selected[k] for k in ('name','occupation','species')})
    return result


if __name__ == '__main__':
    rows = display_rows()
    print(len(rows), 'display rows;', sum(r['approved'] for r in rows.values()), 'approved')
