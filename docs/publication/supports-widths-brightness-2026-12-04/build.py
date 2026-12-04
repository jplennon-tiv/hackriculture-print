from pathlib import Path
from io import BytesIO
import copy,hashlib,json,subprocess
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader,PdfWriter,Transformation
from pypdf.generic import ContentStream,FloatObject,NameObject,DictionaryObject,DecodedStreamObject,ArrayObject
from reportlab.pdfgen.canvas import Canvas
import pypdfium2 as pdfium
R=Path(__file__).resolve().parents[3];D=R/'docs/publication/supports-widths-brightness-2026-12-04';O=R/'output/pdf/supports-widths-brightness-2026-12-04'
assert not (D/'APPROVAL.json').exists()
# Prepare unchanged high-resolution source images plus the brightness variant for print.
source=PdfReader(R/'docs/publication/supports-photo-trial/allotment-beans-and-bracing-03/Vegetable-Guru-Supports-Page-166.pdf')
images={im.name:im.data for im in source.pages[0].images}
c=Canvas(str(O/'photo-source-rgb.pdf'),pagesize=(400,400))
for name in ['X7.jpg','X12.jpg','X16.jpg']:
 c.drawImage(ImageReader(BytesIO(images[name])),0,0,400,400);c.showPage()
c.drawImage(str(D/'assets/Pea-Net-Lightened.png'),0,0,400,400);c.showPage();c.save()
subprocess.run(['/opt/homebrew/bin/gs','-q','-dNOSAFER','-dBATCH','-dNOPAUSE','-sDEVICE=pdfwrite','-dCompatibilityLevel=1.6','-sColorConversionStrategy=CMYK','-sOutputICCProfile='+str(R/'docs/publication/bookvault-print-ready/assets/ISOcoated_v2_300_eci.icc'),'-dDownsampleColorImages=false','-dDownsampleGrayImages=false','-dDownsampleMonoImages=false','-sOutputFile='+str(O/'photo-source-cmyk.pdf'),str(O/'photo-source-rgb.pdf')],check=True)
prepared=PdfReader(O/'photo-source-cmyk.pdf')
reader=PdfReader(O/'baseline-158.pdf');src=reader.pages[0];W,H=map(float,[src.mediabox.width,src.mediabox.height])
w=PdfWriter();p=w.add_page(src);ops=ContentStream(p.get_contents(),w)
# Preserve all live type and exact original glyph streams. Replace only the image/rule plate.
ops.operations[7]=([],b'n')
newwidth=221.457-42.79
wigheight=(265.654-147.085)*newwidth/(429.401-305.535)
dy=wigheight-(265.654-147.085)
# Lower right top paragraph and caption; move lower sections below the enlarged wigwam.
changes={50:-4,86:-4,60:-4,70:-4,96:dy-6,106:dy-9,129:dy-9,140:dy-9,149:dy-9,174:dy-17.753-9,183:dy-18-9,192:dy-18-9}
for i,delta in changes.items():
 args,op=ops.operations[i];assert op==b'Tm';args[5]=FloatObject(float(args[5])-delta)
p.replace_contents(ops)
# CMYK paper from the exact current background plate; lower pair share the original pea-photo width.
b=BytesIO();c=Canvas(b,pagesize=(W,H));c.setFillColorCMYK(0,7/255,29/255,0);c.rect(0,0,W,H,fill=1,stroke=0)
c.setStrokeColorCMYK(53/255,28/255,74/255,4/255);c.setLineWidth(.6)
for y in [382.45+dy-9,513.8+dy-9]:c.line(22.7,H-y,476.1,H-y)
c.save();base=PdfReader(BytesIO(b.getvalue())).pages[0]
p.merge_page(base,over=False)
# Place full-resolution photographs at their approved aspect ratios; no stretching or new crop.
targets={'bean':[42.79,147.085-4,221.457,265.654-4],'wigwam':[367.468-newwidth/2,147.085-4,367.468+newwidth/2,147.085+wigheight-4],'broad':[42.79,520.052+dy-9,178.667,520.052+dy-9+(599.598-520.052)*(178.667-42.79)/(198.185-23.272)],'peas':[42.79,390.977+dy-9,178.667,481.78+dy-9]}
newops=[]
for page_index,(key,box) in enumerate(targets.items()):
 image_object=next(iter(prepared.pages[page_index]['/Resources']['/XObject'].values())).get_object()
 name=NameObject('/Support'+key);p['/Resources']['/XObject'][name]=w._add_object(image_object.clone(w))
 x,t,x2,bottom=box;vals=[x2-x,0,0,bottom-t,x,H-bottom]
 newops.extend([([],b'q'),([FloatObject(a) for a in vals],b'cm'),([name],b'Do'),([],b'Q')])
st=p.get_contents();st.operations+=newops;p.replace_contents(st)
del p['/Resources']['/XObject']['/R2708']
out=O/'Vegetable-Guru-Supports-Beans-and-Peas.pdf';w.add_metadata({'/Title':'The Vegetable Guru — Supports: Beans and peas — revised photo widths and brightness','/Author':'John Lennon'});w.write(out)
def render(path,scale=1.5):
 doc=pdfium.PdfDocument(path);return doc[0].render(scale=scale).to_pil()
render(out).save(O/'page-preview.png')
result=PdfReader(out).pages[0];assert ''.join(result.extract_text().split())==''.join(src.extract_text().split())
f=PdfWriter();spread=f.add_blank_page(W*2,H);spread.merge_page(result);spread.merge_transformed_page(PdfReader(O/'baseline-159.pdf').pages[0],Transformation().translate(W,0));f.write(O/'Supports-Facing-Spread.pdf');render(O/'Supports-Facing-Spread.pdf',1).save(O/'facing-preview.png')
print('top width mm',newwidth*25.4/72,'lower width mm',(178.667-42.79)*25.4/72,'vertical allowance',dy)
