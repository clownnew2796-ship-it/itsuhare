// G3i bounded production and final achievement alternatives. No changes to canonical card data.
// git fetch origin characters/cp-char-001-002
// node tools/run_g3l_selfplay.js [start] [count] > result.json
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
for(const key of ["MPLUS"]){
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
 if(true)for(const [id,attr,old,baseVP] of [["C057","献身",10,6],["C191","技巧",12,6],["C051","英知",11,6],["C147","社交",12,6],["C193","神秘",14,8]]){
  const c=cards.find(x=>x.id===id);if(c.attr!==attr||c.vp!==old||c.co!==0||c.effect||c.out.some(Boolean))throw Error(id);
  c.vp=baseVP;c.effect={kind:"attribute_score",attribute:attr,per:3,cap:26-baseVP};
 }
 if(key==="JOIN"||true)for(const [id,vp,n] of [["C128",5,1],["C133",6,2],["C137",6,2],["C113",6,1]]){
  const c=cards.find(x=>x.id===id);if(c.vp!==vp||c.co||c.effect||c.out.some(Boolean))throw Error(id);
  c.vp-=n;c.joinMerit=n;
 }
 if(key==="MERIT"||true)for(const [id,vp] of [["C050",11],["C053",11],["C195",10]]){
  const c=cards.find(x=>x.id===id);if(c.vp!==vp||c.co||c.effect||c.out.some(Boolean))throw Error(id);
  c.vp=5;c.effect={kind:"merit_score",per:2,cap:19};
 }
 if(key==="PROD"||true)for(const q of w5.patches.filter(x=>x.group==="D")){
  const c=cards.find(x=>x.id===q.id);if(!eq(c.cost,vec(q.before.cost))||!eq(c.out,vec(q.before.production))||c.effect)throw Error(q.id);
  c.out=vec(q.delta.production);c.prodEffect=clone(q.effect);
 }
 if(true){
  for(const id of ["C128","C133","C137","C113"]){let c=cards.find(x=>x.id===id);c.vp+=c.joinMerit;}
  for(const [id,attr] of [["C075","献身"],["C151","技巧"],["C071","英知"],["C092","社交"],["C085","神秘"]]){
   const c=cards.find(x=>x.id===id);if(c.attr!==attr||c.effect||c.joinMerit||c.co||c.cost.reduce((a,b)=>a+b,0)>3)throw Error(id);c.joinMerit=1;
  }
 }
 if(true)for(const id of ["C050","C053","C195"]){let c=cards.find(x=>x.id===id);if(c.effect.kind!=="merit_score")throw Error(id);c.effect.per=3;c.effect.cap=27;}
 if(key==="UNCAP")for(const id of ["C059","C143","C130","C192","C196","C142","C057","C191","C051","C147","C193"]){let c=cards.find(x=>x.id===id);if(!c.effect)throw Error(id);c.effect.cap=1000000;}
 variants[key]=cards;
}

const protectedIds=new Set("C003 C004 C007 C014 C015 C021 C033 C035 C036 C037 C045 C058 C060 C066 C076 C098 C125 C138 C144 C148".split(" "));
const totals=cs=>Array.from({length:9},(_,i)=>cs.filter(c=>c.cost.reduce((s,n)=>s+n,0)===i+2).length);
const sumCost=c=>c.cost.reduce((s,n)=>s+n,0);
const direct=c=>c.cost.every((v,i)=>v<=[2,1,1,0,0][i]);
const original=variants.MPLUS;
const demand=cs=>[0,1,2,3,4].map(k=>cs.reduce((s,c)=>s+c.cost[k],0));
const targetColors=demand(original);
const total0=targetColors.reduce((s,n)=>s+n,0);
function overlayCurve(target){
 const cs=clone(original),orig=new Map(original.map(c=>[c.id,c])),changes=[];
 let cur=totals(cs),total=target.reduce((s,n,i)=>s+n*(i+2),0);
 const desired=targetColors.map(n=>n*total/total0);
 const used=new Set();
 while(cur.some((n,i)=>n!==target[i])){
  let best=null,dem=demand(cs);
  for(let i=0;i<9;i++)if(cur[i]>target[i])for(let j=0;j<9;j++)if(cur[j]<target[j]){
   for(const c of cs)if(sumCost(c)===i+2&&!protectedIds.has(c.id)&&!used.has(c.id)){
    const d=j-i,old=c.cost.slice(),next=old.slice();
    for(let s=0;s<Math.abs(d);s++){
      let kBest=-1,vBest=Infinity;
      for(let k=0;k<5;k++){
       if(d<0&&next[k]===0)continue;
       if(d>0&&j<=1&&k>=3)continue;
       let delta=d>0?1:-1;
       let z=dem[k]+next[k]-old[k]-desired[k];
       let pen=(z+delta)**2-z*z;
       // keep existing color requirements where possible; avoid excessive concentration.
       if(d>0)pen+=next[k]===0?1.5:next[k]*.4;
       else pen+=next[k]===1?2:0;
       if(pen<vBest){vBest=pen;kBest=k}
      }
      if(kBest<0)throw Error("no color");next[kBest]+=d>0?1:-1;
    }
    const n={...c,cost:next};
    const late=c.out[3]+c.out[4],scoring=!!(c.vp||c.co||c.effect);
    let penalty=100*Math.abs(d)+10*Math.abs(d)**2;
    if(d>0&&direct(c)&&!direct(n))penalty+=20+8*late;
    if(d<0&&scoring)penalty+=c.effect?12:4;
    if(d<0&&c.joinMerit)penalty+=8;
    penalty+=next.reduce((s,v,k)=>s+((dem[k]+v-old[k]-desired[k])**2-(dem[k]-desired[k])**2),0)*.4;
    if(!best||penalty<best.penalty)best={c,next,i,j,penalty};
   }
  }
  if(!best)throw Error("curve unavailable");
  const {c,next,i,j}=best;changes.push({id:c.id,before:c.cost.slice(),after:next.slice()});c.cost=next;c.price=sumCost(c);used.add(c.id);cur[i]--;cur[j]++;
 }
 if(!eq(totals(cs),target)||cs.some(c=>protectedIds.has(c.id)&&!eq(c,orig.get(c.id)))||cs.some(c=>!eq({...c,cost:orig.get(c.id).cost,price:orig.get(c.id).price},orig.get(c.id))))throw Error("overlay invariants");
 return {cards:cs,changes};
}

