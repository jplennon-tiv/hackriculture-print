"""Assemble the latest source-bound 170-page candidate, without promoting it."""
from pathlib import Path
import hashlib,json,re,unicodedata
from pypdf import PdfReader,PdfWriter,Transformation,overwrite_configuration
from pypdf.generic import NameObject,TextStringObject,DictionaryObject,ArrayObject,RectangleObject
from pypdf.annotations import Link
overwrite_configuration(zlib_maximum_output_length=160*1024*1024,image_maximum_buffer_size=160*1024*1024)
D=Path(__file__).resolve().parent;R=D.parents[2];O=R/'output/pdf/interior-refresh-2026-11-29';W=185*72/25.4;H=240*72/25.4
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
norm=lambda s:' '.join(unicodedata.normalize('NFKC',s or'').split())
base=R/'output/pdf/current/Vegetable-Guru-Interior.pdf';basehash='99f0f0e9e2416d24fc1208089f6f044314e7929e0fadf640be0a248e9bc1f7d8';assert sha(base)==basehash
protected=[base,R/'output/pdf/bookvault-quality-restored-2026-11-23/Vegetable-Guru-Interior-Original-Margins.pdf',R/'output/pdf/bookvault-second-proof-2026-11-22/cover/Vegetable-Guru-Second-Proof-Cover-CMYK.pdf']
protected_hashes={str(p.relative_to(R)):sha(p)for p in protected}
assert protected_hashes[str(protected[1].relative_to(R))]=='3a71d0011d7d12f29a13ce35f94f0068b5e3cc798d24a68a5a4d6cf07903fb59'
body=O/'Native-Updated-Body-Components.pdf';bodymap=json.loads((D/'BODY-PAGE-MAP.json').read_text())
sources={f:dict(path=base,index=f-1,oldFolio=f,dx=0)for f in [1,4,5,6,7,96]};sources[170]=dict(path=base,index=173,oldFolio=174,dx=0)
for row in bodymap:sources[row['newFolio']]=dict(path=body,index=row['componentIndex'],oldFolio=row['oldFolio'],dx=row['dx'],provenance=row)
troubles=R/'output/pdf/troubles-combined-review-2026-11-28/Vegetable-Guru-Troubles-Current-Review.pdf'
for i in range(41):sources[98+i]=dict(path=troubles,index=i,oldFolio=None,dx=0)
for f,i,name in [(2,0,'Contents-Pages-2-3.pdf'),(3,1,'Contents-Pages-2-3.pdf'),(97,0,'Troubles-Divider-97.pdf'),(139,0,'Techniques-Divider-139.pdf')]:sources[f]=dict(path=O/'navigation'/name,index=i,oldFolio=145 if f==139 else f,dx=0)
for i in range(4):sources[166+i]=dict(path=O/'index/Vegetable-Guru-Index-166-169.pdf',index=i,oldFolio=170+i,dx=0)
assert sorted(sources)==list(range(1,171))
ledger=json.loads((D/'SOURCE-LEDGER.json').read_text())
for s in ledger:assert sha(R/s['path'])==s['sha256']
readers={};writer=PdfWriter();page_map=[];expected=[];ocgs=[];grouped=set()
def bind_legacy_layers(page,folio):
 # The adopted PDF lists these legacy layers as direct dictionaries, separate
 # from the page properties. Rebind the actual properties to shared indirect
 # objects so the layer panel controls the exact native page content.
 found={}
 def visit(res):
  props=res.get('/Properties',{})
  for key,value in list(props.items()):
   obj=value.get_object()
   if obj.get('/Type')!='/OCG':continue
   name=str(obj['/Name']);name=re.sub(r'^Page \d+ · ','',name)
   if name not in found:
    obj[NameObject('/Name')]=TextStringObject(f'Page {folio} · '+name)
    found[name]=writer._add_object(obj)
   props[NameObject(key)]=found[name]
  for ref in res.get('/XObject',{}).values():
   obj=ref.get_object()
   if obj.get('/Subtype')=='/Form':visit(obj.get('/Resources',{}))
 visit(page['/Resources'])
 return list(found.values())
