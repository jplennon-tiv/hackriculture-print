"""Validate every selected source page, bound layer and embedded font; render all170."""
from pathlib import Path
from collections import Counter
import hashlib,importlib.util,json,logging,re,unicodedata
import pdfplumber,pypdfium2 as pdfium
from pypdf import PdfReader,overwrite_configuration
from pypdf.generic import ContentStream,IndirectObject
from PIL import Image,ImageDraw
overwrite_configuration(zlib_maximum_output_length=160*1024*1024,image_maximum_buffer_size=160*1024*1024)
logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent;R=D.parents[2];O=R/'output/pdf/interior-refresh-2026-11-30';renders=O/'renders';renders.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
norm=lambda s:re.sub(r'\s+','',unicodedata.normalize('NFKC',s or'')).lower()
source=O/'Vegetable-Guru-Interior-Refresh-2026-11-30.pdf';pdf=PdfReader(source);maps=json.loads((D/'PAGE-MAP.json').read_text());readers={};cache={}
spec=importlib.util.spec_from_file_location('image_tools',R/'docs/publication/artwork-proposals/2026-11-25-complete-interior-trial-01/review_images.py');imtools=importlib.util.module_from_spec(spec);spec.loader.exec_module(imtools)
def images(page):
 return Counter((int(obj['/Width']),int(obj['/Height']),str(obj.get('/Filter')),hashlib.sha256(obj._data).hexdigest())for _,obj in imtools.image_objects(page['/Resources']))
imagechecks=[];fontchecks=[]
def walk(obj):
 res=obj.get('/Resources',{});yield obj,res
 for ref in res.get('/XObject',{}).values():
  child=ref.get_object()
  if child.get('/Subtype')=='/Form':yield from walk(child)
root_groups=pdf.trailer['/Root']['/OCProperties']['/OCGs'];assert all(isinstance(g,IndirectObject)for g in root_groups)
root_ids={g.idnum for g in root_groups};bound_ids=set();layerpages={}
for row,page in zip(maps,pdf.pages):
 path=R/row['source'];
 if path not in readers:readers[path]=PdfReader(path)
 src=readers[path].pages[row['sourcePage']-1]
 assert images(src)==images(page),(row['folio'],'image stream mismatch')
 imagechecks.append(dict(folio=row['folio'],nativeImageStreamsMatchSelectedComponent=True,images=sum(images(page).values())))
 for obj,res in walk(page):
  for prop in res.get('/Properties',{}).values():
   if prop.get_object().get('/Type')=='/OCG':
    assert isinstance(prop,IndirectObject)and prop.idnum in root_ids,(row['folio'],'unbound layer')
    bound_ids.add(prop.idnum);layerpages.setdefault(prop.idnum,set()).add(row['folio'])
  stream=obj.get_contents()if hasattr(obj,'get_contents')else ContentStream(obj,pdf)
  if stream is None:continue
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
   standard_unused=sub=='/Type1'and str(f.get('/BaseFont'))in ['/Helvetica','/Times-Roman','/Courier']and str(fontkey)not in used
   assert embedded or standard_unused,(row['folio'],sub,f.get('/BaseFont'))
   fontchecks.append(dict(firstFolio=row['folio'],subtype=sub,name=str(f.get('/BaseFont','native Type3')),embedded=embedded,unusedStandardResource=standard_unused))
assert bound_ids==root_ids,('orphan layer controls',root_ids-bound_ids)
texts=[];bounds=[]
with pdfplumber.open(source)as d:
 for f,p in enumerate(d.pages,1):
  text=p.extract_text()or'';texts.append(text)
  assert 'TRIAL'not in text,(f,'trial footer remained')
  if 98<=f<=138:assert 'Page 'in text and 'of'in text
  if 8<=f<=95 or 140<=f<=169:
   feet=[c for c in p.chars if c['top']>645 and c['x0']>450]
   assert str(f)in ''.join(c['text']for c in feet),(f,'printed folio')
  if f in [2,3,7,142,143,164,165,166,167,168,169]:
   assert all(c['x0']>=0 and c['x1']<=p.width+.2 and c['top']>=0 and c['bottom']<=p.height+.2 for c in p.chars),(f,'text outside trim')
   bounds.append(dict(folio=f,nativeTextInsideTrim=True))
 assert sum(t.count('IDENTIFICATION')for t in texts[97:138])==218
 assert sum(t.count('FIX')for t in texts[97:138])==215
 assert 'Celery Heart Rot'not in '\n'.join(texts[97:138])and 'Lettuce Root Maggot'not in '\n'.join(texts[97:138])
 assert 'Organicpestcontrol'.lower()in norm(texts[160])and 'Appendix'.lower()in norm(texts[164])
 assert all(not texts[f-1].strip()for f in [4,6,96,170])