function boundedCurve(target){
 const cs=clone(original),slots=target.flatMap((n,i)=>Array(n).fill(i+2)),N=cs.length,INF=1e7;
 // Hungarian assignment: deterministic minimum-cost perfect matching between cards and price slots.
 const u=Array(N+1).fill(0),v=u.slice(),p=u.slice(),way=u.slice();
 function penalty(c,t){
  const old=sumCost(c),delta=t-old,d=Math.abs(delta);
  if(protectedIds.has(c.id)&&d)return INF;
  if(d>2)return INF;
  const large=c.effect&&(c.vp+c.effect.cap>=24);
  if(large&&t<Math.min(old,7))return INF;
  if(c.vp>=8&&t<Math.min(old,6))return INF;
  if(c.effect&&t<Math.min(old,4))return INF;
  if(c.joinMerit&&t<Math.min(old,3))return INF;
  if(c.prodEffect&&t<Math.min(old,4))return INF;
  let cost=10*d+4*d*d;
  if(delta>0&&direct(c))cost+=t>4?40:5;
  if(delta>0&&direct(c)&&(c.out[3]||c.out[4]))cost+=35;
  if(delta<0&&(large||c.vp>=8))cost+=7*d;
  if(delta<0&&c.joinMerit)cost+=3*d;
  return cost;
 }
 for(let i=1;i<=N;i++){
  p[0]=i;let j0=0,minv=Array(N+1).fill(Infinity),used=Array(N+1).fill(false);
  do{used[j0]=true;let i0=p[j0],delta=Infinity,j1=0;for(let j=1;j<=N;j++)if(!used[j]){let cur=penalty(cs[i0-1],slots[j-1])-u[i0]-v[j];if(cur<minv[j]){minv[j]=cur;way[j]=j0}if(minv[j]<delta){delta=minv[j];j1=j}}for(let j=0;j<=N;j++)if(used[j]){u[p[j]]+=delta;v[j]-=delta}else minv[j]-=delta;j0=j1}while(p[j0]!==0);
  do{let j1=way[j0];p[j0]=p[j1];j0=j1}while(j0);
 }
 const assign=Array(N);for(let j=1;j<=N;j++){assign[p[j]-1]=slots[j-1];if(penalty(cs[p[j]-1],slots[j-1])>=INF)throw Error("infeasible bounded curve")}
 const changes=[],total=slots.reduce((s,n)=>s+n,0),desired=targetColors.map(n=>n*total/total0),dem=demand(cs);
 // preserve initial direct affordability where feasible, then color-demand balance.
 for(let i=0;i<N;i++){const c=cs[i],old=c.cost.slice(),d=assign[i]-sumCost(c);if(!d)continue;
  for(let step=0;step<Math.abs(d);step++){let best=-1,val=Infinity;for(let k=0;k<5;k++){
    if(d<0&&!c.cost[k])continue;
    if(d>0&&assign[i]<=3&&k>=3)continue;
    const n=c.cost.slice(),sgn=Math.sign(d);n[k]+=sgn;
    let z=dem[k]-desired[k],score=(z+sgn)**2-z*z+(d<0&&n[k]===0?2:0)+(d>0&&!c.cost[k]?1:0);
    if(d>0&&direct({...c,cost:old})&&assign[i]<=4&&!direct({...c,cost:n}))score+=100;
    if(d<0&&assign[i]<=4&&!direct({...c,cost:n}))score+=4;
    if(score<val){val=score;best=k}
  }if(best<0)throw Error("color infeasible");c.cost[best]+=Math.sign(d);dem[best]+=Math.sign(d)}
  c.price=sumCost(c);changes.push({id:c.id,before:old,after:c.cost.slice()});
 }
 if(!eq(totals(cs),target)||cs.some((c,i)=>penalty(original[i],sumCost(c))>=INF)||cs.some((c,i)=>!eq({...c,cost:original[i].cost,price:original[i].price},original[i])))throw Error("bounded invariants");
 return {cards:cs,changes};
}
const bCurve=boundedCurve([40,28,24,24,26,24,16,10,8]),cCurve=boundedCurve([40,35,30,32,25,20,10,5,3]);


delete variants.MPLUS;
const mixed=cCurve.cards, scoreChanges={};
variants.MIX=mixed;
for(const variant of ["CUT","SINGLE","SINGLELOW"]){
 const cs=clone(mixed),changes=[];
 for(const c of cs){
  if(!c.effect||!c.vp)continue;
  if(protectedIds.has(c.id))throw Error("protected mixed "+c.id);
  const before={vp:c.vp,effect:clone(c.effect)},e=c.effect;
  if(variant!=="CUT"){
   const count=e.kind==="merit_score"?6:e.kind==="complete_attribute_set_score"?1:3;
   e.per=Math.max(e.per,Math.round((Math.min(e.cap,e.per*count)+c.vp)/count));
   e.cap+=c.vp;
   if(variant==="SINGLELOW"&&e.cap>=24){e.cap=Math.min(28,e.cap);e.per=Math.min(e.per,e.kind==="complete_attribute_set_score"?15:4);}
  }
  c.vp=0;changes.push({id:c.id,price:c.price,before,after:{vp:c.vp,effect:clone(e)}});
 }
 if(cs.length!==200||cs.some((c,i)=>!eq(c.cost,mixed[i].cost)||!eq(c.out,mixed[i].out)||c.joinMerit!==mixed[i].joinMerit||c.rec!==mixed[i].rec||c.attr!==mixed[i].attr||c.co!==mixed[i].co||!eq(c.prodEffect,mixed[i].prodEffect)||(c.vp&&!!(c.effect||c.co))||(protectedIds.has(c.id)&&!eq(c,mixed[i]))))throw Error("score invariants");
 variants[variant]=cs;scoreChanges[variant]=changes;
}
const staticReport={cost:totals(mixed),scoreChanges};



const singleBase=variants.SINGLELOW;
for(const k of Object.keys(variants))delete variants[k];
variants.ONE=singleBase;
const joinTypes={C128:"patron",C133:"ace",C137:"patron",C113:"ace",C075:"patron",C151:"ace",C071:"patron",C092:"patron",C085:"ace"};
const scoreTypes={C050:"patron",C053:"ace",C195:"ace"};
for(const k of ["TWO","TWO6"]){
 const cs=clone(singleBase);
 for(const c of cs){
  if(c.joinMerit){c.joinToken=joinTypes[c.id];if(!c.joinToken)throw Error(c.id);}
  if(c.effect?.kind==="merit_score"){c.effect.token=scoreTypes[c.id];if(!c.effect.token)throw Error(c.id);if(k==="TWO6")c.effect.per=6;}
 }
 if(cs.some((c,i)=>!eq(c.cost,singleBase[i].cost)||!eq(c.out,singleBase[i].out)||c.vp!==singleBase[i].vp||c.joinMerit!==singleBase[i].joinMerit||c.co!==singleBase[i].co||(protectedIds.has(c.id)&&!eq(c,singleBase[i]))))throw Error("token overlay");
 variants[k]=cs;
}
const tokenStatic={joinTypes,scoreTypes};


const tokenBase=variants.TWO;
for(const k of Object.keys(variants))delete variants[k];
for(const k of ["END32","STEP32","STEP12","STEP35","STEP15"])variants[k]=clone(tokenBase);
const units={END32:8,STEP32:9,STEP12:10,STEP35:11,STEP15:12};


const spendBase=variants.STEP15;
for(const k of Object.keys(variants))delete variants[k];
const spendTypes={C040:"patron",C102:"patron",C149:"patron",C147:"patron",C026:"ace",C129:"ace",C134:"ace",C191:"ace"};
const spendChanges={};
for(const key of ["REPLACE15","REPLACE12","MIX15","MIX12"]){
 const cs=clone(spendBase),changes=[];
 if(!key.startsWith("BASE"))for(const c of cs){
  if(!spendTypes[c.id])continue;
  if(protectedIds.has(c.id)||c.price<6||c.joinMerit||c.effect?.token)throw Error("bad special candidate "+c.id);
  const before=c.cost.slice();
  c.special=spendTypes[c.id];
  c.specialN=key.startsWith("MIX")&&["C147","C149","C134","C191"].includes(c.id)?2:1;
  if(key.startsWith("REPLACE")||key.startsWith("MIX"))for(let i=0;i<c.specialN;i++){
   let k=0;for(let j=1;j<4;j++)if(c.cost[j]>c.cost[k])k=j;
   if(!c.cost[k])k=4;
   if(!c.cost[k])throw Error("empty cost");
   c.cost[k]--;
  }
  c.price=c.cost.reduce((s,n)=>s+n,0)+c.specialN;
  if(c.price>10)throw Error("price cap");
  changes.push({id:c.id,attr:c.attr,before,after:c.cost.slice(),special:c.special,specialN:c.specialN,price:c.price});
 }
 if(cs.some((c,i)=>!eq({...c,cost:spendBase[i].cost,price:spendBase[i].price,special:undefined,specialN:undefined},spendBase[i])))throw Error("special changes unrelated");
 variants[key]=cs;spendChanges[key]=changes;
}


const auditBase=variants.MIX15;
for(const k of Object.keys(variants))delete variants[k];
const auditChanges={};
for(const k of ["MIX15"]){
 const cs=clone(auditBase),changes=[];
 for(const c of cs){
  if((k==="SHIHO15"||k==="BOTH15")&&c.id==="C102"){if(c.vp!==0||c.effect||c.co)throw Error(c.id);changes.push({id:c.id,before:c.vp,after:2});c.vp=2;}
  if((k==="ZELDA15"||k==="BOTH15")&&c.id==="C149"){if(c.vp!==12||c.effect||c.co)throw Error(c.id);changes.push({id:c.id,before:c.vp,after:14});c.vp=14;}
 }
 if(cs.some((c,i)=>!eq({...c,vp:auditBase[i].vp},auditBase[i])||(c.vp!==auditBase[i].vp&&!["C102","C149"].includes(c.id))))throw Error("unexpected delta");
 variants[k]=cs;auditChanges[k]=changes;
}


