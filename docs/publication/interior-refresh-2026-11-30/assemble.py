"""Build the source-quality 170-page refresh; preserve previous editions.

Run after palette, navigation, source-note removal and index components.
All displayed text, original photography and optional-content layers stay native.
"""
from pathlib import Path
import hashlib,json,re,unicodedata
from pypdf import PdfReader,PdfWriter,Transformation,overwrite_configuration
from pypdf.generic import NameObject,TextStringObject,DictionaryObject,ArrayObject,RectangleObject
from pypdf.annotations import Link
overwrite_configuration(zlib_maximum_output_length=160*1024*1024,image_maximum_buffer_size=160*1024*1024)
D=Path(__file__).resolve().parent;R=D.parents[2];O=R/'output/pdf/interior-refresh-2026-11-30';W=185*72/25.4;H=240*72/25.4
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
norm=lambda s:' '.join(unicodedata.normalize('NFKC',s or'').split())
base=R/'output/pdf/interior-refresh-2026-11-29/Vegetable-Guru-Interior-Refresh-2026-11-29.pdf';assert sha(base)=='b7406140e4ad2e4032704c6a42186c5f96f105bb8a12fdbf7cf46c1e88d3bd8d'
protected={
 str(base.relative_to(R)):'b7406140e4ad2e4032704c6a42186c5f96f105bb8a12fdbf7cf46c1e88d3bd8d',
 'output/pdf/current/Vegetable-Guru-Interior.pdf':'99f0f0e9e2416d24fc1208089f6f044314e7929e0fadf640be0a248e9bc1f7d8',
 'output/pdf/bookvault-quality-restored-2026-11-23/Vegetable-Guru-Interior-Original-Margins.pdf':'3a71d0011d7d12f29a13ce35f94f0068b5e3cc798d24a68a5a4d6cf07903fb59',
 'output/pdf/bookvault-second-proof-2026-11-22/cover/Vegetable-Guru-Second-Proof-Cover-CMYK.pdf':'a37c9d4216c14643bd7bb46c9fd066bf12fe400a6301365e01b997a8e0821a8e'}
for p,h in protected.items():assert sha(R/p)==h,p
def remap(f):return f
sources={f:dict(path=base,index=f-1,oldFolio=f,status='retained approved content')for f in range(1,171)}
pm=json.loads((D/'palette/PAGE-MAP.json').read_text())
for row in pm:
 f=row['baselineFolio'];sources[f]=dict(path=O/'palette/Vegetable-Guru-Colour-Components.pdf',index=row['componentIndex'],oldFolio=f,status='approved category and page colours; body and artwork preserved')
sources[68]=dict(path=O/'Oriental-Leaves-Rotation-Note.pdf',index=0,oldFolio=68,status='approved category with shungiku rotation exception')
for f,i,name in [(2,0,'Contents-Pages-2-3.pdf'),(3,1,'Contents-Pages-2-3.pdf'),(7,0,'Guides-Divider-7.pdf')]:sources[f]=dict(path=O/'navigation'/name,index=i,oldFolio=f,status='restored A–Z navigation')
removal=json.loads((D/'source-notes/REMOVAL.json').read_text());assert removal['status']=='passed'
for row in removal['rows']:
 f=row['folio'];sources[f]=dict(path=Path(removal['pdf']),index=row['componentIndex'],oldFolio=f,status='source note removed; approved revised component'if f in [142,143,165]else 'source note removed; all other content retained')
