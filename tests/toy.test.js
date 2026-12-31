// The title screen toy's physics, without a browser: stacks stay up, nothing sinks into the table
// or leaves through the walls, tiles come to rest, and the hand follows the finger.
const Toy=require('../src/toy.js');
let checks=0,bad=0;const ok=(c,m)=>{checks++;if(!c){bad++;console.log('FAIL',m)}};
const w=34,h=46,d=23,g=h*55,W=360,floor=200,dt=1/120;
function scene(){const s=Toy.world(g);s.bodies.push(Toy.body(W/2,floor+500,W,500),Toy.body(-500,floor-2000,500,2500),Toy.body(W+500,floor-2000,500,2500));return s}
const tile=(s,x,y,hy)=>{const b=Toy.body(x,y,w/2,hy,1);s.bodies.push(b);return b};
const run=(s,sec,f)=>{for(let i=0;i<sec/dt;i++){f&&f(i*dt);s.step(dt)}};
const bottom=b=>{const c=Math.abs(Math.cos(b.t)),n=Math.abs(Math.sin(b.t));return b.y+c*b.hy+n*b.hx};
const fine=b=>[b.x,b.y,b.t,b.vx,b.vy,b.w].every(Number.isFinite);

// towers of standing and lying tiles stay up (7 lying used to topple: the bounce was fed by the stack's own pushing)
for(const[n,hy]of[[4,h/2],[5,d/2],[7,d/2]]){const s=scene(),L=[];for(let i=0;i<n;i++)L.push(tile(s,100+i*.3,floor-hy-i*2*hy-i*.5,hy));
  run(s,5);ok(L.every((b,i)=>Math.abs(b.x-100)<2&&Math.abs(b.t)<.02),`tower of ${n} stays up`);
  ok(Math.abs(L[n-1].y-(floor-hy-(n-1)*2*hy))<2.5,`tower of ${n} rests on itself ${L[n-1].y}`);ok(s.still(),`tower of ${n} comes to rest`)}

// a tile dropped from high up lands on the table and doesn't sink in
{const s=scene(),b=tile(s,180,-300,h/2);let worst=0;run(s,3,()=>worst=Math.max(worst,bottom(b)-floor));ok(worst<8,'falls onto the table, sinking at most one step for a moment '+worst);ok(Math.abs(bottom(b)-floor)<1,'rests on the table')}

// tossed hard at the walls and the table, tiles stay inside and stop
{const s=scene(),L=[];let out=0;for(let i=0;i<9;i++){const b=tile(s,30+i*36,floor-60-(i%3)*50,i%2?h/2:d/2);b.vx=(i%2?1:-1)*3000;b.vy=-1500+i*300;b.w=(i-4)*5;L.push(b)}
  run(s,12,()=>{for(const b of L)if(b.x<-1||b.x>W+1||bottom(b)>floor+8||!fine(b))out++});
  ok(!out,'tossed tiles stay between the walls and above the table '+out);ok(s.still(),'tossed tiles come to rest');ok(L.every(fine),'no broken numbers')}

// three lying tiles stacked, then each stands up (grows from d to h) keeping its lower edge: the stack rises and stays up
{const s=scene(),L=[];for(let i=0;i<3;i++)L.push(tile(s,150,floor-d/2-i*d,d/2));run(s,1);
  const grow=(b,hy)=>{const dh=hy-b.hy;b.y-=dh;Toy.size(b,b.hx,hy)};
  run(s,.5,t=>L.forEach(b=>grow(b,d/2+(h-d)/2*Math.min(1,t/.4))));run(s,3);
  ok(L.every(b=>Math.abs(b.hy-h/2)<.01&&Math.abs(b.x-150)<2&&Math.abs(b.t)<.03),'stack stands up in place');
  ok(Math.abs(L[2].y-(floor-h/2-2*h))<3,'stood up stack is 3 tiles tall '+L[2].y);
  // and lies back down: the stack settles flat again
  run(s,.5,t=>L.forEach(b=>grow(b,h/2-(h-d)/2*Math.min(1,t/.4))));run(s,3);
  ok(Math.abs(L[2].y-(floor-d/2-2*d))<3&&L.every(b=>Math.abs(b.x-150)<2),'stack lies down in place '+L[2].y)}

// the hand carries a tile to the finger, and the table still wins if the finger goes below it
{const s=scene(),b=tile(s,60,floor-h/2,h/2);s.joint={b,lx:0,ly:0,tx:250,ty:80};run(s,1.5);
  ok(Math.hypot(b.x-250,b.y-80)<4,'tile follows the finger '+b.x+','+b.y);
  s.joint.ty=floor+80;run(s,1.5);ok(bottom(b)<floor+3,'can\'t drag a tile into the table '+bottom(b));
  s.joint=null;b.vx=0;run(s,2);ok(s.still()&&Math.abs(bottom(b)-floor)<1.5,'let go, it rests')}

// two boxes side by side don't touch; overlapping boxes do, with the normal from the first to the second
{const A=Toy.body(0,0,10,10,1),B=Toy.body(25,0,10,10,1);ok(!Toy.collide(A,B),'apart');B.x=18;const c=Toy.collide(A,B);ok(c&&c.length==2&&c[0].nx>.99,'touching, normal points from A to B')}

console.log('toy physics checks',checks,'bad',bad);if(bad)process.exit(1);