const tuningBase=variants.MIX15;
for(const k of Object.keys(variants))delete variants[k];
const cross={"C044":"神秘","C175":"社交","C196":"英知","C111":"社交"};
const dynamic={"C030":["技巧","MANA",1],"C039":["神秘","KNOW",2],"C106":["神秘","REN",3],"C114":["献身","MAT",0]};
const multi={"C025":[2,1,0,0,0],"C041":[0,0,1,2,0],"C117":[2,0,1,0,0],"C182":[0,0,0,1,2]};
const reward={"C022":"patron","C038":"ace","C042":"patron","C101":"patron","C104":"ace","C105":"ace","C108":"patron","C118":"patron","C121":"ace","C155":"ace","C184":"ace"};
const tuningChanges={};
for(const k of ["BASE15","CROSS15","DYNAMIC15","MULTI15","REWARD15","ALL15"]){
 const cs=clone(tuningBase),changes=[];
 for(const c of cs){
 const old=clone(c);
 if((k==="CROSS15"||k==="ALL15")&&cross[c.id]){if(c.effect?.kind!=="attribute_score"||c.effect.attribute!==c.attr)throw Error(c.id);c.effect.attribute=cross[c.id];}
 if((k==="DYNAMIC15"||k==="ALL15")&&dynamic[c.id]){const [a,r,j]=dynamic[c.id];if(c.out[j]!==3||c.prodEffect)throw Error(c.id);c.out[j]=0;c.prodEffect={attribute:a,resource:r,per:1,cap:4};}
 if((k==="MULTI15"||k==="ALL15")&&multi[c.id]){if(c.out.reduce((s,n)=>s+n,0)!==multi[c.id].reduce((s,n)=>s+n,0))throw Error(c.id);c.out=multi[c.id].slice();}
 if((k==="REWARD15"||k==="ALL15")&&reward[c.id]){if(c.vp<2||c.joinMerit||c.special||c.effect||c.co)throw Error(c.id);c.vp--;c.joinMerit=1;c.joinToken=reward[c.id];}
 if(!eq(c,old))changes.push({id:c.id,before:old,after:clone(c)});
 }
 if(cs.some((c,i)=>!eq(c.cost,tuningBase[i].cost)||c.price!==tuningBase[i].price||c.attr!==tuningBase[i].attr||c.rec!==tuningBase[i].rec||c.special!==tuningBase[i].special||c.specialN!==tuningBase[i].specialN||(protectedIds.has(c.id)&&!eq(c,tuningBase[i]))||c.vp>0&&!!(c.effect||c.co)))throw Error("invariants");
 variants[k]=cs;tuningChanges[k]=changes;
}


const nextBase=variants.REWARD15,oldBase=variants.BASE15,multiBase=variants.MULTI15;
const combo=clone(nextBase);for(const c of combo)if(multi[c.id])c.out=multi[c.id].slice();
for(const k of Object.keys(variants))delete variants[k];
const wildIds=["C054","C110","C145","C178"],instantIds={C039:2,C041:3,C169:4,C176:1,C180:0,C183:2},costIds=["C130","C132","C141","C197"];
const nextChanges={};
for(const k of ["BASE15","REWARD15","COMBO15","WILDFEE15","WILDJOIN15","INSTANT15","FULL15"]){
 const cs=clone(k==="BASE15"?oldBase:k==="REWARD15"?nextBase:combo),changes=[];
 for(const c of cs){
 const old=oldBase.find(x=>x.id===c.id);
 if((k==="WILDFEE15"||k==="FULL15")&&costIds.includes(c.id)){
  if(c.special||c.joinMerit||c.price<6)throw Error("wild fee candidate "+c.id);
  let j=0;for(let h=1;h<5;h++)if(c.cost[h]>c.cost[j])j=h;
  c.cost[j]--;c.special="wild";c.specialN=1;
 }
 if((k==="WILDJOIN15"||k==="FULL15")&&wildIds.includes(c.id)){
  if(c.vp<2||c.joinMerit||c.special||c.effect||c.co)throw Error(c.id);
  c.vp-=2;c.joinWild=1;
 }
 if((k==="INSTANT15"||k==="FULL15")&&instantIds[c.id]!==undefined){
  if(c.vp<2||c.joinMerit||c.special||c.effect||c.co)throw Error(c.id);
  c.vp--;c.joinResource=instantIds[c.id];c.joinResourceN=1;
 }
 if(c.price!==c.cost.reduce((n,x)=>n+x,0)+(c.special?c.specialN:0)||c.price!==old.price||c.attr!==old.attr||c.rec!==old.rec||protectedIds.has(c.id)&&!eq(c,old))throw Error("overlay invariant "+c.id);
 if(!eq(c,old))changes.push({id:c.id,before:old,after:clone(c)});
 }
 variants[k]=cs;nextChanges[k]=changes;
}


const synergyBase=variants.FULL15;
for(const k of Object.keys(variants))delete variants[k];
const dyn2={C030:["技巧","MANA",1],C039:["神秘","KNOW",2],C106:["神秘","REN",3],C114:["献身","MAT",0]};
const cross2={C044:"神秘",C175:"社交",C196:"英知",C120:"社交"};
const persons={C135:{token:"patron",per:2,cap:14},C140:{token:"ace",per:3,cap:18}};
const synergyChanges={};
for(const key of ["FULL15","DYN15","CROSS15","PERSON15","SYNERGY15"]){
 const cs=clone(synergyBase),changes=[];
 for(const c of cs){
 const old=clone(c);
 if((key==="DYN15"||key==="SYNERGY15")&&dyn2[c.id]){
 const [a,r,j]=dyn2[c.id];if(c.out[j]!==3||c.prodEffect)throw Error(c.id);c.out[j]=2;c.prodEffect={kind:"attribute_production",attribute:a,resource:r,per:1,cap:2};
 }
 if((key==="CROSS15"||key==="SYNERGY15")&&cross2[c.id]){
 if(c.effect?.kind!=="attribute_score"||c.effect.attribute!==c.attr)throw Error(c.id);c.effect.attribute=cross2[c.id];
 }
 if((key==="PERSON15"||key==="SYNERGY15")&&persons[c.id]){
 if(c.vp<=0||c.effect||c.co||c.out.some(Boolean)||c.special||c.joinMerit||c.joinWild||c.joinResourceN)throw Error(c.id);c.vp=0;c.effect={kind:"merit_score",...persons[c.id]};
 }
 if(!eq(c,old))changes.push({id:c.id,before:old,after:clone(c)});
 }
 if(cs.some((c,i)=>!eq(c.cost,synergyBase[i].cost)||c.price!==synergyBase[i].price||c.attr!==synergyBase[i].attr||c.rec!==synergyBase[i].rec||c.special!==synergyBase[i].special||c.specialN!==synergyBase[i].specialN||c.joinMerit!==synergyBase[i].joinMerit||c.joinToken!==synergyBase[i].joinToken||c.joinWild!==synergyBase[i].joinWild||c.joinResourceN!==synergyBase[i].joinResourceN||c.joinResource!==synergyBase[i].joinResource||protectedIds.has(c.id)&&!eq(c,synergyBase[i])||c.vp>0&&!!(c.effect||c.co)))throw Error("synergy invariant");
 variants[key]=cs;synergyChanges[key]=changes;
}

