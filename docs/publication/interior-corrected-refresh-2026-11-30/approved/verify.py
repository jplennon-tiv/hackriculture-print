"""Verify assembly against accepted pages, including visual identity and navigation."""
from pathlib import Path
import json,hashlib,gc,collections
import numpy as np
from PIL import Image,ImageDraw
import pypdfium2 as pdfium
from pypdf import PdfReader,overwrite_configuration
from pypdf.generic import ContentStream,IndirectObject
overwrite_configuration(zlib_maximum_output_length=160*1024*1024,image_maximum_buffer_size=160*1024*1024)
D=Path(__file__).resolve().parent;R=D.parents[2];O=R/'output/pdf/interior-corrected-refresh-2026-11-30';V=O/'renders';V.mkdir(exist_ok=True)
source=R/'output/pdf/interior-refresh-2026-11-30/Vegetable-Guru-Interior-Refresh-2026-11-30.pdf'
target=O/'Vegetable-Guru-Interior-Corrected-2026-11-30.pdf'
base=PdfReader(source);book=PdfReader(target);assert len(book.pages)==len(base.pages)==170
rows=json.loads((D/'PAGE-MAP.json').read_text())
def links(pdf):
 ids={p.indirect_reference.idnum:f for f,p in enumerate(pdf.pages,1)};out=[]
 for f,p in enumerate(pdf.pages,1):
  for a in p.get('/Annots',[]):
   a=a.get_object();dest=a.get('/Dest') or a.get('/A',{}).get('/D')
   row={'source':f,'rect':list(map(float,a['/Rect'])),'subtype':str(a.get('/Subtype'))}
   if dest:row.update(target=ids[dest[0].idnum],fit=[str(x) for x in dest[1:]])
   else:row['action']={str(k):str(v) for k,v in a.get('/A',{}).items()}
   out.append(row)
 return out
def outlines(pdf,items=None):
 return [outlines(pdf,x) if isinstance(x,list) else [x.title,pdf.get_destination_page_number(x)+1] for x in (pdf.outline if items is None else items)]
assert links(base)==links(book),'Navigation changed'
assert outlines(base)==outlines(book),'Bookmarks changed'
assert base.page_labels==book.page_labels
ocg=book.trailer['/Root']['/OCProperties']['/OCGs'];root_ids={g.idnum for g in ocg};bound=set()
assert [str(g.get_object()['/Name']) for g in ocg]==[str(g.get_object()['/Name']) for g in base.trailer['/Root']['/OCProperties']['/OCGs']]
assert len(ocg)==33
def walk(obj,pdf):
 yield obj
 res=obj.get('/Resources',{});cs=obj.get_contents() if hasattr(obj,'get_contents') else ContentStream(obj,pdf)
 if cs is not None:
  for name in {a[0] for a,op in cs.operations if op==b'Do'}:
   child=res['/XObject'][name].get_object()
   if child.get('/Subtype')=='/Form':yield from walk(child,pdf)
def art(page,pdf):
 found=set()
 for obj in walk(page,pdf):
  res=obj.get('/Resources',{});cs=obj.get_contents() if hasattr(obj,'get_contents') else ContentStream(obj,pdf)
  if cs is not None:
   for name in {a[0] for a,op in cs.operations if op==b'Do'}:
    im=res['/XObject'][name].get_object()
    if im.get('/Subtype')=='/Image':
     mask=im.get('/SMask');found.add((int(im['/Width']),int(im['/Height']),hashlib.sha256(im._data).hexdigest(),hashlib.sha256(mask.get_object()._data).hexdigest() if mask else None))
 return found
def render(doc,index):
 p=doc[index];b=p.render(scale=1.25);im=b.to_pil().convert('RGB').copy();b.close();p.close();return im
