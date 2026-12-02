// One-time authorised migration. Input fingerprints and the consumed receipt
// prevent replay. This is not a general-purpose shared-data writer.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {createHash,randomUUID} from 'node:crypto';

const HERE=path.dirname(fileURLToPath(import.meta.url));
const PRINT=path.resolve(HERE,'../../../..');
const ROOT=path.resolve(PRINT,'../hackriculture-data');
const {readCollection,revision,saveRecords,withoutAudit,canonical,recordPath}=await import(pathToFileURL(path.join(ROOT,'lib/records.mjs')));
const {validateGrowingRotation}=await import(pathToFileURL(path.join(ROOT,'lib/growing-rotation.mjs')));
const {VegetableSchema}=await import(pathToFileURL(path.join(PRINT,'src/schema.ts')));
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const json=value=>Buffer.from(JSON.stringify(value,null,2)+'\n');
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const atomic=(file,bytes)=>{const temp=file+'.'+randomUUID()+'.tmp';try{fs.writeFileSync(temp,bytes,{flag:'wx'});fs.renameSync(temp,file);}finally{if(fs.existsSync(temp))fs.unlinkSync(temp);}};
const actor='admin-correction: John authorised seven growing groups and their rotation mapping on 29 November 2026; recorded by AI:Codex';
assert(!fs.existsSync(path.join(HERE,'SAVE-RECEIPT.json')),'Migration already consumed; inspect its receipt instead of replaying');
const proposal=read(path.join(HERE,'PROPOSAL.json'));
for(const [name,expected] of Object.entries(proposal.expected_input_sha256)) {
  const file=path.join(ROOT,name);
  assert.equal(fs.existsSync(file)?sha(fs.readFileSync(file)):null,expected,`Stale input: ${name}`);
}
const beforeRevision=revision(ROOT);
const before=readCollection('vegetables',ROOT);
const beforeBytes=new Map(Object.keys(before).map(key=>[key,fs.readFileSync(recordPath(ROOT,'vegetables',key))]));
const immutablePaths=['records.json',...Object.keys(readCollection('troubles',ROOT)).map(key=>path.relative(ROOT,recordPath(ROOT,'troubles',key)))];
const immutableHashes=Object.fromEntries(immutablePaths.map(file=>[file,sha(fs.readFileSync(path.join(ROOT,file)))]));
const desiredLabel=new Map(Object.entries(proposal.groups).flatMap(([label,names])=>names.map(name=>[name,label])));
const next=structuredClone(before);
const changed={};
for(const [key,crop]of Object.entries(next)) {
  crop.category=desiredLabel.get(crop.name);
  VegetableSchema.parse(crop);
  assert.equal(typeof crop.category,'string');
  if(crop.category!==before[key].category) changed[key]=crop;
}
const checks=validateGrowingRotation(proposal.groups,proposal.rotation,next);
const categoryChanges=Object.entries(changed).map(([key,crop])=>({key,name:crop.name,before:before[key].category,after:crop.category}));
if(!process.argv.includes('--apply')) {
  console.log(JSON.stringify({mode:'validated-dry-run',checks,categoryChanges},null,2));
  process.exit(0);
}

// Canonical advice/locks/reviews remain byte-equivalent as values; only category
// and its writer-owned field attribution are allowed to change.
const backupsBefore=new Set(fs.readdirSync(path.join(ROOT,'backups/admin')));
const saved=saveRecords({vegetables:changed},{root:ROOT,expectedRevision:beforeRevision,actor});
const after=readCollection('vegetables',ROOT);
for(const [key,old]of Object.entries(before)) {
  const previous=withoutAudit(old),fresh=withoutAudit(after[key]);
  delete previous.category;delete fresh.category;
  assert.equal(canonical(previous),canonical(fresh),`${key}: unintended advice/metadata change`);
  const oldAudit={...old._field_metadata},newAudit={...after[key]._field_metadata};
  delete oldAudit['/category'];delete newAudit['/category'];
  assert.equal(canonical(oldAudit),canonical(newAudit),`${key}: unrelated audit changed`);
  if(!Object.hasOwn(changed,key))assert.equal(sha(fs.readFileSync(recordPath(ROOT,'vegetables',key))),sha(beforeBytes.get(key)),`${key}: unchanged record rewritten`);
}
const newBackups=fs.readdirSync(path.join(ROOT,'backups/admin')).filter(name=>!backupsBefore.has(name));
const canonicalBackup=newBackups.map(name=>path.join(ROOT,'backups/admin',name)).find(dir=>{
  const journal=read(path.join(dir,'transaction.json'));
  return journal.state==='complete'&&journal.files.length===categoryChanges.length&&journal.files.every(item=>categoryChanges.some(change=>item.file===`vegetables/${change.key}/${change.key}.json`));
});
assert(canonicalBackup,'Cannot identify canonical exact-byte backup');
for(const entry of read(path.join(canonicalBackup,'transaction.json')).files) {
  const key=entry.file.split('/')[1];
  assert.equal(sha(fs.readFileSync(path.join(canonicalBackup,entry.backup))),sha(beforeBytes.get(key)),`${key}: preceding bytes mismatch`);
}
const progress={date:'2026-11-29',actor,state:'canonical-categories-saved',beforeRevision,canonicalResult:saved,canonicalBackup,categoryChanges,checks,immutableHashes};
atomic(path.join(HERE,'SAVE-PROGRESS.json'),json(progress));

