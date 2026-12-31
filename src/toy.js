/* The title screen toy's physics: tiles with weight, seen from the front as boxes.
   A small 2D rigid body engine in the style of Box2D Lite (Erin Catto): box against box contacts
   found by the separating axis test and edge clipping, then solved with impulses that remember
   last step's values (warm starting), which is what lets tiles stack without wobbling.
   Units are pixels and seconds. y points down, like the screen. Nothing here touches the page. */
const Toy=(()=>{
  let nid=0;
  const size=(b,hx,hy)=>{b.hx=hx;b.hy=hy;b.im=b.m?1/b.m:0;b.ii=b.m?3/(b.m*(hx*hx+hy*hy)):0};
  // m=0 makes a body that never moves (the table top and the walls)
  const body=(x,y,hx,hy,m=0)=>{const b={id:nid++,x,y,t:0,vx:0,vy:0,w:0,m,off:0};size(b,hx,hy);return b};
  const clip=(v,nx,ny,o)=>{const d0=nx*v[0][0]+ny*v[0][1]-o,d1=nx*v[1][0]+ny*v[1][1]-o,r=[];
    if(d0<=0)r.push(v[0]);if(d1<=0)r.push(v[1]);
    if(d0*d1<0){const k=d0/(d0-d1);r.push([v[0][0]+k*(v[1][0]-v[0][0]),v[0][1]+k*(v[1][1]-v[0][1])])}return r};
  // the edge of box b that faces most against the normal
  const incident=(b,c,s,nx,ny)=>{const n1=-(c*nx+s*ny),n2=-(-s*nx+c*ny),x=b.hx,y=b.hy;
    const p=Math.abs(n1)>Math.abs(n2)?(n1>0?[[x,-y],[x,y]]:[[-x,y],[-x,-y]]):(n2>0?[[x,y],[-x,y]]:[[-x,-y],[x,-y]]);
    return p.map(([u,v])=>[b.x+c*u-s*v,b.y+s*u+c*v])};
  // contact points between two boxes, with the normal pointing from A to B, or null if they don't touch
  function collide(A,B){
    const cA=Math.cos(A.t),sA=Math.sin(A.t),cB=Math.cos(B.t),sB=Math.sin(B.t),dx=B.x-A.x,dy=B.y-A.y;
    const dAx=cA*dx+sA*dy,dAy=-sA*dx+cA*dy,dBx=cB*dx+sB*dy,dBy=-sB*dx+cB*dy;
    const a11=Math.abs(cA*cB+sA*sB),a12=Math.abs(sA*cB-cA*sB),a21=a12,a22=a11;
    const fAx=Math.abs(dAx)-A.hx-(a11*B.hx+a12*B.hy),fAy=Math.abs(dAy)-A.hy-(a21*B.hx+a22*B.hy);
    if(fAx>0||fAy>0)return null;
    const fBx=Math.abs(dBx)-(a11*A.hx+a21*A.hy)-B.hx,fBy=Math.abs(dBy)-(a12*A.hx+a22*A.hy)-B.hy;
    if(fBx>0||fBy>0)return null;
    let ax=0,sep=fAx,nx=dAx>0?cA:-cA,ny=dAx>0?sA:-sA;
    if(fAy>.95*sep+.01*A.hy){ax=1;sep=fAy;nx=dAy>0?-sA:sA;ny=dAy>0?cA:-cA}
    if(fBx>.95*sep+.01*B.hx){ax=2;sep=fBx;nx=dBx>0?cB:-cB;ny=dBx>0?sB:-sB}
    if(fBy>.95*sep+.01*B.hy){ax=3;sep=fBy;nx=dBy>0?-sB:sB;ny=dBy>0?cB:-cB}
    let fx,fy,front,sx,sy,side,neg,pos,inc;
    if(ax<2){const R=A;fx=nx;fy=ny;
      if(ax==0){front=R.x*fx+R.y*fy+R.hx;sx=-sA;sy=cA;side=R.x*sx+R.y*sy;neg=-side+R.hy;pos=side+R.hy}
      else{front=R.x*fx+R.y*fy+R.hy;sx=cA;sy=sA;side=R.x*sx+R.y*sy;neg=-side+R.hx;pos=side+R.hx}
      inc=incident(B,cB,sB,fx,fy)}
    else{const R=B;fx=-nx;fy=-ny;
      if(ax==2){front=R.x*fx+R.y*fy+R.hx;sx=-sB;sy=cB;side=R.x*sx+R.y*sy;neg=-side+R.hy;pos=side+R.hy}
      else{front=R.x*fx+R.y*fy+R.hy;sx=cB;sy=sB;side=R.x*sx+R.y*sy;neg=-side+R.hx;pos=side+R.hx}
      inc=incident(A,cA,sA,fx,fy)}
    let cp=clip(inc,-sx,-sy,neg);if(cp.length<2)return null;
    cp=clip(cp,sx,sy,pos);if(cp.length<2)return null;
    const out=[];
    for(const[px,py]of cp){const s=fx*px+fy*py-front;if(s<=0)out.push({x:px-s*fx,y:py-s*fy,nx,ny,sep:s,pn:0,pt:0})}
    return out.length?out:null}
  const SLOP=.4,BIAS=.2,FRICTION=.6,BOUNCE=.15,ITER=12;
  function world(g){
    const W={g,bodies:[],arb:new Map(),joint:null,vmax:4000};
    W.step=dt=>{
      const L=W.bodies,inv=1/dt,live=new Set();
      for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){
        let A=L[i],B=L[j];if(A.id>B.id)[A,B]=[B,A];
        const key=A.id*4096+B.id;
        if((!A.m&&!B.m)||A.off||B.off){W.arb.delete(key);continue}
        const r=Math.hypot(A.hx,A.hy)+Math.hypot(B.hx,B.hy);
        const cs=Math.abs(A.x-B.x)<r&&Math.abs(A.y-B.y)<r?collide(A,B):null;
        if(!cs){W.arb.delete(key);continue}
        const old=W.arb.get(key);
        // warm start: a contact close to one from last step starts with its impulses
        if(old)for(const c of cs){let best=null,bd=9;for(const o of old.cs){const q=(o.x-c.x)**2+(o.y-c.y)**2;if(q<bd){bd=q;best=o}}if(best){c.pn=best.pn;c.pt=best.pt}}
        W.arb.set(key,{a:A,b:B,cs});live.add(key)}
      for(const k of W.arb.keys())if(!live.has(k))W.arb.delete(k);
      for(const b of L)if(b.m&&!b.off){b.vy+=g*dt;b.vx*=1-.05*dt;b.vy*=1-.05*dt;b.w*=1-.8*dt}
      // how hard each contact is hit, measured before this step's pushing, so stacks don't bounce themselves apart
      for(const{a,b,cs}of W.arb.values())for(const c of cs){const r1x=c.x-a.x,r1y=c.y-a.y,r2x=c.x-b.x,r2y=c.y-b.y;
        const vn=(b.vx-b.w*r2y-a.vx+a.w*r1y)*c.nx+(b.vy+b.w*r2x-a.vy-a.w*r1x)*c.ny;c.bounce=vn<-g*.2?-BOUNCE*vn:0}
      for(const{a,b,cs}of W.arb.values())for(const c of cs){
        const r1x=c.x-a.x,r1y=c.y-a.y,r2x=c.x-b.x,r2y=c.y-b.y,n1=r1x*c.nx+r1y*c.ny,n2=r2x*c.nx+r2y*c.ny;
        c.mn=1/(a.im+b.im+a.ii*(r1x*r1x+r1y*r1y-n1*n1)+b.ii*(r2x*r2x+r2y*r2y-n2*n2));
        const tx=c.ny,ty=-c.nx,t1=r1x*tx+r1y*ty,t2=r2x*tx+r2y*ty;
        c.mt=1/(a.im+b.im+a.ii*(r1x*r1x+r1y*r1y-t1*t1)+b.ii*(r2x*r2x+r2y*r2y-t2*t2));
        c.bias=-BIAS*inv*Math.min(0,c.sep+SLOP);
        const px=c.pn*c.nx+c.pt*tx,py=c.pn*c.ny+c.pt*ty;
        a.vx-=a.im*px;a.vy-=a.im*py;a.w-=a.ii*(r1x*py-r1y*px);b.vx+=b.im*px;b.vy+=b.im*py;b.w+=b.ii*(r2x*py-r2y*px);
        c.r1x=r1x;c.r1y=r1y;c.r2x=r2x;c.r2y=r2y}
      // the hand: a soft spring that pulls the point you grabbed toward your finger
      const J=W.joint;let jm;
      if(J){const b=J.b,c=Math.cos(b.t),s=Math.sin(b.t),rx=c*J.lx-s*J.ly,ry=s*J.lx+c*J.ly,om=2*Math.PI*5,k=b.m*om*om,dd=2*b.m*.9*om;
        const gam=1/(dt*(dd+dt*k)),beta=dt*k*gam,k11=b.im+b.ii*ry*ry+gam,k12=-b.ii*rx*ry,k22=b.im+b.ii*rx*rx+gam,det=1/(k11*k22-k12*k12);
        b.w*=1-6*dt;jm={b,rx,ry,gam,m11:k22*det,m12:-k12*det,m22:k11*det,cx:(b.x+rx-J.tx)*beta,cy:(b.y+ry-J.ty)*beta,ix:0,iy:0,max:dt*b.m*g*30}}
      for(let it=0;it<ITER;it++){
        for(const{a,b,cs}of W.arb.values())for(const c of cs){
          let dvx=b.vx-b.w*c.r2y-a.vx+a.w*c.r1y,dvy=b.vy+b.w*c.r2x-a.vy-a.w*c.r1x;
          let d=c.mn*(-(dvx*c.nx+dvy*c.ny)+Math.max(c.bias,c.bounce));const p0=c.pn;c.pn=Math.max(p0+d,0);d=c.pn-p0;
          let px=d*c.nx,py=d*c.ny;
          a.vx-=a.im*px;a.vy-=a.im*py;a.w-=a.ii*(c.r1x*py-c.r1y*px);b.vx+=b.im*px;b.vy+=b.im*py;b.w+=b.ii*(c.r2x*py-c.r2y*px);
          const tx=c.ny,ty=-c.nx;dvx=b.vx-b.w*c.r2y-a.vx+a.w*c.r1y;dvy=b.vy+b.w*c.r2x-a.vy-a.w*c.r1x;
          d=-c.mt*(dvx*tx+dvy*ty);const mx=FRICTION*c.pn,t0=c.pt;c.pt=Math.max(-mx,Math.min(mx,t0+d));d=c.pt-t0;
          px=d*tx;py=d*ty;
          a.vx-=a.im*px;a.vy-=a.im*py;a.w-=a.ii*(c.r1x*py-c.r1y*px);b.vx+=b.im*px;b.vy+=b.im*py;b.w+=b.ii*(c.r2x*py-c.r2y*px)}
        if(jm){const b=jm.b,cdx=b.vx-b.w*jm.ry,cdy=b.vy+b.w*jm.rx,ux=cdx+jm.cx+jm.gam*jm.ix,uy=cdy+jm.cy+jm.gam*jm.iy;
          const ox=jm.ix,oy=jm.iy;jm.ix-=jm.m11*ux+jm.m12*uy;jm.iy-=jm.m12*ux+jm.m22*uy;
          const l=Math.hypot(jm.ix,jm.iy);if(l>jm.max){jm.ix*=jm.max/l;jm.iy*=jm.max/l}
          const ix=jm.ix-ox,iy=jm.iy-oy;b.vx+=b.im*ix;b.vy+=b.im*iy;b.w+=b.ii*(jm.rx*iy-jm.ry*ix)}}
      for(const b of L)if(b.m&&!b.off){const v=Math.hypot(b.vx,b.vy);if(v>W.vmax){b.vx*=W.vmax/v;b.vy*=W.vmax/v}
        b.w=Math.max(-40,Math.min(40,b.w));b.x+=b.vx*dt;b.y+=b.vy*dt;b.t+=b.w*dt}};
    // true when every tile has come to rest
    W.still=(v=3)=>W.bodies.every(b=>!b.m||b.off||(b.vx*b.vx+b.vy*b.vy<v*v&&Math.abs(b.w)<.06));
    return W}
  return{body,size,world,collide}})();
if(typeof module!='undefined')module.exports=Toy;
