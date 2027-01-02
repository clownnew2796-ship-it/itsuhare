// G3d independent production snapshot exploration. No canonical data edits.
// git fetch origin characters/cp-char-001-002
// node tools/run_g3d_production.js
const {execFileSync}=require("node:child_process");
const ref="eeace423fce41b099e2749d549d113ea1d240959";
const read=p=>execFileSync("git",["show",ref+":"+p],{encoding:"utf8"});
const lines=read("scripts/b2_full_round_diagnostic.js").split("\n");
if(!lines[1].startsWith("const profiles="))throw Error("pinned format");
const base=JSON.parse(lines[1].slice(15).replace(/;$/,"")).B10;
const w=JSON.parse(read("data/proposals/W5-five-color-strategy-comparison.json"));
const res=["MAT","MANA","KNOW","REN","REL"],vec=o=>res.map(k=>o[k]||0),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),clone=x=>JSON.parse(JSON.stringify(x));
const variants={BASE:base};
for(const [key,ids] of [["D099",["C099"]],["D107",["C107"]],["DALL",["C099","C107"]]]){
 let cards=clone(base);
 for(const id of ids){const q=w.patches.find(x=>x.group==="D"&&x.id===id),c=cards.find(x=>x.id===id);
 if(!eq(c.cost,vec(q.before.cost))||!eq(c.out,vec(q.before.production))||c.vp!==q.before.fixed_vp||c.co!==q.before.count_character||res[c.rec]!==q.before.recycle)throw Error(id);
 c.out=vec(q.delta.production);c.effect=clone(q.effect);
 }variants[key]=cards;
}
let source=lines.slice(2).join("\n").split(" // small hand-crafted regression")[0];
function rep(a,b){if(source.split(a).length!==2)throw Error("anchor: "+a);source=source.replace(a,b);}
rep("const score=b=>",`const count=(b,a)=>b.joined.reduce((s,c)=>s+(c.attr===a),0);
 function extra(b,c,k){const e=c.effect;if(!e)return 0;if(e.kind!=="attribute_production")throw Error(e.kind);if(["MAT","MANA","KNOW","REN","REL"][k]!==e.resource)return 0;return Math.min(e.cap,e.per*count(b,e.attribute));}
 function output(b,k){return b.out[k]+b.joined.reduce((s,c)=>s+extra(b,c,k),0);}
 function income(b,c){const e=c.effect;return c.income+(e?Math.min(e.cap,e.per*(count(b,e.attribute)+(c.attr===e.attribute?1:0))):0);}
 const score=b=>`);
rep("const styleFor=(s,b,t)=>s!==\"dynamic\"?s:t>=3||sum(b.out)>=7||(b.pending.some(x=>x.c.vp||x.c.co)&&sum(b.out)>=5)?\"fixed\":\"growth\";",'const styleFor=(s,b,t)=>{const cap=sum([0,1,2,3,4].map(k=>output(b,k)));return s!=="dynamic"?s:t>=3||cap>=7||(b.pending.some(x=>x.c.vp||x.c.co)&&cap>=5)?"fixed":"growth";};');
rep('c.income*(4-t)','income(b,c)*(4-t)');
rep('p.n[h]-b.out[h]>=p.n[r]-b.out[r]','p.n[h]-output(b,h)>=p.n[r]-output(b,r)');
rep('const initial=b.out.slice();','const initial=[0,1,2,3,4].map(k=>output(b,k));');
rep('const n=b.out[k];if(track){track.prod[k]+=n;track.chain+=n-initial[k]}','const n=output(b,k);if(track){track.prod[k]+=n;track.chain+=n-initial[k];for(const c of b.joined){if(c.effect)track.events[c.id].out+=extra(b,c,k);else if(c.id==="C099"||c.id==="C107")track.events[c.id].out+=c.out[k];}}');
rep("picked:0,discard:0","picked:0,discard:0,events:{}");
rep("ts[j].picked+=7;ts[j].discard+=7-bits(m);","ts[j].picked+=7;ts[j].discard+=7-bits(m);owned[j].forEach((c,i)=>{ts[j].events[c.id]={kept:!!(m>>i&1),joined:false,out:0}});");
rep("if(track)track.joinByRound.push(b.joined.length-old);","if(track){track.joinByRound.push(b.joined.length-old);for(const c of b.joined.slice(old))track.events[c.id].joined=true;}");
source+=`
const fixture=(id,attr,cost,effect)=>({id,attr,cost,price:sum(cost),out:zero(),rec:0,vp:0,co:0,income:0,effect});
const e={kind:"attribute_production",attribute:"英知",resource:"KNOW",per:1,cap:4};
const checks=[];
function check(name,test){if(!test)throw Error(name);checks.push(name);}
let b=newBoard(),m=fixture("M","英知",[0,0,1,0,0],e);
check("unjoined excluded",output(b,2)===1);
b.joined.push(m);
check("self included",output(b,2)===2);
let a=fixture("A","英知",[0,0,1,0,0]),z=fixture("Z","技巧",[0,0,2,0,0]);
runRound(b,[a,z],3,null,1);
check("same step not restarted",b.joined.some(c=>c.id==="A")&&b.pending.find(p=>p.c.id==="Z").left===1&&output(b,2)===3);
b=newBoard();b.joined.push(m);a=fixture("A","英知",[1,0,0,0,0]);z=fixture("Z","技巧",[0,0,3,0,0]);runRound(b,[a,z],3,null,1);
check("earlier join updates later output",b.joined.some(c=>c.id==="Z"));
b=newBoard();b.joined.push(m,...Array.from({length:6},(_,i)=>fixture("Q"+i,"英知",[1,0,0,0,0])));
check("cap",output(b,2)===5);
check("other color not counted",output(b,0)===2);
const original=copy(b);runRound(copy(b),[],0,null,1);check("preview immutable",JSON.stringify(b)===JSON.stringify(original));
const rows=[];for(const [profile,cards] of Object.entries(profiles))for(const pair of [["growth","fixed"],["dynamic","fixed"],["growth","dynamic"]])for(const seed of seeds){const ord=shuffle(seed);for(const seat of [0,1]){const styles=seat===0?pair:pair.slice().reverse();const z=game(cards,ord,10,styles);rows.push({profile,seed,pair:pair.join("/"),seat,a:z[seat],b:z[1-seat]})}}return {checks,rows};}
return simulate(profiles,seeds);`;
const seeds=Array.from({length:40},(_,i)=>754000+i);
const result=new Function("profiles","seeds",source)(variants,seeds);
console.log(JSON.stringify({ref,seeds,...result},null,2));
