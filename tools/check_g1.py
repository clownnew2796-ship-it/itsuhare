"""G1 parity check: Python B01 vs pinned standalone B2 JS, common explicit decks.
Run from root: git fetch origin characters/cp-char-001-002
python3 -m tools.check_g1
Node.js required. No game data changes."""
import json
import random
import subprocess
from src.audit37 import Exclusive, mode
from src.engine import Board, RES, draft
from src.template_trial import profile

JS_REF = "eeace423fce41b099e2749d549d113ea1d240959"
STYLES = [("growth","fixed"),("fixed","growth"),("dynamic","fixed"),
          ("fixed","dynamic"),("growth","dynamic"),("dynamic","growth")]

def trace_py(deck, styles):
    boards = [Board(), Board()]
    trace = []
    for t in range(1,5):
        bots = [Exclusive(mode(s,b,t)) for s,b in zip(styles,boards)]
        hands = draft(deck[14*t-14:14*t], [
            lambda h,a,o,i=i: bots[i].pick(boards[i],t,h,a,o) for i in range(2)])
        for i,(b,bot,hand) in enumerate(zip(boards,bots,hands)):
            keep = bot.keep(b,t,hand)
            b.allocate(b.plan(hand,keep),bot.target)
            for r in RES:
                b.allocate([r]*b.output(r),bot.target)
            trace.append([t,i,bot.style,[c["id"] for c in hand],list(keep),
                          [c["id"] for c in b.joined],
                          [[cid,[n.get(r,0) for r in RES]] for cid,(_,n) in b.pending.items()],
                          b.surplus,b.wild,b.score()])
    return trace

def replace_once(s,old,new):
    if s.count(old)!=1:
        raise ValueError("Pinned JS adapter anchor changed: "+old)
    return s.replace(old,new,1)

def js_adapter():
    raw = subprocess.check_output(["git","show",JS_REF+":scripts/b2_full_round_diagnostic.js"],text=True)
    lines=raw.splitlines()
    if not lines[1].startswith("const profiles="):
        raise ValueError("Unexpected embedded profiles")
    embedded=json.loads(lines[1][len("const profiles="):].rstrip(";"))
    src="\n".join(lines[2:]).split(" // small hand-crafted regression")[0]
    for old,new in [
        ("const start=(t-1)*20;","const start=(t-1)*14;"),
        ("start+10,start+10+mode","start+7,start+7+mode"),
        ("const used=new Set;","const trace=[];const used=new Set;"),
        ("runRound(bs[j],owned[j],m,ts[j],t)",
         "runRound(bs[j],owned[j],m,ts[j],t);trace.push([t,j,st[j],owned[j].map(c=>c.id),owned[j].filter((_,i)=>m>>i&1).map(c=>c.id).sort(),bs[j].joined.map(c=>c.id),bs[j].pending.map(p=>[p.c.id,p.n.slice()]),bs[j].surplus,bs[j].wild,score(bs[j])])"),
        ("return bs.map((b,j)=>{","return {trace,stats:bs.map((b,j)=>{"),
        ("surplusEnd:b.surplus}})\n }","surplusEnd:b.surplus}})}\n }"),
    ]:
        src=replace_once(src,old,new)
    src+="""
 const byId=new Map(profiles.C2.map((c,i)=>[c.id,i]));
 return seeds.map(job=>game(profiles.C2,job.ids.map(id=>byId.get(id)),7,job.styles).trace);
}
const input=JSON.parse(require('fs').readFileSync(0,'utf8'));
console.log(JSON.stringify(simulate({C2:input.cards},input.jobs)));
"""
    return embedded["C2"],src

def check():
    cards,src=js_adapter()
    py=profile("C2")
    by_id={c["id"]:c for c in py}
    assert len(cards)==len(by_id)==200 and {c["id"] for c in cards}==set(by_id)
    for c in cards:
        p=by_id[c["id"]]
        assert [c["cost"],c["out"],c["rec"],c["vp"],c["co"]]==[
            [p["cost"].get(r,0) for r in RES],[p["production"].get(r,0) for r in RES],
            RES.index(p["recycle"]),p["fixed_vp"],p["count_character"]],c["id"]
    # One fixed exploratory deck previously checked; then independent Python shuffles.
    fixed=[167,168,30,59,113,177,76,79,181,22,20,136,188,33,100,182,97,92,142,70,152,69,116,48,15,86,138,42,101,23,148,46,10,163,49,115,112,62,56,91,52,87,110,159,157,153,120,80,47,122,134,158,90,81,34,14]
    decks=[[f"C{i:03}" for i in fixed]]
    for seed in (743001,743002,743003,743004):
        ids=sorted(by_id)
        random.Random(seed).shuffle(ids)
        decks.append(ids[:56])
    jobs=[{"ids":ids,"styles":styles} for ids in decks for styles in STYLES]
    actual=json.loads(subprocess.check_output(["node","-e",src],input=json.dumps({"cards":cards,"jobs":jobs}),text=True))
    assert len(actual)==len(jobs)
    for i,(job,got) in enumerate(zip(jobs,actual,strict=True)):
        expected=trace_py([by_id[x] for x in job["ids"]],job["styles"])
        if got!=expected:
            for j,(a,b) in enumerate(zip(expected,got)):
                if a!=b:
                    raise AssertionError(json.dumps({"job":i,"row":j,"python":a,"js":b}))
            raise AssertionError("Trace length mismatch")
    print(f"PASS: 200 cards, {len(jobs)} games, {8*len(jobs)} round-seat rows")

if __name__=="__main__":
    check()
