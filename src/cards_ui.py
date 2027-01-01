"""Screen and print share the same resource glyphs and card geometry."""
from base64 import b64encode
from html import escape
from pathlib import Path
from .engine import RES, RULES
from .characters import display_rows

ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT/'src/table.css').read_text()
LABELS = display_rows()
NAMES = RULES['resource_names']
PALETTE = dict(zip(RES,['#536776','#8654b2','#2166a4','#ae6311','#09785d']))
PATHS = dict(zip(RES,[
    'M4 8 12 4 20 8 12 12Z M4 8V16L12 20 20 16V8 M12 12V20',
    'M12 3Q13 11 21 12Q13 13 12 21Q11 13 3 12Q11 11 12 3Z M18 4V8 M16 6H20',
    'M3 6Q9 5 12 8Q15 5 21 6V18Q16 17 12 20Q8 17 3 18Z M12 8V20',
    'M4 7 8 11 12 5 16 11 20 7 18 16H6Z M7 19H17',
    'M3 10 8 5H16L21 10 12 20Z M3 10H21 M8 5 12 20 16 5'
]))


def icon(r):
    return (f'<svg class="gem" viewBox="0 0 24 24" role="img" aria-label="{NAMES[r]}">'
            f'<title>{NAMES[r]}</title><circle cx="12" cy="12" r="12" fill="{PALETTE[r]}"/>'
            f'<path d="{PATHS[r]}" fill="none" stroke="white" stroke-width="1.65" '
            'stroke-linejoin="round" stroke-linecap="round"/></svg>')


def legend():
    return '<div class="legend">'+''.join(f'<span>{icon(r)}{NAMES[r]}</span>' for r in RES)+'</div>'


def motif(c):
    # A geometric placeholder for unassigned art, keyed by performance template.
    r = next(iter(c['production']),c['recycle'])
    n = int(c['template'][2:])
    towers = ''
    for i in range(12):
        x = i*10
        y = 72+(n*13+i*37+i*i*5)%27
        towers += f'<path d="M{x} 110V{y}l4 -8 4 8V110Z"/>'
        towers += f'<path d="M{x+4} {y}v8" stroke="#f5ddad" stroke-width="1"/>'
    return f"""<svg class="scene" viewBox="0 0 100 114" preserveAspectRatio="xMidYMid slice">
    <rect width="100" height="114" fill="{PALETTE[r]}"/>
    <circle cx="52" cy="49" r="43" fill="#fff" opacity=".08"/>
    <g stroke="#f4dfae" stroke-width=".38" fill="none">
    <circle cx="52" cy="49" r="34"/><circle cx="52" cy="49" r="30"/>
    <path d="M52 10 88 49 52 88 16 49Z M52 10V1 M52 88V105"/>
    <ellipse cx="52" cy="49" rx="48" ry="13" transform="rotate(-28 52 49)"/></g>
    <circle cx="52" cy="49" r="22" fill="#fff6df"/>
    <g fill="#182940" opacity=".65">{towers}</g>
    <path d="M0 92Q36 106 68 95T110 92V115H0Z" fill="#132138"/>
    <path d="M0 95Q36 109 68 98T110 95" stroke="#cfac69" stroke-width=".5" fill="none"/>
    </svg><span class="seal">{escape(c['template'])}</span>"""


def card(c,theme='B',image=None,person=None):
    label = person or LABELS[c['id']]
    name = escape(label['name'])
    job = escape(label['occupation'])
    art = f'<img class="scene" alt="" src="{image}">' if image else motif(c)
    costs = ''.join(icon(r)*c['cost'].get(r,0) for r in RES)
    output = ''.join(icon(r)+f'<b>×{v}</b>' for r,v in c['production'].items()) or '—'
    vp = '人数×1' if c['count_character'] else str(c['fixed_vp'])+' 点'
    description = '加入 '+ ' '.join(NAMES[r]+str(n) for r,n in c['cost'].items())
    return f"""<span class="tile {theme}"><span class="face">
    <span class="art">{art}</span>
    <span class="title"><small>{job}</small><strong>{name}</strong></span>
    <span class="recycle" title="資源化">{icon(c['recycle'])}</span>
    <span class="cost" aria-label="{description}">{costs}</span>
    <span class="band"><b>{vp}</b><span>{output}</span><small>{escape(c['id'])}</small></span>
    </span></span>"""


