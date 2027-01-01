"""Generate the provisional nested 60/150/200 decks."""
from collections import Counter
import json
from pathlib import Path
from random import Random

DATA = Path(__file__).resolve().parents[1] / 'data'
RES = 'MAT MANA KNOW REN REL'.split()
ROLES = 'producer hybrid fixed count_character'.split()
PHASES = 'early mid late'.split()
SPECIES = '人間 エルフ 獣人 竜人 悪魔 天使 吸血鬼 人工生命体 その他'.split()
JOBS = {
    '産業': '船舶機関士 建築士 陶芸家 鉄道整備士 時計職人 園芸技師 織物職人 橋梁技師',
    '魔導': '結界技師 魔導灯職人 魔法薬師 飛行術講師 幻術演出家 精霊通訳士 使い魔訓練士 魔導具修理士',
    '学術': '書籍修復士 気象研究員 司書 植物学者 天文学者 考古学者 数学講師 地質調査員',
    '経済': '生花店主 銀行員 港湾管理者 財団総裁 会計士 市場仲買人 旅館経営者 貿易商',
    '社会': '舞台俳優 看護師 消防士 交通案内員 報道記者 写真家 保育士 放送司会者',
}
FAMILY = '朝凪 花守 水瀬 月島 星川 黒羽 緑野 雪城 春原 橘 白峰 夏目 雨宮 秋庭 森崎 藤波 風間 遠山 日向 深海'.split()
GIVEN = 'アカリ リト ミオ ユズキ カナデ アンナ サラ ノエル リン シオン'.split()


def bag(rng, keys, counts):
    values = [k for k, n in zip(keys, counts) for _ in range(n)]
    rng.shuffle(values)
    return values


def build():
    rng = Random(400)
    slots = json.loads((DATA / 'slots_v0.2.json').read_text())
    # Phase rows, then primary production and recycle deltas.
    for phases, primary, recycle in [
        ([[30,6,0,0],[15,12,6,0],[0,3,15,3]], [18,17,13,11,7], [24,21,18,15,12]),
        ([[17,3,0,0],[8,7,3,0],[0,2,8,2]], [10,9,8,5,5], [13,12,10,8,7]),
    ]:
        prod = bag(rng, RES, primary)
        rec = bag(rng, RES, recycle)
        for phase, counts in zip(PHASES, phases):
            for role in bag(rng, ROLES, counts):
                i = len(slots)+1
                slots.append(dict(id=f'C{i:03}', art_id=f'A{i:03}', gender='female',
                                  phase=phase, role=role, recycle=rec.pop(),
                                  production={prod.pop(): None} if role in ROLES[:2] else {},
                                  count_character=int(role == ROLES[3])))
        assert not prod and not rec

    names = [f+' '+g for f in FAMILY for g in GIVEN]
    rng.shuffle(names)
    tags = {}
    used = {}
    for start, end, mix in [(0,60,[18,8,8,5,5,4,4,4,4]),
                            (60,150,[27,12,12,8,8,6,6,6,5]),
                            (150,200,[15,7,7,4,4,3,3,3,4])]:
        species = bag(rng, SPECIES, mix)
        attrs = bag(rng, JOBS, [(end-start)//5]*5)
        for c in slots[start:end]:
            attr = attrs.pop()
            tags[c['id']] = attr
            c.update(name=names.pop(), occupation=rng.choice(JOBS[attr].split()),
                     species=species.pop(), status='prototype')
            phase = PHASES.index(c['phase'])
            resource = next(iter(c['production']), None)
            for _ in range(1000):
                size = rng.randint(2,4)+3*phase
                choices = RES[:3] if phase == 0 else RES
                cost = dict(Counter(rng.choices(choices, [16,14,12,10,8][:len(choices)], k=size)))
                if phase == 0 and max(cost.values()) > 2:
                    continue
                if resource:
                    threshold = [3,6,9][phase] + int(c['role']=='hybrid' or resource in RES[3:])
                    amount = int(phase == 1)+1+int(size >= threshold)
                    c['production'][resource] = amount
                points = 0
                if c['role'] in ('fixed','hybrid'):
                    points = [size-2, size-1, size+2][phase]
                    if resource:
                        points -= [0,2,4][phase]
                    points = max(1, points)
                group = used.setdefault((c['recycle'], c['count_character']), [])
                vector = [-cost.get(r,0) for r in RES] + [c['production'].get(r,0) for r in RES] + [points]
                if any(all(a >= b for a,b in zip(vector,other)) or
                       all(a <= b for a,b in zip(vector,other)) for other in group):
                    continue
                group.append(vector)
                c.update(cost=cost, fixed_vp=points)
                break
            else:
                raise ValueError(c['id'])
    return slots, tags


if __name__ == '__main__':
    cards, tags = build()
    for name, rows in [('cards', cards[:60]), ('pool200', cards), ('candidate_attributes', tags)]:
        (DATA / (name+'.json')).write_text(json.dumps(rows, ensure_ascii=False, indent=2)+'\n')
