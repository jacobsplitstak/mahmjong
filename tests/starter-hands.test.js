const {KINDS,HANDS,plan,rank,isWin,tally}=require('../src/solver.js');
const ex=s=>s.split(' ').flatMap(g=>{const m=g.match(/^(.+?)x(\d)$/);return m?Array(+m[2]).fill(m[1]):[g]});
let bad=0;const chk=(c,m)=>{if(!c){bad++;console.log('FAIL',m)}};
for(const h of HANDS){const r=ex(h.ex);chk(r.length==14,h.name+' len');chk(isWin(h,r),h.name+' example wins');
 // swapping one tile for a joker: allowed only in groups of 3+
 r.forEach((t,i)=>{const q=r.slice();q[i]='J';const p=plan(h,q),g=plan(h,r).groups.find(g=>g.k==(t[0]=='F'?'F':t));
  const can=!h.noJ&&r.filter(z=>(z[0]=='F'?'F':z)==(t[0]=='F'?'F':t)).length>2; if(can!=(p.need==0))chk(false,h.name+' joker for '+t+' need '+p.need)});}
// independent exhaustive check: recursive search over every group assignment
function brute(h,rack){const c=tally(rack);let best=0;const J=h.noJ?0:c.J;
 const go=(sizes,used,nat,def,ok,minI)=>{ if(!sizes.length){best=Math.max(best,nat+Math.min(J,def));return}
  const[s,...r]=sizes;for(let i=0;i<KINDS.length;i++){const k=KINDS[i];if(used.has(k)||!ok(k))continue;if(c[k]==0&&used.z)continue;
   if(minI&&minI.s==s&&i<minI.i)continue;const u=new Set(used);u.add(k);const a=Math.min(c[k],s);go(r,u,nat+a,def+(s>2?s-a:0),ok,{s,i})}};
 const f=(h.fixed||[]);const base=(ok,runS)=>{const u=new Set(f.map(x=>x[0]));let nat=0,def=0;f.forEach(([k,s])=>{const a=Math.min(c[k],s);nat+=a;if(s>2)def+=s-a});
  if(runS)for(let n=1;n<10;n++){u.add(runS+n);nat+=Math.min(1,c[runS+n])}
  go([...(h.free||[]),...(h.pair?[2]:[]),...(h.pairs?Array(7).fill(2):[])],u,nat,def,ok,null)};
 if(h.run)for(const s of'DBC')base(k=>!(k[0]==s&&k[1]),s);else if(h.suit)for(const s of'DBC')base(k=>k[0]==s&&k[1],0);else base(h.ok||(()=>true),0);return best}
// limit brute to racks drawn from few kinds so it is exhaustive but quick
let seed=7;const rnd=n=>{seed=(seed*1103515245+12345)&0x7fffffff;return Math.floor(seed/0x7fffffff*n)};
let n=0;const T0=Date.now();
for(let it=0;it<260;it++){const wall=KINDS.flatMap(k=>Array(k=='F'?8:4).fill(k)).concat(Array(8).fill('J'));const r=[];const len=rnd(14)+1;const nar=it%3?KINDS.slice().sort(()=>rnd(3)-1).slice(0,7).concat('J'):null;
 while(r.length<len){const i=rnd(wall.length);if(nar&&!nar.includes(wall[i]))continue;r.push(wall.splice(i,1)[0])}
 for(const h of HANDS){if(h.pairs||(['family','low','high'].includes(h.id)&&it>25))continue;if(it>90&&['kongs','garden'].includes(h.id))continue;const p=plan(h,r),b=brute(h,r);n++;chk(p.got==b,`${h.name} ${r} plan ${p.got} brute ${b}`);
  // plan is made only of tiles held
  const c=tally(r);p.groups.forEach(g=>{c[g.k]-=g.have;c.J-=g.j;chk(g.have+g.j<=g.size&&(g.size>2||!g.j),'group shape')});chk(Object.values(c).every(v=>v>=0),'overuse');chk(p.extra.length+p.spareJ+p.got==r.length,'extras add up '+h.name)}}
console.log('brute comparisons',n,'bad',bad,'ms',Date.now()-T0);
let t=Date.now();for(let i=0;i<200;i++)rank(ex('B2x3 D5x2 C7 Ex3 D9x2 Jx2 F1'));console.log('rank ms each',(Date.now()-t)/200);
process.exit(bad?1:0)
