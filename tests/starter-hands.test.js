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
// face-up groups: a separate exhaustive search. Every group in the hand gets a tile, and each face-up group must be a group
// of the same tile and the same size (never the pair). Tiles that aren't held are all alike, so only the first unused one is tried
function bruteL(h,hid,lk){const c=tally(hid),J=h.noJ?0:c.J,LT=lk.reduce((a,g)=>a+g.size,0);let best=-1;if(h.pairs)return -1;
 const isL=k=>lk.some(g=>g.k==k),vs=h.run?[...'DBC'].map(s=>({ok:k=>!(k[0]==s&&k[1]),pre:[1,2,3,4,5,6,7,8,9].map(n=>[s+n,1])})):h.suit?[...'DBC'].map(s=>({ok:k=>k[0]==s&&!!k[1],pre:[]})):[{ok:h.ok||(()=>true),pre:(h.fixed||[]).slice()}];
 for(const v of vs){const slots=[...(h.free||[]),...(h.pair?[2]:[])];
  const go=(i,asg)=>{if(i==slots.length){const all=[...v.pre,...asg],taken=new Set();
    for(const g of lk){const j=all.findIndex(([k,z],x)=>!taken.has(x)&&k==g.k&&z==g.size&&z>2);if(j<0)return;taken.add(j)}
    let nat=0,def=0;all.forEach(([k,z],x)=>{if(taken.has(x))return;const a=Math.min(c[k],z);nat+=a;if(z>2)def+=z-a});best=Math.max(best,nat+Math.min(J,def)+LT);return}
   const used=new Set([...v.pre,...asg].map(x=>x[0]));let zero=0;
   for(const k of KINDS){if(used.has(k)||!v.ok(k))continue;if(!c[k]&&!isL(k)&&zero++)continue;asg.push([k,slots[i]]);go(i+1,asg);asg.pop()}};
  go(0,[])}
 return best}
let nl=0,dead=0;const T1=Date.now();
for(let it=0;it<140;it++){const wall=KINDS.flatMap(k=>Array(k=='F'?8:4).fill(k)).concat(Array(8).fill('J')),nar=KINDS.slice().sort(()=>rnd(3)-1).slice(0,6).concat('J');
 const take=k=>{const i=wall.indexOf(k);if(i<0)return 0;wall.splice(i,1);return 1};
 // one or two face-up groups, mostly ones a hand could really hold
 const lk=[];for(let q=0;q<1+rnd(2);q++){const k=rnd(4)?nar[rnd(6)]:['F','r','g','s','N','E','W','S'][rnd(8)];if(lk.some(g=>g.k==k))continue;const size=3+(rnd(3)==0)+(rnd(12)==0),j=rnd(3)?0:1+rnd(2);let ok=1;for(let x=0;x<size-j;x++)ok&=take(k);for(let x=0;x<j;x++)ok&=take('J');if(ok&&size-j>0)lk.push({k,size,j})}
 const LT=lk.reduce((a,g)=>a+g.size,0),len=Math.min(14-LT,rnd(12)+1),r=[];let guard=0;while(r.length<len&&guard++<5000){const i=rnd(wall.length);if(it%3&&!nar.includes(wall[i]))continue;r.push(wall.splice(i,1)[0])}
 for(const h of HANDS){if(['family','low','high'].includes(h.id)&&it>30)continue;const p=plan(h,r,lk),b=bruteL(h,r,lk);nl++;if(p.no)dead++;
  chk((p.no?-1:p.got)==b,`face up ${JSON.stringify(lk)} ${h.name} ${r} plan ${p.no?-1:p.got} brute ${b}`);if(p.no)continue;
  // each face-up group is in the plan as it is, and the rest is made only of hidden tiles
  chk(lk.every(g=>p.groups.some(q=>q.lk&&q.k==g.k&&q.size==g.size&&q.j==g.j&&q.have==g.size-g.j)),'face-up group kept '+h.name);
  const c=tally(r);p.groups.forEach(g=>{if(g.lk)return;c[g.k]-=g.have;c.J-=g.j;chk(g.have+g.j<=g.size&&(g.size>2||!g.j),'group shape')});chk(Object.values(c).every(v=>v>=0),'overuse with face up');
  chk(p.extra.length+p.spareJ+p.got==r.length+LT,'extras add up with face up '+h.name);chk(new Set(p.groups.map(g=>g.k)).size==p.groups.length,'every group a different tile')}}
// no face-up groups: the third argument changes nothing
for(const h of HANDS){const r=ex('B2x3 D5x2 C7 Ex3 D9x2 Jx2 F1');chk(JSON.stringify(plan(h,r).groups)==JSON.stringify(plan(h,r,[]).groups),'empty face up '+h.name)}
// the cases found by review: a face-up 3 is not a 4, 3 Flowers are not the 4 Flowers, a Joker stays in its group
const pl=(id,hid,lk)=>plan(HANDS.find(h=>h.id==id),ex(hid),lk);
chk(pl('kongs','D5 B8x4 C1x4 rx2',[{k:'D5',size:3,j:0}]).no,'3 face up is not a kong');chk(pl('family','D5 B8x4 C1x4 rx2',[{k:'D5',size:3,j:0}]).need==3,'Big Family 3 to go');
chk(pl('kongs','B8x4 C1x4 rx2',[{k:'D5',size:4,j:0}]).need==0,'4 face up wins Three Kongs');chk(pl('garden','B4x4 C6x3 D9x3',[{k:'F',size:3,j:0}]).no,'3 Flowers are not the 4 Flowers');
chk(pl('garden','B4x4 C6x3 D9x3',[{k:'F',size:4,j:1}]).need==0,'4 Flowers with a Joker');chk(pl('winds','Nx3 Ex3 Wx3 Sx2',[{k:'D5',size:3,j:1}]).no,'a face-up group can’t be the pair');
chk(pl('suit','B1x3 B2x3 B3x2 B4x2',[{k:'D5',size:3,j:0}]).need==11,'face-up Dots pin One Suit to Dots');chk(pl('pairs','D1x2 B3x2 C4x2 D8x2 Fx2 gx2',[{k:'W',size:3,j:0}]).no,'no face-up groups in Seven Pairs');
chk(pl('straight','D1 D2 D3 D4 D5 D6 D7 D8 D9 rx2',[{k:'C5',size:3,j:0}]).need==0&&pl('straight','D1 D2 D3 D4 D6 D7 D8 D9 rx2',[{k:'D5',size:3,j:0}]).need>0,'the straight’s group of 3 comes from outside its suit');
console.log('face-up comparisons',nl,'of them impossible',dead,'bad',bad,'ms',Date.now()-T1);
let t=Date.now();for(let i=0;i<200;i++)rank(ex('B2x3 D5x2 C7 Ex3 D9x2 Jx2 F1'));console.log('rank ms each',(Date.now()-t)/200);
process.exit(bad?1:0)
