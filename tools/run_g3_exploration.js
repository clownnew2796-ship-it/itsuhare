// G3 exploratory runner; pinned independent JS model; no game data writes.
// git fetch origin characters/cp-char-001-002
// node tools/run_g3_exploration.js middle|early|diagnosis
const {execFileSync}=require("node:child_process");
const ref="eeace423fce41b099e2749d549d113ea1d240959";
const raw=execFileSync("git",["show",ref+":scripts/b2_full_round_diagnostic.js"],{encoding:"utf8"});
const lines=raw.split("\n");if(!lines[1].startsWith("const profiles="))throw Error("pinned format");
const base=JSON.parse(lines[1].slice(15).replace(/;$/,"")).B10;
const middle=[["C039",3],["C042",4],["C183",4],["C184",3],["C188",4]];
const demand=[["C052",4,2],["C055",4,2],["C189",0,1],["C190",0,1],["C197",0,1]];
const early=[["C013",4],["C017",3],["C061",3],["C067",4],["C078",3],["C090",4]];
const protectedIds=new Set(["C003","C004","C007","C014","C015","C021","C033","C035","C036","C037","C045","C058","C060","C066","C076","C098","C125","C138","C144","C148","C025","C030","C099","C107","C059","C143","C130","C192","C196","C142","C103","C109","C186","C111","C116","C120","C044","C126","C175","C043","C046","C128","C049","C137","C136"]);
function variant(supply,needs){const cards=JSON.parse(JSON.stringify(base)),idx=new Map(cards.map(x=>[x.id,x]));
 for(const [id,k] of supply){let c=idx.get(id);if(protectedIds.has(id)||c.out[2]<2)throw Error(id);c.out[2]--;c.out[k]++}
 for(const [id,k,n] of needs){let c=idx.get(id);if(protectedIds.has(id)||c.cost[k]<n)throw Error(id);c.cost[k]-=n;c.cost[2]+=n}
 return cards;
}
const mode=process.argv[2]||"middle";
if(!["middle","early","diagnosis"].includes(mode))throw Error("invalid mode");
let source=lines.slice(2).join("\n").split(" // small hand-crafted regression")[0];
function rep(a,b){if(source.split(a).length!==2)throw Error("anchor: "+a);source=source.replace(a,b)}
if(mode==="diagnosis"){
 rep("if(track)track.waste[k]++}}","if(track){track.waste[k]++;if(k===2){track.greenWasteProd++;if(b.pending.length)track.greenMismatch++;else track.greenIdle++;}}}}");
 rep("if(best<0){if(track)track.waste[k]++;","if(best<0){if(track){track.waste[k]++;if(k===2)track.greenWasteRecycle++;}");
 rep("if(track)track.joinByRound.push(b.joined.length-old);","if(track){track.joinByRound.push(b.joined.length-old);for(const c of b.joined.slice(old))track.events[c.id].joined=t;}");
 rep("if(track){track.prod[k]+=n;track.chain+=n-initial[k]}","if(track){track.prod[k]+=n;track.chain+=n-initial[k];if(k===2){for(const c of b.joined)track.events[c.id].greenOut+=c.out[k];}}");
 rep("picked:0,discard:0","picked:0,discard:0,events:{},greenWasteProd:0,greenWasteRecycle:0,greenMismatch:0,greenIdle:0");
 rep("ts[j].picked+=7;ts[j].discard+=7-bits(m);","ts[j].picked+=7;ts[j].discard+=7-bits(m);owned[j].forEach((c,i)=>{ts[j].events[c.id]={picked:t,kept:!!(m>>i&1),joined:0,greenOut:0,greenCost:c.cost[2]}});");
}
if(mode==="early")rep('s!=="dynamic"?s:', 's==="switch2"?(t>=2?"fixed":"growth"):s!=="dynamic"?s:');
const variants=mode==="middle"?{G30:base,G3S:variant(middle,[]),G3D:variant([],demand),G3SD:variant(middle,demand)}:mode==="early"?{G30:base,G3E:variant(early,[])}:{G30:base};
const pairs=[["growth","fixed"],["dynamic","fixed"],["growth","dynamic"]];if(mode==="early")pairs.push(["dynamic","switch2"]);
const start={diagnosis:746000,middle:747000,early:748000}[mode],seeds=Array.from({length:60},(_,i)=>start+i);
source+="\nconst rows=[];for(const [profile,cards] of Object.entries(profiles))for(const pair of pairs)for(const seed of seeds){const ord=shuffle(seed);for(const seat of [0,1]){const styles=seat===0?pair:pair.slice().reverse();const z=game(cards,ord,10,styles);rows.push({profile,seed,pair:pair.join('/'),seat,a:z[seat],b:z[1-seat]})}}return rows;}\nreturn simulate(profiles,seeds);";
const rows=new Function("profiles","seeds","pairs",source)(variants,seeds,pairs);
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length,rd=x=>+x.toFixed(4);
const ci=a=>{let m=mean(a),se=Math.sqrt(a.reduce((s,x)=>s+(x-m)**2,0)/(a.length-1)/a.length);return [rd(m-2.001*se),rd(m+2.001*se)]};
const margin=x=>x.a.score-x.b.score,green=x=>(x.a.waste[2]+x.b.waste[2])/2;
const groups={};for(const x of rows)(groups[x.profile+"|"+x.pair]??=[]).push(x);
const agg=(g,f)=>rd(mean(g.map(f)));const summary=[];
for(const [k,v] of Object.entries(groups)){let [key,pair]=k.split("|"),b=groups["G30|"+pair];const paired=f=>seeds.map(seed=>mean(v.filter(x=>x.seed===seed).map(f))-mean(b.filter(x=>x.seed===seed).map(f)));
summary.push({key,pair,n:v.length,a:agg(v,x=>x.a.score),b:agg(v,x=>x.b.score),margin:agg(v,margin),marginOwnCI:ci(seeds.map(seed=>mean(v.filter(x=>x.seed===seed).map(margin)))),win:agg(v,x=>margin(x)>0?1:margin(x)===0?.5:0),r1two:agg(v,x=>(+(x.a.joinByRound[0]>=2)+ +(x.b.joinByRound[0]>=2))/2),waste:[0,1,2,3,4].map(i=>agg(v,x=>(x.a.waste[i]+x.b.waste[i])/2)),greenDiff:rd(mean(paired(green))),greenCI:ci(paired(green)),marginDiff:rd(mean(paired(margin))),marginCI:ci(paired(margin))})}
console.log(JSON.stringify({ref,mode,seeds,summary,rows},null,2));
