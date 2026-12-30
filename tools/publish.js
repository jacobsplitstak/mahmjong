// Puts the app online: npm run publish:site
// Rebuilds, checks the hand finder, then pushes the dist/ folder to the gh-pages branch.
// GitHub Pages is set to "Deploy from a branch: gh-pages / (root)", and updates the site in a minute or two.
const {execSync}=require('child_process'),run=c=>execSync(c,{stdio:'inherit',cwd:require('path').join(__dirname,'..')}),out=c=>execSync(c,{cwd:require('path').join(__dirname,'..')}).toString().trim();
run('node tools/build.js');
run('npm run test:logic');
if(out('git status --porcelain'))throw new Error('There are unsaved changes. Commit them first so the site matches what is saved.');
run('git push origin main');
const sha=out('git subtree split --prefix dist main');
run(`git push --force origin ${sha}:refs/heads/gh-pages`);
console.log('\nSent. The site updates in a minute or two: https://jacobsplitstak.github.io/mahmjong/');
