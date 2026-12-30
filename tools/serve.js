// Try the app in a browser: npm run serve   |   on a phone on the same Wi-Fi: npm run serve -- --lan
// Sends the same headers as the live site (from dist/_headers), so problems they cause show up here first.
const http=require('http'),fs=require('fs'),path=require('path'),os=require('os'),lan=process.argv.includes('--lan'),port=8123,dist=path.join(__dirname,'../dist');
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.webmanifest':'application/manifest+json','.png':'image/png','.svg':'image/svg+xml'};
// "/path" lines start a rule, indented "Name: value" lines belong to it. "/*" matches everything.
const rules=[];try{let r=null;for(const l of fs.readFileSync(path.join(dist,'_headers'),'utf8').split(/\r?\n/)){if(/^\S/.test(l)){r={p:l.trim(),h:{}};rules.push(r)}else if(r&&l.includes(':')){const i=l.indexOf(':');r.h[l.slice(0,i).trim().toLowerCase()]=l.slice(i+1).trim()}}}catch(e){}
const extra=u=>Object.assign({},...rules.filter(r=>r.p=='/*'||r.p==u).map(r=>r.h));
http.createServer((q,r)=>{
  let p;try{p=decodeURIComponent(q.url.split('?')[0])}catch(e){r.writeHead(400);return r.end()}
  const url=p;if(p.endsWith('/'))p+='index.html';
  const file=path.join(dist,path.normalize(p).replace(/^([\\/]*\.\.)+/,''));
  if(!file.startsWith(dist)||path.basename(file)=='_headers'||!fs.existsSync(file)||!fs.statSync(file).isFile()){r.writeHead(404);return r.end()}
  r.writeHead(200,{...extra(url),'content-type':types[path.extname(file)]||'application/octet-stream','cache-control':'no-store'});r.end(fs.readFileSync(file));
}).listen(port,lan?'0.0.0.0':'127.0.0.1',()=>{console.log(`http://localhost:${port}`);if(lan)Object.values(os.networkInterfaces()).flat().filter(a=>a.family=='IPv4'&&!a.internal).forEach(a=>console.log(`http://${a.address}:${port}  (phone)`))});