// Named unsupported resources: exact-input guards, shared lock, prior bytes,
// prepared journal, atomic individual replacements and rollback on failure.
const newFiles={'vegetable_groups.json':proposal.groups,'growing_rotation.json':proposal.rotation};
const lock=path.join(ROOT,'.records.lock');
const fd=fs.openSync(lock,'wx');
const oldBytes={};let journal,navBackup,receipt;const installed=[];
try {
  fs.writeSync(fd,json({pid:process.pid,actor}));
  assert.equal(revision(ROOT),saved.revision,'Canonical records changed before group-map save');
  validateGrowingRotation(proposal.groups,proposal.rotation,readCollection('vegetables',ROOT));
  for(const name of Object.keys(newFiles)) {
    const file=path.join(ROOT,name);oldBytes[name]=fs.existsSync(file)?fs.readFileSync(file):null;
    assert.equal(oldBytes[name]===null?null:sha(oldBytes[name]),proposal.expected_input_sha256[name],`Stale input under lock: ${name}`);
  }
  navBackup=path.join(ROOT,'backups/admin',new Date().toISOString().replaceAll(':','-')+'-'+randomUUID());fs.mkdirSync(navBackup,{recursive:true});
  journal={state:'prepared',actor,canonicalRevision:saved.revision,files:Object.keys(newFiles).map((name,index)=>({file:name,backup:oldBytes[name]===null?null:index+'.json',previous_sha256:oldBytes[name]===null?null:sha(oldBytes[name]),sha256:sha(json(newFiles[name]))}))};
  for(const entry of journal.files)if(entry.backup)fs.writeFileSync(path.join(navBackup,entry.backup),oldBytes[entry.file],{flag:'wx'});
  receipt=path.join(navBackup,'transaction.json');atomic(receipt,json(journal));
  for(const [name,value]of Object.entries(newFiles)){atomic(path.join(ROOT,name),json(value));installed.push(name);}
  journal.state='complete';atomic(receipt,json(journal));
} catch(error) {
  for(const name of installed.reverse())if(oldBytes[name]===null)fs.unlinkSync(path.join(ROOT,name));else atomic(path.join(ROOT,name),oldBytes[name]);
  if(journal){journal.state='rolled_back';journal.error=String(error);atomic(receipt,json(journal));}
  throw error;
} finally {fs.closeSync(fd);fs.unlinkSync(lock);}
for(const [file,hash]of Object.entries(immutableHashes))assert.equal(sha(fs.readFileSync(path.join(ROOT,file))),hash,`${file}: changed unexpectedly`);
const finalChecks=validateGrowingRotation(read(path.join(ROOT,'vegetable_groups.json')),read(path.join(ROOT,'growing_rotation.json')),readCollection('vegetables',ROOT));
const result={...progress,state:'complete',navigationBackup:navBackup,finalChecks,preservation:'Canonical names, keys, order, all advice, approvals, locks, dependency signatures, unrelated field attribution, all Troubles records and records.json unchanged. Only the 35 changed vegetable category fields and their /category attribution changed.',navigationFiles:journal.files};
atomic(path.join(HERE,'SAVE-RECEIPT.json'),json(result));
fs.unlinkSync(path.join(HERE,'SAVE-PROGRESS.json'));
console.log(JSON.stringify({state:result.state,checks:finalChecks,changedCategories:saved.changed,canonicalBackup,navigationBackup:navBackup},null,2));
