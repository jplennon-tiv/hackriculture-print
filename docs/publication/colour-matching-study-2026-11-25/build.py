"""Controlled, reversible prepress comparison. No source or official PDF writes."""
from pathlib import Path
import hashlib,io,json,math,subprocess
import numpy as np
from PIL import Image,ImageCms
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject,DecodedStreamObject,NumberObject,DictionaryObject,TextStringObject
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent
O=R/'output/pdf/colour-matching-study-2026-11-25';O.mkdir(parents=True,exist_ok=True)
for n in ['sources','screens','cmyk','renders']:(D/n).mkdir(exist_ok=True)
P=R/'output/pdf/bookvault-second-proof-2026-11-22/interior/Vegetable-Guru-Interior-Production-Preparation.pdf'
OFF=R/'output/pdf/current/Vegetable-Guru-Interior.pdf'
ICC=R/'docs/publication/bookvault-print-ready/assets/ISOcoated_v2_300_eci.icc'
POP='/Users/johnlennon/.cache/codex-runtimes/codex-primary-runtime/dependencies/bin/override/pdftoppm'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
before=sha(OFF)
s=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB'));target=ImageCms.getOpenProfile(str(ICC))
(D/'sRGB.icc').write_bytes(s.tobytes())
to=ImageCms.buildTransform(s,target,'RGB','CMYK',renderingIntent=1,flags=ImageCms.Flags.BLACKPOINTCOMPENSATION)
back=ImageCms.buildTransform(target,s,'CMYK','RGB',renderingIntent=1)

spec=[
 {'id':1,'name':'Digging: soil and spade','folio':156,'box':[67.904,445.819,249.496,548.019],'gamma':0.86,'note':'Lift soil midtones and shadows; retain a convincing dark base.'},
 {'id':2,'name':'No-dig: beds and compost','folio':156,'box':[266.496,445.819,447.960,548.019],'gamma':0.90,'note':'Open the compost and lawn shadows without whitening the paving.'},
 {'id':3,'name':'Growing Techniques divider','folio':145,'file':'docs/publication/artwork-proposals/2026-11-24-growing-techniques-jeans-12/assets/Background-Old-Jeans.png','gamma':1.0,'green_chroma_reduction':0.12,'note':'Restrain the brightest yellow-greens; preserve skin, denim and overall light.'},
 {'id':4,'name':'Compost: timber and dark detail','folio':154,'box':[60.5039349212,399.2317314576,455.5039176629,564.3188836989],'gamma':0.95,'note':'A smaller lift: shadow-preserving print conversion already does useful work.'},
 {'id':5,'name':'Greenhouse: pots and shaded foliage','folio':168,'box':[31.0039360704,209.1739369767,249.2539269766,354.6739309142],'gamma':0.92,'note':'Improve separation in the shaded pots and soil; protect the bright structure.'},
 {'id':6,'name':'Winter kale: cool seasonal colour','folio':149,'resource':'/FormXob.99af7a2fca75854faaf477b67014ff0c','gamma':0.97,'note':'A very small tonal lift, retaining the cool winter atmosphere.'},
]
p=PdfReader(P)
for rec in spec:
 n=rec['id'];src=D/'sources'/f'{n:02d}.png'
 if rec.get('box'):
  scale=360/72;height=float(p.pages[rec['folio']-1].mediabox.height);l,b,r,t=rec['box']
  box=[math.ceil(l*scale),math.ceil((height-t)*scale),math.floor(r*scale),math.floor((height-b)*scale)]
  subprocess.run([POP,'-f',str(rec['folio']),'-l',str(rec['folio']),'-singlefile','-r','360','-x',str(box[0]),'-y',str(box[1]),'-W',str(box[2]-box[0]),'-H',str(box[3]-box[1]),'-png','-displayprofile',str(D/'sRGB.icc'),'-defaultrgbprofile',str(D/'sRGB.icc'),str(P),str(src.with_suffix(''))],check=True,capture_output=True)
  im=Image.open(src).convert('RGB');rec['source_pdf']=str(P.relative_to(R));rec['render_crop_pixels']=box
 elif rec.get('resource'):
  img=p.pages[rec['folio']-1].images[rec['resource']];im=img.image.convert('RGB');rec['source_pdf']=str(P.relative_to(R))
 else:
  ip=R/rec['file'];im=Image.open(ip).convert('RGB');rec['source_file_sha256']=sha(ip)
 im.save(src,icc_profile=s.tobytes());a=np.asarray(im).astype(np.float64)/255
 # A luminance curve blends back toward unchanged highlights. Equal channel
 # offsets preserve opponent colour differences; geometry is never resampled.
 lum=a@np.array([0.2126,0.7152,0.0722]);gamma=rec['gamma']
 change=(lum**gamma-lum)*(1-np.clip((lum-.65)/.30,0,1))
 adjusted=a+change[:,:,None]
 if rec.get('green_chroma_reduction'):
  # Smooth green dominance mask excludes skin/soil; reduce chroma toward the
  # existing luminance so this study changes colour, not leaf brightness.
  strength=np.clip((a[:,:,1]-a[:,:,0]-.015)/.10,0,1)*np.clip((a[:,:,1]-a[:,:,2]-.015)/.16,0,1)
  strength*=rec['green_chroma_reduction']
  adjusted=adjusted+(lum[:,:,None]-adjusted)*strength[:,:,None]
 edited=Image.fromarray(np.rint(np.clip(adjusted,0,1)*255).astype('uint8'))
 rec['pixels']=list(im.size);rec['source_sha256']=sha(src)
 for label,pixels in [('A',im),('B',edited)]:
  cmyk=ImageCms.applyTransform(pixels,to)
  cmyk.save(D/'cmyk'/f'{n:02d}-{label}.tif',compression='tiff_lzw',icc_profile=target.tobytes())
  screen=ImageCms.applyTransform(cmyk,back)
  screen.save(D/'screens'/f'{n:02d}-{label}.png',icc_profile=s.tobytes())
  assert screen.size==im.size
 rec['screen_change_mean_abs']=float(np.abs(np.array(Image.open(D/'screens'/f'{n:02d}-A.png'),dtype=float)-np.array(Image.open(D/'screens'/f'{n:02d}-B.png'),dtype=float)).mean())
 print(n,rec['name'],im.size,round(rec['screen_change_mean_abs'],2),flush=True)

