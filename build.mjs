// Build dist/ for GitHub Pages. Decodes *.b64 binaries (PDF/PNG) committed as text
// because the Muse GitHub connector pushes UTF-8 only.
import {cpSync,mkdirSync,readdirSync,readFileSync,writeFileSync,rmSync,existsSync} from 'fs';
import {join} from 'path';
rmSync('dist',{recursive:true,force:true});mkdirSync('dist',{recursive:true});
for(const p of ['index.html','data','src','assets']) cpSync(p,join('dist',p),{recursive:true});
for(const dir of ['pdf','img']){
  mkdirSync(join('dist',dir),{recursive:true});
  if(existsSync(dir)) for(const f of readdirSync(dir)){
    if(f.endsWith('.b64')) writeFileSync(join('dist',dir,f.slice(0,-4)),Buffer.from(readFileSync(join(dir,f),'utf8').trim(),'base64'));
    else if(!f.startsWith('.')) cpSync(join(dir,f),join('dist',dir,f));
  }
}
for(const f of readdirSync('dist/assets/brand')) if(f.endsWith('.b64')){writeFileSync(join('dist/assets/brand',f.slice(0,-4)),Buffer.from(readFileSync(join('dist/assets/brand',f),'utf8').trim(),'base64'));rmSync(join('dist/assets/brand',f));}
writeFileSync('dist/favicon.ico',Buffer.from(readFileSync('favicon.ico.b64','utf8').trim(),'base64'));
writeFileSync('dist/.nojekyll','');
const days=JSON.parse(readFileSync('data/days.json','utf8')).days;
for(const d of days){for(const f of [`pdf/day${d.day}-nanny-gujarati.pdf`,`img/day${d.day}-nanny-sheet.png`]) if(!existsSync(join('dist',f))) throw new Error('Missing '+f);}
console.log('Built dist:',days.length,'days, PDFs+PNGs verified');
