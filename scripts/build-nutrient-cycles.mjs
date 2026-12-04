import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {chromium} from 'playwright';
import {readNutrientCycleCopy, nutrientCopyPath} from './lib/nutrient-cycle-copy.mjs';

// Legacy standalone layout, now resolved per edition. Current folio-141 native proofs
// are owned by docs/publication/seaweed-units-2026-12-04/. Frozen approvals stay read-only.
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const dir=path.join(root,'docs/publication/topic-pages/nutrient-cycles');
const copyPath=nutrientCopyPath;
const selected=process.argv.find(arg=>arg.startsWith('--units='))?.split('=')[1];
const formats=selected?[selected]:['imperial','metric'];
if(formats.some(unit=>!['imperial','metric'].includes(unit)))throw Error('Use --units=imperial or --units=metric');
const proofDir=path.join(root,'output/pdf/nutrient-cycles/by-edition');
await fs.mkdir(proofDir,{recursive:true});
for(const units of formats){
const c=readNutrientCycleCopy(units);
const output=path.join(proofDir,units+'.pdf');
const htmlPath=path.join(proofDir,units+'.html');
const design=JSON.parse(await fs.readFile(path.join(dir,'COMPOSITION.json'),'utf8'));
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
for(const [file,hash] of Object.entries(design.assets))if(sha(await fs.readFile(path.join(root,file)))!==hash)throw Error('Artwork changed: '+file);
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const p=t=>'<p>'+esc(t)+'</p>';
const footer=folio=>`<footer><span>GROWING TECHNIQUES</span><span>${folio}</span></footer>`;
const body=`<article id="nutrient-cycles" class="sheet verso nutrient-reference" data-folio="${c.folio}"><div class="page-content">
<header><p class="eyebrow">${esc(c.eyebrow)}</p><h1>${esc(c.heading.main)} <span>${esc(c.heading.accent)}</span></h1><p class="lead">${esc(c.lead)}</p></header>
<section class="nutrients" aria-label="Nutrients and practical gardening activities"><p class="table-note">${esc(c.table.note)}</p>
<table><colgroup><col class="nutrient-col"><col class="benefit-col"><col class="activity-col"></colgroup><thead><tr>${c.table.headings.map(h=>'<th scope="col">'+esc(h)+'</th>').join('')}</tr></thead><tbody>${c.table.rows.map(r=>'<tr><th scope="row">'+(r.symbol?'<span class="element">'+esc(r.symbol)+'</span>':'')+esc(r.name)+'</th><td>'+esc(r.benefit)+'</td><td>'+esc(r.activity)+'</td></tr>').join('')}</tbody></table></section>
<div class="examples">${c.examples.map(e=>'<section class="example '+esc(e.key)+'"><figure><img src="'+esc(e.image)+'" alt="'+esc(e.alt)+'"></figure><div><h2>'+esc(e.title)+'</h2>'+p(e.text)+'</div></section>').join('')}</div>
</div>${footer(c.folio)}</article>`;
const html=`<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Nutrient cycles — The Vegetable Guru</title><link rel="stylesheet" href="/docs/publication/topic-pages/techniques-expansion/references/collection-approved-2026-10-12/draft.css"><link rel="stylesheet" href="/docs/publication/topic-pages/nutrient-cycles/draft.css"></head><body><main>${body}</main></body></html>`;
await fs.writeFile(htmlPath,html);await fs.mkdir(path.dirname(output),{recursive:true});
const browser=await chromium.launch();
try{
 const page=await browser.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(e.message));page.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url());});
 await page.goto('http://127.0.0.1:5173/'+path.relative(root,htmlPath).split(path.sep).join('/'),{waitUntil:'networkidle'});await page.emulateMedia({media:'print'});
 await page.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()));});
 const check=await page.evaluate(()=>{
  const mm=96/25.4,rd=x=>Math.round(x*1000)/1000;
  const pages=[...document.querySelectorAll('.sheet')].map(s=>{
   const b=s.getBoundingClientRect(),content=s.querySelector('.page-content').getBoundingClientRect(),source=s.querySelector('.source-note')?.getBoundingClientRect(),footer=s.querySelector('footer').getBoundingClientRect();
   const blocks=[...s.querySelectorAll('h1,h2,h3,p,img,th,td,footer')].map(e=>{const r=e.getBoundingClientRect();return {tag:e.tagName,text:e.innerText||e.getAttribute('src'),leftMm:rd((r.left-b.left)/mm),rightMm:rd((r.right-b.left)/mm),topMm:rd((r.top-b.top)/mm),bottomMm:rd((r.bottom-b.top)/mm),fontPt:rd(parseFloat(getComputedStyle(e).fontSize)*.75),overflow:e.scrollWidth>e.clientWidth+1};});
   return {folio:Number(s.dataset.folio),text:s.innerText,sourceNoteClearanceMm:source?rd((source.top-content.bottom)/mm):null,footerClearanceMm:rd((footer.top-Math.max(source?.bottom??0,content.bottom))/mm),blocks};
  });
  return {pages,fonts:[...document.fonts].map(f=>({family:f.family,status:f.status})),images:[...document.images].map(i=>({src:i.getAttribute('src'),loaded:i.complete&&i.naturalWidth>0}))};
 });
 const violations=[];
 for(const pg of check.pages){
  const [left,right]=pg.folio%2?[16.85,177.15]:[7.85,168.15];
  for(const b of pg.blocks)if(b.leftMm<left||b.rightMm>right||b.topMm<5||b.bottomMm>233||b.overflow)violations.push(`${pg.folio} ${b.tag} ${b.text}: unsafe/overflow`);
  if(pg.sourceNoteClearanceMm!==null&&pg.sourceNoteClearanceMm<1)violations.push(`${pg.folio} source note clearance ${pg.sourceNoteClearanceMm}`);
  if(pg.footerClearanceMm<3)violations.push(`${pg.folio} footer clearance ${pg.footerClearanceMm}`);
 }
 const result={status:'Proposed page; visual PDF review pending',units,output,copy:copyPath,copySha256:sha(await fs.readFile(copyPath)),errors,violations,...check};
 await fs.writeFile(path.join(proofDir,units+'-CHECKS.json'),JSON.stringify(result,null,2)+'\n');
 if(errors.length||violations.length||check.images.some(i=>!i.loaded)||check.fonts.some(f=>f.status!=='loaded'))throw Error(JSON.stringify({errors,violations}));
 await page.pdf({path:output,preferCSSPageSize:true,printBackground:true,displayHeaderFooter:false});
 console.log(JSON.stringify({output,pages:check.pages.map(p=>({folio:p.folio,sourceClearanceMm:p.sourceNoteClearanceMm,footerClearanceMm:p.footerClearanceMm}))}));
}finally{await browser.close();}

}