let source=lines.slice(2).join("\n").split(" // small hand-crafted regression")[0];function rep(a,b){if(source.split(a).length!==2)throw Error(a);source=source.replace(a,b)}
rep("const score=b=>b.joined.reduce((s,c)=>s+c.vp+c.co*b.joined.length,0);",`const count=(b,a)=>b.joined.filter(c=>c.attr===a).length;
 function effectScore(b,c){const e=c.effect;if(!e)return 0;let n;if(e.kind==="attribute_score")n=count(b,e.attribute);else if(e.kind==="total_character_score")n=b.joined.length;else if(e.kind==="merit_score")n=(b.award||0)+(b.joinMerit||0);else if(e.kind==="complete_attribute_set_score")n=Math.min(...e.attributes.map(a=>count(b,a)));else throw Error(e.kind);return Math.min(e.cap,e.per*n)}
 const score=b=>b.joined.reduce((s,c)=>s+c.vp+c.co*b.joined.length+effectScore(b,c),0);
 function forecast(b,t,c){const e=c.effect;if(!e)return 0;const n=b.joined.length,remaining=2*(5-t),project=a=>count(b,a)+(c.attr===a?1:0)+Math.max(0,remaining-1)*(count(b,a)+1)/(n+5);let v;if(e.kind==="attribute_score")v=project(e.attribute);else if(e.kind==="total_character_score")v=n+remaining;else if(e.kind==="merit_score")v=(b.award||0)+(b.joinMerit||0)+(4-t)*1.2;else if(e.kind==="complete_attribute_set_score")v=Math.min(...e.attributes.map(project));else throw Error(e.kind);return Math.min(e.cap,e.per*v)}
 const collectorBonus=(b,c)=>{let n=count(b,c.attr),bonus=.3*Math.min(n,4);for(const q of b.joined){let e=q.effect;if(e&&e.kind==="attribute_score"&&e.attribute===c.attr&&effectScore(b,q)<e.cap)bonus+=e.per*.7;if(e&&e.kind==="complete_attribute_set_score"&&e.attributes.includes(c.attr)&&n===Math.min(...e.attributes.map(a=>count(b,a)))&&effectScore(b,q)<e.cap)bonus+=e.per*.5;}return bonus;};
 if(effectScore({joined:[{attr:"英知"},{attr:"英知"}]},{effect:{kind:"attribute_score",attribute:"英知",per:2,cap:3}})!==3)throw Error("cap");
 if(effectScore({joined:[{attr:"英知"},{attr:"技巧"}]},{effect:{kind:"complete_attribute_set_score",attributes:["英知","技巧","献身"],per:4,cap:12}})!==0)throw Error("set");`);
rep("x.c.vp||x.c.co","x.c.vp||x.c.co||x.c.effect");
rep('const value=(b,t,c,s)=>(c.vp+(s==="growth"?1:.5)*c.co*(b.joined.length+2*(5-t))+c.income*(4-t)*(s==="growth"?1.7:.65)+.2)/c.price;',`const value=(b,t,c,s)=>{const a=(s==="collector"||s==="combo"||s==="wide")?styleFor("dynamic",b,t):s;return (c.vp+(a==="growth"?1:.5)*forecast(b,t,c)+(a==="growth"?1:.5)*c.co*(b.joined.length+2*(5-t))+c.income*(4-t)*(a==="growth"?1.7:.65)+.2+(c.joinMerit||0)+((s==="collector"||s==="combo"||s==="wide")?collectorBonus(b,c):0))/c.price;};`);
rep("picked:0,discard:0","picked:0,discard:0,events:{}");
rep("ts[j].picked+=7;ts[j].discard+=7-bits(m);","ts[j].picked+=7;ts[j].discard+=7-bits(m);owned[j].forEach((c,i)=>{ts[j].events[c.id]={kept:!!(m>>i&1),joined:false,points:0,bonus:0}});");
rep("return {...s,gap,score:score(b)","const counts={};for(const c of b.joined){let e=s.events[c.id];e.joined=true;e.points=c.vp+c.co*b.joined.length+effectScore(b,c);e.bonus=effectScore(b,c);e.fixed=c.vp;e.multiplier=c.co*b.joined.length;e.attr=c.attr;counts[c.attr]=(counts[c.attr]||0)+1;}return {...s,counts,gap,score:score(b)");
rep("out:[2,1,1,0,0],surplus:0,wild:0","out:[2,1,1,0,0],surplus:0,wild:0,award:0,joinMerit:0,unit:0,roundProd:zero()");
rep("out:b.out.slice(),surplus:b.surplus,wild:b.wild","out:b.out.slice(),surplus:b.surplus,wild:b.wild,award:b.award,joinMerit:b.joinMerit,unit:b.unit,roundProd:b.roundProd.slice()");
rep("const score=b=>b.joined.reduce((s,c)=>s+c.vp+c.co*b.joined.length+effectScore(b,c),0);","const score=b=>b.award+b.joinMerit+achievement(b)+b.joined.reduce((s,c)=>s+c.vp+c.co*b.joined.length+effectScore(b,c),0); function achievement(b){if(b.unit<2)return 0;const colors=['献身','技巧','英知','社交','神秘'];return (b.unit===6?0:3)*colors.filter(a=>count(b,a)>=3).length+(b.unit===7?0:4)*Math.min(...colors.map(a=>count(b,a)))+(b.unit===5?0:1)*b.joined.filter(c=>c.price>=8).length;}");
rep("const n=b.out[k];if(track)","const n=b.out[k];b.roundProd[k]=n;if(track)");
rep("return [v,-z.pending.length]","if(z.unit>=4)v+=Math.min(2,z.roundProd.filter(n=>n>=3).length);if(t<4&&z.unit>=2)v+=.7*(achievement(z)-achievement(b));return [v,-z.pending.length]");
rep("function game(cards,ord,mode,styles){const bs=[newBoard(),newBoard()],ts=bs.map","function game(cards,ord,mode,styles,unit){const bs=[newBoard(),newBoard()];bs.forEach(b=>b.unit=unit);const ts=bs.map");
rep("runRound(bs[j],owned[j],m,ts[j],t)}","runRound(bs[j],owned[j],m,ts[j],t)}if(unit>=4){const won=[0,0];for(let k=0;k<5;k++){const a=bs[0].roundProd[k],b=bs[1].roundProd[k];if(Math.max(a,b)>=3&&a!==b)won[a>b?0:1]++;}for(let j=0;j<2;j++)bs[j].award+=Math.min(2,won[j]);}");
rep("return {...s,counts,gap,score:score(b)","return {...s,counts,gap,award:b.award,achievement:achievement(b),score:score(b)");
rep("const styleFor=(s,b,t)=>",`function output(b,k){return b.out[k]+b.joined.reduce((s,c)=>{let e=c.prodEffect;return s+(e&&["MAT","MANA","KNOW","REN","REL"][k]===e.resource?Math.min(e.cap,e.per*count(b,e.attribute)):0)},0);}
function projectedIncome(b,c){let e=c.prodEffect;return c.income+(e?Math.min(e.cap,e.per*(count(b,e.attribute)+(c.attr===e.attribute?1:0))):0);}
function finish(b,c){b.joined.push(c);b.joinMerit+=c.joinMerit||0;for(let j=0;j<5;j++)b.out[j]+=c.out[j];}
const styleFor=(s,b,t)=>`);
if(source.split("b.joined.push(p.c);for(let j=0;j<5;j++)b.out[j]+=p.c.out[j];").length!==3)throw Error("join anchors");
source=source.replaceAll("b.joined.push(p.c);for(let j=0;j<5;j++)b.out[j]+=p.c.out[j];","finish(b,p.c);");
rep("const initial=b.out.slice();","const initial=[0,1,2,3,4].map(k=>output(b,k));");
rep("const n=b.out[k];b.roundProd[k]=n;","const n=output(b,k);b.roundProd[k]=n;");
rep("p.n[h]-b.out[h]>=p.n[r]-b.out[r]","p.n[h]-output(b,h)>=p.n[r]-output(b,r)");
source=source.replaceAll("sum(b.out)","sum([0,1,2,3,4].map(k=>output(b,k)))");
rep("c.income*(4-t)","projectedIncome(b,c)*(4-t)");
rep("award:b.award,achievement:achievement(b)","award:b.award,joinMerit:b.joinMerit,achievement:achievement(b)");
rep("return [v,-z.pending.length]","if((s==='combo'||s==='wide')&&t<4){for(const c of b.joined)v+=.9*(effectScore(z,c)-effectScore(b,c));for(const c of z.joined.slice(b.joined.length)){const without={...z,joined:z.joined.filter(q=>q.id!==c.id)};v+=.7*(forecast(without,t,c)-forecast(b,t,c));}}return [v,-z.pending.length]");

