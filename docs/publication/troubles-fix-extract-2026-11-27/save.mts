import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {readCollection,readRecord,revision,saveRecords,recordPath,canonical,withoutAudit} from '../../../../hackriculture-data/lib/records.mjs';
import {TroublesDataSchema,TroublePrintSummarySchema} from '../../../src/schema.ts';
import {assertAiWritable,reviewAiField,signature} from '../../../src/lib/aiPrint.ts';
const here=path.dirname(fileURLToPath(import.meta.url));
const root=path.resolve(here,'../../../../hackriculture-data');
const recipe=JSON.parse(fs.readFileSync(path.join(here,'COPY.json'),'utf8'));
recipe.entries=recipe.entries.filter(e=>['speckled_yellows','manganese_deficiency'].includes(e.key));
const receiptFile=path.join(here,'SAVE-RECEIPT.json');
assert(!fs.existsSync(receiptFile),'Consumed transaction: do not repeat.');
const hash=x=>createHash('sha256').update(x).digest('hex');
const beforeRevision=revision(root);
const all=readCollection('troubles',root);
const manifest=JSON.parse(fs.readFileSync(path.join(root,'records.json'),'utf8'));
const fingerprints=Object.fromEntries(['vegetables','troubles'].flatMap(c=>manifest[c].map(k=>{
 const f=recordPath(root,c,k);return [path.relative(root,f),hash(fs.readFileSync(f))];
})));
const groups=[...new Set(recipe.entries.map(e=>e.group))];
const updates=Object.fromEntries(groups.map(k=>[k,structuredClone(all[k])]));
const now=new Date().toISOString();
const actor='admin-correction: John explicitly corrected manganese-fortified seaweed to manganese-fortified seaweed extract on 27 November 2026; recorded by AI:Codex';
const changed=[];
for(const e of recipe.entries){
 const c=updates[e.group].conditions[e.key],old=all[e.group].conditions[e.key];
 assertAiWritable(old,'treatment');
 assert.equal(e.print,old.ai_treatment.replace('manganese-fortified seaweed;', 'manganese-fortified seaweed extract;'));
 assert.equal(e.treatment,old.treatment.replace('A seaweed feed fortified with micronutrients','A seaweed extract fortified with micronutrients'));
 assert(!/seek advice|obtain advice|in the source/i.test(e.treatment+' '+e.print));
 c.treatment=e.treatment;c.ai_treatment=e.print;
 c.ai_print.fields.treatment={
  updated_at:now,updated_by:'AI:Codex',status:'draft',locked:old.ai_print.fields.treatment.locked,
  dependencies:Object.fromEntries(Object.keys(old.ai_print.fields.treatment.dependencies).map(k=>[k,signature(c[k])])),
  output_signature:signature(e.print),
 };
 c.metadata={...(c.metadata??{}),organic_fix_research:{
  checked_on:'2026-11-27',scope:'User-authorised seaweed extract terminology correction; all prior research sources retained.',
  sources:e.sources,
  evidence_record:'hackriculture-resources/summaries/troubles-fix-organic-remedies-2026-11-27/SOURCES-2026-11-27.md',
  dosing_policy:'Use a product approved for organic growing and its crop-specific label instructions. No brand or universal dose is prescribed.',
 }};
 assert(reviewAiField(c,'treatment',c,true).usable);
 // Identity, diagnostics, prevention, images, ranks and their historic review records remain exact.
 const strip=c=>{const x=structuredClone(c);delete x.treatment;delete x.ai_treatment;delete x.metadata;x.ai_print.fields.treatment=null;return x;};
 assert.equal(canonical(strip(c)),canonical(strip(old)));
 const preservedMetadata={...(c.metadata??{})};delete preservedMetadata.organic_fix_research;
 assert.equal(canonical(preservedMetadata),canonical(Object.fromEntries(Object.entries(old.metadata??{}).filter(([k])=>k!=='organic_fix_research'))));
 changed.push({group:e.group,key:e.key,name:c.name,folio:e.folio,before:{treatment:old.treatment,print:old.ai_treatment},after:{treatment:c.treatment,print:c.ai_treatment},sources:e.sources});
}
function validate(data){
 TroublesDataSchema.parse(data);
 for(const [g,v] of Object.entries(data)){
  assert(typeof v.source_heading==='string'&&v.source_heading);
  for(const [k,c] of Object.entries(v.conditions??{})){
   assert(typeof c.name==='string'&&c.name, g+'.'+k);
   assert(c.rank===undefined || (typeof c.rank==='number'&&c.rank>=1&&c.rank<=10));
   assert(c.applies_to===undefined||(Array.isArray(c.applies_to)&&c.applies_to.every(x=>typeof x==='string')));
   if(c.print_summary!=null)TroublePrintSummarySchema.parse(c.print_summary);
  }
 }
}
validate(updates);
for(const [g,v] of Object.entries(updates)){
 assert.equal(canonical(v.ai_layout),canonical(all[g].ai_layout));
 const selected=new Set(recipe.entries.filter(e=>e.group===g).map(e=>e.key));
 for(const [k,c] of Object.entries(v.conditions))if(!selected.has(k))assert.equal(canonical(c),canonical(all[g].conditions[k]));
}
if(!process.argv.includes('--save')){
 console.log(JSON.stringify({validated:true,groups,conditions:changed.length,revision:beforeRevision},null,2));process.exit(0);
}
const proof=JSON.parse(fs.readFileSync(path.join(here,'CHECKS.json'),'utf8'));
assert(proof.otherNativeGlyphsUnchanged && proof.entries.length===10);
assert.equal(proof.copySha256,hash(fs.readFileSync(path.join(here,'COPY.json'))),'Rebuild proof after copy changes.');
const backupRoot=path.join(root,'backups/admin');
const beforeBackups=new Set(fs.readdirSync(backupRoot));
const result=saveRecords({troubles:updates},{root,actor,expectedRevision:beforeRevision});
assert.equal(result.changed,3);
const added=fs.readdirSync(backupRoot).filter(x=>!beforeBackups.has(x));
assert.equal(added.length,1);
const backup=path.join(backupRoot,added[0]);
const journal=JSON.parse(fs.readFileSync(path.join(backup,'transaction.json'),'utf8'));
assert.equal(journal.state,'complete');assert.equal(journal.files.length,3);
for(const item of journal.files)assert.equal(hash(fs.readFileSync(path.join(backup,item.backup))),fingerprints[item.file]);
const after=Object.fromEntries(groups.map(g=>[g,readRecord('troubles',g,root)]));validate(after);
for(const g of groups)assert.equal(canonical(withoutAudit(after[g])),canonical(withoutAudit(updates[g])));
const expectedPaths=new Set(groups.map(g=>path.relative(root,recordPath(root,'troubles',g))));
for(const [f,oldHash] of Object.entries(fingerprints))if(!expectedPaths.has(f))assert.equal(hash(fs.readFileSync(path.join(root,f))),oldHash,'Unrelated record changed: '+f);
const stale=[];
for(const e of recipe.entries){
 const c=after[e.group].conditions[e.key];
 assert(reviewAiField(c,'treatment',c,true).usable);
 for(const field of ['description','prevention'])stale.push({group:e.group,key:e.key,field,...reviewAiField(c,field,c)});
}
const receipt={date:'2026-11-27',actor,authorisation:recipe.authorisation,beforeRevision,result,backup,exactPriorBytesVerified:true,
 records:journal.files.map(f=>({...f,beforeSha256:fingerprints[f.file],afterSha256:hash(fs.readFileSync(path.join(root,f.file)))})),
 changes:changed,
 validation:['Changed records pass current Zod and admin-equivalent semantic checks before and after save.','All non-target conditions and all other record files unchanged.','Descriptions, prevention, images, ranks, identities, locks and previous layout metadata preserved.','Three manganese treatments are current source-linked drafts; no new editorial approval stamped.'],
 dependencies:{unchangedDescriptionPreventionReviews:stale,note:'Historical description/prevention reviews and three group-layout approvals remain untouched and become stale where dependent on changed treatment. Ordinary exports fall back to canonical advice; explicit draft review uses the new concise FIX text. No website/video outputs regenerated.'},
 copySha256:proof.copySha256,proof:proof.pdf,officialPdfChanged:false};
fs.writeFileSync(receiptFile,JSON.stringify(receipt,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({changedRecords:result.changed,changedConditions:changed.length,backup,revision:result.revision,receipt:receiptFile},null,2));

