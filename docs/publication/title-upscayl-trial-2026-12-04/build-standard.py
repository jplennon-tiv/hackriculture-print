from pathlib import Path
from io import BytesIO
import hashlib,json,importlib.util,shutil
from PIL import Image,ImageDraw,ImageFont
import pypdfium2 as pdfium
from pypdf import PdfReader,PdfWriter,Transformation
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3,landscape
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
R=Path(__file__).resolve().parents[3];N=R/'docs/publication/title-upscayl-trial-2026-12-04';O=R/'output/pdf/title-upscayl-trial-2026-12-04'
assert not (N/'APPROVAL.json').exists(),'Approved trial: make a new revision'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=R/'docs/publication/artwork-proposals/2026-11-25-interior-title-actor-redraw-08/Layered-Title-Page/Background.png'
before=R/'output/pdf/print-metadata-corrections-2026-12-04/Vegetable-Guru-Title-Copyright-2026-No-ISBN.pdf'
afterimage=O/'upscaled/Title-Photograph-Upscayl-Standard-2x.png';after=O/'Vegetable-Guru-Title-Upscayl-Standard-2x-Trial.pdf'
assert sha(before)=='9755e96c1687ca50ab6257e56316a61003c4521e93e6622a914d7cedc23715f4'
a=Image.open(source).convert('RGB');b=Image.open(afterimage).convert('RGB');assert a.size==(1101,1428) and b.size==(2202,2856)
helper=source.parent/'replace_background.py';spec=importlib.util.spec_from_file_location('title_bg_replace',helper);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
replacement=module.replace(before,afterimage,after,minimum_ppi=300)
old=PdfReader(before);new=PdfReader(after);p0,p1=old.pages[0],new.pages[0]
for box in ['mediabox','cropbox','trimbox','bleedbox']:assert list(getattr(p0,box))==list(getattr(p1,box))
assert p0.get_contents().get_data()==p1.get_contents().get_data();assert p0.extract_text()==p1.extract_text()
assert '2026' in p1.extract_text() and 'ISBN' not in p1.extract_text()
# Page 1: native, actual-size page comparison on an A3 landscape sheet.
W,H=landscape(A3);buf=BytesIO();c=canvas.Canvas(buf,pagesize=(W,H));c.setFillColorRGB(.97,.97,.94);c.rect(0,0,W,H,fill=1,stroke=0);c.setFillColorRGB(.04,.22,.14);c.setFont('Helvetica-Bold',17);c.drawString(16*mm,281*mm,'Photographic title page - Upscayl 2x trial')
c.setFont('Helvetica',10);c.drawString(16*mm,273*mm,'Actual page size: 185 x 240 mm. Print this A3 sheet at 100%, without Fit.')
x0=16.67*mm;x1=218.33*mm;y=20*mm
for x,label in [(x0,'BEFORE - approved page, 151 ppi'),(x1,'AFTER - Standard 2x, 302 ppi')]:c.setFont('Helvetica-Bold',10);c.drawString(x,263*mm,label)
c.setFont('Helvetica',8);c.drawString(16*mm,10*mm,'Only the photograph is upscaled. Native lettering, shading, oval, copyright and page geometry are unchanged. Trial - not approved.')
c.save();buf.seek(0);w=PdfWriter();w.add_page(PdfReader(buf).pages[0]);w.pages[0].merge_transformed_page(p0,Transformation().translate(x0,y));w.pages[0].merge_transformed_page(p1,Transformation().translate(x1,y))
# Page 2: same crops, same displayed size; ordinary Lanczos enlargement for the
# original avoids exaggerating pixelation through nearest-neighbour display.
regions=[('Face and cap',(790,250,1010,470)),('Leaves and flowers',(220,920,550,1250)),('Wheelbarrow and produce',(720,750,1080,1110))]
buf=BytesIO();c=canvas.Canvas(buf,pagesize=(W,H));c.setFillColorRGB(.97,.97,.94);c.rect(0,0,W,H,fill=1,stroke=0);c.setFillColorRGB(.04,.22,.14);c.setFont('Helvetica-Bold',17);c.drawString(16*mm,281*mm,'Detail comparison - deliberately enlarged')
c.setFont('Helvetica',10);c.drawString(16*mm,273*mm,'Original above; Upscayl below. Compare likeness, natural texture and edge detail at the same scale.')
for i,(label,box) in enumerate(regions):
 left=(16+i*134)*mm;sz=110*mm;c.setFont('Helvetica-Bold',11);c.drawString(left,263*mm,label)
 ac=a.crop(box).resize(((box[2]-box[0])*2,(box[3]-box[1])*2),Image.Resampling.LANCZOS);bc=b.crop(tuple(v*2 for v in box))
 for im,base,label2 in [(ac,146*mm,'BEFORE - original source, ordinary enlargement'),(bc,23*mm,'AFTER - Upscayl Standard 2x')]:
  c.setFont('Helvetica',8);c.drawString(left,base+sz+2*mm,label2);c.drawImage(ImageReader(im),left,base,width=sz,height=sz)
 if i==0:
  panel=Image.new('RGB',(ac.width*2+36,ac.height+50),'#f7f7f0');draw=ImageDraw.Draw(panel);font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',18);draw.text((8,10),'BEFORE',font=font,fill='#103d2c');draw.text((ac.width+28,10),'UPSCAYL 2x',font=font,fill='#103d2c');panel.paste(ac,(8,42));panel.paste(bc,(ac.width+28,42));panel.save(O/'Face-Before-After-Standard.png')