rep("award:0,joinMerit:0,unit:0,roundProd:zero()","award:0,joinMerit:0,unit:0,policy:'combo',t:1,phase:-1,roundProd:zero()");
rep("joinMerit:b.joinMerit,unit:b.unit,roundProd:b.roundProd.slice()","joinMerit:b.joinMerit,unit:b.unit,policy:b.policy,t:b.t,phase:b.phase,roundProd:b.roundProd.slice()");
rep("bs.forEach(b=>b.unit=unit)","bs.forEach((b,i)=>{b.unit=unit;b.policy=styles[i]})");
rep("const old=b.joined.length;","b.t=t;b.phase=-1;const old=b.joined.length;");
rep("const n=output(b,k);b.roundProd[k]=n;","b.phase=k;const n=output(b,k);b.roundProd[k]=n;");
rep("if(best<0||p.left<b.pending[best].left||p.left===b.pending[best].left&&p.c.id<b.pending[best].c.id)best=i","if(best<0||betterTarget(b,p,b.pending[best]))best=i");
rep("if(p.n[k]&&(best<0||p.left<b.pending[best].left||p.left===b.pending[best].left&&p.c.id<b.pending[best].c.id))best=j","if(p.n[k]&&(best<0||betterTarget(b,p,b.pending[best])))best=j");
rep("function evalPlan(b,t,hand,mask,s){",`function targetPriority(b,p){const c=p.c;let later=0;for(let k=b.phase+1;k<5;k++)later+=c.out[k];return (1.5*later+(4-b.t)*.6*projectedIncome(b,c)+.18*(c.vp+effectScore(b,c))+1.2*(c.joinMerit||0))/(p.left+.5);}
 function betterTarget(b,p,q){if(b.policy==='priority'){let d=targetPriority(b,p)-targetPriority(b,q);if(d)return d>0;}return p.left<q.left||p.left===q.left&&p.c.id<q.c.id;}
 const advanced=s=>s==='planner'||s==='priority';
 const expanded=s=>s==='wide'||advanced(s);
 function futureExtra(b,t){const remaining=2.5*(4-t),n=b.joined.length,project=a=>count(b,a)+remaining*(count(b,a)+1)/(n+5);let v=0;for(const c of b.joined){const e=c.effect;if(e){let x;if(e.kind==='attribute_score')x=project(e.attribute);else if(e.kind==='total_character_score')x=n+remaining;else if(e.kind==='merit_score')x=b.award+b.joinMerit+(4-t)*1.3;else if(e.kind==='complete_attribute_set_score')x=Math.min(...e.attributes.map(project));else throw Error(e.kind);v+=Math.min(e.cap,e.per*x)-effectScore(b,c);}v+=c.co*remaining;}return v;}
 function boardPotential(b,z,t){let v=score(z)-score(b)+.7*(futureExtra(z,t)-futureExtra(b,t));const rem=4-t;for(let k=0;k<5;k++){const out=output(z,k);v+=rem*1.5*(Math.min(out,4)+.45*Math.max(0,out-4));}for(const p of z.pending){const c=p.c;const progress=(c.price-p.left)/c.price;let feasible=1;for(let k=0;k<5;k++)if(p.n[k]>rem*(output(z,k)+.5))feasible*=.5;v+=.6*progress*feasible*(c.vp+forecast(z,t,c)+rem*projectedIncome(z,c)+(c.joinMerit||0));}return v+.4*z.wild+Math.min(2,z.roundProd.filter(n=>n>=3).length);}
 function evalPlan(b,t,hand,mask,s){`);
rep("let v=0;if(t===4)","if(advanced(s)&&t<4)return [boardPotential(b,z,t),-z.pending.length];let v=0;if(t===4)");
rep("if(bits(m)<=4)masks.push(m)","if(expanded(s)||bits(m)<=4)masks.push(m)");
rep("function keep(b,t,hand,s){let beam=",`function keep(b,t,hand,s){if(expanded(s)){let best=0,sc=evalPlan(b,t,hand,0,s);for(let m=1;m<1<<hand.length;m++){const v=evalPlan(b,t,hand,m,s);if(cmp(v,sc)>0){sc=v;best=m;}}return best;}let beam=`);

rep("award:0,joinMerit:0,unit:0,policy:","award:0,joinMerit:0,patron:0,ace:0,unit:0,policy:");
rep("joinMerit:b.joinMerit,unit:b.unit,policy:","joinMerit:b.joinMerit,patron:b.patron,ace:b.ace,unit:b.unit,policy:");
rep("n=(b.award||0)+(b.joinMerit||0);","n=e.token?(b[e.token]||0):(b.award||0)+(b.joinMerit||0);");
rep("v=(b.award||0)+(b.joinMerit||0)+(4-t)*1.2;","v=e.token?(b[e.token]||0)+(4-t)*.6:(b.award||0)+(b.joinMerit||0)+(4-t)*1.2;");
rep("x=b.award+b.joinMerit+(4-t)*1.3;","x=e.token?b[e.token]+(4-t)*.65:b.award+b.joinMerit+(4-t)*1.3;");
rep("b.joinMerit+=c.joinMerit||0;","b.joinMerit+=c.joinMerit||0;if(c.joinToken)b[c.joinToken]+=c.joinMerit;");
rep("if(unit>=4){const won=[0,0];for(let k=0;k<5;k++){const a=bs[0].roundProd[k],b=bs[1].roundProd[k];if(Math.max(a,b)>=3&&a!==b)won[a>b?0:1]++;}for(let j=0;j<2;j++)bs[j].award+=Math.min(2,won[j]);}",`if(unit>=4){const won=[[],[]];for(let k=0;k<5;k++){const a=bs[0].roundProd[k],b=bs[1].roundProd[k];if(Math.max(a,b)>=3&&a!==b)won[a>b?0:1].push(k);}for(let j=0;j<2;j++){const b=bs[j];for(const k of won[j].slice(0,2)){b.award++;if(unit>=8){const token=k===2?chooseToken(b):k===0||k===3?'patron':'ace';b[token]++;}}}}`);
rep("function game(cards,ord,mode,styles,unit){",`function chooseToken(b){let a=0,p=0;for(const c of b.joined){const e=c.effect;if(!e?.token)continue;const delta=Math.min(e.cap,e.per*(b[e.token]+1))-Math.min(e.cap,e.per*b[e.token]);if(e.token==='patron')p+=delta;else a+=delta;}return p>a?'patron':a>p?'ace':b.patron<=b.ace?'patron':'ace';}
 function game(cards,ord,mode,styles,unit){`);
rep("award:b.award,joinMerit:b.joinMerit,achievement:achievement(b)","award:b.award,joinMerit:b.joinMerit,patron:b.patron,ace:b.ace,achievement:achievement(b)");