def study():
    photo = 'data:image/png;base64,'+b64encode((ROOT/'assets/trial11/T01.png').read_bytes()).decode()
    sample = dict(id='T01',cost=dict(MAT=2,MANA=1,KNOW=2),production=dict(KNOW=2),
                  recycle='REL',fixed_vp=3,count_character=0)
    panels = ''
    for key,title in zip('ABCD',['白磁','夜の書庫','透光','古書']):
        face = card(sample,key,'data:,',dict(name='リゼ',occupation='王立図書館の司書'))
        bands = f'<article>{face}</article>'*3
        panels += f'<section><h2>{key}　{title}</h2>{face}<div class="stack">{bands}</div></section>'
    return f"""<!doctype html><html lang="ja"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>イツハレ ｜ カード比較</title><style>{CSS} .study .scene{{content:url('{photo}')}}</style><main class="study">
    <header><strong>イツハレ　/　意匠比較</strong>ART STUDY　·　T01　 /　 63 × 88 mm</header>
    <p>同一の仮設定で比較　　左：加入コスト　　右上：資源化　　下：得点・生産・試験ID</p>
    <div class="panels">{panels}</div>{legend()}
    <p>下段は下端10 mmの露出を3枚分再現。A4横・倍率100%で印刷。人物・数値は比較専用。</p>
    <div class="ruler">50 mm</div></main></html>"""


def portraits():
    # Standalone fixtures, deliberately unrelated to C and A identifiers.
    samples = [
        ('T01','リゼ','王立図書館の司書',dict(MAT=2,MANA=1,KNOW=2),dict(KNOW=2),'REL',3,0),
        ('T02','ナギ','海辺の陶器店主',dict(MAT=2),dict(MANA=1,REN=1),'MAT',0,0),
        ('T03','ヴェラ','経営者',dict(MAT=2,MANA=2,KNOW=2,REN=2,REL=2),{},'KNOW',0,1),
    ]
    images = ''
    tiles = ''
    for tid,name,job,cost,out,recycle,vp,mult in samples:
        data = b64encode((ROOT/f'assets/trial11/{tid}.webp').read_bytes()).decode()
        images += f".{tid} img{{content:url(data:image/webp;base64,{data})}}"
        fixture = dict(id=tid,cost=cost,production=out,recycle=recycle,
                       fixed_vp=vp,count_character=mult)
        tile = card(fixture,'B','data:,',dict(name=name,occupation=job))
        tiles += f'<article class="{tid}">{tile}</article>'
    return f"""<!doctype html><html lang="ja"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>イツハレ｜人物比較</title><style>{CSS}{images}
    main{{max-width:1080px}}.trio{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}
    .mini,.stack{{width:min(100%,500px)}}.strip{{display:flex;gap:28px;align-items:center}}
    .strip>section{{flex:1;min-width:0}}.stack{{margin:0;max-width:300px}}
    .trio .scene{{object-position:center top}}
    h2{{font-size:17px}}
    @media screen and (max-width:750px){{
      .strip{{display:block}}.large{{grid-template-columns:1fr}}.mini{{gap:5px}}
    }}
    @media print{{
      @page{{size:A4 portrait;margin:0}}
      main{{padding:10mm 6mm}}.large{{grid-template-columns:repeat(3,63mm);gap:4mm}}
      .strip{{display:block}}.stack{{width:63mm}}
    }}
    </style><main><header><strong>イツハレ　/　夜の書庫</strong> B　 ·　人物比較　 /　 T01 – T03</header>
    <p>左列　加入コスト　　右上　資源化　　下端　得点・生産・試験ID</p>
    <div class="trio large">{tiles}</div>{legend()}
    <div class="strip"><section><h2>ドラフト縮小</h2><div class="trio mini">{tiles}</div></section>
    <section><h2>所属後　/　下端10 mm</h2><div class="stack">{tiles}</div></section></div>
    <p>人物・数値は比較専用。T02は作画再確認中。A4縦・倍率100%で印刷。</p>
    <div class="ruler">50 mm</div></main></html>"""