for i in range(4):sources[166+i]=dict(path=O/'index/Vegetable-Guru-Index-166-169.pdf',index=i,oldFolio=166+i,status='updated index and navigation')
assert sorted(sources)==list(range(1,171))
palette_check=json.loads((D/'palette/PRESERVATION-CHECKS.json').read_text());assert palette_check['passed'] and palette_check['pages']==129
assert sha(O/'palette/Vegetable-Guru-Colour-Components.pdf')==palette_check['componentSHA256']
assert sha(Path(removal['pdf']))==removal['sha256']
for row in json.loads((D/'navigation/MANIFEST.json').read_text())['components']:assert sha(R/row['output'])==row['sha256']
readers={p:PdfReader(p)for p in {r['path']for r in sources.values()}};hashes={str(p.relative_to(R)):sha(p)for p in readers}
writer=PdfWriter();page_map=[];expected=[];ocgs=[];layer_ids=set()
def register_actual_layers(page,folio):
 # Register only OCGs actually referenced by retained page resources. This
 # naturally excludes superseded baseline navigation groups and keeps shared
 # contents groups shared. No direct dictionary lookalikes or orphan controls.
 def visit(res):
  for key,ref in list(res.get('/Properties',{}).items()):
   obj=ref.get_object()
   if obj.get('/Type')!='/OCG':continue
   if not hasattr(ref,'idnum'):
    ref=writer._add_object(obj);res['/Properties'][NameObject(key)]=ref
   if ref.idnum not in layer_ids:
    name=str(obj.get('/Name','Layer'));name=re.sub(r'^(?:Pages? [0-9–-]+) · ','',name)
    label='Pages 2–3'if folio in [2,3]else f'Page {folio}'
    obj[NameObject('/Name')]=TextStringObject(label+' · '+name)
    ocgs.append(ref);layer_ids.add(ref.idnum)
  for ref in res.get('/XObject',{}).values():
   obj=ref.get_object()
   if obj.get('/Subtype')=='/Form':visit(obj.get('/Resources',{}))
 visit(page.get('/Resources',{}))
for f in range(1,171):
 row=sources[f];p=row['path'];src=readers[p].pages[row['index']]
 expected.append(norm(src.extract_text()));box=list(map(float,src.trimbox));assert abs(box[2]-box[0]-W)<.02 and abs(box[3]-box[1]-H)<.02,(f,box)
 page=writer.add_page(src);page.pop('/Annots',None)
 if abs(box[0])+abs(box[1])>1e-6:page.add_transformation(Transformation().translate(-box[0],-box[1]))
 for key in ['/MediaBox','/CropBox','/TrimBox','/BleedBox']:page[NameObject(key)]=RectangleObject([0,0,W,H])
 page.pop('/ArtBox',None);register_actual_layers(page,f)
 page_map.append(dict(folio=f,source=str(p.relative_to(R)),sourcePage=row['index']+1,baselineFolio=row['oldFolio'],status=row['status'],trimOriginPt=box[:2],nativeTextSha256=hashlib.sha256(expected[-1].encode()).hexdigest()))
 if f%30==0:print('Assembled',f,'pages',flush=True)
assert len(ocgs)==33,len(ocgs)
a=ArrayObject(ocgs);writer._root_object[NameObject('/OCProperties')]=DictionaryObject({NameObject('/OCGs'):a,NameObject('/D'):DictionaryObject({NameObject('/Order'):a,NameObject('/ON'):a,NameObject('/BaseState'):NameObject('/ON')})})
original=readers[base]
if '/OutputIntents'in original.trailer['/Root']:writer._root_object[NameObject('/OutputIntents')]=original.trailer['/Root']['/OutputIntents'].clone(writer)
writer.page_layout='/TwoPageRight';writer.page_mode='/UseOutlines';writer.set_page_label(0,169,style='/D',start=1)
writer.add_metadata({'/Title':'The Vegetable Guru — complete interior refresh — 30 November 2026','/Author':'John Lennon','/Subject':'170-page review: A–Z guides; approved category backgrounds; restored Rotation pages; single-page Appendix; printed source notes removed. Native text, images and editable layers retained. Image DPI and print brightness work remain deferred.'})
ids={p.indirect_reference.idnum:i+1 for i,p in enumerate(original.pages)};links=[]
for old,p in enumerate(original.pages,1):
 if old in [2,3,7,142,143,165]or old>=166:continue
 f=remap(old)
 for a in p.get('/Annots',[]):
  a=a.get_object()
  if a.get('/Subtype')!='/Link':continue
  rect=list(map(float,a['/Rect']));dest=a.get('/Dest')or a.get('/A',{}).get('/D')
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
# New explanatory components can provide an optional exact link map with final
# folios. No guessed destinations are synthesized from incidental numerals.
extra=D/'EXPLANATION-LINKS.json'
if extra.exists():
 rows=json.loads(extra.read_text());rows=rows['links']if isinstance(rows,dict)else rows
 for row in rows:
  writer.add_annotation(row['source_folio']-1,Link(rect=row['rect'],target_page_index=row['destination_folio']-1));links.append(dict(source=row['source_folio'],target=row['destination_folio'],rect=row['rect'],kind='explanation'))
