import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {readRecord,revision,saveRecords,recordPath,canonical,withoutAudit} from '../../../../hackriculture-data/lib/records.mjs';
import {VegetableSchema,VegetablePrintExtractsSchema,RankedTextSchema} from '../../../src/schema.ts';
import {assertVegetableExtractWritable,extractDependencies,printChecksum,resolveVegetableExtracts} from '../../../src/lib/vegetablePrint.ts';
const d=path.dirname(fileURLToPath(import.meta.url)),root=path.resolve(d,'../../../../hackriculture-data');
const receipt=path.join(d,'SAVE-RECEIPT.json');assert(!fs.existsSync(receipt),'Consumed save; do not repeat.');
const recipe=JSON.parse(fs.readFileSync(path.join(d,'COPY.json'),'utf8'));const checks=JSON.parse(fs.readFileSync(path.join(d,'CHECKS.json'),'utf8'));
const hash=(b:any)=>createHash('sha256').update(b).digest('hex');assert.equal(checks.copySha256,hash(fs.readFileSync(path.join(d,'COPY.json'))));
const beforeRevision=revision(root),before=readRecord('vegetables','asparagus',root),next=structuredClone(before);
const file=recordPath(root,'vegetables','asparagus'),priorBytes=fs.readFileSync(file);
for(const slot of ['key_notes','looking_after_the_crop'] as const)assertVegetableExtractWritable(before,slot);
assert.equal(next.ai_print_extracts.sections.key_notes.value[1].title,recipe.title.before);
next.ai_print_extracts.sections.key_notes.value[1].title=recipe.title.after;
assert(next.looking_after_the_crop[1].text.imperial.startsWith('Apply a 1–2 in. mulch'));
for(const unit of ['imperial','metric']){
 next.looking_after_the_crop[1].text[unit]=recipe.care[unit].after+' This feeds the crowns and conserves moisture. Keep growth points clear.';
 next.looking_after_the_crop[1].short_text[unit]=recipe.care[unit].after;
 next.ai_print_extracts.sections.looking_after_the_crop.value[1].text[unit]=recipe.care[unit].after;
}
const actor='admin-correction: John supplied Asparagus header and annual mound/ridge care wording and requested hackriculture-data updates on 28 November 2026; recorded by AI:Codex';
for(const slot of ['key_notes','looking_after_the_crop']){
 const e=next.ai_print_extracts.sections[slot];e.dependencies=extractDependencies(next,Object.keys(e.dependencies));e.output_checksum=printChecksum(e.value);e.updated_at=new Date().toISOString();e.updated_by='AI:Codex, implementing John’s exact requested wording';e.status='draft';
 e.editorial_note+=' 28 November 2026: author-supplied '+(slot==='key_notes'?'shorter perennial-weed heading.':'annual soil mound/ridge and mulch wording; exact Traditional measurements copy with existing metric equivalent.')+' Separate current-book proof recorded in asparagus-copy-revision-2026-11-28. No layout approval renewed.';
}
function validate(v:any){VegetableSchema.parse(v);VegetablePrintExtractsSchema.parse(v.ai_print_extracts);v.looking_after_the_crop.forEach((x:any)=>RankedTextSchema.parse(x));assert.equal(v.name,before.name);}
validate(next);
function omitChanges(v:any){const x=structuredClone(withoutAudit(v));x.looking_after_the_crop[1].text=null;x.looking_after_the_crop[1].short_text=null;x.ai_print_extracts.sections.key_notes=null;x.ai_print_extracts.sections.looking_after_the_crop=null;return x;}
assert.equal(canonical(omitChanges(next)),canonical(omitChanges(before)));
for(const slot of ['key_notes','looking_after_the_crop']){
 const old=before.ai_print_extracts.sections[slot].value,now=next.ai_print_extracts.sections[slot].value;assert.equal(old.length,now.length);for(let i=0;i<old.length;i++)if(i!==1)assert.equal(canonical(old[i]),canonical(now[i]));
}
if(!process.argv.includes('--save')){console.log('Validated one complete Asparagus record; two source-linked extract sections; both unit pairs.');process.exit(0);}
const backupRoot=path.join(root,'backups/admin'),existing=new Set(fs.readdirSync(backupRoot));
const result=saveRecords({vegetables:{asparagus:next}},{root,actor,expectedRevision:beforeRevision});assert.equal(result.changed,1);
const added=fs.readdirSync(backupRoot).filter(x=>!existing.has(x));assert.equal(added.length,1);const backup=path.join(backupRoot,added[0]);
const journal=JSON.parse(fs.readFileSync(path.join(backup,'transaction.json'),'utf8'));assert.equal(journal.state,'complete');assert.equal(journal.files.length,1);assert.equal(journal.files[0].file,'vegetables/asparagus/asparagus.json');assert(fs.readFileSync(path.join(backup,journal.files[0].backup)).equals(priorBytes));
const saved=readRecord('vegetables','asparagus',root);validate(saved);assert.equal(canonical(withoutAudit(saved)),canonical(withoutAudit(next)));
const changes:any[]=[];
function diff(a:any,b:any,p=''){if(canonical(a)===canonical(b))return;if(a&&b&&typeof a==='object'&&typeof b==='object'){for(const k of new Set([...Object.keys(a),...Object.keys(b)]))if(k!=='_field_metadata')diff(a[k],b[k],p+'/'+k);}else changes.push({path:p,before:a,after:b});}diff(before,saved);
fs.writeFileSync(receipt,JSON.stringify({date:'2026-11-28',actor,authorisation:recipe.authorisation,beforeRevision,result,backup,exactPriorBytesVerified:true,record:'vegetables/asparagus/asparagus.json',beforeSha256:hash(priorBytes),afterSha256:hash(fs.readFileSync(file)),changes,validation:'Changed full record and ranked entries pass Zod before and after save; all non-target content, ranks, artwork, locks and existing layout metadata preserved.',dependencies:resolveVegetableExtracts(saved,true).warnings,note:'Changed extracts are current source-linked drafts. Other historical dependency signatures and layout approval remain intact and truthfully stale where affected. Canonical key_notes retains its distinct raised-bed advice; the requested strip title belongs to ai_print_extracts.sections.key_notes.value[1].title. The canonical full care paragraph retains its existing feeding/moisture rationale and growth-point caution after the exact author wording. Traditional-measurements current-book proof is separately rebuilt; metric text validated, no current metric book built.'},null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({saved:1,backup,receipt},null,2));
