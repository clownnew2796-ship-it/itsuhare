"""Read-only display projection. Never merge presentation data into engine cards."""
import csv
import json
from pathlib import Path
from .engine import DATA

FIELDS = ('card_id','art_id','status','approval_ref','name','occupation','species')


def ledger_profiles(doc, directory, index):
    """PR #10 ledger. Only publish individually approved fields in a reviewed batch."""
    if doc.get('status') not in ('draft_20_not_approved','draft','mixed','approved'):
        raise ValueError('Unknown ledger status')
    rows = doc.get('characters')
    if not isinstance(rows,list):
        raise ValueError('Missing characters')
    attrs = json.loads((directory/'candidate_attributes.json').read_text())
    profiles = {}
    mirror = {}
    for row in rows:
        cid = row['id']
        if cid in profiles or cid not in index or row['art_id'] != index[cid]['art_id']:
            raise ValueError(f'Duplicate or mismatched ID: {cid}')
        ref = row['performance_reference']
        if (ref['attribute_candidate'] != attrs[cid] or
                any(ref[k]!=index[cid][k] for k in ('phase','role'))):
            raise ValueError(f'Performance review required: {cid}')
        if any(link['id'] not in index for link in row['relations']):
            raise ValueError(f'Unknown relation: {cid}')
        approval = row['approval']
        profile = {}
        for area,keys in [('name',('card_name',)),('character',('species','occupation'))]:
            status = approval[area]
            if status not in ('draft','pending','approved','rejected'):
                raise ValueError(f'Unknown approval status: {cid}')
            if status == 'approved':
                proof = approval.get(area+'_ref')
                if (doc['status'] not in ('mixed','approved') or
                        not isinstance(proof,str) or not proof.strip()):
                    raise ValueError(f'Approval conflict: {cid}/{area}')
                for key in keys:
                    if not isinstance(row[key],str) or not row[key].strip():
                        raise ValueError(f'Empty display field: {cid}')
                    profile['name' if key=='card_name' else key] = row[key]
        profiles[cid] = profile
        mirror[cid] = dict(row, **{k:ref[k] for k in ('attribute_candidate','phase','role')},
                           mechanical_context=ref['context'],
                           related_id=next((link['id'] for link in row['relations']), ''),
                           **{k+'_status':approval[k] for k in ('name','character','art')})
    path = directory/'characters.csv'
    if path.exists():
        with path.open(encoding='utf-8-sig',newline='') as f:
            reader = csv.DictReader(f)
            columns = reader.fieldnames or []
            if not {'id','art_id','card_name','species','occupation','name_status',
                    'character_status','art_status'} <= set(columns):
                raise ValueError('Missing ledger CSV columns')
            seen = set()
            for line in reader:
                cid = line['id']
                if cid not in mirror or cid in seen or any(
                        k not in mirror[cid] or str(mirror[cid][k]) != v for k,v in line.items()):
                    raise ValueError(f'Ledger CSV mismatch: {cid}')
                seen.add(cid)
            if seen != set(mirror):
                raise ValueError('Ledger CSV incomplete')
    return profiles


def display_rows(directory=DATA):
    directory = Path(directory)
    pool = json.loads((directory/'pool200.json').read_text(encoding='utf8'))
    index = {c['id']: c for c in pool}
    if len(pool) != 200 or any(index.get(f'C{i:03}',{}).get('art_id') != f'A{i:03}'
                               for i in range(1,201)):
        raise ValueError('Invalid pool identifiers')
    source = directory/'characters.json'
    rows = json.loads(source.read_text(encoding='utf-8-sig')) if source.exists() else []
    if isinstance(rows,dict):
        profiles = ledger_profiles(rows,directory,index)
    else:
        profiles = legacy_profiles(rows,directory,source,index)
    result = {}
    for cid,card in index.items():
        profile = profiles.get(cid,{})
        result[cid] = dict(card_id=cid, art_id=card['art_id'],
                           approved=len(profile)==3, name_approved='name' in profile,
                           character_approved='species' in profile,
                           **{k:profile.get(k,card[k]) for k in ('name','occupation','species')})
    return result


def legacy_profiles(rows,directory,source,index):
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
    return {cid:{k:r[k] for k in ('name','occupation','species')}
            for cid,r in profiles.items() if r['status']=='approved'}


if __name__ == '__main__':
    rows = display_rows()
    print(len(rows), 'display rows;', sum(r['approved'] for r in rows.values()), 'approved')