# Native type around independently saved photographic samples.
pdf=O/'Vegetable-Guru-Colour-Matching-Comparison.pdf';raw=D/'comparison-unprofiled.pdf'
fontroot=R/'docs/assets/vegetable-guru-stock/allotment-handover-2026-11-19/atlas/source/fonts'
pdfmetrics.registerFont(TTFont('VGRegular',str(fontroot/'NotoSans-Regular.ttf')))
pdfmetrics.registerFont(TTFont('VGBold',str(fontroot/'NotoSans-Bold.ttf')))
c=canvas.Canvas(str(raw),pagesize=(420*mm,297*mm),initialFontName='VGRegular');c.setTitle('The Vegetable Guru — colour matching comparison')
INK='#173E2C';MUTED='#58655B'
def txt(x,y,text,size=10,bold=False,colour=INK):
 c.setFillColor(colour);c.setFont('VGBold' if bold else 'VGRegular',size);c.drawString(x,y,text)
def photo(file,x,y,w,h):
 im=Image.open(file);ratio=min(w/im.width,h/im.height);ww=im.width*ratio;hh=im.height*ratio
 c.drawImage(ImageReader(im),x+(w-ww)/2,y+(h-hh)/2,width=ww,height=hh)
def bg(w,h):c.setFillColor('#F7F6F1');c.rect(0,0,w,h,fill=1,stroke=0)
W,H=420*mm,297*mm;bg(W,H)
txt(15*mm,H-18*mm,'The Vegetable Guru | Colour matching',21,True)
txt(15*mm,H-27*mm,'A  Original source     B  Gentle adjustment     Both shown through the same print profile',11)
txt(15*mm,H-34*mm,'Review studies only. Open the following pages for larger comparisons.',9,colour=MUTED)
for i,rec in enumerate(spec):
 col=i%2;row=i//2;x=(15+col*200)*mm;top=H-(46+row*76)*mm
 txt(x,top,f"{rec['id']:02d}  {rec['name']}  |  p{rec['folio']}",11,True)
 for k,label in enumerate(['A','B']):
  xx=x+k*96*mm;txt(xx,top-7*mm,label,9,True)
  photo(D/'screens'/f"{rec['id']:02d}-{label}.png",xx,top-62*mm,91*mm,52*mm)