native=pdfium.PdfDocument(target);prior=pdfium.PdfDocument(source);checks=[];font_seen=set();font_count=0
for row,p in zip(rows,book.pages):
 f=row['folio'];changed=row['sourcePage']==1 and f not in [1]
 # Only the accepted correction paths have one-page sources.
 corrected='interior-rendering-sweep' in row['source']
 ref=PdfReader(R/row['source']) if corrected else base;sp=ref.pages[row['sourcePage']-1]
 assert p.extract_text()==sp.extract_text(),(f,'native text')
 assert p.get_contents().get_data()==sp.get_contents().get_data(),(f,'content stream')
 for box in ['mediabox','cropbox','trimbox','bleedbox']:assert list(getattr(p,box))==list(getattr(sp,box)),(f,box)
 assert art(p,book)==art(sp,ref),(f,'active image/mask samples')
 for obj in walk(p,book):
  res=obj.get('/Resources',{})
  for prop in res.get('/Properties',{}).values():
   if prop.get_object().get('/Type')=='/OCG':assert isinstance(prop,IndirectObject) and prop.idnum in root_ids;bound.add(prop.idnum)
  for key,r in res.get('/Font',{}).items():
   font=r.get_object();ident=r.idnum if hasattr(r,'idnum') else id(font)
   if ident in font_seen:continue
   font_seen.add(ident);desc=font.get('/FontDescriptor')
   if font.get('/Subtype')=='/Type0':desc=font['/DescendantFonts'][0].get_object().get('/FontDescriptor')
   embedded=bool(font.get('/Subtype')=='/Type3' and font.get('/CharProcs')) or bool(desc and any(k in desc.get_object() for k in ['/FontFile','/FontFile2','/FontFile3']))
   if not embedded:
    cs=obj.get_contents() if hasattr(obj,'get_contents') else ContentStream(obj,book)
    used=set();cur=None
    for a,op in cs.operations if cs is not None else []:
     if op==b'Tf':cur=a[0]
     elif op in [b'Tj',b'TJ',b"'",b'"']:used.add(cur)
    assert key not in used,(f,'unembedded used font',key)
   else:font_count+=1
 actual=render(native,f-1)
 if corrected:
  rd=pdfium.PdfDocument(R/row['source']);expected=render(rd,0);rd.close()
 else:expected=render(prior,f-1)
 assert np.array_equal(np.asarray(actual),np.asarray(expected)),(f,'rendered pixels differ')
 actual.save(V/f'folio-{f:03d}.jpg',quality=90,subsampling=0)
 checks.append({'folio':f,'nativeTextAndContentExact':True,'activeArtAndMasksExact':True,'renderedPixelsIdenticalToSelectedSource':True})
 if f%20==0:print('Verified and rendered',f,'of 170',flush=True);gc.collect()
assert bound==root_ids
for start in range(1,171,15):
 sheet=Image.new('RGB',(1500,1245),'#dedede');draw=ImageDraw.Draw(sheet)
 for k,f in enumerate(range(start,min(start+15,171))):
  im=Image.open(V/f'folio-{f:03d}.jpg');im.thumbnail((290,384));x=k%5*300+5;y=k//5*415;sheet.paste(im,(x,y+24));draw.text((x,y+6),f'Page {f}',fill='black')
 sheet.save(V/f'contact-{start:03d}-{min(start+14,170):03d}.jpg',quality=92)
def outline_count(a):return sum(outline_count(v) if isinstance(v,list) and v and isinstance(v[0],list) else 1 for v in a)
record={'status':'Passed','pages':170,'correctedPages':129,'unchangedPages':41,'links':len(links(book)),'bookmarksUnchanged':True,'layerGroups':33,'allLayersBound':True,'embeddedFontResources':font_count,'pageLabelsAndBoxesExact':True,'all170PagesPixelIdenticalToSelectedSources':True,'pagesChecked':checks}
(D/'CHECKS.json').write_text(json.dumps(record,indent=2)+'\n')
print('All 170 pages verified; links, bookmarks, native fonts, original art and 33 layer groups retained.',flush=True)