for phrase,f in [('Clear perennial weeds first.',13),('as a cabbage substitute',29),("Unlike celery",38),('dormant in the winter months',64),('best roots; ideally',70),('Culprits can include Deer, Badgers and Rats',89),('62–63',164),('68–69',164)]:
 assert norm(phrase)in norm(texts[f-1]),(f,phrase)
assert norm('56–57')not in norm(texts[163])and norm('60–61')not in norm(texts[163])
order=json.loads((D/'GUIDE-ORDER.json').read_text());assert len(order)==44
for group in order:
 assert group['oldFolios'][0]%2==group['newFolios'][0]%2==0
assert [f for g in order for f in g['newFolios']]==list(range(8,96))
assert all(g['oldFolios']==g['newFolios']for g in order)
pm=json.loads((D/'palette/PAGE-MAP.json').read_text());pm=pm['pages']if isinstance(pm,dict)else pm
remap={old:new for g in order for old,new in zip(g['oldFolios'],g['newFolios'])}
for row in pm:
 f=remap.get(row['baselineFolio'],row['baselineFolio'])
 assert norm(row['category'])in norm(texts[f-1]),(f,'group header',row['category'])
checks=dict(status='passed',pdf=str(source.relative_to(R)),sha256=sha(source),pages=170,imagePages=imagechecks,fontResources=fontchecks,conditionEntries=218,fixParagraphs=215,approvedGuideCopyVerified=True,guidePairsAZ=44,guideParityPreserved=True,updatedGreenhouseRefs=[62,63,68,69],layerControls=[dict(name=str(g.get_object()['/Name']),folios=sorted(layerpages[g.idnum]))for g in root_groups],bounds=bounds)
# Audit every page for source-note remnants in the tiny-note band.
with pdfplumber.open(source)as audit:
 for f,p in enumerate(audit.pages,1):
  bottom=''.join(c['text']for c in p.chars if 628<c['top']<640 and c['size']<7.2)
  assert not re.search(r'Sources:|Growing needs:|John:|Full sources:',bottom),(f,bottom)
checks['sourceNotesRemoved']=22
save(D/'RESOURCE-CHECKS.json',checks)
doc=pdfium.PdfDocument(source)
def render(f,scale=1):
 page=doc[f-1];bm=page.render(scale=scale);im=bm.to_pil().convert('RGB').copy();bm.close();page.close();return im
for start in range(1,171,15):
 sheet=Image.new('RGB',(1500,1245),'#dedede');draw=ImageDraw.Draw(sheet)
 for k,f in enumerate(range(start,min(start+15,171))):
  im=render(f,.65);im.thumbnail((290,384));x=k%5*300+5;y=k//5*415;sheet.paste(im,(x,y+24));draw.text((x,y+6),f'Page {f}',fill='black')
 sheet.save(renders/f'contact-{start:03d}-{min(start+14,170):03d}.jpg',quality=88)
 print('Rendered through',min(start+14,170),flush=True)
for f in [2,3,7,8,20,26,38,54,60,61,84,85,86,87,88,89,90,91,92,93,94,95,98,104,112,113,118,119,124,126,131,132,137,138,142,143,164,165,166,167,168,169]:render(f,1.45).save(renders/f'folio-{f:03d}.jpg',quality=90)
for left in [2,8,20,26,38,54,60,84,86,88,90,92,94,98,104,112,118,124,130,136,142,164,166,168]:
 a=render(left,1.05);b=render(left+1,1.05);spread=Image.new('RGB',(a.width+b.width,a.height),'white');spread.paste(a,(0,0));spread.paste(b,(a.width,0));spread.save(renders/f'spread-{left}-{left+1}.jpg',quality=90)
print('All native resources checked; all170 pages rendered.',flush=True)
