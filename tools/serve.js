// Try the app in a browser: npm run serve   |   on a phone on the same Wi-Fi: npm run serve -- --lan   |   another port: -- --port 8124
// Sends the same headers as the live site (from dist/_headers), so problems they cause show up here first.
// Also runs the "Play together" rooms with the same logic as the live site (worker/room.mjs), kept in memory.
const http=require('http'),fs=require('fs'),path=require('path'),os=require('os'),crypto=require('crypto'),url=require('url');
const lan=process.argv.includes('--lan'),pi=process.argv.indexOf('--port'),port=pi>0?+process.argv[pi+1]:8123,dist=path.join(__dirname,'../dist');
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.webmanifest':'application/manifest+json','.png':'image/png','.svg':'image/svg+xml'};
// "/path" lines start a rule, indented "Name: value" lines belong to it. "/*" matches everything.
const rules=[];try{let r=null;for(const l of fs.readFileSync(path.join(dist,'_headers'),'utf8').split(/\r?\n/)){if(/^\S/.test(l)){r={p:l.trim(),h:{}};rules.push(r)}else if(r&&l.includes(':')){const i=l.indexOf(':');r.h[l.slice(0,i).trim().toLowerCase()]=l.slice(i+1).trim()}}}catch(e){}
// the live site lists its own wss:// addresses. Here the rooms are on ws://this computer
const extra=u=>{const h=Object.assign({},...rules.filter(r=>r.p=='/*'||r.p==u).map(r=>r.h));if(h['content-security-policy'])h['content-security-policy']=h['content-security-policy'].replace('connect-src','connect-src ws:');return h};
const server=http.createServer((q,r)=>{
  let p;try{p=decodeURIComponent(q.url.split('?')[0])}catch(e){r.writeHead(400);return r.end()}
  const u=p;if(p.endsWith('/'))p+='index.html';
  const file=path.join(dist,path.normalize(p).replace(/^([\\/]*\.\.)+/,''));
  if(!file.startsWith(dist)||path.basename(file)=='_headers'||!fs.existsSync(file)||!fs.statSync(file).isFile()){r.writeHead(404);return r.end()}
  r.writeHead(200,{...extra(u),'content-type':types[path.extname(file)]||'application/octet-stream','cache-control':'no-store'});r.end(fs.readFileSync(file));
});

/* ---------- a small WebSocket server, just enough for the party rooms ---------- */
function upgrade(q,sock,head,onMsg,onClose){const k=q.headers['sec-websocket-key'];if(!k)return sock.destroy();
  sock.write('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: '+crypto.createHash('sha1').update(k+'258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64')+'\r\n\r\n');
  let buf=Buffer.from(head||[]),open=true;
  const frame=(op,d)=>{const n=d.length,h=n<126?Buffer.from([0x80|op,n]):n<65536?Buffer.from([0x80|op,126,n>>8,n&255]):null;if(h&&open&&!sock.destroyed)sock.write(Buffer.concat([h,d]))};
  const ws={send:t=>frame(1,Buffer.from(t)),close:()=>{if(!open)return;frame(8,Buffer.alloc(0));open=false;sock.end()}};
  const eat=()=>{while(buf.length>=2){const op=buf[0]&15,masked=buf[1]&128;let n=buf[1]&127,o=2;
    if(n==126){if(buf.length<4)return;n=buf.readUInt16BE(2);o=4}else if(n==127)return sock.destroy();
    const mk=o;if(masked)o+=4;if(buf.length<o+n)return;const d=Buffer.from(buf.subarray(o,o+n));if(masked)for(let i=0;i<n;i++)d[i]^=buf[mk+i%4];buf=buf.subarray(o+n);
    if(op==8){ws.close();return}if(op==9)frame(10,d);else if(op==1)onMsg(ws,d.toString('utf8'))}};
  sock.on('data',c=>{buf=Buffer.concat([buf,c]);eat()});sock.on('close',()=>{open=false;onClose(ws)});sock.on('error',()=>{});eat()}

/* ---------- party rooms, like worker/index.js but in memory ---------- */
import(url.pathToFileURL(path.join(__dirname,'../worker/room.mjs')).href).then(({hello,act,view,CODE})=>{
  const rooms=new Map(),keys=new Map();// code -> {r, socks}, socket -> that phone's key
  const seen=new Map(),online=t=>[...t.socks].filter(w=>Date.now()-(seen.get(w)||0)<60e3).map(w=>keys.get(w)).filter(Boolean);// here = spoke in the last minute
  const push=t=>{t.on=online(t).sort().join();const v=view(t.r,online(t));for(const w of t.socks){const k=keys.get(w);if(k)w.send(JSON.stringify({t:'s',r:v,me:t.r.seats.findIndex(s=>s&&s.key==k)}))}};
  const save=t=>{t.r.v++;t.r.at=Date.now();if(t.r.step=='over'){push(t);t.r=null}};
  const handle=(t,w,raw)=>{seen.set(w,Date.now());if(raw=='ping')return w.send('pong');if(raw.length>2000)return;let o;try{o=JSON.parse(raw)}catch(e){return}
    if(o&&o.t==='hello'){const h=hello(t.r,o);if(h.err)return w.send(JSON.stringify({t:'err',e:h.err}));t.r=h.room;keys.set(w,o.key);save(t);return push(t)}
    const k=keys.get(w);if(!k||!t.r){if(!t.r)w.send(JSON.stringify({t:'err',e:'none'}));return}
    if(o&&o.t==='look'){if(online(t).sort().join()!==t.on)push(t);return}// a phone asks: is everyone still here?
    /* a message the rules can't read must never stop the server */
    let ch=0;try{ch=act(t.r,k,o,online(t))}catch(e){ch=0}
    if(ch){save(t);if(t.r)push(t)}};
  server.on('upgrade',(q,sock,head)=>{const m=q.url.match(/^\/party\/([A-Z]{4})$/);if(!m||!CODE.test(m[1]))return sock.destroy();
    const t=rooms.get(m[1])||{r:null,socks:new Set()};rooms.set(m[1],t);
    upgrade(q,sock,head,(w,raw)=>{t.socks.add(w);handle(t,w,raw)},w=>{t.socks.delete(w);keys.delete(w);if(t.r)push(t)})});
  server.listen(port,lan?'0.0.0.0':'127.0.0.1',()=>{console.log(`http://localhost:${port}`);if(lan)Object.values(os.networkInterfaces()).flat().filter(a=>a.family=='IPv4'&&!a.internal).forEach(a=>console.log(`http://${a.address}:${port}  (phone)`))});
});
