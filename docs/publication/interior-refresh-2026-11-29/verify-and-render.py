"""Check complete candidate resources and create native-text browsing companion."""
from pathlib import Path
from collections import Counter
import hashlib,importlib.util,io,json,logging,re
import pdfplumber,pypdfium2 as pdfium
from pypdf import PdfReader,PdfWriter,overwrite_configuration
from pypdf.generic import EncodedStreamObject,NameObject,NumberObject,ArrayObject,ContentStream,IndirectObject
from PIL import Image,ImageDraw
overwrite_configuration(zlib_maximum_output_length=160*1024*1024,image_maximum_buffer_size=160*1024*1024)
logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent;R=D.parents[2];O=R/'output/pdf/interior-refresh-2026-11-29';renders=D/'renders';renders.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
source=O/'Vegetable-Guru-Interior-Refresh-2026-11-29.pdf';pdf=PdfReader(source);maps=json.loads((D/'PAGE-MAP.json').read_text());readers={};cache={}
spec=importlib.util.spec_from_file_location('image_tools',R/'docs/publication/artwork-proposals/2026-11-25-complete-interior-trial-01/review_images.py');imtools=importlib.util.module_from_spec(spec);spec.loader.exec_module(imtools)
def images(page):
 return Counter((int(obj['/Width']),int(obj['/Height']),str(obj.get('/Filter')),sha_bytes(obj._data))for _,obj in imtools.image_objects(page['/Resources']))
sha_bytes=lambda b:hashlib.sha256(b).hexdigest()
imagechecks=[];fontchecks=[]
def walk(obj):
 res=obj.get('/Resources',{});yield obj,res
 for ref in res.get('/XObject',{}).values():
  child=ref.get_object()
  if child.get('/Subtype')=='/Form':yield from walk(child)
root_groups=pdf.trailer['/Root']['/OCProperties']['/OCGs'];assert all(isinstance(g,IndirectObject)for g in root_groups)
root_ids={g.idnum for g in root_groups};bound_ids=set()
for row,page in zip(maps,pdf.pages):
 path=R/row['source'];readers.setdefault(path,PdfReader(path));src=readers[path].pages[row['sourcePage']-1]
 assert images(src)==images(page),(row['folio'],'image stream mismatch')
 imagechecks.append(dict(folio=row['folio'],nativeImageStreamsUnchanged=True,images=sum(images(page).values())))
 for obj,res in walk(page):
  for prop in res.get('/Properties',{}).values():
   if prop.get_object().get('/Type')=='/OCG':
    assert isinstance(prop,IndirectObject)and prop.idnum in root_ids,(row['folio'],'unbound layer')
    bound_ids.add(prop.idnum)
  stream=obj.get_contents()if hasattr(obj,'get_contents')else ContentStream(obj,pdf)
  current=None;used=set()
  for args,op in stream.operations:
   if op==b'Tf':current=str(args[0])
   elif op in [b'Tj',b'TJ',b"'",b'"']:used.add(current)
  for fontkey,ref in res.get('/Font',{}).items():
   f=ref.get_object();key=(id(ref.pdf),ref.idnum)if hasattr(ref,'idnum')else id(f)
   if key in cache:continue
   cache[key]=1;sub=f.get('/Subtype');desc=f.get('/FontDescriptor')
   if sub=='/Type0':desc=f['/DescendantFonts'][0].get_object().get('/FontDescriptor')
   embedded=bool(sub=='/Type3'and f.get('/CharProcs'))or bool(desc and any(k in desc.get_object()for k in ['/FontFile','/FontFile2','/FontFile3']))
   # ReportLab includes an unused standard Helvetica resource on exact source
   # pages; no displayed text relies on that optional resource.
   standard_unused=sub=='/Type1'and str(f.get('/BaseFont'))in ['/Helvetica','/Times-Roman','/Courier']and str(fontkey)not in used
   assert embedded or standard_unused,(row['folio'],sub,f.get('/BaseFont'))
   fontchecks.append(dict(firstFolio=row['folio'],subtype=sub,name=str(f.get('/BaseFont','native Type3')),embedded=embedded,unusedStandardResource=standard_unused))
assert bound_ids==root_ids,('orphan layer controls',root_ids-bound_ids)
texts=[]
with pdfplumber.open(source)as d:
 for f,p in enumerate(d.pages,1):
  text=p.extract_text()or'';texts.append(text)
  assert 'TRIAL'not in text,(f,'trial footer remained')
  if 98<=f<=138:assert 'Page 'in text and 'of'in text
 assert sum(t.count('IDENTIFICATION')for t in texts[97:138])==218
 assert sum(t.count('FIX')for t in texts[97:138])==215
 assert 'Celery Heart Rot'not in '\n'.join(texts[97:138])and 'Lettuce Root Maggot'not in '\n'.join(texts[97:138])
 assert 'Organicpestcontrol'in re.sub(r'\s+','',texts[160])and 'Appendix'in re.sub(r'\s+','',texts[164])
 assert all(not texts[f-1].strip()for f in [4,6,96,170])
for phrase,f in [('Clear perennial weeds first.',13),('as a cabbage substitute',29),("Unlike celery",38),('dormant in the winter months',64),('best roots; ideally',70),('Culprits can include Deer, Badgers and Rats',89)]:
 assert re.sub(r'\s+','',phrase)in re.sub(r'\s+','',texts[f-1]),(f,phrase)
save(D/'RESOURCE-CHECKS.json',dict(pdf= str(source.relative_to(R)),imagePages=imagechecks,fontResources=fontchecks,conditionEntries=218,fixParagraphs=215,approvedGuideCopyVerified=True))
doc=pdfium.PdfDocument(source)
def render(f,scale=1):
 page=doc[f-1];bm=page.render(scale=scale);im=bm.to_pil().convert('RGB').copy();bm.close();page.close();return im
for start in range(1,171,15):
 sheet=Image.new('RGB',(1500,1245),'#dedede');draw=ImageDraw.Draw(sheet)
 for k,f in enumerate(range(start,min(start+15,171))):
  im=render(f,.65);im.thumbnail((290,384));x=k%5*300+5;y=k//5*415;sheet.paste(im,(x,y+24));draw.text((x,y+6),f'Page {f}',fill='black')
 sheet.save(renders/f'contact-{start:03d}-{min(start+14,170):03d}.jpg',quality=88)
 print('Rendered through',min(start+14,170),flush=True)
for f in [2,3,13,29,38,64,70,89,97,139,141,160,161,162,163,164,165,166,167,168,169]:render(f,1.45).save(renders/f'folio-{f:03d}.jpg',quality=90)
for left in [2,138,140,160,162,164,166,168]:
 a=render(left,1.05);b=render(left+1,1.05);spread=Image.new('RGB',(a.width+b.width,a.height),'white');spread.paste(a,(0,0));spread.paste(b,(a.width,0));spread.save(renders/f'spread-{left}-{left+1}.jpg',quality=90)
import runpy
runpy.run_path(str(D/'build-browsing.py'),run_name='__main__')
