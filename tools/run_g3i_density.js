// G3i bounded production and final achievement alternatives. No changes to canonical card data.
// git fetch origin characters/cp-char-001-002
// node tools/run_g3i_density.js [start] [count] > result.json
const {execFileSync}=require("node:child_process");
const ref="eeace423fce41b099e2749d549d113ea1d240959";
const read=p=>execFileSync("git",["show",ref+":"+p],{encoding:"utf8"});
const lines=read("scripts/b2_full_round_diagnostic.js").split("\n");
if(!lines[1].startsWith("const profiles="))throw Error("pinned format");
const base=JSON.parse(lines[1].slice(15).replace(/;$/,"")).B10;
const w=JSON.parse(read("data/proposals/W6-score-exit-redundancy.json"));
const w5=JSON.parse(read("data/proposals/W5-five-color-strategy-comparison.json"));
const overlay=JSON.parse(read("data/proposals/W4B-occupation-balance-overlay.json"));
const res=["MAT","MANA","KNOW","REN","REL"],vec=o=>res.map(k=>o[k]||0),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),clone=x=>JSON.parse(JSON.stringify(x));
for(const c of base){let x=overlay.rows.find(r=>r.id===c.id);if(!x||c.attr!==x.attribute||!eq(c.cost,vec(x.performance.cost))||!eq(c.out,vec(x.performance.production))||res[c.rec]!==x.performance.recycle||c.vp!==x.performance.fixed_vp||c.co!==x.performance.count_character)throw Error(c.id);}
const variants={};
for(const key of ["MIX","X5","X5L"]){
 const cards=clone(base);
 if(true)for(const [id,k] of [["C013",4],["C017",3],["C061",3],["C067",4],["C078",3],["C090",4]]){const c=cards.find(x=>x.id===id);if(c.out[2]!==2)throw Error(id);c.out[2]--;c.out[k]++;}
 if(key==="BASE"||key==="G3E"){variants[key]=cards;continue;}
 for(const q of w.patches.filter(x=>x.attribute!=="神秘")){
  const c=cards.find(x=>x.id===q.id);
  if(!eq(c.cost,vec(q.before.cost))||!eq(c.out,vec(q.before.production))||c.vp!==q.before.fixed_vp||c.co!==q.before.count_character||res[c.rec]!==q.before.recycle)throw Error(q.id);
  if(q.id==="C128"&&key!=="YTRI")continue;
  c.vp=Math.floor(q.before.fixed_vp/2);c.effect=clone(q.effect);
  c.effect.cap=Math.min(q.effect.cap,q.before.fixed_vp+(Object.keys(q.before.production).length?2:3))-c.vp;
  if(q.id==="C046"&&key!=="YTRI")c.effect={kind:"attribute_score",attribute:"社交",per:2,cap:6};
  if(q.id==="C043"&&key!=="YTRI")c.effect={kind:"complete_attribute_set_score",attributes:["社交",{"C043":"技巧","C046":"英知","C128":"神秘"}[q.id]],per:3,cap:6};
 }
 if(key!=="COMBO"){
  for(const q of w5.patches.filter(x=>["M","W","S"].includes(x.group))){
   const c=cards.find(x=>x.id===q.id);
   if(!eq(c.cost,vec(q.before.cost))||!eq(c.out,vec(q.before.production))||c.vp!==q.before.fixed_vp||c.co!==q.before.count_character||res[c.rec]!==q.before.recycle)throw Error(q.id);
   c.co=0;c.vp=q.id==="C142"?6:4;c.effect=clone(q.effect);
   c.effect.per=q.id==="C142"?(key!=="COMBO"?12:9):(key!=="COMBO"?4:3);
   c.effect.cap=(key!=="COMBO"?32:24)-c.vp;
  }
  if(key==="H24P")for(const q of w5.patches.filter(x=>x.group==="P")){
   const c=cards.find(x=>x.id===q.id);
   if(!eq(c.out,vec(q.before.production))||!eq(c.cost,vec(q.before.cost)))throw Error(q.id);
   c.out=vec(q.delta.production);
  }
 }
 if(key!=="MIX")for(const [id,attr,old,baseVP] of [["C057","献身",10,6],["C191","技巧",12,6],["C051","英知",11,6],["C147","社交",12,6],["C193","神秘",14,8]]){
  const c=cards.find(x=>x.id===id);if(c.attr!==attr||c.vp!==old||c.co!==0||c.effect||c.out.some(Boolean))throw Error(id);
  c.vp=baseVP;c.effect={kind:"attribute_score",attribute:attr,per:3,cap:26-baseVP};
 }
 variants[key]=cards;
}
let source=lines.slice(2).join("\n").split(" // small hand-crafted regression")[0];function rep(a,b){if(source.split(a).length!==2)throw Error(a);source=source.replace(a,b)}
rep("const score=b=>b.joined.reduce((s,c)=>s+c.vp+c.co*b.joined.length,0);",`const count=(b,a)=>b.joined.filter(c=>c.attr===a).length;
 function effectScore(b,c){const e=c.effect;if(!e)return 0;let n;if(e.kind==="attribute_score")n=count(b,e.attribute);else if(e.kind==="total_character_score")n=b.joined.length;else if(e.kind==="complete_attribute_set_score")n=Math.min(...e.attributes.map(a=>count(b,a)));else throw Error(e.kind);return Math.min(e.cap,e.per*n)}
 const score=b=>b.joined.reduce((s,c)=>s+c.vp+c.co*b.joined.length+effectScore(b,c),0);
 function forecast(b,t,c){const e=c.effect;if(!e)return 0;const n=b.joined.length,remaining=2*(5-t),project=a=>count(b,a)+(c.attr===a?1:0)+Math.max(0,remaining-1)*(count(b,a)+1)/(n+5);let v;if(e.kind==="attribute_score")v=project(e.attribute);else if(e.kind==="total_character_score")v=n+remaining;else if(e.kind==="complete_attribute_set_score")v=Math.min(...e.attributes.map(project));else throw Error(e.kind);return Math.min(e.cap,e.per*v)}
 const collectorBonus=(b,c)=>{let n=count(b,c.attr),bonus=.3*Math.min(n,4);for(const q of b.joined){let e=q.effect;if(e&&e.kind==="attribute_score"&&e.attribute===c.attr&&effectScore(b,q)<e.cap)bonus+=e.per*.7;if(e&&e.kind==="complete_attribute_set_score"&&e.attributes.includes(c.attr)&&n===Math.min(...e.attributes.map(a=>count(b,a)))&&effectScore(b,q)<e.cap)bonus+=e.per*.5;}return bonus;};
 if(effectScore({joined:[{attr:"英知"},{attr:"英知"}]},{effect:{kind:"attribute_score",attribute:"英知",per:2,cap:3}})!==3)throw Error("cap");
 if(effectScore({joined:[{attr:"英知"},{attr:"技巧"}]},{effect:{kind:"complete_attribute_set_score",attributes:["英知","技巧","献身"],per:4,cap:12}})!==0)throw Error("set");`);
