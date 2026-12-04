from pathlib import Path
from io import BytesIO
import hashlib,json
import numpy as np
import pypdfium2 as pdfium
from pypdf import PdfReader,PdfWriter,Transformation
from pypdf.generic import FloatObject,NameObject,TextStringObject,RectangleObject
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'output/pdf/channel-portrait-search-2026-12-04'
BASE=ROOT/'output/pdf/interior-corrected-refresh-2026-11-30/Vegetable-Guru-Interior-Corrected-2026-11-30.pdf'
CURRENT=OUT/'baseline-introduction.pdf'
assert not (Path(__file__).parent/'APPROVAL.json').exists(), 'Approved component: create a new revision.'
MASTER=ROOT/'docs/publication/artwork-proposals/2026-11-25-introduction-oval-layout-01/Vegetable-Guru-Introduction-Oval-Trial.pdf'
PORTRAIT='/FormXob.cea31e2c832eee320cb7a5b5285e5b88'
EXPECTED={BASE:'6ce7fb8dc59e91136e27c67d45698c4cbe1f04c062793b1f58dc2a86ef97979b',MASTER:'9a3d6eabfdff06d0b546b9b18a67fce4815e9dec097ec5e52445a159019326a5'}
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(8*1024*1024),b''):h.update(chunk)
 return h.hexdigest()
def render(p,scale=1.6):
 doc=pdfium.PdfDocument(p);return doc[0].render(scale=scale).to_pil().convert('RGB')
for p,h in EXPECTED.items():assert sha(p)==h
approved=PdfReader(CURRENT).pages[0]
rows=json.loads((OUT/'native-results.json').read_text());checks=[]
for row in rows:
 key=row['id'];image=Path(row['frames'][0]['file']).resolve();writer=PdfWriter(clone_from=MASTER);page=writer.pages[0]
 assert page.get_contents().operations==approved.get_contents().operations
 for box in ['cropbox','trimbox','bleedbox']:setattr(page,box,RectangleObject(getattr(approved,box)))
 for name,ref in approved['/Resources']['/XObject'].items():page['/Resources']['/XObject'][name]=ref.clone(writer)
 buf=BytesIO();c=canvas.Canvas(buf,pagesize=(10,10),invariant=1);c.drawImage(str(image),0,0,1,1);c.save()
 im=next(iter(PdfReader(buf).pages[0]['/Resources']['/XObject'].values())).get_object()
 assert (im['/Width'],im['/Height'])==(1920,1080)
 page['/Resources']['/XObject'][NameObject(PORTRAIT)]=writer._add_object(im.clone(writer))
 stream=page.get_contents();ops=stream.operations;draw=next(i for i,(a,o) in enumerate(ops) if o==b'Do' and a==[PORTRAIT])
 # Native 16:9 frame; move horizontally to keep the author's face inside the original oval.
 x={'A':56,'B':54,'C':19}[key];top=0 if key=='C' else -4;width=98*16/9;height=98
 ops[draw-1]=([FloatObject(v) for v in [width*mm,0,0,height*mm,x*mm,float(page.mediabox.height)-(top+height)*mm]],b'cm')
 expected_text=approved.extract_text()
 if key=='A':
  j=next(i for i,(a,o) in enumerate(ops) if o==b'Tj' and a==['YouTube channel 2026'])
  ops[j]=([TextStringObject('YouTube channel')],b'Tj');expected_text=expected_text.replace('YouTube channel 2026','YouTube channel')
 stream.operations=ops;page.replace_contents(stream)
 page['/Resources']['/Properties']['/VGIntroLayer2'][NameObject('/Name')]=TextStringObject('02 Author channel still '+key)
 writer.add_metadata({'/Title':'The Vegetable Guru - Introduction portrait '+key,'/Author':'John Lennon','/Subject':'Unapproved portrait option from a real channel video; native text and original oval retained.'})
 buf=BytesIO();writer.write(buf);native=PdfReader(buf);clean=PdfWriter();clean.add_page(native.pages[0]);clean.root_object[NameObject('/OCProperties')]=native.trailer['/Root']['/OCProperties'].clone(clean);clean.add_metadata(dict(writer.metadata))
 out=OUT/f'Introduction-Option-{key}.pdf';clean.write(out)
 result=PdfReader(out).pages[0];assert result.extract_text()==expected_text
 for name,ref in approved['/Resources']['/XObject'].items():
  if name!=PORTRAIT:assert ref.get_object()._data==result['/Resources']['/XObject'][name].get_object()._data
 before=np.asarray(render(CURRENT,2));after=render(out,2);diff=np.any(before!=np.asarray(after),axis=2);outside=diff.copy();outside[:600,560:]=False;assert not outside.any()
 after.save(OUT/f'introduction-option-{key}.png')
 # Facing blank retained for contextual visual checking.
 facing=PdfWriter();w,h=float(page.mediabox.width),float(page.mediabox.height);spread=facing.add_blank_page(w*2,h);spread.merge_transformed_page(result,Transformation().translate(w,0));facing.write(OUT/f'facing-option-{key}.pdf')
 checks.append({'option':key,'title':row['title'],'videoPath':row['path'],'requestedSeconds':row['times'][0],'stillPath':str(image.relative_to(ROOT)),'stillSha256':sha(image),'nativePixels':[1920,1080],'placementMm':{'x':x,'top':top,'width':width,'height':height,'effectivePpi':1080/(98/25.4)},'pdfPath':str(out.relative_to(ROOT)),'pdfSha256':sha(out),'caption':('Still from the author’s / YouTube channel' if key=='A' else 'Still from the author’s / YouTube channel 2026'),'yearEvidence':('Unverified; year omitted in this trial' if key=='A' else 'Local YouTube metadata: 2026-05-16' if key=='B' else 'Local YouTube metadata: 2026-05-08'),'checks':['Native text identical except unverified year omitted in A','Lower photo bytes identical','Pixel changes confined to upper portrait/caption','Same original oval and native typography; image aspect ratio preserved']})
