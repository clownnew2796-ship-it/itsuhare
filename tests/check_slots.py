"""Rebuild provisional slots with --write, or verify the saved allocation."""
import argparse
import json
from pathlib import Path
from random import Random

DATA = Path(__file__).resolve().parents[1] / "data"
RES = ["MAT", "MANA", "KNOW", "REN", "REL"]


def allocation(counts, seed):
    values = [key for key, count in zip(RES, counts) for _ in range(count)]
    Random(seed).shuffle(values)
    return values


def build():
    primary = allocation([12, 11, 9, 7, 5], 35)
    recycle = allocation([16, 14, 12, 10, 8], 36)
    rows = []
    for phase, counts in [('early', (20, 4, 0, 0)), ('mid', (10, 8, 4, 0)),
                          ('late', (0, 2, 10, 2))]:
        for role, count in zip(('producer', 'hybrid', 'fixed', 'count_character'), counts):
            for _ in range(count):
                n = len(rows) + 1
                produces = role in ('producer', 'hybrid')
                rows.append(dict(
                    id=f'C{n:03}', art_id=f'A{n:03}', status='slot', gender='female',
                    name=None, occupation=None, species=None, phase=phase, role=role,
                    cost=None, recycle=recycle.pop(),
                    production={primary.pop(): None} if produces else {},
                    fixed_vp=None if role in ('hybrid', 'fixed') else 0,
                    count_character=1 if role == 'count_character' else 0))
    assert not primary and not recycle and len(rows) == 60
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    rules = json.loads((DATA / 'rules_v0.2.json').read_text())
    assert rules['resource_order'] == RES
    assert rules['deck_cards'] == 60 and rules['copies_per_card'] == 1
    assert (rules['players'], rules['rounds'], rules['hand_size']) == (2, 4, 7)
    starter = rules['starter']
    assert starter['id'] == 'S000' and starter['copies'] == 2
    assert starter['production'] == dict(zip(RES, [2, 1, 1, 0, 0]))
    path = DATA / 'slots_v0.2.json'
    expected = build()
    if args.write:
        path.write_text(json.dumps(expected, indent=2) + '\n')
    if json.loads(path.read_text()) != expected:
        raise ValueError('Slot allocation differs from reconstructed V0.2')
    print('OK: 60 provisional slots, 44 producers including hybrids, 56 dealt, 4 unused')


if __name__ == '__main__':
    main()
