// planMine against a separate slow check on made-up hands
const fs=require('fs');const src=fs.readFileSync(require('path').join(__dirname,'../src/app.html'),'utf8');const {KINDS,tally}=require('../src/solver.js');
const a=src.indexOf('const MAXH='),b=src.indexOf('const line=');const int=(v,a,b,d)=>Number.isInteger(v)&&v>=a&&v<=b?v:d;
const {ways,planMine}=new Function('int','KINDS','tally',src.slice(a,b)+';return{ways,planMine}')(int,KINDS,tally);
let seed=3;const rnd=n=>{seed=(seed*1103515245+12345)&0x7fffffff;return Math.floor(seed/0x7fffffff*n)};
const S='123456789FNEWSD0';let bad=0,n=0;
for(let i=0;i<1500;i++){const g=[];let t=0;while(t<14){const k=Math.min(rnd(6)+1,14-t);g.push({s:S[rnd(16)],n:k,c:rnd(3)});t+=k}const h={g,sh:rnd(4)};h.ways=ways(h);
 // slow: loop suits and shifts by hand, count each tile kind
 const wall=KINDS.flatMap(k=>Array(k=='F'?8:4).fill(k)).concat(Array(8).fill('J')),r=[];const near=h.ways[rnd(h.ways.length)].flatMap(([k,z])=>Array(z).fill(k));for(const k of near)if(rnd(3)){const j=wall.indexOf(k);if(j>=0)r.push(wall.splice(j,1)[0])}while(r.length<13)r.push(wall.splice(rnd(wall.length),1)[0]);
 const c=tally(r);let best=0;for(const p of['DBC','DCB','BDC','BCD','CDB','CBD'])for(let d=-8;d<9;d++){const ns=g.filter(q=>/[1-9]/.test(q.s));if(d&&(!h.sh||d%h.sh||!ns.length))continue;if(ns.some(q=>+q.s+d<1||+q.s+d>9||(d&&h.sh==3&&(+q.s+d)%3)))continue;
  const need={},big={};g.forEach(q=>{const k=/[1-9]/.test(q.s)?p[q.c]+(+q.s+d):q.s=='D'?{D:'s',B:'g',C:'r'}[p[q.c]]:q.s=='0'?'s':q.s;need[k]=(need[k]||0)+q.n;if(q.n>2)big[k]=(big[k]||0)+q.n});
  let nat=0,def=0;for(const k in need){const u=Math.min(c[k],need[k]);nat+=u;const small=need[k]-(big[k]||0);def+=Math.max(0,(big[k]||0)-Math.max(0,u-small))}best=Math.max(best,nat+Math.min(def,c.J))}
 const q=planMine(h,r);n++;if(q.got!=best||q.extra.length+q.spareJ+q.got!=13){bad++;if(bad<4)console.log(g.map(q=>q.s.repeat(q.n)+q.c).join(' '),h.sh,r.join(),q.got,best)}}
console.log('my card finder checks',n,'bad',bad);
process.exit(bad?1:0)
