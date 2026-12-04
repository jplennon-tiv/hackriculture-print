from pathlib import Path
import json,hashlib,importlib.util,sys,re
from pypdf import PdfReader,PdfWriter,overwrite_configuration
from pypdf.generic import NameObject,DictionaryObject,NumberObject
import pdfplumber
R=Path(__file__).resolve().parents[3]
O=R/'output/pdf/final-review-2026-12-04';O.mkdir(parents=True,exist_ok=True)
T=R/'tmp/pdfs/final-review-2026-12-04'
overwrite_configuration(zlib_maximum_output_length=180*1024*1024,image_maximum_buffer_size=180*1024*1024)
spec=importlib.util.spec_from_file_location('native',R/'scripts/interior-six-fixes.py');native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
u=native.u
sha=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
BASE=R/'output/pdf/interior-corrected-refresh-2026-11-30/Vegetable-Guru-Interior-Corrected-2026-11-30.pdf'
def source_map():
 sources={f:{'path':str(BASE.relative_to(R)),'page':f} for f in range(1,171)}
 paths={
 1:'title-upscayl-trial-2026-12-04/Vegetable-Guru-Title-Upscayl-2x-Trial.pdf',
 2:'remaining-upscayl-2026-12-04/components/Vegetable-Guru-Contents-2-Upscayl.pdf',
 3:'remaining-upscayl-2026-12-04/components/Vegetable-Guru-Contents-3-Upscayl.pdf',
 5:'introduction-respectable-2026-12-04/Vegetable-Guru-Introduction-Respectable-Gardening.pdf',
 7:'opener-soft-focus-correction-2026-12-04/components/Vegetable-Guru-Vegetable-Guides-7-Soft-Focus-Corrected.pdf',
 92:'outdoor-tomato-variety-2026-12-01/approved/Vegetable-Guru-Outdoor-Tomatoes-Page-92.pdf',
 97:'opener-soft-focus-correction-2026-12-04/components/Vegetable-Guru-Vegetable-Troubles-97-Soft-Focus-Corrected.pdf',
 139:'remaining-upscayl-2026-12-04/components/Vegetable-Guru-Growing-Techniques-139-Upscayl.pdf',
 141:'seaweed-units-2026-12-04/Vegetable-Guru-Nutrient-Cycles-Traditional.pdf',
 142:'rotation-ph-brightness-2026-12-04/Vegetable-Guru-Rotation-Planning-142.pdf',
 143:'rotation-ph-brightness-2026-12-04/Vegetable-Guru-Rotation-Planning-143.pdf',
 144:'rotation-ph-brightness-2026-12-04/Vegetable-Guru-Testing-and-Adjusting-pH.pdf',
 154:'turf-digging-title-2026-12-04/Vegetable-Guru-Digging-Lifting-Turf.pdf',
 156:'fruit-cage-copy-2026-12-04/Vegetable-Guru-Netting-Fruit-Cage.pdf',
 158:'supports-widths-brightness-2026-12-04/Vegetable-Guru-Supports-Beans-and-Peas.pdf',
 159:'supports-stakes-brightness-2026-12-04/Vegetable-Guru-Supports-Stakes-Cages-and-Wind.pdf'}
 for f,p in paths.items():sources[f]={'path':'output/pdf/'+p,'page':1}
 return sources
def assemble_working():
 assert sha(BASE)=='6ce7fb8dc59e91136e27c67d45698c4cbe1f04c062793b1f58dc2a86ef97979b'
 sources=source_map(); readers={};w=PdfWriter();ledger=[]
 for f,s in sources.items():
  p=R/s['path']
  if p not in readers:readers[p]=PdfReader(p);ledger.append({'path':s['path'],'sha256':sha(p)})
  w.add_page(readers[p].pages[s['page']-1],excluded_keys=['/Annots'])
 w.write(O/'Selected-Components.pdf');save(T/'SOURCES.json',{'pages':sources,'files':ledger})
 print('Selected all 170 approved components',flush=True)
def tag():
 w=PdfWriter(clone_from=O/'Selected-Components.pdf');records={};seen=set();at=1000
 manifest=json.loads((R/'docs/publication/kindle-full-draft-2026-12-01/metric-measurements-2026-12-03.json').read_text())
 folios={1,2,3,7,118,121,122,139,141,165,168}|set(range(8,14))|{64,65,78,79}
 for row in manifest['nodes']:
  f=int(re.search(r'-(\d+)\.xhtml',row['file']).group(1));folios.add(f)
  if '/guide-' in row['file']:folios.add(f+1)
 for pi,p in enumerate(w.pages):
  if pi+1 not in folios:continue
  for obj,path in u.walk(p):
   key=obj.indirect_reference.idnum if obj.indirect_reference else id(obj)
   if key in seen:continue
   seen.add(key);s=u.get_stream(obj,w)
   if s is None:continue
   font=None;size=None;ops=[];fonts=obj.get('/Resources',{}).get('/Font',{})
   for i,(a,op) in enumerate(s.operations):
    if op==b'Tf':font=str(a[0]);size=float(a[1])
    if op in [b'Tj',b'TJ']:
     vals=[a[0]] if op==b'Tj' else [v for v in a[0] if isinstance(v,(str,bytes))]
     text=''.join(u.decode(v,fonts[font].get_object()) for v in vals)
     records[at]={'page':pi,'folio':pi+1,'path':list(path),'op':i,'text':text,'fonts':[font],'tf':size}
     ops.append(([NameObject('/Span'),DictionaryObject({NameObject('/MCID'):NumberObject(at)})],b'BDC'))
     ops.append((a,op));ops.append(([],b'EMC'));at+=1
    else:ops.append((a,op))
   s.operations=ops;u.put_stream(obj,s)
 w.write(O/'Tagged-Working.pdf');del w
 with pdfplumber.open(O/'Tagged-Working.pdf') as doc:
  for pi in sorted(f-1 for f in folios):
   p=doc.pages[pi]
   for c in p.chars:
    k=c.get('mcid')
    if k not in records:continue
    records[k].setdefault('chars',[]).append({q:c[q] for q in ['text','matrix','fontname','size','adv','x0','x1','top','bottom','non_stroking_color']})
   p.close()
   if (pi+1)%10==0:print('Measured native type through folio',pi+1,flush=True)
 for k,r in records.items():
  if r.get('chars'):
   assert ''.join(c['text'] for c in r['chars'])==r['text'],(k,r['text'])
 save(T/'TEXT-MAP.json',records)
 print('Native text operations measured:',len(records),flush=True)
if __name__=='__main__':
 if not (O/'Selected-Components.pdf').exists():assemble_working()
 tag()
