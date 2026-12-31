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
// face-up groups on made-up hands: each one must be a group of the same tile and size in the hand. The slow check takes those
// groups out of each way by hand, then counts the rest the same slow way as above
let nl=0,dead=0;
for(let i=0;i<900;i++){const g=[];let t=0;while(t<14){const k=Math.min(rnd(6)+1,14-t);g.push({s:S[rnd(16)],n:k,c:rnd(3)});t+=k}const h={g,sh:rnd(4)};h.ways=ways(h);
 const wall=KINDS.flatMap(k=>Array(k=='F'?8:4).fill(k)).concat(Array(8).fill('J')),take=k=>{const j=wall.indexOf(k);if(j<0)return 0;wall.splice(j,1);return 1};
 const w0=h.ways[rnd(h.ways.length)],bigs=w0.filter(([k,z])=>z>2),lk=[];
 // usually a group the hand really has, sometimes the wrong size or a tile it doesn't use
 for(let q=0;q<1+rnd(2)&&bigs.length;q++){let[k,z]=bigs[rnd(bigs.length)];if(!rnd(5))z+=rnd(2)?1:-1;if(!rnd(8))k=KINDS[rnd(KINDS.length)];if(z<3||lk.some(x=>x.k==k))continue;const j=rnd(3)?0:1;let ok=1;for(let x=0;x<z-j;x++)ok&=take(k);for(let x=0;x<j;x++)ok&=take('J');if(ok)lk.push({k,size:z,j})}
 if(!lk.length)continue;const LT=lk.reduce((a,x)=>a+x.size,0),r=[];if(LT>13)continue;
 for(const k of w0.flatMap(([k,z])=>Array(z).fill(k)))if(r.length<13-LT&&rnd(3)&&take(k))r.push(k);while(r.length<13-LT)r.push(wall.splice(rnd(wall.length),1)[0]);
 const c=tally(r);let best=-1;for(const p of['DBC','DCB','BDC','BCD','CDB','CBD'])for(let d=-8;d<9;d++){const ns=g.filter(q=>/[1-9]/.test(q.s));if(d&&(!h.sh||d%h.sh||!ns.length))continue;if(ns.some(q=>+q.s+d<1||+q.s+d>9||(d&&h.sh==3&&(+q.s+d)%3)))continue;
  const gs=g.map(q=>[/[1-9]/.test(q.s)?p[q.c]+(+q.s+d):q.s=='D'?{D:'s',B:'g',C:'r'}[p[q.c]]:q.s=='0'?'s':q.s,q.n]);let fits=1;
  for(const x of lk){const j=gs.findIndex(([k,z])=>k==x.k&&z==x.size&&z>2);if(j<0){fits=0;break}gs.splice(j,1)}if(!fits)continue;
  const need={},big={};gs.forEach(([k,z])=>{need[k]=(need[k]||0)+z;if(z>2)big[k]=(big[k]||0)+z});
  let nat=0,def=0;for(const k in need){const u=Math.min(c[k],need[k]);nat+=u;const small=need[k]-(big[k]||0);def+=Math.max(0,(big[k]||0)-Math.max(0,u-small))}best=Math.max(best,nat+Math.min(def,c.J)+LT)}
 const q=planMine(h,r,lk);nl++;if(q.no)dead++;
 if((q.no?-1:q.got)!=best||(!q.no&&(q.extra.length+q.spareJ+q.got!=13||!lk.every(x=>q.groups.some(y=>y.lk&&y.k==x.k&&y.size==x.size&&y.j==x.j))))){bad++;if(bad<4)console.log('face up',JSON.stringify(lk),g.map(q=>q.s.repeat(q.n)+q.c).join(' '),h.sh,r.join(),q.no?-1:q.got,best)}}
console.log('my card face-up checks',nl,'of them impossible',dead,'bad',bad);

process.exit(bad?1:0)
