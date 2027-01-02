// CP-M02 G2 exploratory reproduction. Node.js; no dependencies.
// Fetch pinned commit first: git fetch origin characters/cp-char-001-002
// node tools/run_g2_exploration.js [C2|R2|B10] [start=745000] [count=60]
// Output contains full game rows and seed-cluster summaries. No writes to game data.
const {execFileSync}=require("node:child_process");
const ref="eeace423fce41b099e2749d549d113ea1d240959";
const raw=execFileSync("git",["show",ref+":scripts/b2_full_round_diagnostic.js"],{encoding:"utf8"});
const lines=raw.split("\n");
if(!lines[1].startsWith("const profiles="))throw Error("pinned profile format");
const embedded=JSON.parse(lines[1].slice("const profiles=".length).replace(/;$/,""));
const selected=process.argv[2]||"B10", start=Number(process.argv[3]||745000),count=Number(process.argv[4]||60);
if(!["C2","R2","B10"].includes(selected)||!Number.isSafeInteger(start)||!Number.isSafeInteger(count)||count<2||count>1000)throw Error("invalid arguments");
const seeds=Array.from({length:count},(_,i)=>start+i);
let source=lines.slice(2).join("\n").split(" // small hand-crafted regression")[0];
source+=`
const rows=[]; for(const [profile,cards] of Object.entries(profiles))for(const mode of [7,10])for(const pair of [['growth','fixed'],['dynamic','fixed'],['growth','dynamic']])for(const seed of seeds){const ord=shuffle(seed);for(const seat of [0,1]){const styles=seat===0?pair:pair.slice().reverse();const z=game(cards,ord,mode,styles);rows.push({profile,mode,pair:pair.join('/'),seed,seat,a:z[seat],b:z[1-seat]})}}return rows;}
return simulate(profiles,seeds);`;
const rows=new Function("profiles","seeds",source)({[selected]:embedded[selected]},seeds);
const groups={};for(const x of rows){const k=[x.mode,x.pair].join("|");(groups[k]??=[]).push(x)}
const mean=a=>a.reduce((a,x)=>a+x,0)/a.length;
const rd=x=>Math.round(x*10000)/10000;
const ci=a=>{const m=mean(a),se=Math.sqrt(a.reduce((s,x)=>s+(x-m)**2,0)/(a.length-1)/a.length);return [rd(m-2.001*se),rd(m+2.001*se)]}; // t(59), only nominal 95% for n=60
const pairBySeed=(g,f)=>seeds.map(seed=>mean(g.filter(x=>x.seed===seed).map(f)));
const margin=x=>x.a.score-x.b.score;
const summary=Object.entries(groups).map(([k,g])=>({k,n:g.length,a:rd(mean(g.map(x=>x.a.score))),b:rd(mean(g.map(x=>x.b.score))),margin:rd(mean(g.map(margin))),marginCI:count===60?ci(pairBySeed(g,margin)):null,win:rd(mean(g.map(x=>margin(x)>0?1:margin(x)===0?.5:0))),r1:rd(mean(g.map(x=>x.a.joinByRound[0]))),r1zero:rd(mean(g.map(x=>+(x.a.joinByRound[0]===0)))),r1two:rd(mean(g.map(x=>+(x.a.joinByRound[0]>=2)))),waste:[0,1,2,3,4].map(i=>rd(mean(g.map(x=>x.a.waste[i])))),wild:[0,1,2,3,4].map(i=>rd(mean(g.map(x=>x.a.wildPaid[i]))))}));
const differences=['growth/fixed','dynamic/fixed','growth/dynamic'].map(pair=>{let a=pairBySeed(groups['7|'+pair],margin),b=pairBySeed(groups['10|'+pair],margin);let d=b.map((v,i)=>v-a[i]);return {pair,marginDiff:rd(mean(d)),ci:count===60?ci(d):null}});
console.log(JSON.stringify({ref,selected,seeds,summary,differences,rows},null,2));