const rrStart=source.indexOf("function runRound("),rrEnd=source.indexOf("function allocateMixed(");
if(rrStart<0||rrEnd<rrStart)throw Error("round anchors");
source=source.slice(0,rrStart)+"function planRound(b,hand,mask,track,t){\n b.t=t;b.phase=-1;const old=b.joined.length;\n for(let j=0;j<hand.length;j++)if(mask>>j&1){const c=hand[j];b.pending.push({c,n:c.cost.slice(),left:c.price});if(track)for(let k=0;k<5;k++)track.need[k]+=c.cost[k]}\n const tokens=hand.filter((_,i)=>!(mask>>i&1)).map(c=>c.rec);\n if(track)for(const k of tokens)track.recycle[k]++;\n allocateMixed(b,tokens,track);\n return {old,initial:[0,1,2,3,4].map(k=>output(b,k))};\n }\n function phaseAllocate(b,k,n,track,ctx){b.phase=k;b.roundProd[k]=n;if(track){track.prod[k]+=n;track.chain+=n-ctx.initial[k]}allocate(b,k,n,track)}\n function runRound(b,hand,mask,track,t){const ctx=planRound(b,hand,mask,track,t);for(let k=0;k<5;k++)phaseAllocate(b,k,output(b,k),track,ctx);if(track)track.joinByRound.push(b.joined.length-ctx.old);return b}\n function rules(unit){return {min:unit===10||unit===12?1:3,cap:unit===11||unit===12?5:2,step:unit>=9};}\n function awardColor(bs,k,ns,won,unit,ts){const rule=rules(unit);if(Math.max(...ns)<rule.min||ns[0]===ns[1])return -1;const j=ns[0]>ns[1]?0:1;if(won[j]>=rule.cap)return -1;const b=bs[j],token=k===2?chooseToken(b):k===0||k===3?'patron':'ace';b.award++;b[token]++;won[j]++;if(ts){ts[j].awardColors[k]++;ts[j].awardTokens[token]++;}return j;}\n function actualRound(bs,owned,masks,ts,t,unit){\n const ctx=bs.map((b,j)=>planRound(b,owned[j],masks[j],ts[j],t)),won=[0,0],rule=rules(unit);\n for(let k=0;k<5;k++){const ns=bs.map(b=>output(b,k));if(rule.step)awardColor(bs,k,ns,won,unit,ts);for(let j=0;j<2;j++)phaseAllocate(bs[j],k,ns[j],ts[j],ctx[j]);}\n if(!rule.step)for(let k=0;k<5;k++)awardColor(bs,k,bs.map(b=>b.roundProd[k]),won,unit,ts);\n for(let j=0;j<2;j++){ts[j].joinByRound.push(bs[j].joined.length-ctx[j].old);ts[j].awardRounds.push(won[j]);}\n }\n "+source.slice(rrEnd);
rep("picked:0,discard:0,events:{}","picked:0,discard:0,events:{},awardColors:zero(),awardTokens:{patron:0,ace:0},awardRounds:[]");
const gameStart=source.indexOf("   for(let j=0;j<2;j++){const m=keep(bs[j]"),gameEnd=source.indexOf("\n  }\n  return bs.map",gameStart);
if(gameStart<0||gameEnd<gameStart)throw Error("game anchors");
source=source.slice(0,gameStart)+`   const masks=bs.map((b,j)=>keep(b,t,owned[j],st[j]));
 for(let j=0;j<2;j++){const m=masks[j];ts[j].picked+=7;ts[j].discard+=7-bits(m);owned[j].forEach((c,i)=>{ts[j].events[c.id]={kept:!!(m>>i&1),joined:false,points:0,bonus:0}});}
 actualRound(bs,owned,masks,ts,t,unit);`+source.slice(gameEnd);


rep("x.price=sum(x.cost);","x.price=sum(x.cost)+(x.special?(x.specialN||1):0);");
rep("patron:0,ace:0,unit:0","patron:0,ace:0,spent:{patron:0,ace:0},unit:0");
rep("patron:b.patron,ace:b.ace,unit:b.unit","patron:b.patron,ace:b.ace,spent:{...b.spent},unit:b.unit");
rep("const score=b=>b.award+b.joinMerit+achievement(b)","const score=b=>(b.unit>=8?b.patron+b.ace:b.award+b.joinMerit)+achievement(b)");
rep("function allocate(b,k,n,track){","function settleSpecial(b,track){\n while(true){\n  let best=-1;\n  for(let i=0;i<b.pending.length;i++){\n   const p=b.pending[i];if(!p.c.special||p.left!==(p.c.specialN||1)||p.n.some(Boolean)||b[p.c.special]<(p.c.specialN||1))continue;\n   if(best<0||betterTarget(b,p,b.pending[best]))best=i;\n  }\n  if(best<0)return;\n  const p=b.pending.splice(best,1)[0],token=p.c.special;\n  const n=p.c.specialN||1;b[token]-=n;b.spent[token]+=n;\n  if(track)track.spendByCard[p.c.id]=(track.spendByCard[p.c.id]||0)+n;\n  p.left-=n;finish(b,p.c);\n }\n }\n "+"function allocate(b,k,n,track){");
rep("if(r>=0&&!p.n[r])continue;","if(r>=0&&!p.n[r]||r<0&&!p.n.some(Boolean))continue;");
rep("function fill(i,r){const p=b.pending[i];p.n[r]--;p.left--;if(!p.left){finish(b,p.c);b.pending.splice(i,1)}}","function fill(i,r){const p=b.pending[i];p.n[r]--;p.left--;if(!p.left){finish(b,p.c);b.pending.splice(i,1)}settleSpecial(b,track)}");
rep("if(--p.left===0){finish(b,p.c);b.pending.splice(best,1)}}","if(--p.left===0){finish(b,p.c);b.pending.splice(best,1)}settleSpecial(b,track)}");
rep("const ctx=bs.map((b,j)=>planRound(b,owned[j],masks[j],ts[j],t)),won=[0,0],rule=rules(unit);","const ctx=bs.map((b,j)=>planRound(b,owned[j],masks[j],ts[j],t)),won=[0,0],rule=rules(unit);");
rep("if(rule.step)awardColor(bs,k,ns,won,unit,ts);for(let j=0;j<2;j++)phaseAllocate(bs[j],k,ns[j],ts[j],ctx[j]);","if(rule.step)awardColor(bs,k,ns,won,unit,ts);for(let j=0;j<2;j++){bs[j].phase=k;settleSpecial(bs[j],ts[j]);phaseAllocate(bs[j],k,ns[j],ts[j],ctx[j]);}");
rep("allocateMixed(b,tokens,track);\n return","settleSpecial(b,track);allocateMixed(b,tokens,track);\n return");
rep("if(track)for(let k=0;k<5;k++)track.need[k]+=c.cost[k]","if(track){for(let k=0;k<5;k++)track.need[k]+=c.cost[k];if(c.special)track.specialNeed[c.special]+=c.specialN||1}");
rep("awardRounds:[]}","awardRounds:[],specialNeed:{patron:0,ace:0},spendByCard:{}}");
rep("const counts={};for(const c of b.joined)","for(const token of ['patron','ace']){const left=b.pending.filter(p=>p.c.special===token).reduce((n,p)=>n+(p.c.specialN||1),0);if(s.specialNeed[token]!==left+b.spent[token])throw Error('special cost balance');if(b[token]<0||b[token]+b.spent[token]!==s.awardTokens[token]+b.joined.filter(c=>c.joinToken===token).reduce((n,c)=>n+c.joinMerit,0))throw Error('token balance');}const counts={};for(const c of b.joined)");
rep("patron:b.patron,ace:b.ace,achievement:achievement(b)","patron:b.patron,ace:b.ace,spent:b.spent,achievement:achievement(b)");
rep("for(const p of z.pending){const c=p.c;const progress=(c.price-p.left)/c.price;let feasible=1;","for(const p of z.pending){const c=p.c;const progress=(c.price-p.left)/c.price;let feasible=c.special&&z[c.special]<(c.specialN||1)?(rem>0?.65:0):1;");


rep("spendByCard:{}}","spendByCard:{},rounds:[]}");
rep("actualRound(bs,owned,masks,ts,t,unit);",`const prev=bs.map((b,j)=>({joined:b.joined.length,pending:b.pending.length,waste:ts[j].waste.slice(),prod:ts[j].prod.slice(),chain:ts[j].chain,wildPaid:sum(ts[j].wildPaid),award:b.award,joinMerit:b.joinMerit,spent:b.spent.patron+b.spent.ace,score:score(b),ids:new Set(b.joined.map(c=>c.id))}));
 actualRound(bs,owned,masks,ts,t,unit);
 if(hands.some(h=>h.length!==mode-7))throw Error("draft remainder");
 for(let j=0;j<2;j++){const b=bs[j],s=ts[j],p=prev[j],gap=zero();for(const q of b.pending){if(q.left!==sum(q.n)+(q.c.special?(q.c.specialN||1):0)||q.n.some(n=>n<0)||q.left<=0)throw Error("pending balance");for(let k=0;k<5;k++)gap[k]+=q.n[k];}for(let k=0;k<5;k++)if(s.need[k]!==s.paid[k]+s.wildPaid[k]+gap[k]||s.prod[k]+s.recycle[k]!==s.paid[k]+s.waste[k])throw Error("round resource balance");if(s.picked!==b.joined.length+b.pending.length+s.discard||sum(s.waste)!==5*s.converted+b.surplus||s.converted!==sum(s.wildPaid)+b.wild||b.patron+b.ace+b.spent.patron+b.spent.ace!==b.award+b.joinMerit)throw Error("round account");
 s.rounds.push({t,picks:owned[j].map(c=>c.id),kept:owned[j].filter((c,i)=>masks[j]>>i&1).map(c=>c.id),scrap:7-bits(masks[j]),newJoin:b.joined.filter(c=>!p.ids.has(c.id)).map(c=>c.id),joined:b.joined.length,pending:b.pending.map(q=>({id:q.c.id,left:q.left,n:q.n.slice(),special:q.c.special||null})),prod:s.prod.map((n,k)=>n-p.prod[k]),waste:s.waste.map((n,k)=>n-p.waste[k]),chain:s.chain-p.chain,wildPaid:sum(s.wildPaid)-p.wildPaid,wild:b.wild,award:b.award-p.award,joinReward:b.joinMerit-p.joinMerit,spent:b.spent.patron+b.spent.ace-p.spent,score:score(b),patron:b.patron,ace:b.ace});}
 `);


