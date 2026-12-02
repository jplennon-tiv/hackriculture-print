// Bounded migration follow-up: preserve verified body-layout choices after the
// authorised category rename. Never rebase an already-stale companion.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
const HERE=path.dirname(fileURLToPath(import.meta.url));
const PRINT=path.resolve(HERE,'../../../..');
const ROOT=path.resolve(PRINT,'../hackriculture-data');
const {readCollection,revision,saveRecords,withoutAudit,canonical,recordPath}=await import(pathToFileURL(path.join(ROOT,'lib/records.mjs')));
const {printChecksum,layoutDependencies,resolveVegetablePrintLayout}=await import(pathToFileURL(path.join(PRINT,'src/lib/vegetablePrint.ts')));
const {VegetableSchema}=await import(pathToFileURL(path.join(PRINT,'src/schema.ts')));
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
assert(!fs.existsSync(path.join(HERE,'LAYOUT-REBASE-RECEIPT.json')),'Consumed rebase; inspect receipt, do not replay');
const migration=read(path.join(HERE,'SAVE-RECEIPT.json'));
const audit=read(path.join(HERE,'LAYOUT-CATEGORY-AUDIT.json'));
const beforeRevision=revision(ROOT);
const before=readCollection('vegetables',ROOT);
const beforeBytes=new Map(Object.keys(before).map(key=>[key,fs.readFileSync(recordPath(ROOT,'vegetables',key))]));
const backup=path.join(migration.canonicalBackup,'transaction.json');
const oldEntries=read(backup).files;
const updates={},proofs=[];
for(const key of audit.candidates) {
  const entry=oldEntries.find(item=>item.file===`vegetables/${key}/${key}.json`);assert(entry,'Missing pre-migration backup');
  const oldBytes=fs.readFileSync(path.join(migration.canonicalBackup,entry.backup));const old=JSON.parse(oldBytes);
  const current=before[key],next=structuredClone(current);
  const oldContent=withoutAudit(old),currentContent=withoutAudit(current);delete oldContent.category;delete currentContent.category;
  assert.equal(canonical(oldContent),canonical(currentContent),`${key}: an input besides category changed`);
  assert.equal(canonical(old.ai_print_layout.dependencies),canonical(layoutDependencies(old)),`${key}: source was already stale`);
  assert.equal(old.ai_print_layout.locked,false,`${key}: locked layout is not eligible`);
  const oldResolved=resolveVegetablePrintLayout(old);
  assert(oldResolved.layout && oldResolved.warning===null,`${key}: old companion was not usable`);
  next.ai_print_layout.dependencies.category=printChecksum(next.category);
  const nextResolved=resolveVegetablePrintLayout(next);
  assert.deepEqual(nextResolved,oldResolved,`${key}: body-layout choice changed`);
  const bodyOld={...current.ai_print_layout,dependencies:{...current.ai_print_layout.dependencies}};
  const bodyNew={...next.ai_print_layout,dependencies:{...next.ai_print_layout.dependencies}};
  delete bodyOld.dependencies.category;delete bodyNew.dependencies.category;
  assert.equal(canonical(bodyOld),canonical(bodyNew),`${key}: layout metadata changed beyond category linkage`);
  VegetableSchema.parse(next);
  updates[key]=next;
  proofs.push({key,preMigrationSha256:sha(oldBytes),beforeSha256:sha(beforeBytes.get(key)),
    oldCategoryDependency:current.ai_print_layout.dependencies.category,newCategoryDependency:next.ai_print_layout.dependencies.category,
    outputChecksum:next.ai_print_layout.output_checksum,rendererRevision:next.ai_print_layout.renderer_revision,
    status:next.ai_print_layout.status,locked:next.ai_print_layout.locked,allOtherInputsIdentical:true,resolvedBodyLayoutIdentical:true});
}
const omitted=audit.rows.filter(row=>row.layout&&!row.eligible).map(row=>({key:row.key,preExistingSourceMismatches:row.oldSourceMismatchKeys,warning:row.oldWarning}));
if(!process.argv.includes('--apply')){console.log(JSON.stringify({mode:'validated-dry-run',candidates:proofs.length,keys:proofs.map(p=>p.key),preExistingStaleUnchanged:omitted},null,2));process.exit(0);}
const actor='AI:Codex, verified category-only saved-layout dependency rebase for John-authorised regrouping; body inputs, choices, output checksum, status and locks preserved';
const backupsBefore=new Set(fs.readdirSync(path.join(ROOT,'backups/admin')));
const result=saveRecords({vegetables:updates},{root:ROOT,expectedRevision:beforeRevision,actor});
const after=readCollection('vegetables',ROOT);
for(const [key,record]of Object.entries(before)) {
  if(!Object.hasOwn(updates,key)){assert.equal(sha(fs.readFileSync(recordPath(ROOT,'vegetables',key))),sha(beforeBytes.get(key)),`${key}: excluded record changed`);continue;}
  const previous=structuredClone(withoutAudit(record)),fresh=structuredClone(withoutAudit(after[key]));
  delete previous.ai_print_layout.dependencies.category;delete fresh.ai_print_layout.dependencies.category;
  assert.equal(canonical(previous),canonical(fresh),`${key}: unexpected content change`);
  const oldAudit={...record._field_metadata},newAudit={...after[key]._field_metadata};
  delete oldAudit['/ai_print_layout/dependencies/category'];delete newAudit['/ai_print_layout/dependencies/category'];
  assert.equal(canonical(oldAudit),canonical(newAudit),`${key}: unrelated audit change`);
  assert.deepEqual(resolveVegetablePrintLayout(after[key]).layout,updates[key].ai_print_layout.value);
}
const newBackups=fs.readdirSync(path.join(ROOT,'backups/admin')).filter(name=>!backupsBefore.has(name));
const savedBackup=newBackups.map(name=>path.join(ROOT,'backups/admin',name)).find(dir=>{
  const journal=read(path.join(dir,'transaction.json'));
  return journal.state==='complete'&&journal.files.length===proofs.length&&journal.files.every(item=>Object.hasOwn(updates,item.file.split('/')[1]));
});
assert(savedBackup,'Missing exact-byte rebase backup');
for(const entry of read(path.join(savedBackup,'transaction.json')).files)assert.equal(sha(fs.readFileSync(path.join(savedBackup,entry.backup))),sha(beforeBytes.get(entry.file.split('/')[1])));
const receipt={date:'2026-11-29',actor,beforeRevision,result,backup:savedBackup,proofs,preExistingStaleUnchanged:omitted,
  scope:'Only ai_print_layout.dependencies.category and its writer-owned audit leaf changed. No source advice, body-layout values, output checksums, approval states/dates, locks, renderer revisions or unrelated dependencies changed. The ordinary AI guard remained enabled.',
  exactPriorBytesVerified:true,reviewStatus:'Existing body choices retained; new category typography and colours remain part of the review candidate, not newly approved output.'};
fs.writeFileSync(path.join(HERE,'LAYOUT-REBASE-RECEIPT.json'),JSON.stringify(receipt,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({changed:result.changed,revision:result.revision,backup:savedBackup,preExistingStaleUnchanged:omitted.length},null,2));
