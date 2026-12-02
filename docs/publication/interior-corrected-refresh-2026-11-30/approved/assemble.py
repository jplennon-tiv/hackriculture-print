"""Assemble accepted rendering corrections without changing page identities/navigation."""
from pathlib import Path
import hashlib,json
from pypdf import PdfReader,PdfWriter,overwrite_configuration
from pypdf.generic import NameObject,ContentStream
overwrite_configuration(zlib_maximum_output_length=160*1024*1024,image_maximum_buffer_size=160*1024*1024)
D=Path(__file__).resolve().parent;R=D.parents[2];O=R/'output/pdf/interior-corrected-refresh-2026-11-30';O.mkdir(exist_ok=True)
S=R/'docs/publication/interior-rendering-sweep-2026-11-30'
BASE=R/'output/pdf/interior-refresh-2026-11-30/Vegetable-Guru-Interior-Refresh-2026-11-30.pdf'
TARGET=O/'Vegetable-Guru-Interior-Corrected-2026-11-30.pdf'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
changes=json.loads((S/'PAGE-CHANGES.json').read_text())
assert sha(BASE)==changes['sourceSHA256']
assert len(changes['pages'])==129
protected=json.loads((R/'docs/publication/interior-refresh-2026-11-30/ASSEMBLY-CHECKS.json').read_text())['protectedHashesUnchanged']
protected[str(BASE.relative_to(R))]=sha(BASE)
for p,h in protected.items():assert sha(R/p)==h,p

def prune_unused_xobjects(page,reader):
 # Only discard unused XObject name bindings. ICC profiles, soft masks, fonts,
 # patterns and their resources are left intact. Shared resource dictionaries
 # retain the union of uses across all visited Forms.
 seen=set();resources={}
 def visit(obj):
  key=id(obj)
  if key in seen:return
  seen.add(key)
  res=obj.get('/Resources',{});res=res.get_object() if hasattr(res,'get_object') else res
  if not res:return
  xs=res.get('/XObject',{});xs=xs.get_object() if hasattr(xs,'get_object') else xs
  if not xs:return
  cs=obj.get_contents() if hasattr(obj,'get_contents') else ContentStream(obj,reader)
  used={a[0] for a,op in cs.operations if op==b'Do'} if cs is not None else set()
  k=id(xs)
  if k not in resources:resources[k]=(xs,set())
  resources[k][1].update(used)
  for name in used:
   child=xs[name].get_object()
   if child.get('/Subtype')=='/Form':visit(child)
 visit(page)
 removed=0
 for xs,used in resources.values():
  for key in list(xs):
   if key not in used:del xs[key];removed+=1
 return removed

base=PdfReader(BASE);readers=[];page_map=[];pruned=0
for row in changes['pages']:
 path=R/row['pdf'];assert sha(path)==row['sha256'],path
 reader=PdfReader(path);readers.append(reader);src=reader.pages[0];f=row['folio'];dst=base.pages[f-1]
 assert list(src.mediabox)==list(dst.mediabox),(f,'geometry')
 assert src.extract_text()==dst.extract_text(),(f,'text')
 pruned+=prune_unused_xobjects(src,reader)
 # PdfReader's flattened PageObject can differ from its original indirect
 # dictionary. Update both: cloning the document root follows the latter.
 original_dict=dst.indirect_reference.get_object()
 for obj in [dst,original_dict]:
  for key in ['/Contents','/Resources','/Group']:
   if key in src:obj[NameObject(key)]=src.raw_get(key)
   else:obj.pop(key,None)
 page_map.append({'folio':f,'source':row['pdf'],'sha256':row['sha256'],'sourcePage':1})
 if len(page_map)%30==0:print('Accepted pages installed:',len(page_map),flush=True)

# Cloning the modified reader follows only the reachable object graph while
# retaining source page references used by links, outlines and optional layers.
writer=PdfWriter(clone_from=base)
for row,reader in zip(changes['pages'],readers):
 assert writer.pages[row['folio']-1].get_contents().get_data()==reader.pages[0].get_contents().get_data(),('Accepted contents not installed',row['folio'])
writer.add_metadata({'/Title':'The Vegetable Guru — corrected complete interior — 30 November 2026','/Author':'John Lennon','/Subject':'170-page interior with accepted rendering corrections. Native text, original artwork, navigation and layers preserved. Photo resolution uplift and print brightness review remain deferred.'})
writer.compress_identical_objects(remove_duplicates=True,remove_unreferenced=False)
writer.write(TARGET)
for p,h in protected.items():assert sha(R/p)==h,p
save(D/'PAGE-MAP.json',[next((r for r in page_map if r['folio']==f),{'folio':f,'source':str(BASE.relative_to(R)),'sha256':changes['sourceSHA256'],'sourcePage':f}) for f in range(1,171)])
save(D/'APPROVAL.json',{'date':'2026-11-30','userQuote':"Ok I think we're in a good place now - these changes are all good. Please now regenerate the full set of pages. Thanks.",'scope':'Accepted correction sweep and complete interior rebuild; no supplier upload or official-edition promotion requested.','acceptedPages':page_map})
save(D/'ASSEMBLY.json',{'status':'Assembled; verification follows','pdf':str(TARGET.relative_to(R)),'sha256':sha(TARGET),'bytes':TARGET.stat().st_size,'pages':170,'correctedPages':129,'unchangedPages':41,'unusedXObjectBindingsRemoved':pruned,'protectedHashesUnchanged':protected})
print(json.dumps({'pdf':str(TARGET),'MB':round(TARGET.stat().st_size/1e6,1),'correctedPages':129,'prunedUnusedBindings':pruned}),flush=True)
