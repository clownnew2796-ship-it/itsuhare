"""Local C2 playtest. Run with python3 -m src.table."""
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
import random
from urllib.parse import parse_qs
from .cards_ui import CSS, LABELS, ROOT, card, icon, legend, portraits, study
from .engine import Board, HAND, RES, ROUNDS, RULES, draft, produce
from .experiment import Planner
from .template_trial import profile

NAMES = RULES['resource_names']
DECK = profile('C2')
SCRIPT = (ROOT/'src/table.js').read_text()
ZOOM = '<button type="button" class="zoom">拡大・比較</button>'


def tokens(values):
    return ' '.join(f'{NAMES[r]}{values[r]}' for r in RES if values.get(r)) or 'なし'


def gallery(cards):
    return '<div class="grid">'+''.join('<article class="entry">'+card(c)+ZOOM+'</article>' for c in cards)+'</div>'


def board_view(b):
    bands = ''.join('<article>'+card(c)+'</article>' for c in b.joined)
    return (f'<div class="board"><div class="stack">{bands}</div></div>'
            + '<details><summary>所属カードを展開</summary>'+gallery(b.joined)+'</details>') if bands else ''


def breakdown(b):
    fixed = sum(c['fixed_vp'] for c in b.joined)
    result = f'固定 {fixed}点 ・ 人数倍率 {b.score()-fixed}点'
    if b.score():
        def points(c):
            return c['fixed_vp'] + len(b.joined)*c['count_character']
        best = max(b.joined,key=points)
        result += f"　最多得点 {escape(LABELS[best['id']]['name'])} {points(best)}点"
    return result


class Pause(Exception):
    pass


