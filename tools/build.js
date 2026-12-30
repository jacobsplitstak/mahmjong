// Joins the source files into one self-contained page: dist/index.html. No packages needed.
const fs=require('fs'),path=require('path'),root=path.join(__dirname,'..'),read=f=>fs.readFileSync(path.join(root,f));
function build(){
  const fonts=[400,700].map(w=>`@font-face{font-family:Rubik;font-weight:${w};font-display:swap;src:url(data:font/woff2;base64,${read(`src/fonts/rubik-latin-${w}-normal.woff2`).toString('base64')})}\n`).join('');
  // drop the module.exports line that only the tests use
  const code=f=>read(f).toString('utf8').replace(/if\(typeof module.*\n?/g,'');
  // function replacers, so "$" in the code is never treated as a pattern
  return read('src/app.html').toString('utf8').replaceAll('/*FONTS*/',()=>fonts).replaceAll('/*TILES*/',()=>code('src/tiles.js')).replaceAll('/*SOLVER*/',()=>code('src/solver.js'));
}
module.exports=build;
if(require.main===module){const out=build();fs.mkdirSync(path.join(root,'dist'),{recursive:true});fs.writeFileSync(path.join(root,'dist/index.html'),out);console.log('Built dist/index.html,',Math.round(Buffer.byteLength(out)/1024),'KB')}