txt(15*mm,10*mm,'ISO Coated v2 300% / FOGRA39 + shadow-preserving conversion. Screen comparison; no paper-white simulation.',8,colour=MUTED)
c.showPage()
for rec in spec:
 W,H=297*mm,210*mm;c.setPageSize((W,H));bg(W,H)
 txt(12*mm,H-16*mm,f"{rec['id']:02d}  {rec['name']}",20,True)
 txt(12*mm,H-25*mm,f"Book folio {rec['folio']}  |  Matching source, crop, dimensions and print profile",10,colour=MUTED)
 for k,label in enumerate(['A','B']):
  x=(12+k*141)*mm;txt(x,H-39*mm,label+'  '+('Original source' if label=='A' else 'Gentle adjustment'),12,True)
  photo(D/'screens'/f"{rec['id']:02d}-{label}.png",x,40*mm,132*mm,126*mm)
 txt(12*mm,29*mm,rec['note'],10)
 txt(12*mm,20*mm,'A already includes the common shadow-preserving print conversion; it is not a capture of the current PDF.',8,colour=MUTED)
 txt(12*mm,12*mm,'FOGRA39 screen simulation without paper-white simulation. Official book and printer files are unchanged.',8,colour=MUTED)
 c.showPage()
c.save()

# Explicit sRGB on displayed proof samples prevents the CMYK output intent of
# the book being accidentally applied again to these already simulated pixels.
q=PdfReader(raw);w=PdfWriter(clone_from=q);icc=DecodedStreamObject();icc.set_data(s.tobytes());icc[NameObject('/N')]=NumberObject(3);icc[NameObject('/Alternate')]=NameObject('/DeviceRGB');iref=w._add_object(icc)
for page in w.pages:
 for ref in page['/Resources'].get('/XObject',{}).values():
  ob=ref.get_object()
  if ob.get('/Subtype')=='/Image' and ob.get('/ColorSpace')=='/DeviceRGB':ob[NameObject('/ColorSpace')]=ArrayObject([NameObject('/ICCBased'),iref])
w.add_metadata({'/Title':'The Vegetable Guru — colour matching comparison','/Author':'John Lennon','/Subject':'Six reversible source-based prepress colour studies; not a printer master'})
with pdf.open('wb') as f:w.write(f)
assert sha(OFF)==before
evidence={'date':'2026-11-25','status':'proposal for John; not installed','official_pdf_unchanged_sha256':before,'source_pdf':str(P.relative_to(R)),'source_pdf_sha256':sha(P),'target_profile':str(ICC.relative_to(R)),'target_profile_sha256':sha(ICC),'common_conversion':'sRGB to ISO Coated v2 300% FOGRA39, relative colourimetric + black-point compensation; then target CMYK to sRGB display, relative colourimetric; no paper-white simulation','notes':['Both A and B start from original RGB source, not a CMYK round-trip','A is common-profile control, not the current assembled PDF','Same pixel dimensions, crops and scene geometry; no image regeneration or sharpening','B uses modest highlight-protected luminance curves; divider uses only a green-dominance chroma reduction','Original source, active masters, archived files and ordered pair are not written'],'samples':spec,'pdf':str(pdf.relative_to(R)),'pdf_sha256':sha(pdf),'pdf_bytes':pdf.stat().st_size,'pdf_pages':len(PdfReader(pdf).pages),'lcms_version':ImageCms.core.littlecms_version}
(D/'STUDY.json').write_text(json.dumps(evidence,indent=2)+'\n')
print(json.dumps({'pdf':str(pdf),'bytes':pdf.stat().st_size,'pages':7}))
