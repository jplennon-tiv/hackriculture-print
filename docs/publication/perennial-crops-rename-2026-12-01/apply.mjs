// Bounded author-requested label change. --prepare records fingerprints;
// --apply consumes them once. No PDF renderer or full-book builder is invoked.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
import {createHash, randomUUID} from 'node:crypto';
import {readCollection, revision, saveRecords, canonical, withoutAudit, recordPath} from '../../../../hackriculture-data/lib/records.mjs';
import {readBookLayout, bookLayoutRevision, saveBookLayout, validateBookLayout} from '../../../../hackriculture-data/lib/book-layout.mjs';
import {validateGrowingRotation} from '../../../../hackriculture-data/lib/growing-rotation.mjs';
import {VegetableSchema} from '../../../src/schema.ts';
import {layoutDependencies, resolveVegetablePrintLayout, printChecksum} from '../../../src/lib/vegetablePrint.ts';

const D=path.dirname(fileURLToPath(import.meta.url)), P=path.resolve(D,'../../..'), R=path.resolve(P,'../hackriculture-data');
const OLD='Perennials & Mushrooms', NEW='Perennial Crops';
const actor='admin-correction: John selected PERENNIAL CROPS on 1 December 2026; label-only change recorded by AI:Codex';
const sha=b=>createHash('sha256').update(b).digest('hex');
const bytes=p=>fs.readFileSync(p), read=p=>JSON.parse(bytes(p));
const encode=o=>JSON.stringify(o,null,2)+'\n';
const atomic=(p,b)=>{const t=p+'.'+randomUUID()+'.tmp';try{fs.writeFileSync(t,b,{flag:'wx'});fs.renameSync(t,p);}finally{if(fs.existsSync(t))fs.unlinkSync(t);}};
const printFiles=[
 'src/print/familyThemes.json','src/print/vegetable_palettes.json',
 'docs/publication/interior-revisions-2026-11-30/colour-review/STAGED-PALETTES.json',
 'docs/publication/interior-revisions-2026-11-30/rotation-planning/copy.json',
 'docs/publication/interior-revisions-2026-11-30/appendix-summary/copy.json',
 'docs/publication/interior-refresh-2026-11-30/index/build_index.py'
];
const keys=['artichoke_globe','artichoke_jerusalem','asparagus','mushroom','rhubarb'];
const targets=[...keys.map(k=>recordPath(R,'vegetables',k)),path.join(R,'book-layout/contents.json'),
 path.join(R,'vegetable_groups.json'),path.join(R,'growing_rotation.json'),...printFiles.map(f=>path.join(P,f))];
const planPath=path.join(D,'PLAN.json'),receiptPath=path.join(D,'SAVE-RECEIPT.json');
assert(!fs.existsSync(receiptPath),'Consumed rename: inspect SAVE-RECEIPT.json; do not replay');
const beforeRevision=revision(R), bookRevision=bookLayoutRevision(R);
const before=readCollection('vegetables',R), next=structuredClone(before), updates={}, layoutChecks=[];
for(const key of keys){
 const old=before[key], fresh=next[key];assert.equal(old.category,OLD,key);fresh.category=NEW;
 const layout=old.ai_print_layout, resolved=resolveVegetablePrintLayout(old);
 const eligible=layout && !layout.locked && resolved.layout && resolved.warning===null && canonical(layout.dependencies)===canonical(layoutDependencies(old));
 if(eligible){
  fresh.ai_print_layout.dependencies.category=printChecksum(NEW);
  assert.deepEqual(resolveVegetablePrintLayout(fresh),resolved,`${key}: body layout must remain identical`);
 }
 layoutChecks.push({key,categoryDependencyUpdated:!!eligible,previousWarning:resolved.warning??null,
  bodyLayoutUnchanged:!!eligible,approvalAndLocksUnchanged:true});
 VegetableSchema.parse(fresh);updates[key]=fresh;
}
const groups=Object.fromEntries(Object.entries(read(path.join(R,'vegetable_groups.json'))).map(([k,v])=>[k===OLD?NEW:k,v]));
const rotation=read(path.join(R,'growing_rotation.json'));
const group=rotation.groups.find(g=>g.id==='perennials-mushrooms');assert.equal(group.label,OLD);group.label=NEW;
const checks=validateGrowingRotation(groups,rotation,next);
const book=readBookLayout({root:R}),contents=structuredClone(book.contents);
const family=contents.families.find(f=>f.id===group.id);assert.equal(family.heading,OLD);family.heading=NEW;
validateBookLayout({...book,contents},{root:R});
const unsupported=new Map([[path.join(R,'vegetable_groups.json'),encode(groups)],[path.join(R,'growing_rotation.json'),encode(rotation)]]);
for(const f of printFiles){
 const p=path.join(P,f), old=bytes(p).toString();
 const fresh=f.endsWith('.py')?old.replaceAll('Perennials & mushrooms','Perennial crops'):old.replaceAll(OLD,NEW);
 assert.notEqual(fresh,old,`No label found: ${f}`);
 if(f.endsWith('.json'))JSON.parse(fresh);
 unsupported.set(p,fresh);
}
const beforeBytes=new Map(targets.map(p=>[p,bytes(p)]));
const fingerprints=Object.fromEntries([...beforeBytes].map(([p,b])=>[p,sha(b)]));
if(process.argv.includes('--prepare')){
 assert(!fs.existsSync(planPath),'Plan already exists; inspect it before preparing again');
 fs.writeFileSync(planPath,encode({date:'2026-12-01',actor,beforeRevision,bookRevision,fingerprints,checks,layoutChecks}),{flag:'wx'});
 console.log(encode({mode:'prepared',files:targets.length,checks,layoutChecks}));process.exit(0);
}
assert(process.argv.includes('--apply'),'Use --prepare or --apply');
const plan=read(planPath);assert.deepEqual(fingerprints,plan.fingerprints,'Inputs changed since preparation');
assert.equal(beforeRevision,plan.beforeRevision);assert.equal(bookRevision,plan.bookRevision);
const untouched=new Map();
for(const collection of ['vegetables','troubles'])for(const key of Object.keys(readCollection(collection,R))){
 const p=recordPath(R,collection,key);if(!targets.includes(p))untouched.set(p,sha(bytes(p)));
}
untouched.set(path.join(R,'records.json'),sha(bytes(path.join(R,'records.json'))));
const checkpoint=read(path.join(P,'docs/publication/interior-corrected-refresh-2026-11-30/SET-APPROVAL.json'));
const protectedFiles=[...checkpoint.files.flatMap(f=>[f.workingPath,f.approvedPath].map(p=>[path.join(P,p),f.sha256])),...checkpoint.sourceSnapshots.map(f=>[path.join(P,f.snapshot),f.sha256])];
for(const [p,h] of protectedFiles)assert.equal(sha(bytes(p)),h,`Approved baseline changed: ${p}`);
const progress={date:'2026-12-01',actor,oldLabel:OLD,newLabel:NEW,checks,layoutChecks,stages:[],pdfRebuilt:false};
const saveProgress=()=>atomic(path.join(D,'SAVE-PROGRESS.json'),encode(progress));
const backupDirs=new Set(fs.readdirSync(path.join(R,'backups/admin')));
const saved=saveRecords({vegetables:updates},{root:R,expectedRevision:beforeRevision,actor});
assert.equal(saved.changed,5);progress.stages.push({kind:'records',result:saved});saveProgress();
const bookSaved=saveBookLayout({contents},{root:R,expectedRevision:bookRevision,actor});
assert.equal(bookSaved.changed,1);progress.stages.push({kind:'book-copy',result:bookSaved});saveProgress();

