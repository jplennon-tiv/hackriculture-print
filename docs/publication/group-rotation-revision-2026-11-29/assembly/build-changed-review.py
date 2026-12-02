"""Native-text smaller review of every changed page, with original folio labels."""
from pathlib import Path
import hashlib,json
from pypdf import PdfReader,PdfWriter
from pypdf.annotations import Link
from pypdf.generic import NameObject,ArrayObject,DictionaryObject,IndirectObject
D=Path(__file__).resolve().parent;R=D.parents[3];O=R/'output/pdf/group-rotation-revision-2026-11-29'
source=O/'Vegetable-Guru-Interior-Seven-Groups-2026-11-29-Browsing.pdf';reader=PdfReader(source);writer=PdfWriter()
folios=[2,3,7]+list(range(8,96))+list(range(98,139))+[142,143]+list(range(164,172));lookup={f:i for i,f in enumerate(folios)}
assert len(folios)==142
ocgs=[];seen=set()
def collect(res):
 for ref in res.get('/Properties',{}).values():
  if ref.get_object().get('/Type')=='/OCG'and ref.idnum not in seen:ocgs.append(ref);seen.add(ref.idnum)
 for ref in res.get('/XObject',{}).values():
  obj=ref.get_object()
  if obj.get('/Subtype')=='/Form':collect(obj.get('/Resources',{}))
for i,f in enumerate(folios):
 page=writer.add_page(reader.pages[f-1]);page.pop('/Annots',None);collect(page['/Resources']);writer.set_page_label(i,i,style='/D',start=f)
a=ArrayObject(ocgs);writer._root_object[NameObject('/OCProperties')]=DictionaryObject({NameObject('/OCGs'):a,NameObject('/D'):DictionaryObject({NameObject('/Order'):a,NameObject('/ON'):a,NameObject('/BaseState'):NameObject('/ON')})})
ids={p.indirect_reference.idnum:f for f,p in enumerate(reader.pages,1)};kept=0;outside=[]
for f in folios:
 for ref in reader.pages[f-1].get('/Annots',[]):
  obj=ref.get_object();dest=obj.get('/Dest')or obj.get('/A',{}).get('/D');rect=list(obj['/Rect'])
  if dest:
   target=ids[dest[0].idnum]
   if target in lookup:writer.add_annotation(lookup[f],Link(rect=rect,target_page_index=lookup[target]));kept+=1
   else:outside.append(dict(sourceFolio=f,targetFolio=target))
  elif obj.get('/A',{}).get('/S')=='/URI':writer.add_annotation(lookup[f],Link(rect=rect,url=str(obj['/A']['/URI'])));kept+=1
for label,f in [('Contents',2),('Guides divider',7),('Annual guides',8),('Perennials & mushrooms',86),('Troubles colours and group headers',98),('Rotation & planning',142),('Greenhouse reference update',164),('Appendix',165),('Index',168)]:writer.add_outline_item(label,lookup[f])
writer.page_mode='/UseOutlines';writer.add_metadata({'/Title':'The Vegetable Guru — all changed pages — seven groups','/Author':'John Lennon','/Subject':'142 selected pages with original book folios, native text and reduced-resolution review images. Links to unchanged omitted pages are disabled; use the full book for complete navigation. Candidate awaiting review; not for print.'})
out=O/'Vegetable-Guru-Seven-Groups-All-Changed-Pages.pdf';writer.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);writer.write(out)
result=PdfReader(out);assert len(result.pages)==142
for i,f in enumerate(folios):assert result.pages[i].extract_text()==reader.pages[f-1].extract_text(),f
assert result.page_labels==list(map(str,folios))
ids2={p.indirect_reference.idnum:i for i,p in enumerate(result.pages)}
for page in result.pages:
 for ref in page.get('/Annots',[]):
  obj=ref.get_object();dest=obj.get('/Dest')or obj.get('/A',{}).get('/D')
  if dest:assert dest[0].idnum in ids2
report=dict(pdf=str(out.relative_to(R)),sha256=hashlib.sha256(out.read_bytes()).hexdigest(),bytes=out.stat().st_size,selectedPageCount=142,originalFolios=folios,nativeTextUnchanged=True,layerGroups=len(ocgs),retainedWorkingLinks=kept,linksToOmittedPagesRemoved=outside)
(D/'CHANGED-REVIEW-CHECKS.json').write_text(json.dumps(report,indent=2)+'\n');print('All142 changed pages review created and checked.',flush=True)
