from pathlib import Path
from io import BytesIO
import hashlib,json,re,unicodedata,subprocess,importlib.util,shutil
import numpy as np
import pypdfium2 as pdfium
from pypdf import PdfReader,PdfWriter,Transformation
from pypdf.generic import NameObject,FloatObject
from reportlab.pdfgen.canvas import Canvas
R=Path(__file__).resolve().parents[3];D=R/'docs/publication/rotation-ph-brightness-2026-12-04';O=R/'output/pdf/rotation-ph-brightness-2026-12-04';assert not (D/'APPROVAL.json').exists(),'Approved proof: make a new revision'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assets=[D/'assets/Kale-Lightened.png',D/'assets/Soil-Test-Lightened.png',D/'assets/Applying-Lime-Lightened.png']
INPUT_HASHES={'output/pdf/rotation-ph-brightness-2026-12-04/baseline-142.pdf': 'f3f8cb4bd6edbca91eb18ec081f32732de65d797c675ae110eaff1b350904428', 'output/pdf/rotation-ph-brightness-2026-12-04/baseline-143.pdf': '4c9f2d3cfa01b0a185c099ed25e12d97c76b426cf4d80f4566cc24a3392be7eb', 'output/pdf/rotation-ph-brightness-2026-12-04/baseline-144.pdf': 'c348920a820701c2a01cc2cd0a693964c5b91c282c118700cbc9f10585fe1268', 'output/pdf/rotation-ph-brightness-2026-12-04/baseline-145.pdf': '4a61d99ca24a4246315331346f6a1da208cd51ee1186679ff01bcc63fa4d68de', 'docs/publication/rotation-ph-brightness-2026-12-04/assets/Kale-Lightened.png': '1e4e730206fb4a1fe964616cdf2ee4f136b3fc18eab6ff3c1e17e1bcce86b642', 'docs/publication/rotation-ph-brightness-2026-12-04/assets/Soil-Test-Lightened.png': '750a9e12396a30ba8ca6cf44ee4ebc462efbfb4bcad748495633dac478717743', 'docs/publication/rotation-ph-brightness-2026-12-04/assets/Applying-Lime-Lightened.png': 'ac00d94f5a50c6111a891e98cf2640d795d7e7671c913e198d5736997aaf4502', 'docs/publication/interior-revisions-2026-11-30/rotation-planning/copy.json': 'b4bde0411e5315fbed899ec08dc44e6a500dedc0c1858c7d38af49e27ba7a902', 'docs/publication/interior-revisions-2026-11-30/rotation-planning/build.py': '6d7d3270c547f05d29179a54ba8999757a5f672a2b970604649c055a41b80781', 'docs/publication/group-rotation-revision-2026-11-29/explanation/build.py': '0fe5c403e79b76c7d2ec8e91fcc30876d906bcf973a499d549a13119b71f1b19', 'docs/publication/interior-revisions-2026-11-30/colour-review/STAGED-PALETTES.json': '00ca8afdc7930131393fbf0aa9f8c78f5dfcf3d1267be4c58f9f64ecdf696fbc'}
for path,expected in INPUT_HASHES.items():assert sha(R/path)==expected,'Input changed: '+path
# Keep all original source/edit assets intact; prepare images separately for embedding.
c=Canvas(str(O/'photo-source-rgb.pdf'),pagesize=(400,400))
for path in assets:c.drawImage(str(path),0,0,400,400);c.showPage()
c.save()
subprocess.run(['/opt/homebrew/bin/gs','-q','-dNOSAFER','-dBATCH','-dNOPAUSE','-sDEVICE=pdfwrite','-dCompatibilityLevel=1.6','-sColorConversionStrategy=CMYK','-sOutputICCProfile='+str(R/'docs/publication/bookvault-print-ready/assets/ISOcoated_v2_300_eci.icc'),'-dDownsampleColorImages=false','-dDownsampleGrayImages=false','-dDownsampleMonoImages=false','-sOutputFile='+str(O/'photo-source-cmyk.pdf'),str(O/'photo-source-rgb.pdf')],check=True)
rgb=PdfReader(O/'photo-source-rgb.pdf');cmyk=PdfReader(O/'photo-source-cmyk.pdf')
# Refresh only Rotation 142–143 with the exact already-authorised December wording.
owner=R/'docs/publication/interior-revisions-2026-11-30/rotation-planning/build.py';spec=importlib.util.spec_from_file_location('rotation_current',owner);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
control=O/'rotation-current-copy';control.mkdir(exist_ok=True);module.O=control;module.m.O=control
layout_checks=[module.Page(142).first(),module.Page(143).second()];assert not any(c['violations'] for c in layout_checks)
normal=lambda s:re.sub(r'\s+','',unicodedata.normalize('NFKC',s))
for n in [142,143]:
 old=PdfReader(O/f'baseline-{n}.pdf').pages[0].extract_text().replace('Perennials &\nMushrooms','Perennial Crops').replace('Perennials & Mushrooms','Perennial Crops')
 old=old.replace('Crop groups: useful examples','Main vegetable families').replace('the six rotating groups into four blocks.','the six rotating groups into the four traditional blocks.')
 actual=PdfReader(control/f'Rotation-{n}.pdf').pages[0].extract_text();assert normal(old)==normal(actual),f'Unintended wording change on {n}'
