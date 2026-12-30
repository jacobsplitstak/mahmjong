// Joins the source files into one self-contained page, dist/index.html, then adds the files that let
// phones install it and use it offline (manifest, service worker, icons). No packages needed.
const fs=require('fs'),path=require('path'),root=path.join(__dirname,'..'),read=f=>fs.readFileSync(path.join(root,f));
function build(){
  const fonts=[400,700].map(w=>`@font-face{font-family:Rubik;font-weight:${w};font-display:swap;src:url(data:font/woff2;base64,${read(`src/fonts/rubik-latin-${w}-normal.woff2`).toString('base64')})}\n`).join('');
  // drop the module.exports line that only the tests use
  const code=f=>read(f).toString('utf8').replace(/if\(typeof module.*\n?/g,'');
  // function replacers, so "$" in the code is never treated as a pattern
  return read('src/app.html').toString('utf8').replaceAll('/*FONTS*/',()=>fonts).replaceAll('/*TILES*/',()=>code('src/tiles.js')).replaceAll('/*SOLVER*/',()=>code('src/solver.js'));
}
const ICONS=['icon-192.png','icon-512.png','icon-maskable-512.png','apple-touch-icon.png','icon.svg'];
function write(){
  const out=build(),dist=path.join(root,'dist'),h=b=>require('crypto').createHash('sha256').update(b).digest('hex').slice(0,12);
  fs.mkdirSync(path.join(dist,'icons'),{recursive:true});
  fs.writeFileSync(path.join(dist,'index.html'),out);
  fs.copyFileSync(path.join(root,'src/pwa/manifest.webmanifest'),path.join(dist,'manifest.webmanifest'));
  const icons=ICONS.map(f=>{fs.copyFileSync(path.join(root,'assets',f),path.join(dist,'icons',f));return read('assets/'+f)});
  // the version changes whenever the page, manifest or any icon changes, so phones pick up updates
  const version=h(Buffer.concat([Buffer.from(out),read('src/pwa/manifest.webmanifest'),...icons]));
  fs.writeFileSync(path.join(dist,'sw.js'),read('src/pwa/sw.js').toString('utf8').replace('/*VERSION*/',version));
  console.log('Built dist/index.html,',Math.round(Buffer.byteLength(out)/1024),'KB, plus install files. Version',version);
}
module.exports=build;
if(require.main===module)write();
