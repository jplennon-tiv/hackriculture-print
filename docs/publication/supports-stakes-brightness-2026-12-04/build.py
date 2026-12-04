from pathlib import Path
from io import BytesIO
import json,hashlib,subprocess
import numpy as np
import pypdfium2 as pdfium
from reportlab.pdfgen.canvas import Canvas
from pypdf import PdfReader,PdfWriter,Transformation
from pypdf.generic import ContentStream,FloatObject,NameObject,DictionaryObject,ArrayObject,DecodedStreamObject
R=Path(__file__).resolve().parents[3];D=R/'docs/publication/supports-stakes-brightness-2026-12-04';O=R/'output/pdf/supports-stakes-brightness-2026-12-04';O.mkdir(parents=True,exist_ok=True)
assert not (D/'APPROVAL.json').exists(),'Approved component: make a separate revision'
source=R/'output/pdf/supports-widths-brightness-2026-12-04/baseline-159.pdf'
left=R/'output/pdf/supports-widths-brightness-2026-12-04/Vegetable-Guru-Supports-Beans-and-Peas.pdf'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(left)=='3eb6b6d542e1d9043e6b1ff4849314a3860205c26d586ab34694dbd767c781d5'
assets=[D/'assets/03-Form-Cage-Lightened.png',D/'assets/04-Tomato-Cage-Lightened.png',D/'assets/05-Braced-Frame-Lightened.png']
c=Canvas(str(O/'photo-source-rgb.pdf'),pagesize=(400,400))
for path in assets:c.drawImage(str(path),0,0,400,400);c.showPage()
c.save()
subprocess.run(['/opt/homebrew/bin/gs','-q','-dNOSAFER','-dBATCH','-dNOPAUSE','-sDEVICE=pdfwrite','-dCompatibilityLevel=1.6','-sColorConversionStrategy=CMYK','-sOutputICCProfile='+str(R/'docs/publication/bookvault-print-ready/assets/ISOcoated_v2_300_eci.icc'),'-dDownsampleColorImages=false','-dDownsampleGrayImages=false','-dDownsampleMonoImages=false','-sOutputFile='+str(O/'photo-source-cmyk.pdf'),str(O/'photo-source-rgb.pdf')],check=True)
assert sha(source)=='af1062db703e2344795778535f3398196c35d88373ae862960411da419f75097','Baseline changed; review before rebuilding'
prepared=PdfReader(O/'photo-source-cmyk.pdf');reader=PdfReader(source);src=reader.pages[0];W,H=map(float,[src.mediabox.width,src.mediabox.height]);writer=PdfWriter();page=writer.add_page(src)
new_width=217.703-48.045;old_width=204.19058-68.31376;old_height=496.78841-405.98569;new_height=old_height*new_width/old_width;dy=new_height-old_height
stream=page.get_contents();ops=stream.operations;assert ops[7][1]==b'Do';ops[7]=([],b'n')
for i in [145,179,182]:
 args,op=ops[i];assert op==b'Tm';args[5]=FloatObject(float(args[5])-dy)
# All content outside three changed photographs/caption and shifted windbreak is untouched.
plate=page['/Resources']['/XObject'].raw_get('/R2723')
def nums(values):return [FloatObject(v) for v in values]
def paint_image(name,box):
 x,t,x2,b=box;return [([],b'q'),(nums([x2-x,0,0,b-t,x,H-b]),b'cm'),([NameObject(name)],b'Do'),([],b'Q')]
graphics=[([],b'q'),(nums([541.417,0,0,697.323,-8.5039,-8.503927195]),b'cm'),([NameObject('/R2723')],b'Do'),([],b'Q')]
# Erase only the old windbreak plate; reuse the exact original shape/colour translated down.
graphics += [([],b'q'),(nums([0,7/255,29/255,0]),b'k'),(nums([45,H-621,459,106]),b're'),([],b'f'),([],b'Q')]
f=DecodedStreamObject();f.set_data(b'q 541.417 0 0 697.323 -8.5039 -8.503927195 cm /Plate Do Q');f.update({NameObject('/Type'):NameObject('/XObject'),NameObject('/Subtype'):NameObject('/Form'),NameObject('/BBox'):ArrayObject(nums([45,H-621,504,H-515])),NameObject('/Resources'):DictionaryObject({NameObject('/XObject'):DictionaryObject({NameObject('/Plate'):plate})})})
page['/Resources']['/XObject'][NameObject('/MovedWindbreak')]=writer._add_object(f)
graphics += [([],b'q'),(nums([1,0,0,1,0,-dy]),b'cm'),([NameObject('/MovedWindbreak')],b'Do'),([],b'Q')]
boxes=[[48.045,269.406,133.625,371.466],[145.636,266.405,217.703,374.467],[48.045,405.98569,217.703,405.98569+new_height]]
images=[]
for i,(path,box) in enumerate(zip(assets,boxes)):
 obj=next(iter(prepared.pages[i]['/Resources']['/XObject'].values())).get_object();name='/Lightened'+str(i+3);page['/Resources']['/XObject'][NameObject(name)]=writer._add_object(obj.clone(writer));graphics+=paint_image(name,box);images.append({'number':i+3,'asset':str(path.relative_to(R)),'sha256':sha(path),'boundsPtFromTop':box,'ppi':round(float(obj['/Width'])/(box[2]-box[0])*72),'pixels':[obj['/Width'],obj['/Height']]})
