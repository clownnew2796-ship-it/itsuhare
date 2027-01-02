// G3b: independent numeric and score-effect exploration, no game-data writes.
// git fetch origin characters/cp-char-001-002
// node tools/run_g3b_exploration.js numeric|score > result.json
const {execFileSync}=require("node:child_process");
const ref="eeace423fce41b099e2749d549d113ea1d240959";
const read=p=>execFileSync("git",["show",ref+":"+p],{encoding:"utf8"});
const lines=read("scripts/b2_full_round_diagnostic.js").split("\n");
if(!lines[1].startsWith("const profiles="))throw Error("pinned profile format");
const base=JSON.parse(lines[1].slice(15).replace(/;$/,"")).B10;
const w=JSON.parse(read("data/proposals/W5-five-color-strategy-comparison.json"));
const overlay=JSON.parse(read("data/proposals/W4B-occupation-balance-overlay.json"));
const res=["MAT","MANA","KNOW","REN","REL"],vec=o=>res.map(k=>o[k]||0);
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),clone=x=>JSON.parse(JSON.stringify(x));
const mode=process.argv[2]||"numeric";
if(!["numeric","score"].includes(mode))throw Error("mode");
for(const c of base){const x=overlay.rows.find(r=>r.id===c.id);if(!x||c.attr!==x.attribute||!eq(c.cost,vec(x.performance.cost))||!eq(c.out,vec(x.performance.production))||res[c.rec]!==x.performance.recycle||c.vp!==x.performance.fixed_vp||c.co!==x.performance.count_character)throw Error(c.id);}
const variants=mode==="numeric"?{B10:base,G3E:clone(base)}:{W50:base};
if(mode==="numeric")for(const [id,k] of [["C013",4],["C017",3],["C061",3],["C067",4],["C078",3],["C090",4]]){const c=variants.G3E.find(x=>x.id===id);if(c.out[2]!==2)throw Error(id);c.out[2]--;c.out[k]++;}
for(const key of mode==="numeric"?["W5P","W5K","W5PK","W5L"]:["W5M","W5W","W5T","W5S","W5ML"]){
const cards=clone(base);
for(const q of w.patches.filter(x=>w.variants[key].groups.includes(x.group))){
 const c=cards.find(x=>x.id===q.id),b=base.find(x=>x.id===q.id);
 if(!eq(b.cost,vec(q.before.cost))||!eq(b.out,vec(q.before.production))||b.vp!==q.before.fixed_vp||b.co!==q.before.count_character||res[b.rec]!==q.before.recycle)throw Error(q.id+" before");
 if(q.delta.cost)c.cost=vec(q.delta.cost);if(q.delta.production)c.out=vec(q.delta.production);
 if("count_character" in q.delta)c.co=q.delta.count_character;if("fixed_vp" in q.delta)c.vp=q.delta.fixed_vp;
 if(q.effect)c.effect=q.effect;
}variants[key]=cards;
}
let source=lines.slice(2).join("\n").split(" // small hand-crafted regression")[0];
function rep(a,b){if(source.split(a).length!==2)throw Error("anchor: "+a);source=source.replace(a,b);}
if(mode==="score"){
rep("const score=b=>b.joined.reduce((s,c)=>s+c.vp+c.co*b.joined.length,0);",`const count=(b,a)=>b.joined.filter(c=>c.attr===a).length;
 function effectScore(b,c){const e=c.effect;if(!e)return 0;let n;if(e.kind==="attribute_score")n=count(b,e.attribute);else if(e.kind==="total_character_score")n=b.joined.length;else if(e.kind==="complete_attribute_set_score")n=Math.min(...e.attributes.map(a=>count(b,a)));else throw Error(e.kind);return Math.min(e.cap,e.per*n)}
 const score=b=>b.joined.reduce((s,c)=>s+c.vp+c.co*b.joined.length+effectScore(b,c),0);
 function forecast(b,t,c){const e=c.effect;if(!e)return 0;const n=b.joined.length,remaining=2*(5-t),project=a=>count(b,a)+(c.attr===a?1:0)+Math.max(0,remaining-1)*(count(b,a)+1)/(n+5);let v;if(e.kind==="attribute_score")v=project(e.attribute);else if(e.kind==="total_character_score")v=n+remaining;else if(e.kind==="complete_attribute_set_score")v=Math.min(...e.attributes.map(project));else throw Error(e.kind);return Math.min(e.cap,e.per*v)}
 if(effectScore({joined:[{attr:"英知"},{attr:"英知"}]},{effect:{kind:"attribute_score",attribute:"英知",per:2,cap:3}})!==3)throw Error("cap");
 if(effectScore({joined:[{attr:"英知"},{attr:"技巧"}]},{effect:{kind:"complete_attribute_set_score",attributes:["英知","技巧","献身"],per:10,cap:30}})!==0)throw Error("set");`);
rep("x.c.vp||x.c.co","x.c.vp||x.c.co||x.c.effect");
rep('(c.vp+(s==="growth"?1:.5)*c.co','(c.vp+(s==="growth"?1:.5)*forecast(b,t,c)+(s==="growth"?1:.5)*c.co');
}
rep("picked:0,discard:0","picked:0,discard:0,events:{}");
rep("ts[j].picked+=7;ts[j].discard+=7-bits(m);","ts[j].picked+=7;ts[j].discard+=7-bits(m);owned[j].forEach((c,i)=>{ts[j].events[c.id]={kept:!!(m>>i&1),joined:false,points:0,oldPoints:0}});");
if(mode==="numeric")rep("if(track)track.joinByRound.push(b.joined.length-old);","if(track){track.joinByRound.push(b.joined.length-old);for(const c of b.joined.slice(old))track.events[c.id].joined=true;}");
else rep("return {...s,gap,score:score(b)","for(const c of b.joined){let e=s.events[c.id];e.joined=true;e.points=c.vp+c.co*b.joined.length+effectScore(b,c);e.oldPoints=c.vp+c.co*b.joined.length;}return {...s,gap,score:score(b)");
const seeds=Array.from({length:mode==="numeric"?60:40},(_,i)=>(mode==="numeric"?749000:750000)+i);
source+="\nconst rows=[];for(const [profile,cards] of Object.entries(profiles))for(const pair of [['growth','fixed'],['dynamic','fixed'],['growth','dynamic']])for(const seed of seeds){const ord=shuffle(seed);for(const seat of [0,1]){const styles=seat===0?pair:pair.slice().reverse();const z=game(cards,ord,10,styles);rows.push({profile,seed,pair:pair.join('/'),seat,a:z[seat],b:z[1-seat]})}}return rows;}\nreturn simulate(profiles,seeds);";
const rows=new Function("profiles","seeds",source)(variants,seeds);
console.log(JSON.stringify({ref,mode,seeds,rows},null,2));