// Navigation and named print resources have no suitable existing writer.
const lock=path.join(R,'.records.lock'),fd=fs.openSync(lock,'wx');let release=true,journal,backup;const installed=[];
try{
 fs.writeSync(fd,encode({pid:process.pid,actor}));assert.equal(revision(R),saved.revision);
 assert.equal(bookLayoutRevision(R),bookSaved.revision);
 for(const p of unsupported.keys())assert.equal(sha(bytes(p)),fingerprints[p],`Stale named input: ${p}`);
 validateGrowingRotation(groups,rotation,readCollection('vegetables',R));
 backup=path.join(R,'backups/admin',new Date().toISOString().replaceAll(':','-')+'-'+randomUUID());fs.mkdirSync(backup);
 journal={state:'prepared',actor,scope:'perennial-crops-label',files:[...unsupported].map(([p,b],i)=>({file:path.relative(R,p),backup:i+'.source',beforeSha256:fingerprints[p],afterSha256:sha(b)}))};
 for(const f of journal.files)fs.writeFileSync(path.join(backup,f.backup),beforeBytes.get(path.resolve(R,f.file)),{flag:'wx'});
 atomic(path.join(backup,'transaction.json'),encode(journal));
 for(const [p,b] of unsupported){atomic(p,b);installed.push(p);}
 journal.state='complete';atomic(path.join(backup,'transaction.json'),encode(journal));
}catch(error){
 try{for(const p of installed.reverse())atomic(p,beforeBytes.get(p));if(journal){journal.state='rolled_back';atomic(path.join(backup,'transaction.json'),encode(journal));}}
 catch(rollbackError){release=false;throw new AggregateError([error,rollbackError],'Preserve lock and inspect recovery journal');}
 throw error;
}finally{fs.closeSync(fd);if(release)fs.unlinkSync(lock);}
progress.stages.push({kind:'named-resources',backup});saveProgress();
const after=readCollection('vegetables',R);
for(const key of keys){
 assert.equal(canonical(withoutAudit(after[key])),canonical(withoutAudit(updates[key])),`${key}: unexpected content change`);
 const a={...before[key]._field_metadata},b={...after[key]._field_metadata};
 for(const p of ['/category','/ai_print_layout/dependencies/category']){delete a[p];delete b[p];}
 assert.deepEqual(a,b,`${key}: unrelated attribution changed`);
}
for(const [p,h] of [...untouched,...protectedFiles])assert.equal(sha(bytes(p)),h,`Preserved file changed: ${p}`);
progress.backups=fs.readdirSync(path.join(R,'backups/admin')).filter(n=>!backupDirs.has(n)).map(n=>path.join(R,'backups/admin',n));
const backed=new Set();
for(const dir of progress.backups)for(const f of read(path.join(dir,'transaction.json')).files){
 const p=path.resolve(R,f.file);assert(beforeBytes.has(p),`Unexpected backup target: ${p}`);
 assert.equal(sha(bytes(path.join(dir,f.backup))),fingerprints[p]);backed.add(p);
}
assert.equal(backed.size,targets.length);
progress.state='complete';progress.exactPriorBytesVerified=true;
progress.files=targets.map(p=>({file:p,beforeSha256:fingerprints[p],afterSha256:sha(bytes(p))}));
progress.preservation='Stable IDs, memberships, advice, layout values, approvals, locks, palettes and all approved PDF/snapshot bytes preserved. Already-stale layouts were not rebased.';
atomic(receiptPath,encode(progress));fs.unlinkSync(path.join(D,'SAVE-PROGRESS.json'));
console.log(encode({state:'complete',files:targets.length,backups:progress.backups,checks,layoutChecks,pdfRebuilt:false}));
