import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {readCollection,readRecord,revision,saveRecords,recordPath,canonical,withoutAudit} from '../../../../hackriculture-data/lib/records.mjs';
import {TroublesDataSchema} from '../../../src/schema.ts';
import {reviewAiField} from '../../../src/lib/aiPrint.ts';

const here=path.dirname(fileURLToPath(import.meta.url));
const root=path.resolve(here,'../../../../hackriculture-data');
const printRoot=path.resolve(here,'../../..');
const out=path.join(here,'APPROVAL.json');
assert(!fs.existsSync(out),'Approval already recorded; do not replay.');
const sha=(b)=>createHash('sha256').update(b).digest('hex');
const copy=JSON.parse(fs.readFileSync(path.join(here,'COPY.json'),'utf8'));
const checks=JSON.parse(fs.readFileSync(path.join(here,'CHECKS.json'),'utf8'));
const library=JSON.parse(fs.readFileSync(path.join(here,'LIBRARY.json'),'utf8'));
const pdf=path.join(printRoot,checks.pdf);
assert.equal(sha(fs.readFileSync(pdf)),checks.sha256);
assert.equal(sha(fs.readFileSync(path.join(here,'COPY.json'))),checks.copySha256);
assert.equal(library.current_version_number,2);
const rev=revision(root),all=readCollection('troubles',root);
const groups=[...new Set(copy.entries.map(e=>e.group))];
const updates=Object.fromEntries(groups.map(g=>[g,structuredClone(all[g])]));
const previous=Object.fromEntries(groups.map(g=>[g,fs.readFileSync(recordPath(root,'troubles',g))]));
const now=new Date().toISOString();
const fields=[];
for(const e of copy.entries){
 const c=updates[e.group].conditions[e.key];
 assert.equal(c.ai_treatment,e.print,'Current print wording differs from approved proof.');
 assert.equal(c.treatment,e.treatment,'Source changed since proof.');
 assert(reviewAiField(c,'treatment',c,true).usable,'Dependencies changed since proof.');
 const before=structuredClone(c.ai_print.fields.treatment);
 c.ai_print.fields.treatment={...before,status:'approved',approved_at:now,approved_by:'John Lennon'};
 assert(reviewAiField(c,'treatment',c).usable);
 fields.push({group:e.group,key:e.key,folio:e.folio,print:e.print,before,after:c.ai_print.fields.treatment});
}
TroublesDataSchema.parse(updates);
// The only intentional data changes are these ten treatment review decisions.
for(const g of groups){
 const restored=structuredClone(updates[g]);
 for(const e of copy.entries.filter(e=>e.group===g))restored.conditions[e.key].ai_print.fields.treatment=all[g].conditions[e.key].ai_print.fields.treatment;
 assert.equal(canonical(restored),canonical(all[g]));
}
const frozen=path.join(here,'approved');fs.mkdirSync(frozen,{recursive:true});
const frozenFiles={};
for(const file of [pdf,...['COPY.json','CHECKS.json','LIBRARY.json','build-body.py','apply-headers.py'].map(n=>path.join(here,n))]){
 const dest=path.join(frozen,path.basename(file));assert(!fs.existsSync(dest),'Do not overwrite frozen evidence.');
 fs.copyFileSync(file,dest);frozenFiles[path.relative(printRoot,dest)]={sha256:sha(fs.readFileSync(dest)),bytes:fs.statSync(dest).size};
}
const backups=path.join(root,'backups/admin'),oldBackups=new Set(fs.readdirSync(backups));
const actor="admin-correction: recorded John Lennon's explicit approval of the latest eight-page FIX proof on 27 November 2026; recorded by AI:Codex";
const result=saveRecords({troubles:updates},{root,expectedRevision:rev,actor});
assert.equal(result.changed,5);
const added=fs.readdirSync(backups).filter(n=>!oldBackups.has(n));assert.equal(added.length,1);
const backup=path.join(backups,added[0]);
const journal=JSON.parse(fs.readFileSync(path.join(backup,'transaction.json'),'utf8'));
assert.equal(journal.state,'complete');assert.equal(journal.files.length,5);
for(const f of journal.files){
 const g=path.basename(f.file,'.json');assert.equal(sha(fs.readFileSync(path.join(backup,f.backup))),sha(previous[g]));
}
const after=Object.fromEntries(groups.map(g=>[g,readRecord('troubles',g,root)]));TroublesDataSchema.parse(after);
for(const g of groups)assert.equal(canonical(withoutAudit(after[g])),canonical(withoutAudit(updates[g])));
for(const e of copy.entries)assert(reviewAiField(after[e.group].conditions[e.key],'treatment',after[e.group].conditions[e.key]).usable);
const record={date:'2026-11-27',recorded_at:now,status:'approved',approved_by:'John Lennon',recorded_by:'AI:Codex',user_approval:"That's great - approved.",
 scope:['Exact latest eight-page proof and its ten displayed FIX paragraphs.','Manganese-fortified seaweed extract terminology in all three manganese entries.','Approved category headings and one-line Page x of y stickers as shown.'],
 folios:checks.pages,library_file_id:library.library_file_id,library_version:library.current_version_number,file_id:library.file_id,
 frozen_files:frozenFiles,canonical_print_approval:{actor,beforeRevision:rev,result,backup,exactPreviousBytesVerified:true,fields},
 limitations:['No additional boron product, dose or natural-remedy formulation selected.','Historical description/prevention and layout approvals/signatures are untouched.','Official full interior, remaining 39 header pages, ordered supplier files and colour/DPI work remain unchanged.']};
fs.writeFileSync(out,JSON.stringify(record,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({approval:out,approvedPrintFields:fields.length,changedRecords:result.changed,backup,pdfUnchanged:sha(fs.readFileSync(pdf))===checks.sha256},null,2));