for f in range(1,171):
 row=sources[f];p=row['path'];readers.setdefault(p,PdfReader(p));doc=readers[p];src=doc.pages[row['index']]
 expected.append(norm(src.extract_text()));box=list(map(float,src.trimbox));assert abs(box[2]-box[0]-W)<.02 and abs(box[3]-box[1]-H)<.02,(f,box)
 page=writer.add_page(src);page.pop('/Annots',None)
 if abs(box[0])+abs(box[1])>1e-6:page.add_transformation(Transformation().translate(-box[0],-box[1]))
 for key in ['/MediaBox','/CropBox','/TrimBox','/BleedBox']:page[NameObject(key)]=RectangleObject([0,0,W,H])
 page.pop('/ArtBox',None)
 if p==base and f in [1,5,7]:ocgs.extend(bind_legacy_layers(page,f))
 if p not in grouped:
  for g in doc.trailer['/Root'].get('/OCProperties',{}).get('/OCGs',[]):
   name=str(g.get_object().get('/Name','Layer'))
   if p==base:continue
   clone=g.clone(writer);target=clone.get_object()
   if p!=base:target[NameObject('/Name')]=TextStringObject(('Pages 2–3'if f==2 else f'Page {f}')+' · '+name)
   ocgs.append(clone)
  grouped.add(p)
 page_map.append(dict(folio=f,source=str(p.relative_to(R)),sourcePage=row['index']+1,originalFolio=row['oldFolio'],trimOriginPt=box[:2],marginTranslationPt=row['dx'],nativeTextSha256=hashlib.sha256(expected[-1].encode()).hexdigest()))
 if f%30==0:print('Assembled',f,'pages',flush=True)
assert len(ocgs)==33,len(ocgs)
a=ArrayObject(ocgs);writer._root_object[NameObject('/OCProperties')]=DictionaryObject({NameObject('/OCGs'):a,NameObject('/D'):DictionaryObject({NameObject('/Order'):a,NameObject('/ON'):a,NameObject('/BaseState'):NameObject('/ON')})})
original=readers[base]
if '/OutputIntents'in original.trailer['/Root']:writer._root_object[NameObject('/OutputIntents')]=original.trailer['/Root']['/OutputIntents'].clone(writer)
writer.page_layout='/TwoPageRight';writer.page_mode='/UseOutlines';writer.set_page_label(0,169,style='/D',start=1)
writer.add_metadata({'/Title':'The Vegetable Guru — refreshed interior — 29 November 2026','/Author':'John Lennon','/Subject':'170-page candidate incorporating approved revisions and new Organic pest control. Appendix page 165 is a draft awaiting author review. Native text and editable opening-page layers retained. Image DPI uplift and colour review remain deferred; not a printer upload.'})
entries=json.loads((R/'docs/publication/troubles-combined-review-2026-11-28/approved/ENTRY-MAP.json').read_text())
groups=json.loads((R/'docs/publication/troubles-combined-review-2026-11-28/approved/SOURCE-MAP.json').read_text())['groups']
def remap(old):
 if old<98:return old
 if old<=144:
  group=next(g for g in groups if old in g['oldFolios'])
  if old==group['oldFolios'][0]:return group['newFolios'][0]
  return min([e['folio']for e in entries if e['originalFolio']==old]or group['newFolios'])
 if old<=166:return old-6
 if old<=169:return old-5
 return old-4
ids={p.indirect_reference.idnum:i+1 for i,p in enumerate(original.pages)};links=[]
for old,p in enumerate(original.pages,1):
 if old in [2,3,97]or 98<=old<=145 or 170<=old<=173:continue
 f=remap(old);dx=sources[f]['dx']
 for a in p.get('/Annots',[]):
  a=a.get_object()
  if a.get('/Subtype')!='/Link':continue
  rect=list(map(float,a['/Rect']));rect=[rect[0]+dx,rect[1],rect[2]+dx,rect[3]];dest=a.get('/Dest')or a.get('/A',{}).get('/D')
  if dest:
   target=remap(ids[dest[0].idnum]);writer.add_annotation(f-1,Link(rect=rect,target_page_index=target-1));links.append(dict(source=f,target=target,rect=rect,kind='retained and remapped'))
  elif a.get('/A',{}).get('/S')=='/URI':
   uri=str(a['/A']['/URI']);writer.add_annotation(f-1,Link(rect=rect,url=uri));links.append(dict(source=f,uri=uri,rect=rect,kind='retained external'))
