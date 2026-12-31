// Joins the source files into one self-contained page, dist/index.html, then adds the files that let
// phones install it and use it offline (manifest, service worker, icons). No packages needed.
const fs=require('fs'),path=require('path'),root=path.join(__dirname,'..'),read=f=>fs.readFileSync(path.join(root,f));
const MON=['January','February','March','April','May','June','July','August','September','October','November','December'];
// CHANGELOG.md is the one place changes are written down. The newest 5 versions show in the app's footer.
function news(){
  const md=read('CHANGELOG.md').toString('utf8').replace(/\r/g,''),list=[];
  for(const part of md.split(/^## /m).slice(1)){
    const m=part.match(/^(\d+\.\d+\.\d+) \((\d{4})-(\d\d)-(\d\d)\)\n/);
    if(!m)throw new Error('CHANGELOG.md: each version line must look like "## 1.2.0 (2026-12-30)"');
    const items=[...part.matchAll(/^- (.+)$/gm)].map(x=>x[1].trim());
    if(!items.length)throw new Error(`CHANGELOG.md: version ${m[1]} needs at least one line starting with "- "`);
    list.push({v:m[1],d:`${MON[m[3]-1]} ${+m[4]}, ${m[2]}`,items});
  }
  const v=JSON.parse(read('package.json')).version;
  if(!list.length||list[0].v!==v)throw new Error(`CHANGELOG.md must start with "## ${v} (date)" to match the version in package.json`);
  const e=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  // the changelog is typed with straight quotes. The app uses curly ones everywhere else, so the list is shown the same way
  const curl=s=>s.replace(/"([^"]*)"/g,'“$1”').replace(/'/g,'’');
  return `<details id="news"><summary>What’s new (version ${v})</summary>${list.slice(0,5).map(c=>`<h3>${c.v}, ${c.d}</h3><ul>${c.items.map(i=>`<li>${e(curl(i))}</li>`).join('')}</ul>`).join('')}</details>`;
}
function build(){
  const fonts=[400,700].map(w=>`@font-face{font-family:Rubik;font-weight:${w};font-display:swap;src:url(data:font/woff2;base64,${read(`src/fonts/rubik-latin-${w}-normal.woff2`).toString('base64')})}\n`).join('');
  // drop the module.exports line that only the tests use
  const code=f=>read(f).toString('utf8').replace(/if\(typeof module.*\n?/g,'');
  // function replacers, so "$" in the code is never treated as a pattern
  return read('src/app.html').toString('utf8').replaceAll('/*FONTS*/',()=>fonts).replaceAll('/*TILES*/',()=>code('src/tiles.js')).replaceAll('/*SOLVER*/',()=>code('src/solver.js')).replaceAll('/*TOY*/',()=>code('src/toy.js')).replaceAll('<!--NEWS-->',()=>news());
}
const ICONS=['icon-192.png','icon-512.png','icon-maskable-512.png','apple-touch-icon.png','icon.svg'];
function write(){
  const out=build(),dist=path.join(root,'dist'),h=b=>require('crypto').createHash('sha256').update(b).digest('hex').slice(0,12);
  fs.mkdirSync(path.join(dist,'icons'),{recursive:true});
  fs.writeFileSync(path.join(dist,'index.html'),out);
  fs.copyFileSync(path.join(root,'src/pwa/manifest.webmanifest'),path.join(dist,'manifest.webmanifest'));
  // security and caching rules for the Cloudflare host (it reads this file; it is never served)
  fs.copyFileSync(path.join(root,'src/pwa/_headers'),path.join(dist,'_headers'));
  const icons=ICONS.map(f=>{fs.copyFileSync(path.join(root,'assets',f),path.join(dist,'icons',f));return read('assets/'+f)});
  // the version changes whenever the page, manifest, service worker or any icon changes, so phones pick up updates
  const sw=read('src/pwa/sw.js').toString('utf8');
  const version=h(Buffer.concat([Buffer.from(out),read('src/pwa/manifest.webmanifest'),Buffer.from(sw),...icons]));
  const swOut=sw.replace('/*VERSION*/',version).replace('/*ICONS*/',ICONS.map(f=>`'./icons/${f}'`).join(','));
  // if any file the offline copy needs were missing, phones would silently stay on the old version
  const listed=[...swOut.match(/const FILES=\[([^\]]*)\]/)[1].matchAll(/'\.\/([^']*)'/g)].map(m=>m[1]||'index.html');
  for(const f of listed)if(!fs.existsSync(path.join(dist,f)))throw new Error('sw.js lists a file that is not in dist/: '+f);
  fs.writeFileSync(path.join(dist,'sw.js'),swOut);
  console.log('Built dist/index.html,',Math.round(Buffer.byteLength(out)/1024),'KB, plus install files. Version',version);
}
module.exports=build;
if(require.main===module)write();
