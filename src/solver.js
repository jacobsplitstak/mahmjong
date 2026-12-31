/* Hand finder. A rack is a list of kinds: D1..C9, N E W S, r g s, F (any Flower), J (Joker). */
const KINDS=[...'DBC'].flatMap(s=>[1,2,3,4,5,6,7,8,9].map(n=>s+n)).concat([...'NEWSrgs'],['F']);
const num=k=>k[1]?+k[1]:0;
/* fixed: exact groups. free: sizes of any-tile groups, biggest first. ok: which tiles may be used. run: 1-9 in one suit. */
const HANDS=[
{id:'family',name:'Big Family',lv:'Easy',v:25,x:'X',d:'Any four groups of 3, plus a pair.',ex:'B2x3 D5x3 C7x3 Ex3 D9x2',free:[3,3,3,3],pair:1},
{id:'kongs',name:'Three Kongs',lv:'Easy',v:25,x:'X',d:'Any three groups of 4, plus a pair.',ex:'D3x4 B8x4 C1x4 rx2',free:[4,4,4],pair:1},
{id:'garden',name:'Flower Garden',lv:'Easy',v:25,x:'X',d:'4 Flowers, any group of 4, and any two groups of 3.',ex:'F1 F2 F3 F4 B4x4 C6x3 D9x3',fixed:[['F',4]],free:[4,3,3]},
{id:'low',name:'Low Numbers',lv:'Medium',v:30,x:'X',d:'Four groups of 3, plus a pair. Use only 1s, 2s, 3s, and 4s, in any suits.',ex:'D1x3 B2x3 C3x3 D4x3 C2x2',free:[3,3,3,3],pair:1,ok:k=>num(k)>0&&num(k)<5},
{id:'high',name:'High Numbers',lv:'Medium',v:30,x:'X',d:'Four groups of 3, plus a pair. Use only 6s, 7s, 8s, and 9s, in any suits.',ex:'B6x3 D7x3 C8x3 B9x3 C6x2',free:[3,3,3,3],pair:1,ok:k=>num(k)>5},
{id:'suit',name:'One Suit',lv:'Medium',v:35,x:'X',d:'Four groups of 3, plus a pair, all in the same suit.',ex:'B1x3 B3x3 B6x3 B8x3 B9x2',free:[3,3,3,3],pair:1,suit:1},
{id:'dragons',name:'Three Dragons',lv:'Hard',v:40,x:'X',d:'3 Red, 3 Green, and 3 Soap, plus any group of 3 and any pair.',ex:'rx3 gx3 sx3 D5x3 B1x2',fixed:[['r',3],['g',3],['s',3]],free:[3],pair:1},
{id:'winds',name:'Four Winds',lv:'Hard',v:40,x:'X',d:'3 of each wind, plus any pair.',ex:'Nx3 Ex3 Wx3 Sx3 C2x2',fixed:[['N',3],['E',3],['W',3],['S',3]],free:[],pair:1},
{id:'pairs',name:'Seven Pairs',lv:'Hard',v:50,x:'C',d:'Any seven different pairs. No Jokers at all.',ex:'D1x2 B3x2 C4x2 D8x2 F1 F3 gx2 Wx2',pairs:7,noJ:1},
{id:'straight',name:'Long Straight',lv:'Hard',v:50,x:'C',d:'1 through 9 in one suit. Then a group of 3 and a pair, both made of tiles from outside that suit. Jokers only in the group of 3.',ex:'D1 D2 D3 D4 D5 D6 D7 D8 D9 C5x3 rx2',run:1,free:[3],pair:1}];
function tally(rack){const c={J:0};KINDS.forEach(k=>c[k]=0);rack.forEach(t=>{const k=t[0]=='F'?'F':t;if(k in c)c[k]++});return c}
/* returns {got, need, groups:[{k,size,have,j,pair}], extra:[kinds]} for the best way to build hand h.
   lk: groups already face up on the table, [{k,size,j}] (j of the size are Jokers). Then rack is only the hidden tiles.
   A face-up group can't change, so it must fill a group of the same tile and the same size in the hand, never the pair.
   If it can't, the answer is {no:1}: this hand can't be made any more */