class Table:
    def __init__(self,seed,actions):
        self.seed = seed
        self.actions = actions
        self.index = 0
        self.boards = [Board(),Board()]
        self.turn = 1
        self.revealed = []
        self.stage = '計画'
        self.log = []
        self.losses = [0,0,0,0]

    def frame(self,body):
        scores = ''
        details = ''
        for name,b in zip(('あなた','CPU'),self.boards):
            scores += (f'<div><b>{name}　{b.score()}点</b>　加入 {len(b.joined)}　予定 {len(b.pending)}'
                       f'<br>残余 {b.surplus}/5　万能 {b.wild}<br><small>生産　'
                       + ''.join(icon(r)+str(b.output(r)) for r in RES)
                       + f'</small><small>{breakdown(b)}</small></div>')
            details += f'<details><summary>{name}の所属・加入予定</summary>'+board_view(b)
            details += ''.join(f"<p>{cid}　残り {tokens(needs)}</p>" for cid,(_,needs) in b.pending.items())
            details += '</details>'
        details += (f"<p>あなたの累計余剰（万能変換前）　資源化 {self.losses[0]} ／ "
                    f"生産・種類不一致 {self.losses[1]} ／ 生産・予定なし {self.losses[2]} ／ 任意の見送り {self.losses[3]}</p>")
        return f"""<!doctype html><html lang="ja"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>イツハレ｜C2 試遊</title>
<style>{CSS}</style><main><header><strong>イツハレ　/　C2 試遊</strong>
<span>第 {self.turn} / 4 ラウンド　山順 {self.seed}</span><a href="/design" target="_blank">カード4案</a><a href="/portraits" target="_blank">人物比較</a><a href="/">新しい対戦</a></header>
<section class="scores">{scores}</section>{legend()}
<small>左列は加入コスト、右上は資源化、下段は得点・生産・ID。中央のPT番号は仮性能の種類です。</small>
{body}{details}
<details><summary>あなたの生産履歴</summary><div class="history">{'<br>'.join(self.log)}</div></details>
<details><summary>遊び方・試験条件</summary>各ラウンド7枚から1枚ずつ同時に選び、残りを交換します。
加入予定にしないカードは各1資源に変換。コストを満たすと即加入し、後続の生産に参加します。
物資→魔力→知識→名声→秘宝の順に生産。余剰5で万能1。未完成は持越し。
4ラウンド後に所属の得点を比較します。名称・性能は仮設定。CPUは固定点優先です。</details></main>
<dialog aria-label="カード比較"><section></section><div class="row"><button class="pin action"></button>
<form method="dialog"><button class="action">閉じる</button></form></div></dialog>
<script>{SCRIPT}</script></html>"""

    def ask(self,heading,options,plan=False):
        if self.index < len(self.actions):
            value = self.actions[self.index]
            self.index += 1
            if plan:
                chosen = value.split(',') if value else []
                if set(chosen)<=options.keys():
                    return chosen
            elif value in options:
                return value
            raise ValueError('Invalid move')
        items = ''
        for key,text in options.items():
            if key == 'pass':
                items += f'<button name="move" value="pass">{text}</button>'
                continue
            items += '<div class="entry">'
            if plan:
                items += f'<label><input type="checkbox" name="keep" value="{key}"><span></span>{text}</label>'
            else:
                items += f'<button name="move" value="{key}">{text}</button>'
            items += ZOOM+'</div>'
        submit = '<button class="action" name="move" value="plan">計画を確定</button>' if plan else ''
        history = escape('|'.join(self.actions))
        body = f"""{heading}<form method="post"><input type="hidden" name="seed" value="{self.seed}">
<input type="hidden" name="history" value="{history}"><div class="grid">{items}</div>{submit}</form>"""
        if self.revealed:
            body += '<details><summary>今回の公開札（あなた → CPU）</summary>'
            body += ''.join(gallery(h) for h in self.revealed)+'</details>'
        raise Pause(self.frame(body))

    def pick(self,hand,own,opp):
        self.revealed = [own,opp]
        msg = f'<h2>ドラフト　{len(own)+1} / 7</h2>1枚選ぶと残りを交換します。'
        if opp:
            msg += f"　CPUの直前の選択　{opp[-1]['id']} {escape(LABELS[opp[-1]['id']]['name'])}"
        key = self.ask(msg,{c['id']:card(c) for c in hand})
        return next(i for i,c in enumerate(hand) if c['id']==key)

    def pay(self,b,r):
        options = {}
        for cid,(c,needs) in b.pending.items():
            for k,v in needs.items():
                if v and r in (None,k):
                    options[cid+k] = f"<b>{NAMES[k]}を置く</b>残り {tokens(needs)}<br>"+card(c)
        if not options:
            if r is not None:
                self.losses[0 if self.stage=='計画' else (1 if b.pending else 2)] += 1
            return None
        options['pass'] = '万能を持ち越す' if r is None else '残余に送る'
        key = self.ask(f"<h2>{icon(r) if r else ''} {self.stage}　{NAMES.get(r,'万能')} 1個の配置</h2>",options)
        if key=='pass':
            if r is not None:
                self.losses[3] += 1
            return None
        return key[:4],key[4:]

    def run(self):
        deck = DECK.copy()
        random.Random(self.seed).shuffle(deck)
        player,cpu = self.boards
        bot = Planner('fixed')
        for self.turn in range(1,ROUNDS+1):
            end = self.turn*HAND*2
            picks = draft(deck[end-HAND*2:end],[self.pick,
                lambda h,a,o: bot.pick(cpu,self.turn,h,a,o)])
            self.revealed = picks
            keep = self.ask('<h2>加入計画</h2>加入予定にする札を選択。未選択は資源化します。確定後の変更はできません。',
                            {c['id']:card(c) for c in picks[0]},True)
            self.stage = '計画'
            resources = player.plan(picks[0],keep)
            other = cpu.plan(picks[1],bot.keep(cpu,self.turn,picks[1]))
            player.allocate(resources,self.pay)
            cpu.allocate(other,bot.target)
            initial = {r:player.output(r) for r in RES}
            joined = len(player.joined)
            self.log.append(f'第{self.turn}ラウンド')
            def stage(resource):
                amount = player.output(resource)
                bonus = amount-initial[resource]
                self.log.append(f'{NAMES[resource]} {amount}' + (f'（連鎖 +{bonus}）' if bonus else ''))
                self.stage = NAMES[resource]+'生産'
            produce(self.boards,[self.pay,bot.target],on_step=stage)
            for c in player.joined[joined:]:
                self.log.append('生産中に加入　'+escape(LABELS[c['id']]['name']))
        delta = player.score()-cpu.score()
        result = '共同勝利' if not delta else ('あなたの勝利' if delta>0 else 'CPUの勝利')
        return self.frame(f'<h2>対戦終了　{result}</h2><a href="/?seed={self.seed}">同じ山順で再戦</a>')


def render(seed,actions):
    try:
        return Table(seed,actions).run()
    except Pause as stop:
        return stop.args[0]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.partition("?")[0]=="/portraits":
            return self.send_content(portraits().encode())
        if self.path.partition('?')[0]=='/design':
            return self.send_content(study().encode())
        self.respond(parse_qs(self.path.partition('?')[2]),False)

    def do_POST(self):
        try:
            size = int(self.headers.get('Content-Length','0'))
        except ValueError:
            return self.send_error(400)
        if not 0<size<=8192:
            return self.send_error(400)
        self.respond(parse_qs(self.rfile.read(size).decode('ascii',errors='replace'),keep_blank_values=True),True)

    def respond(self,fields,post):
        try:
            seed = int(fields.get('seed',[random.randrange(1000000)])[0])
            actions = []
            if post:
                history = fields['history'][0]
                actions = history.split('|') if history else []
                move = fields['move'][0]
                actions.append(','.join(fields.get('keep',[])) if move=='plan' else move)
            content = render(seed,actions).encode()
        except (ValueError,KeyError):
            return self.send_error(400)
        self.send_content(content)

    def send_content(self,content):
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Length',str(len(content)))
        self.end_headers()
        self.wfile.write(content)


if __name__=='__main__':
    HTTPServer(('127.0.0.1',8080),Handler).serve_forever()
