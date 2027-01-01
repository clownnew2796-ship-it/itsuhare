// Analytical checks of the provisional 60-card pool; NOT a game simulation.
function choose(n,k){if(k<0||k>n)return 0;let v=1;for(let i=1;i<=k;i++)v=v*(n-i+1)/i;return v;}
const atLeastOne=(K,n)=>1-choose(60-K,n)/choose(60,n);
const percent=x=>(100*x).toFixed(2)+'%';
for(const [label,K] of [['early',24],['MAT',16],['MANA',14],['KNOW',12],['REN',10],['REL',8]]) console.log(label,K,percent(atLeastOne(K,7)),percent(atLeastOne(K,14)));
console.log('early >=2 in 7',percent(1-(choose(36,7)+24*choose(36,6))/choose(60,7)));
console.log('both count scorers dealt',percent(56*55/(60*59)));
console.log('at least one count scorer dealt',percent(1-4*3/(60*59)));