c.setFont('Helvetica',8);c.drawString(16*mm,10*mm,'Source: retained lossless photograph. The AI result may alter fine texture; judge it at print size as well as enlarged. No face-recovery pass.')
c.save();buf.seek(0);w.add_page(PdfReader(buf).pages[0]);w.add_metadata({'/Title':'The Vegetable Guru - title photograph Upscayl comparison','/Author':'John Lennon / Hackriculture','/Subject':'Original versus Upscayl Standard 2x; actual-size A3 comparison and enlarged detail; trial only'});comparison=O/'Vegetable-Guru-Title-Upscayl-Standard-Before-After.pdf';w.write(comparison)
for path in [before,after]:
 d=pdfium.PdfDocument(path);d[0].render(scale=2).to_pil().save(O/('Title-Before.png' if path==before else 'Title-After-Standard.png'))
d=pdfium.PdfDocument(comparison)
for i in range(len(d)):d[i].render(scale=1.3).to_pil().save(O/f'Comparison-Standard-{i+1}.png')
assert sha(before)=='9755e96c1687ca50ab6257e56316a61003c4521e93e6622a914d7cedc23715f4'
modeldir=Path('/Applications/Upscayl.app/Contents/Resources/models');engine=Path('/Applications/Upscayl.app/Contents/Resources/bin/upscayl-bin')
# Actual future facing spread: the approved blank reverse on the left,
# this photographic title on physical page 3 at the right.
leaf=R/'output/pdf/plain-title-leaf-2026-12-04/Vegetable-Guru-Plain-Title-and-Blank-Reverse.pdf'
facing=PdfWriter();pw,ph=float(p1.mediabox.width),float(p1.mediabox.height);sp=facing.add_blank_page(pw*2,ph);sp.merge_page(PdfReader(leaf).pages[1]);sp.merge_transformed_page(p1,Transformation().translate(pw,0));facingpath=O/'Title-Standard-Facing-Spread.pdf';facing.write(facingpath)
fd=pdfium.PdfDocument(facingpath);fd[0].render(scale=1).to_pil().save(O/'Title-Standard-Facing-Spread.png')
report={'date':'2026-12-04','status':'Upscayl trial prepared; awaiting visual review and John’s decision','source':{'path':str(source.relative_to(R)),'sha256':sha(source),'pixels':list(a.size)},'approvedBefore':{'path':str(before.relative_to(R)),'sha256':sha(before)},'upscaledImage':{'path':str(afterimage.relative_to(R)),'sha256':sha(afterimage),'pixels':list(b.size)},'page':{'path':str(after.relative_to(R)),'sha256':sha(after),'bytes':after.stat().st_size},'comparison':{'path':str(comparison.relative_to(R)),'sha256':sha(comparison),'pages':2,'paper':'A3 landscape; page 1 contains two actual-size book pages'},'upscayl':{'version':'2.15.0','installedApp':'/Applications/Upscayl.app','model':'upscayl-standard-4x','modelScale':4,'outputScale':2,'engineSha256':sha(engine),'models':{ext:sha(modeldir/('upscayl-standard-4x'+ext)) for ext in ['.bin','.param']},'processing':'Local Apple GPU using the bundled Upscayl engine; model output resized to 2x by Upscayl itself, as in the desktop UI','extraFaceRecovery':False,'doubleUpscayl':False,'outputFormat':'PNG'},'replacement':replacement,'checks':['Native text and all content operations byte-identical','Original embedded font programs and seven PDF layer names unchanged','2026 copyright retained and ISBN placeholder absent','Original aspect ratio, image placement and page boxes unchanged','2202 x 2856 pixels; effective resolution above 300 ppi','Approved source page SHA-256 unchanged'],'detailRegions':regions,'scope':'This photographic title page only; all other book images and approved print masters unchanged.'}
(O/'CHECKS-Standard.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(json.dumps({'page':report['page'],'comparison':report['comparison'],'effectivePpi':replacement['effective_ppi']},indent=2))