stream.operations=graphics+ops;page.replace_contents(stream)
out=O/'Vegetable-Guru-Supports-Stakes-Cages-and-Wind.pdf';writer.add_metadata({'/Title':'The Vegetable Guru — Supports: Stakes, cages and wind — width and brightness review','/Author':'John Lennon'});writer.write(out)
result=PdfReader(out).pages[0]
assert ''.join(result.extract_text().split())==''.join(src.extract_text().split())
def shows(p):return [(str(a),op) for a,op in p.get_contents().operations if op in [b'Tj',b'TJ']]
assert shows(result)==shows(src)
assert list(result.mediabox)==list(src.mediabox)
for n,f in src['/Resources']['/Font'].items():
 if '/ToUnicode' in f.get_object():assert f.get_object()['/ToUnicode'].get_data()==result['/Resources']['/Font'][n]['/ToUnicode'].get_data()
assert result['/Resources']['/XObject']['/R2723']._data==src['/Resources']['/XObject']['/R2723']._data

def render(path,scale=2):
 doc=pdfium.PdfDocument(path);return doc[0].render(scale=scale).to_pil().convert('RGB')
before=np.asarray(render(source));after=render(out);after.save(O/'page-preview.png');a=np.asarray(after);diff=np.any(a!=before,axis=2)
# Three changed image bounds, lower caption, and old/new windbreak box are the only permitted regions.
allowed=[[47,265,219,376],[47,405,219,522],[55,498,220,535],[44,514,505,646]]
remaining=diff.copy()
for x,t,x2,b in allowed:remaining[int(t*2):int(b*2)+1,int(x*2):int(x2*2)+1]=False
assert not remaining.any(),f'Unexpected changed pixels: {remaining.sum()}'
assert not diff[248:480,90:440].any(),'Images 1 and 2 changed'
facing=PdfWriter();spread=facing.add_blank_page(W*2,H);spread.merge_page(PdfReader(left).pages[0]);spread.merge_transformed_page(result,Transformation().translate(W,0));fp=O/'Supports-Updated-Facing-Spread.pdf';facing.write(fp);render(fp,1).save(O/'facing-preview.png')
checks={'date':'2026-12-04','status':'Prepared for John’s review; not approved','logicalFolio':159,'physicalPageAfterApprovedTitleLeaf':161,'source':{'path':str(source.relative_to(R)),'sha256':sha(source)},'leftApprovedPage':{'path':str(left.relative_to(R)),'sha256':sha(left)},'files':[{'path':str(p.relative_to(R)),'sha256':sha(p),'bytes':p.stat().st_size} for p in [out,fp]],'images':images,'lowerPhotoWidthMm':new_width*25.4/72,'lowerPhotoHeightMm':new_height*25.4/72,'windbreakAndCaptionShiftDownMm':dy*25.4/72,'checks':['All original text-showing commands and extracted words retained','Original font encodings, type sizes and trim retained','Images 1 and 2 have exactly identical rendered pixels','No rendered pixels change outside the three requested photo areas, lower caption and moved windbreak box','Bottom photo left/right edges equal the pair above','Full frame retained, no cropping of braces or support feet','Changed photographs prepared in CMYK without downsampling','Facing spread pairs this page with the newly approved Beans and peas page'],'outsideAllowedChangedPixelCount':int(remaining.sum()),'next':'Visual page/spread review, then present to John; no full-book assembly or supplier action'}
(O/'CHECKS.json').write_text(json.dumps(checks,indent=2,ensure_ascii=False)+'\n');print(json.dumps({'lowerWidthMm':checks['lowerPhotoWidthMm'],'boxShiftMm':checks['windbreakAndCaptionShiftDownMm'],'checks':checks['checks']},indent=2))