rep("spent:{patron:0,ace:0},unit:0","spent:{patron:0,ace:0,wild:0},rewardQueue:[],rewardOrd:zero(),rewardWild:0,unit:0");
rep("spent:{...b.spent},unit:b.unit","spent:{...b.spent},rewardQueue:b.rewardQueue.slice(),rewardOrd:b.rewardOrd.slice(),rewardWild:b.rewardWild,unit:b.unit");
rep("for(let j=0;j<5;j++)b.out[j]+=c.out[j];}","for(let j=0;j<5;j++)b.out[j]+=c.out[j];if(c.joinWild){b.wild+=c.joinWild;b.rewardWild+=c.joinWild;}if(c.joinResourceN){b.rewardOrd[c.joinResource]+=c.joinResourceN;for(let i=0;i<c.joinResourceN;i++)b.rewardQueue.push(c.joinResource);}}");
const astart=source.indexOf("function allocate(b,k,n,track)"),aend=source.indexOf("function planRound",astart);if(astart<0||aend<0)throw Error("allocate anchors");
source=source.slice(0,astart)+"function drain(b,tokens,track){\n const input=tokens.slice();\n function target(r){let best=-1;for(let i=0;i<b.pending.length;i++){const p=b.pending[i];if(r>=0&&!p.n[r]||r<0&&!p.n.some(Boolean))continue;if(best<0||betterTarget(b,p,b.pending[best]))best=i}return best}\n function fill(i,r){const p=b.pending[i];p.n[r]--;p.left--;if(!p.left){b.pending.splice(i,1);finish(b,p.c)}settleSpecial(b,track)}\n settleSpecial(b,track);\n while(true){\n  if(b.rewardQueue.length||input.length){\n   const k=b.rewardQueue.length?b.rewardQueue.shift():input.shift();\n   const j=target(k);\n   if(j>=0){fill(j,k);if(track)track.paid[k]++}\n   else{b.surplus++;if(b.surplus===5){b.surplus=0;b.wild++;if(track)track.converted++}if(track)track.waste[k]++;settleSpecial(b,track)}\n   continue;\n  }\n  if(b.wild){const j=target(-1);if(j>=0){const p=b.pending[j];let r=-1;for(let h=0;h<5;h++)if(p.n[h]&&(r<0||p.n[h]-output(b,h)>=p.n[r]-output(b,r)))r=h;b.wild--;fill(j,r);if(track)track.wildPaid[r]++;continue;}}\n  break;\n }\n }\n function allocate(b,k,n,track){drain(b,Array(n).fill(k),track)}\n "+source.slice(aend);
const mstart=source.indexOf("function allocateMixed"),mend=source.indexOf("function targetPriority",mstart);if(mstart<0||mend<0)throw Error("mixed anchors");
source=source.slice(0,mstart)+"function allocateMixed(b,tokens,track){drain(b,tokens,track)}\n "+source.slice(mend);
rep("specialNeed:{patron:0,ace:0}","specialNeed:{patron:0,ace:0,wild:0}");
if(source.split("s.prod[k]+s.recycle[k]!==s.paid[k]+s.waste[k]").length!==3)throw Error("resource ledger count");
source=source.replaceAll("s.prod[k]+s.recycle[k]!==s.paid[k]+s.waste[k]","s.prod[k]+s.recycle[k]+b.rewardOrd[k]!==s.paid[k]+s.waste[k]");
if(source.split("s.converted!==sum(s.wildPaid)+b.wild").length!==3)throw Error("wild ledger count");
source=source.replaceAll("s.converted!==sum(s.wildPaid)+b.wild","s.converted+b.rewardWild!==sum(s.wildPaid)+b.wild+b.spent.wild");
rep("s.rounds.push({t,picks:","if(b.rewardQueue.length||b.wild<0||s.specialNeed.wild!==b.spent.wild+b.pending.filter(p=>p.c.special==='wild').reduce((n,p)=>n+(p.c.specialN||1),0))throw Error('round wild fee');s.rounds.push({t,rewardOrd:b.rewardOrd.slice(),rewardWild:b.rewardWild,wildSpent:b.spent.wild,picks:");
rep("score:score(b),joined:b.joined.length","score:score(b),rewardOrd:b.rewardOrd,rewardWild:b.rewardWild,joined:b.joined.length");

