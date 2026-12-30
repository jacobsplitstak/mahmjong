// Puts the app online: npm run publish:site
// Rebuilds, checks the hand finder, then pushes main to GitHub. Cloudflare is connected to the repo
// and republishes the dist/ folder (see wrangler.jsonc) within a minute or two of each push.
const {execSync}=require('child_process'),cwd=require('path').join(__dirname,'..'),run=c=>execSync(c,{stdio:'inherit',cwd}),out=c=>execSync(c,{cwd}).toString().trim();
run('node tools/build.js');
run('npm run test:logic');
if(out('git status --porcelain'))throw new Error('There are unsaved changes (or dist/ was out of date). Commit them first so the site matches what is saved.');
run('git push origin main');
console.log('\nSent. Cloudflare updates the site in a minute or two: https://mahmjong.jacoba1998.workers.dev/');