toc=json.loads((D/'navigation/CONTENTS.json').read_text());writer.add_outline_item('Title and copyright',0);writer.add_outline_item('Contents',1);bookmarks=2;parent=None;subparent=None
for p in toc['pages']:
 for row in p['entries']:
  label,f=row['label'],row['folio']
  if label in ['Vegetable Guides','Vegetable Troubles','Growing Techniques']:parent=writer.add_outline_item(label,f-1);subparent=None
  elif label=='Appendix':appendix_parent=writer.add_outline_item(label,f-1);parent=None;subparent=None
  elif label in ['Introduction','Index']:writer.add_outline_item(label,f-1);parent=None;subparent=None
  elif row.get('kind')=='subsection':subparent=writer.add_outline_item(label,f-1,parent=parent)
  else:writer.add_outline_item(label,f-1,parent=subparent or parent)
  bookmarks+=1
out=O/'Vegetable-Guru-Interior-Refresh-2026-11-30.pdf';writer.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);writer.write(out)
final=PdfReader(out);assert len(final.pages)==170
for i,p in enumerate(final.pages):
 assert abs(float(p.mediabox.width)-W)<.001 and abs(float(p.mediabox.height)-H)<.001
 assert norm(p.extract_text())==expected[i],(i+1,'Native text differs from selected component')
for f in [4,6,96,170]:assert not expected[f-1]
assert len(final.trailer['/Root']['/OCProperties']['/OCGs'])==33
ids={p.indirect_reference.idnum:i+1 for i,p in enumerate(final.pages)};actual=[]
for f,p in enumerate(final.pages,1):
 for a in p.get('/Annots',[]):
  a=a.get_object();dest=a.get('/Dest')or a.get('/A',{}).get('/D')
  if dest:assert 1<=ids[dest[0].idnum]<=170;actual.append((f,ids[dest[0].idnum]))
assert actual==[(l['source'],l['target'])for f in range(1,171)for l in links if l['source']==f and'target'in l]
for p,h in {**protected,**hashes}.items():assert sha(R/p)==h,p
save(D/'PAGE-MAP.json',page_map);save(D/'NAVIGATION.json',dict(links=links,count=len(links),bookmarks=bookmarks))
ledger=[dict(path=p,sha256=h,pages=len(readers[R/p].pages))for p,h in hashes.items()];save(D/'SOURCE-LEDGER.json',ledger)
report=dict(date='2026-11-30',status='assembled; visual checks follow',pdf=str(out.relative_to(R)),pages=170,sha256=sha(out),bytes=out.stat().st_size,trimMM=[185,240],nativeTextMatchesComponentPages=170,independentLayerGroups=33,links=len(links),bookmarks=bookmarks,blankFolios=[4,6,96,170],guidesAZ=[8,95],organicPestControl=161,rotation=[142,143],appendix=[165],index=[166,169],sourceNotesRemovedFolios=[r['folio']for r in removal['rows']],protectedHashesUnchanged=protected,imageUpscalingPerformed=False,photographColourAdjustmentPerformed=False,categoryPaletteRevised=True,supplierUploadPerformed=False,officialEditionChanged=False)
save(D/'ASSEMBLY-CHECKS.json',report);print(json.dumps(report,indent=2),flush=True)
