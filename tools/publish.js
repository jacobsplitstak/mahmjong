// Puts the app online: npm run publish:site
// Rebuilds, runs the checks, then pushes main to GitHub. Cloudflare is connected to the repo
// and republishes the dist/ folder (see wrangler.jsonc) within a minute or two of each push.
const {execSync}=require('child_process'),cwd=require('path').join(__dirname,'..');
const run=c=>execSync(c,{stdio:'inherit',cwd}),out=c=>execSync(c,{cwd,stdio:['ignore','pipe','pipe']}).toString().trim();
const stop=m=>{console.error('\nNot published. '+m);process.exit(1)};
try{
  if(out('git rev-parse --abbrev-ref HEAD')!=='main')stop('Switch to the main branch first: git checkout main');
  run('node tools/build.js');
  run('npm run test:logic');
  // the screen checks need Python with Playwright (see CLAUDE.md). Run them when they're installed
  let py=true;try{out('python -c "import playwright"')}catch(e){py=false}
  if(py)run('npm run test:app');else console.log('(Skipped the screen checks: Python with Playwright is not installed.)');
  if(out('git status --porcelain'))stop('There are unsaved changes (or dist/ was out of date). Commit them first so the site matches what is saved.');
  run('git fetch -q origin main');
  if(+out('git rev-list --count main..origin/main'))stop('GitHub has changes this computer does not. Run "git pull", then try again.');
  if(!+out('git rev-list --count origin/main..main')){console.log('\nNothing new to send. The site already has this version.');process.exit(0)}
  run('git push origin main');
}catch(e){stop('A step above failed. Read the message just above this line.')}
console.log('\nSent. Cloudflare updates the site in a minute or two: https://mahmjong.app/');