# A compact first page, followed by three actual-size Introduction trials.
contact=OUT/'Portrait-Shortlist.pdf';W,H=595.276,841.89;c=canvas.Canvas(str(contact),pagesize=(W,H),invariant=1)
c.setFillColorRGB(.08,.24,.18);c.setFont('Helvetica-Bold',18);c.drawString(32,H-30,'Introduction: three real channel portraits')
c.setFont('Helvetica',9);c.drawString(32,H-47,'Options for review. Full page trials follow in the same A, B, C order.')
for i,row in enumerate(rows):
 y=H-66-i*254;c.setFont('Helvetica-Bold',11);c.drawString(32,y,row['id']+'  '+row['title'])
 c.setFont('Helvetica',9);c.drawRightString(W-32,y,f"{row['times'][0]:.0f} seconds")
 c.drawImage(row['frames'][0]['file'],(W-400)/2,y-232,width=400,height=225)
c.showPage();c.save();render(contact,1.7).save(OUT/'portrait-shortlist.png')
combined=PdfWriter();combined.add_page(PdfReader(contact).pages[0])
for row in rows:
 key=row['id'];combined.append(OUT/f'Introduction-Option-{key}.pdf',outline_item='Option '+key+' - '+row['title'])
combined.add_metadata({'/Title':'The Vegetable Guru - Author portrait options','/Author':'John Lennon'});combined.write(OUT/'Vegetable-Guru-Introduction-Channel-Portrait-Options.pdf')
for p,h in EXPECTED.items():assert sha(p)==h
(OUT/'CHECKS.json').write_text(json.dumps({'date':'2026-12-04','status':'Three unapproved search candidates and native page trials','options':checks,'protectedInputs':{str(p.relative_to(ROOT)):h for p,h in EXPECTED.items()},'combinedPdfSha256':sha(OUT/'Vegetable-Guru-Introduction-Channel-Portrait-Options.pdf'),'scope':'No full-book assembly, brightness editing, upload or order. Native PNG frames are unretouched; PDF crops only.'},indent=2,ensure_ascii=False)+'\n')
print('Built and checked three portrait trials and four-page review PDF.')