rep("x.c.vp||x.c.co","x.c.vp||x.c.co||x.c.effect");
rep('const value=(b,t,c,s)=>(c.vp+(s==="growth"?1:.5)*c.co*(b.joined.length+2*(5-t))+c.income*(4-t)*(s==="growth"?1.7:.65)+.2)/c.price;',`const value=(b,t,c,s)=>{const a=s==="collector"?styleFor("dynamic",b,t):s;return (c.vp+(a==="growth"?1:.5)*forecast(b,t,c)+(a==="growth"?1:.5)*c.co*(b.joined.length+2*(5-t))+c.income*(4-t)*(a==="growth"?1.7:.65)+.2+(s==="collector"?collectorBonus(b,c):0))/c.price;};`);
rep("picked:0,discard:0","picked:0,discard:0,events:{}");
rep("ts[j].picked+=7;ts[j].discard+=7-bits(m);","ts[j].picked+=7;ts[j].discard+=7-bits(m);owned[j].forEach((c,i)=>{ts[j].events[c.id]={kept:!!(m>>i&1),joined:false,points:0,bonus:0}});");
rep("return {...s,gap,score:score(b)","const counts={};for(const c of b.joined){let e=s.events[c.id];e.joined=true;e.points=c.vp+c.co*b.joined.length+effectScore(b,c);e.bonus=effectScore(b,c);e.fixed=c.vp;e.multiplier=c.co*b.joined.length;e.attr=c.attr;counts[c.attr]=(counts[c.attr]||0)+1;}return {...s,counts,gap,score:score(b)");
rep("out:[2,1,1,0,0],surplus:0,wild:0","out:[2,1,1,0,0],surplus:0,wild:0,award:0,unit:0,roundProd:zero()");
rep("out:b.out.slice(),surplus:b.surplus,wild:b.wild","out:b.out.slice(),surplus:b.surplus,wild:b.wild,award:b.award,unit:b.unit,roundProd:b.roundProd.slice()");
rep("const score=b=>b.joined.reduce((s,c)=>s+c.vp+c.co*b.joined.length+effectScore(b,c),0);","const score=b=>b.award+achievement(b)+b.joined.reduce((s,c)=>s+c.vp+c.co*b.joined.length+effectScore(b,c),0); function achievement(b){if(b.unit<2)return 0;const colors=['献身','技巧','英知','社交','神秘'];return 3*colors.filter(a=>count(b,a)>=3).length+4*Math.min(...colors.map(a=>count(b,a)))+(b.unit===4?1:3)*b.joined.filter(c=>c.price>=8).length;}");
rep("const n=b.out[k];if(track)","const n=b.out[k];b.roundProd[k]=n;if(track)");
rep("return [v,-z.pending.length]","if(z.unit===1||z.unit===3||z.unit===4)v+=Math.min(2,z.roundProd.filter(n=>n>=3).length);if(t<4&&z.unit>=2)v+=.7*(achievement(z)-achievement(b));return [v,-z.pending.length]");
rep("function game(cards,ord,mode,styles){const bs=[newBoard(),newBoard()],ts=bs.map","function game(cards,ord,mode,styles,unit){const bs=[newBoard(),newBoard()];bs.forEach(b=>b.unit=unit);const ts=bs.map");
rep("runRound(bs[j],owned[j],m,ts[j],t)}","runRound(bs[j],owned[j],m,ts[j],t)}if(unit===1||unit===3||unit===4){const won=[0,0];for(let k=0;k<5;k++){const a=bs[0].roundProd[k],b=bs[1].roundProd[k];if(Math.max(a,b)>=3&&a!==b)won[a>b?0:1]++;}for(let j=0;j<2;j++)bs[j].award+=Math.min(2,won[j]);}");
rep("return {...s,counts,gap,score:score(b)","return {...s,counts,gap,award:b.award,achievement:achievement(b),score:score(b)");
source+="\nconst rows=[];for(const [profile,cards] of Object.entries(profiles))for(const pair of [['growth','fixed'],['dynamic','fixed'],['collector','fixed'],['collector','dynamic']])for(const seed of seeds){const ord=shuffle(seed);for(const seat of [0,1]){const styles=seat===0?pair:pair.slice().reverse();const z=game(cards,ord,10,styles,profile==='X5L'?4:3);rows.push({profile,seed,pair:pair.join('/'),seat,a:z[seat],b:z[1-seat]})}}return rows;}\nreturn simulate(profiles,seeds);";
const start=Number(process.argv[2]||764000),n=Number(process.argv[3]||20);if(!Number.isSafeInteger(start)||!Number.isSafeInteger(n)||n<2)throw Error("args");const seeds=Array.from({length:n},(_,i)=>start+i);
const rows=new Function("profiles","seeds",source)(variants,seeds);
console.log(JSON.stringify({ref,seeds,rows},null,2));