nav=json.loads((D/'navigation/LINK-ROWS.json').read_text())['rows']
for row in nav:
 f=row['page'];origin=page_map[f-1]['trimOriginPt'];x,y,r,t=row['rect_pdf_points'];rect=[x-origin[0],y-origin[1],r-origin[0],t-origin[1]]
 writer.add_annotation(f-1,Link(rect=rect,target_page_index=row['destination']-1));links.append(dict(source=f,target=row['destination'],rect=rect,kind='contents or divider',label=row['label']))
index=json.loads((D/'index/LINKS.json').read_text());index=index['links']if isinstance(index,dict)else index
for row in index:
 writer.add_annotation(row['source_folio']-1,Link(rect=row['rect'],target_page_index=row['destination_folio']-1))
 links.append(dict(source=row['source_folio'],target=row['destination_folio'],rect=row['rect'],kind='index',entry=row['entry_id']))
toc=json.loads((D/'navigation/CONTENTS.json').read_text());writer.add_outline_item('Title and copyright',0);writer.add_outline_item('Contents',1);bookmarks=2;parent=None
for p in toc['pages']:
 for row in p['entries']:
  label,f=row['label'],row['folio']
  if label in ['Vegetable Guides','Vegetable Troubles','Growing Techniques']:parent=writer.add_outline_item(label,f-1)
  elif label in ['Introduction','Index','Appendix']:writer.add_outline_item(label,f-1);parent=None
  else:writer.add_outline_item(label,f-1,parent=parent)
  bookmarks+=1
out=O/'Vegetable-Guru-Interior-Refresh-2026-11-29.pdf';writer.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);writer.write(out)
final=PdfReader(out);assert len(final.pages)==170
for i,p in enumerate(final.pages):
 assert abs(float(p.mediabox.width)-W)<.001 and abs(float(p.mediabox.height)-H)<.001
 assert norm(p.extract_text())==expected[i],(i+1,'Native text differs from component')
for f in [4,6,96,170]:assert not expected[f-1]
assert len(final.trailer['/Root']['/OCProperties']['/OCGs'])==33
ids={p.indirect_reference.idnum:i+1 for i,p in enumerate(final.pages)};actual=[]
for f,p in enumerate(final.pages,1):
 for a in p.get('/Annots',[]):
  a=a.get_object();dest=a.get('/Dest')or a.get('/A',{}).get('/D')
  if dest:assert 1<=ids[dest[0].idnum]<=170;actual.append((f,ids[dest[0].idnum]))
assert len(actual)==sum('target'in l for l in links)
assert actual==[(l['source'],l['target'])for f in range(1,171)for l in links if l['source']==f and'target'in l]
for path,digest in protected_hashes.items():assert sha(R/path)==digest
for s in ledger:assert sha(R/s['path'])==s['sha256']
save(D/'PAGE-MAP.json',page_map);save(D/'NAVIGATION.json',dict(links=links,count=len(links),bookmarks=bookmarks))
report=dict(date='2026-11-29',status='candidate assembled; visual verification follows; appendix draft',pdf=str(out.relative_to(R)),pages=170,sha256=sha(out),bytes=out.stat().st_size,trimMM=[185,240],nativeTextMatchesComponentPages=170,independentLayerGroups=33,links=len(links),bookmarks=bookmarks,blankFolios=[4,6,96,170],approvedNewPage=161,appendixDraftPage=165,protectedHashesUnchanged=protected_hashes,sourceHashes=[dict(path=str(p.relative_to(R)),sha256=sha(p))for p in readers],imageUpscalingPerformed=False,colourAdjustmentPerformed=False,supplierUploadPerformed=False,officialEditionChanged=False)
save(D/'ASSEMBLY-CHECKS.json',report);print(json.dumps(report,indent=2),flush=True)
