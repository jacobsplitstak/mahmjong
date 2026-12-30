// Try the app in a browser: npm run serve   |   on a phone on the same Wi-Fi: npm run serve -- --lan
const http=require('http'),fs=require('fs'),path=require('path'),os=require('os'),lan=process.argv.includes('--lan'),port=8123,dist=path.join(__dirname,'../dist');
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.webmanifest':'application/manifest+json','.png':'image/png','.svg':'image/svg+xml'};
http.createServer((q,r)=>{
  let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';
  const file=path.join(dist,path.normalize(p).replace(/^([\\/]*\.\.)+/,''));
  if(!file.startsWith(dist)||!fs.existsSync(file)||!fs.statSync(file).isFile()){r.writeHead(404);return r.end()}
  r.writeHead(200,{'content-type':types[path.extname(file)]||'application/octet-stream','cache-control':'no-store'});r.end(fs.readFileSync(file));
}).listen(port,lan?'0.0.0.0':'127.0.0.1',()=>{console.log(`http://localhost:${port}`);if(lan)Object.values(os.networkInterfaces()).flat().filter(a=>a.family=='IPv4'&&!a.internal).forEach(a=>console.log(`http://${a.address}:${port}  (phone)`))});