source+="\nconst unitFor=p=>(p.endsWith('12')?10:12);const checks=[];function check(n,x){if(!x)throw Error(n);checks.push(n)};let b=newBoard();const j={id:'J',attr:'献身',cost:[1,0,0,0,0],price:1,out:zero(),rec:0,vp:0,co:0,joinMerit:2};let z=runRound(copy(b),[j],1,null,1);check('join reward once',z.joinMerit===2);check('preview isolated',b.joinMerit===0);runRound(z,[],0,null,2);check('no repeat',z.joinMerit===2);check('scrap no reward',runRound(copy(b),[j],0,null,1).joinMerit===0);let m={effect:{kind:'merit_score',per:2,cap:19}};check('merit multiplier',effectScore({...z,award:3},m)===10);check('merit cap',effectScore({...z,award:10},m)===19);let p={id:'P',attr:'献身',out:zero(),prodEffect:{attribute:'献身',resource:'MAT',per:1,cap:4}};finish(b,p);check('attribute self counts',output(b,0)===3);check('dynamic production snapshot',runRound(copy(b),[j],1,null,1).roundProd[0]===3);check('later snapshot updates',output(runRound(copy(b),[j],1,null,1),0)===4);const hand=[j,{...j,id:'K'},{...j,id:'L'}];let full=newBoard();let chosen=keep(full,1,hand,'wide');check('full mask optimal',Array.from({length:8},(_,i)=>i).every(i=>cmp(evalPlan(full,1,hand,chosen,'wide'),evalPlan(full,1,hand,i,'wide'))>=0));let q1={c:{...j,id:'A',out:zero(),income:0},left:1},q2={c:{...j,id:'B',out:[0,0,0,2,0],income:2},left:1};check('default target stable',betterTarget(newBoard(),q1,q2));check('priority favors later production',betterTarget({...newBoard(),policy:'priority'},q2,q1));let tb=newBoard();check('equal choice patron',chooseToken(tb)==='patron');tb.patron=1;check('balance choice ace',chooseToken(tb)==='ace');const pa={effect:{kind:'merit_score',token:'patron',per:4,cap:28}};const aa={effect:{kind:'merit_score',token:'ace',per:4,cap:28}};tb.patron=3;tb.ace=1;check('separate multiplier',effectScore(tb,pa)===12&&effectScore(tb,aa)===4);tb.joined.push({...aa,id:'A'});check('choice follows marginal score',chooseToken(tb)==='ace');tb.ace=7;check('capped multiplier chooses other',chooseToken(tb)==='patron');const tc={...j,id:'TJ',joinToken:'patron',joinMerit:2};let tz=runRound(newBoard(),[tc],1,null,1);check('join token once',tz.patron===2&&tz.ace===0&&tz.joinMerit===2);runRound(tz,[],0,null,2);check('no token repeat',tz.patron===2);check('scrap grants no token',runRound(newBoard(),[tc],0,null,1).patron===0);const cloned=copy(tz);cloned.patron++;check('token preview isolated',tz.patron===2&&cloned.patron===3);let ab=[newBoard(),newBoard()],ww=[0,0];check('award tie',awardColor(ab,0,[3,3],ww,12,null)===-1);check('award zero',awardColor(ab,0,[0,0],ww,12,null)===-1);check('threshold3 blocks two',awardColor(ab,0,[2,1],ww,9,null)===-1);check('threshold1 white patron',awardColor(ab,0,[2,1],ww,10,null)===0&&ab[0].patron===1);check('black ace',awardColor(ab,1,[1,0],ww,10,null)===0&&ab[0].ace===1);check('cap2 blocks third',awardColor(ab,2,[2,1],ww,10,null)===-1);check('cap5 permits third',awardColor(ab,2,[2,1],ww,12,null)===0);check('green gives one',ab[0].patron+ab[0].ace===3);check('yellow patron blue ace',awardColor(ab,3,[1,0],ww,12,null)===0&&awardColor(ab,4,[1,0],ww,12,null)===0&&ab[0].patron===3&&ab[0].ace===2);let sb=newBoard();sb.unit=12;sb.patron=1;const sp={id:'SP',attr:'献身',cost:[1,0,0,0,0],price:2,out:zero(),rec:0,vp:5,co:0,special:'patron'};let sx=runRound(copy(sb),[sp],1,null,1);check('special paid once',sx.spent.patron===1&&sx.patron===0&&sx.joined.length===1);check('spend removes base point',score(sx)===5);check('spend preview isolated',sb.patron===1&&sb.spent.patron===0);let sn=newBoard();sn.unit=12;sn.ace=2;sn.wild=3;runRound(sn,[sp],1,null,1);check('wild or ace cannot pay patron',sn.pending.length===1&&sn.pending[0].left===1&&sn.ace===2&&sn.patron===0);sn.patron=1;settleSpecial(sn,null);check('later token completes',sn.joined.length===1&&sn.patron===0&&sn.spent.patron===1);settleSpecial(sn,null);check('no repeat payment',sn.spent.patron===1);let sm=newBoard();sm.unit=12;sm.patron=2;sm.joined.push({id:'M',attr:'献身',vp:0,co:0,effect:{kind:'merit_score',token:'patron',per:4,cap:28}});let sv=score(sm);let sz=runRound(sm,[sp],1,null,1);check('spending reduces multiplier',effectScore(sz,sz.joined[0])===4&&score(sz)===sv);let d2={...sp,id:'D2',specialN:2,price:3};let d=newBoard();d.unit=12;d.patron=1;d.ace=4;d.wild=2;runRound(d,[d2],1,null,1);check('two tokens atomic shortage',d.pending.length===1&&d.pending[0].left===2&&d.patron===1&&d.spent.patron===0&&d.ace===4);d.patron++;settleSpecial(d,null);check('two tokens exact payment',d.patron===0&&d.spent.patron===2&&d.joined.length===1&&score(d)===9);settleSpecial(d,null);check('no double spending two',d.spent.patron===2);let dm=newBoard();dm.unit=12;dm.patron=4;dm.joined.push({id:'DM',attr:'献身',vp:0,co:0,effect:{kind:'merit_score',token:'patron',per:4,cap:28}});let oldScore=score(dm);runRound(dm,[d2],1,null,1);check('two tokens removes ten points before new card',score(dm)===oldScore-10+5&&dm.patron===2);let da=newBoard();da.unit=12;da.ace=2;let dA={...d2,id:'DA',special:'ace'};runRound(da,[dA],1,null,1);check('two ace payment',da.ace===0&&da.spent.ace===2&&da.joined.length===1);const rewardCard={...sp,id:'RW',price:1,special:undefined,out:zero(),vp:0,joinWild:1};const rewardTarget={...sp,id:'RT',cost:[0,0,0,0,1],price:1,special:undefined,out:zero(),vp:0};let rw=newBoard();rw.unit=12;runRound(rw,[rewardCard,rewardTarget],3,null,1);check('wild join reward completes next card',rw.joined.length===2&&rw.rewardWild===1&&rw.wild===0);let rr=newBoard();rr.unit=12;const instant={...rewardCard,id:'RI',joinWild:0,joinResource:4,joinResourceN:1};runRound(rr,[instant,rewardTarget],3,null,1);check('immediate resource chain',rr.joined.length===2&&rr.rewardOrd[4]===1&&rr.roundProd[4]===0);runRound(rr,[],0,null,2);check('instant and wild no recurring reward',rr.rewardOrd[4]===1&&rr.rewardWild===0);let rs=newBoard();rs.unit=12;rs.surplus=4;rs.pending.push({c:instant,n:[1,0,0,0,0],left:1});allocate(rs,0,1,null);check('instant surplus converts',rs.surplus===0&&rs.wild===1);let rt=newBoard();rt.unit=12;const fee={...sp,id:'WF',special:'wild',specialN:1,price:2};rt.patron=2;rt.ace=2;runRound(rt,[fee],1,null,1);check('wild fee not paid by people',rt.pending.length===1&&rt.pending[0].left===1&&rt.spent.wild===0);rt.wild=1;settleSpecial(rt,null);check('wild fee exact payment',rt.pending.length===0&&rt.spent.wild===1&&rt.wild===0&&rt.patron===2&&rt.ace===2);let ri=newBoard();ri.unit=12;const late={...instant,id:'RL',out:[1,1,0,0,0]};let rz=runRound(copy(ri),[late,rewardTarget],3,null,1);check('same color not repeated and later color participates',rz.roundProd[0]===2&&rz.roundProd[1]===2&&rz.joined.length===2);check('reward preview isolated',ri.rewardOrd[4]===0&&ri.rewardWild===0&&ri.rewardQueue.length===0);check('scrap grants no resource reward',runRound(newBoard(),[instant],0,null,1).rewardOrd[4]===0);let vd=newBoard();vd.unit=12;let vc={...sp,id:'VD',special:undefined,attr:'英知',out:[0,0,2,0,0],vp:0,prodEffect:{kind:'attribute_production',attribute:'神秘',resource:'KNOW',per:1,cap:2}};finish(vd,vc);check('variable base floor',output(vd,2)===3);vd.joined.push({id:'V1',attr:'神秘'});check('variable one matching',output(vd,2)===4);vd.joined.push({id:'V2',attr:'神秘'},{id:'V3',attr:'神秘'});check('variable total max four',output(vd,2)===5);let xs={...sp,attr:'技巧',effect:{kind:'attribute_score',attribute:'社交',per:1,cap:4}};check('cross excludes own attribute',effectScore({joined:[xs,{attr:'社交'},{attr:'社交'}]},xs)===2);let ps={...sp,effect:{kind:'merit_score',token:'patron',per:2,cap:14}};check('person multiplier cap and separate token',effectScore({patron:8,ace:0},ps)===14&&effectScore({patron:0,ace:8},ps)===0);const rows=[];for(const [profile,cards] of Object.entries(profiles))for(const mode of [7,10])for(const pair of [['priority','priority'],['priority','growth']])for(const seed of seeds){const ord=shuffle(seed);for(const seat of (pair[0]===pair[1]?[0]:[0,1])){const styles=seat===0?pair:pair.slice().reverse();const z=game(cards,ord,mode,styles,unitFor(profile));rows.push({profile,mode,seed,pair:pair.join('/'),seat,a:z[seat],b:z[1-seat]})}}return {rows,checks};}\nreturn simulate(profiles,seeds);";
const start=Number(process.argv[2]||772000),n=Number(process.argv[3]||30);if(!Number.isSafeInteger(start)||!Number.isSafeInteger(n)||n<2)throw Error("args");const seeds=Array.from({length:n},(_,i)=>start+i);
const result=new Function("profiles","seeds",source)(variants,seeds);
console.log(JSON.stringify({ref,seeds,synergyChanges,...result},null,2));
