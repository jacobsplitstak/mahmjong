// Proves the source still builds the exact v1.0.0 app that was handed off.
// Once you change the app on purpose, this SHOULD fail. Then retire it, or update docs/ORIGINAL-SHA256.txt.
const fs=require('fs'),path=require('path'),h=b=>require('crypto').createHash('sha256').update(b).digest('hex'),root=path.join(__dirname,'..');
const want=fs.readFileSync(path.join(root,'docs/ORIGINAL-SHA256.txt'),'utf8').trim().split(/\s+/)[0],got=h(Buffer.from(require('./build.js')(),'utf8')),dist=h(fs.readFileSync(path.join(root,'dist/index.html')));
console.log('original  ',want);console.log('fresh build',got);console.log('dist file ',dist);
if(got!==want||dist!==want){console.error('\nNOT the same as the original app.');process.exit(1)}console.log('\nExact match: this is the original app.');
