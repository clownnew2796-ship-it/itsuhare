// R4 exploratory leader comparison: individual production and score isolated.
// git fetch origin characters/cp-char-001-002
// node tools/run_g3e_leaders.js R4S|R4T [start] [count]
const {execFileSync}=require("node:child_process");
const ref="eeace423fce41b099e2749d549d113ea1d240959",read=p=>execFileSync("git",["show",ref+":"+p],{encoding:"utf8"});
const lines=read("scripts/b2_full_round_diagnostic.js").split("\n");
if(!lines[1].startsWith("const profiles="))throw Error("pinned format");
const base=JSON.parse(lines[1].slice(15).replace(/;$/,"")).B10;
const r4=JSON.parse(read("data/proposals/R4-leader-performance-comparison.json"));
const res=["MAT","MANA","KNOW","REN","REL"],vec=o=>res.map(k=>o[k]||0);
const common={id:"B",production:[2,1,1,0,0],score:null};
const jobs=[];
const mode=process.argv[2]||"R4T",start=Number(process.argv[3]||756000),count=Number(process.argv[4]||10);
if(!["R4S","R4T"].includes(mode)||!Number.isSafeInteger(start)||!Number.isSafeInteger(count)||count<2)throw Error("args");
const overrides={L04:{per:1},L06:{per:2},L08:{per:2},L09:{minimum_fixed_vp:4},L10:{per:3}};
const ls=r4.leaders.map(l=>({id:l.id,production:common.production,score:mode==="R4S"?l.side_a.score:{...l.side_a.score,cap:6,...overrides[l.id]}}));
for(let i=0;i<ls.length;i++)for(let j=i+1;j<ls.length;j++)jobs.push({mode,a:ls[i],b:ls[j]});
let source=lines.slice(2).join("\n").split(" // small hand-crafted regression")[0];
function rep(a,b){if(source.split(a).length!==2)throw Error("anchor: "+a);source=source.replace(a,b);}
rep("const newBoard=()=>({joined:[],pending:[],out:[2,1,1,0,0],surplus:0,wild:0});","const newBoard=(leader)=>({joined:[],pending:[],out:leader.production.slice(),leader,surplus:0,wild:0});");
rep("out:b.out.slice(),surplus:b.surplus","out:b.out.slice(),leader:b.leader,surplus:b.surplus");
rep("const score=b=>b.joined.reduce((s,c)=>s+c.vp+c.co*b.joined.length,0);",`const count=(b,a)=>b.joined.filter(c=>c.attr===a).length;
 function leaderScore(b){const e=b.leader.score;if(!e)return 0;let n;if(e.kind==="attribute_score")n=count(b,e.attribute);else if(e.kind==="complete_attribute_set_score")n=Math.min(...e.attributes.map(a=>count(b,a)));else if(e.kind==="fixed_production_threshold_score")n=b.joined.filter(c=>sum(c.out)>=e.minimum).length;else if(e.kind==="attribute_fixed_vp_threshold_score")n=b.joined.filter(c=>c.attr===e.attribute&&c.vp>=e.minimum_fixed_vp).length;else throw Error(e.kind);return Math.min(e.cap,e.per*n);}
 const ordinaryScore=b=>b.joined.reduce((s,c)=>s+c.vp+c.co*b.joined.length,0);
 const score=b=>ordinaryScore(b)+leaderScore(b);
 function leaderBonus(b,c){const e=b.leader.score;if(!e||leaderScore(b)>=e.cap)return 0;const delta=leaderScore({...b,joined:b.joined.concat(c)})-leaderScore(b);if(delta)return delta;if(e.kind==="complete_attribute_set_score"&&e.attributes.includes(c.attr)&&count(b,c.attr)===Math.min(...e.attributes.map(a=>count(b,a))))return e.per*.5;return 0;}
`);
rep("c.vp+(s===\"growth\"?1:.5)*c.co","c.vp+leaderBonus(b,c)+(s===\"growth\"?1:.5)*c.co");
rep("function game(cards,ord,mode,styles){const bs=[newBoard(),newBoard()]","function game(cards,ord,mode,styles,leaders){const bs=leaders.map(newBoard)");
rep("return {...s,gap,score:score(b)","return {...s,gap,ordinaryScore:ordinaryScore(b),leaderScore:leaderScore(b),score:score(b)");
source+=`
const checks=[];const check=(n,x)=>{if(!x)throw Error(n);checks.push(n)};
let b=newBoard({production:[2,1,1,0,0],score:{kind:"attribute_score",attribute:"献身",per:2,cap:3}});b.joined=[{attr:"献身",vp:0,co:0,out:zero()},{attr:"献身",vp:0,co:0,out:zero()}];check("cap",leaderScore(b)===3);check("leader not joined",b.joined.length===2);b.leader={score:{kind:"complete_attribute_set_score",attributes:["献身","技巧"],per:3,cap:9}};check("missing color",leaderScore(b)===0);
const rows=[];for(const job of jobs)for(const seed of seeds){const ord=shuffle(seed);for(const seat of [0,1]){const leaders=seat===0?[job.a,job.b]:[job.b,job.a];const z=game(profiles.B10,ord,10,["dynamic","dynamic"],leaders);rows.push({mode:job.mode,id:job.a.id,opponent:job.b.id,seed,seat,a:z[seat],b:z[1-seat]})}}return {checks,rows};}
return simulate(profiles,seeds);`;
const seeds=Array.from({length:count},(_,i)=>start+i);
const result=new Function("profiles","seeds","jobs","common",source)({B10:base},seeds,jobs,common);
console.log(JSON.stringify({ref,seeds,...result},null,2));