assert not layout_checks[1].get('appendix_note_included',False)
p142=O/'Vegetable-Guru-Rotation-Planning-142.pdf';shutil.copy2(control/'Rotation-142.pdf',p142)
# Kale image replacement preserves all current-copy native page commands and clipping.
w=PdfWriter();p=w.add_page(PdfReader(control/'Rotation-143.pdf').pages[0]);target='/FormXob.0e498c66c1b1e0020e25bef3ec5497b1';assert target in p['/Resources']['/XObject']
image=next(iter(rgb.pages[0]['/Resources']['/XObject'].values())).get_object();p['/Resources']['/XObject'][NameObject(target)]=w._add_object(image.clone(w));p143=O/'Vegetable-Guru-Rotation-Planning-143.pdf';w.write(p143)
# The two pH image frames retain exact current bounds. All typography/other artwork stays byte-native.
source=PdfReader(O/'baseline-144.pdf').pages[0];w=PdfWriter();p=w.add_page(source);H=float(p.mediabox.height)
boxes=[[340.8180945192455,H-446.9294692491774,462.43159961201593,H-365.13198244740613],[340.8180945192455,H-236.05704914552857,462.43159961201593,H-155.00999800248917]]
ops=p.get_contents().operations;prefix=[]
for i,box in enumerate(boxes):
 obj=next(iter(cmyk.pages[i+1]['/Resources']['/XObject'].values())).get_object();name=NameObject('/BrightPhoto'+str(i));p['/Resources']['/XObject'][name]=w._add_object(obj.clone(w));x,t,x2,b=box
 prefix += [([],b'q'),([FloatObject(v) for v in [x2-x,0,0,b-t,x,H-b]],b'cm'),([name],b'Do'),([],b'Q')]
stream=p.get_contents();stream.operations=ops+prefix;p.replace_contents(stream);p144=O/'Vegetable-Guru-Testing-and-Adjusting-pH.pdf';w.write(p144)
def render(path,scale=2):
 doc=pdfium.PdfDocument(path);return doc[0].render(scale=scale).to_pil().convert('RGB')
def shows(p):return [(str(a),op) for a,op in p.get_contents().operations if op in [b'Tj',b'TJ']]
checks=[]
for n,path,before_path,allowed in [(143,p143,control/'Rotation-143.pdf',[[152,121,209,177]]),(144,p144,O/'baseline-144.pdf',[[340,232,464,317],[340,443,464,527]])]:
 before=PdfReader(before_path).pages[0];after=PdfReader(path).pages[0];assert shows(before)==shows(after);assert normal(before.extract_text())==normal(after.extract_text());assert list(before.mediabox)==list(after.mediabox)
 a=np.asarray(render(before_path));im=render(path);b=np.asarray(im);d=np.any(a!=b,axis=2);rem=d.copy()
 for x,t,x2,y2 in allowed:rem[int(t*2):int(y2*2)+1,int(x*2):int(x2*2)+1]=False
 assert not rem.any(),(n,int(rem.sum()));im.save(O/f'page-{n}.png');checks.append({'folio':n,'textCommandsUnchanged':True,'noChangedPixelsOutsideTargetPhotos':True})
render(p142).save(O/'page-142.png')
combined=PdfWriter()
for path in [p143,p144]:combined.append(path)
review=O/'Vegetable-Guru-Remaining-Photo-Brightness-Review.pdf';combined.add_metadata({'/Title':'The Vegetable Guru — Remaining photograph brightness review','/Author':'John Lennon'});combined.write(review)
for left,right,label in [(p142,p143,'Rotation'),(p144,O/'baseline-145.pdf','pH')]:
 lp=PdfReader(left).pages[0];rp=PdfReader(right).pages[0];W,H=float(lp.mediabox.width),float(lp.mediabox.height);w=PdfWriter();s=w.add_blank_page(W*2,H);s.merge_page(lp);s.merge_transformed_page(rp,Transformation().translate(W,0));out=O/f'{label}-Facing-Spread.pdf';w.write(out);render(out,1).save(O/f'{label}-facing.png')
report={'date':'2026-12-04','status':'Prepared for John’s review; not approved','scope':'Three mild brightness edits; picture dimensions, crops and positions unchanged. Saved author-approved Rotation wording carried forward. No full-book or Kindle rebuild.','logicalFolios':[142,143,144],'physicalPagesAfterTitleLeaf':[144,145,146],'checks':checks,'rotationLayoutChecks':[{k:c[k] for k in ['folio','content_bottom_mm','violations','images']} for c in layout_checks],'savedWordingIncluded':['Perennial Crops','Main vegetable families','The table shows one practical way to fit the six rotating groups into the four traditional blocks.'],'phImageBoundsPtFromTop':boxes,'files':[{'path':str(p.relative_to(R)),'sha256':sha(p),'bytes':p.stat().st_size} for p in [p142,p143,p144,review]],'copySource':{'path':str((owner.parent/'copy.json').relative_to(R)),'sha256':sha(owner.parent/'copy.json')}}
(O/'CHECKS.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(json.dumps({'checks':checks,'files':report['files']},indent=2))