function plan(h,rack,lk){lk=lk||[];const c=tally(rack),J=h.noJ?0:c.J,LJ=lk.reduce((a,g)=>a+g.j,0);let best=null;
 const none=()=>({h,no:1,got:0,need:14,groups:[],extra:[],spareJ:0});
 const fixed=(h.fixed||[]).slice(),free=(h.free||[]).slice(),LB=[];
 if(lk.length&&h.pairs)return none();
 for(const g of lk){if(LB.some(b=>b.k==g.k))return none();const i=fixed.findIndex(f=>f[0]==g.k);
  if(i>=0){if(fixed[i][1]!=g.size)return none();fixed.splice(i,1)}else{const q=free.indexOf(g.size);if(q<0)return none();free.splice(q,1)}
  LB.push({k:g.k,size:g.size,have:g.size-g.j,j:g.j,lk:1,fx:i>=0})}
 const finish=gs=>{let j=J;const joinable=gs.filter(g=>g.size>2&&!g.lk).sort((a,b)=>(b.have-a.have));
  gs.forEach(g=>{if(!g.lk)g.j=0});for(const g of joinable){const u=Math.min(j,g.size-g.have);g.j=u;j-=u}
  const nat=gs.reduce((a,g)=>a+g.have,0),got=nat+(J-j)+LJ;if(!best||got>best.got||(got==best.got&&nat>best.nat))best={got,nat,groups:gs,left:c.J-(J-j)}};
 const G=(k,size)=>({k,size,have:Math.min(c[k],size)});
 const rest=(ok,base,free,pair)=>{if(!LB.every(b=>b.fx||ok(b.k)))return;base=[...LB,...base];const used=new Set(base.map(g=>g.k)),pool=KINDS.filter(k=>ok(k)&&!used.has(k));
  /* groups of one size: the best choice is always the kinds you hold most of */
  const pick=(ex,size,n)=>pool.filter(k=>!ex.includes(k)).sort((a,b)=>Math.min(c[b],size)-Math.min(c[a],size)).slice(0,n);
  const big=free.filter(s=>s==free[0]).length,sm=free.length-big;
  const fill=(ex,extra)=>{if(!free.length)return finish([...base,...extra].map(g=>({...g})));
   if(!sm)return finish([...base,...pick(ex,free[0],big).map(k=>G(k,free[0])),...extra].map(g=>({...g})));
   for(const k of pool)if(!ex.includes(k))finish([...base,G(k,free[0]),...pick([...ex,k],free[1],sm).map(q=>G(q,free[1])),...extra].map(g=>({...g})))};
  if(pair)for(const p of pool)fill([p],[G(p,2)]);else fill([],[])};
 if(h.pairs)finish(KINDS.slice().sort((a,b)=>Math.min(c[b],2)-Math.min(c[a],2)).slice(0,7).map(k=>G(k,2)));
 else if(h.run)for(const s of 'DBC')rest(k=>k[0]!=s||!k[1],[1,2,3,4,5,6,7,8,9].map(n=>G(s+n,1)),free,1);
 else if(h.suit)for(const s of 'DBC')rest(k=>k[0]==s&&!!k[1],[],free,1);
 else rest(h.ok||(()=>true),fixed.map(([k,n])=>G(k,n)),free,h.pair);
 if(!best)return none();
 const left={...c};delete left.J;best.groups.forEach(g=>{if(!g.lk)left[g.k]-=g.have});
 return{h,got:best.got,need:14-best.got,groups:best.groups,extra:KINDS.flatMap(k=>Array(left[k]).fill(k)),spareJ:best.left}}
const rank=rack=>HANDS.map(h=>plan(h,rack)).sort((a,b)=>a.need-b.need||a.h.v-b.h.v);
const isWin=(h,rack)=>rack.length==14&&plan(h,rack).need==0;
if(typeof module!='undefined')module.exports={KINDS,HANDS,plan,rank,isWin,tally};
