from pathlib import Path
from io import BytesIO
import hashlib,json
import numpy as np
import pypdfium2 as pdfium
from pypdf import PdfReader,PdfWriter,Transformation
from pypdf.generic import FloatObject,NameObject,TextStringObject
from reportlab.lib.units import mm
R=Path(__file__).resolve().parents[3]
SOURCE=R/'output/pdf/channel-portrait-search-2026-12-04/Introduction-Option-C.pdf'
assert not (Path(__file__).parent/'APPROVAL.json').exists(), 'Approved component: create a new revision.'
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == 'bfd5d52f25a245e9f9fa65a80581efea68abfc8d51b1f41d915419ab24a797ab'
OUT=R/'output/pdf/introduction-channel-c-wider-2026-12-04';OUT.mkdir(exist_ok=True)
SHAPE=[['M',130,-14.72],['C',105,-7.36,100,14.72,105,39.56],['C',106,49,108,57,113,64],['C',126,77,157,82,183,78],['C',216,74,232,43,216,10.12],['C',200,-22.08,155,-31.28,130,-14.72]]
x,top,h=58,0,80;w=h*16/9
writer=PdfWriter(clone_from=SOURCE);p=writer.pages[0];H=float(p.mediabox.height);stream=p.get_contents();ops=stream.operations
assert ops[38][1]==b'm' and ops[43][1]==b'h'
path=[]
for cmd in SHAPE:
 vals=[v*mm if i%2==0 else H-v*mm for i,v in enumerate(cmd[1:])]
 path.append(([FloatObject(v) for v in vals],b'm' if cmd[0]=='M' else b'c'))
ops[38:43]=path
j=next(i for i,(a,o) in enumerate(ops) if o==b'Do' and a==['/FormXob.cea31e2c832eee320cb7a5b5285e5b88'])
ops[j-1]=([FloatObject(v) for v in [w*mm,0,0,h*mm,x*mm,H-(top+h)*mm]],b'cm')
for caption in ['Still from the author\x01s','YouTube channel 2026']:
 j=next(i for i,(a,o) in enumerate(ops) if o==b'Tj' and a==[caption]);k=next(i for i in range(j,-1,-1) if ops[i][1]==b'Tm');a=list(ops[k][0]);a[4]=FloatObject(float(a[4])+14*mm);a[5]=FloatObject(float(a[5])+12*mm);ops[k]=(a,b'Tm')
stream.operations=ops;p.replace_contents(stream)
p['/Resources']['/Properties']['/VGIntroLayer2'][NameObject('/Name')]=TextStringObject('02 Channel portrait C - wider view with seeds')
writer.add_metadata({'/Title':'The Vegetable Guru - Introduction - portrait C with seed packets','/Author':'John Lennon','/Subject':'Wider field of view, shallower oval and raised caption. Unretouched source frame, native text and lower photograph retained. Review only.'})
output=OUT/'Vegetable-Guru-Introduction-C-With-Seed-Packets.pdf';writer.write(output)
result=PdfReader(output).pages[0];original=PdfReader(SOURCE).pages[0]
assert result.extract_text()==original.extract_text()
for name,ref in original['/Resources']['/XObject'].items():assert ref.get_object()._data==result['/Resources']['/XObject'][name].get_object()._data

def render(file,scale=2):
 d=pdfium.PdfDocument(file);return d[0].render(scale=scale).to_pil().convert('RGB')
before=render(SOURCE);after=render(output);changed=np.any(np.asarray(before)!=np.asarray(after),axis=2);outside=changed.copy();outside[:600,560:]=False;assert not outside.any();after.save(OUT/'introduction-c-with-seeds.png')
facing=PdfWriter();spread=facing.add_blank_page(float(p.mediabox.width)*2,H);spread.merge_transformed_page(result,Transformation().translate(float(p.mediabox.width),0));facing.write(OUT/'Facing-Blank-and-Introduction.pdf');render(OUT/'Facing-Blank-and-Introduction.pdf',1).save(OUT/'facing-spread.png')
# Sample the curve to check the native body-text clearances. No paragraph reflow.
points=[];last=None
for cmd in SHAPE:
 if cmd[0]=='M':last=cmd[1:];points.append(last);continue
 a=last;b=cmd[1:3];c=cmd[3:5];d=cmd[5:7]
 for i in range(1,401):
  t=i/400;s=1-t;points.append([s*s*s*a[k]+3*s*s*t*b[k]+3*s*t*t*c[k]+t*t*t*d[k] for k in [0,1]])
 last=d
layout=json.loads((R/'docs/publication/artwork-proposals/2026-11-25-introduction-oval-layout-01/Layout.json').read_text())
clear=[]
for line in layout['lines']:
 if line['baseline']>84:continue
 xs=[]
 for y in np.linspace(line['baseline']-3.8,line['baseline']+1,40):
  for a,b in zip(points,points[1:]+points[:1]):
   if (a[1]<=y<b[1]) or (b[1]<=y<a[1]):xs.append(a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]))
 if xs:clear.append({'baselineMm':line['baseline'],'clearanceMm':min(xs)-line['x']-line['width']})
assert min(r['clearanceMm'] for r in clear)>3.5,clear
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
report={'date':'2026-12-04','status':'Wider C requested; new crop awaiting review','sourcePage':{'path':str(SOURCE.relative_to(R)),'sha256':sha(SOURCE)},'output':{'path':str(output.relative_to(R)),'sha256':sha(output)},'sourceImage':'output/pdf/channel-portrait-search-2026-12-04/stills/C-00018.000.png','imagePlacementMm':{'x':x,'top':top,'width':w,'height':h,'nativePixels':[1920,1080],'ppi':1080/(h/25.4)},'ovalMm':SHAPE,'captionMoveMm':{'right':14,'up':12},'bodyClearances':clear,'checks':['Exact native text unchanged','All original image streams unchanged, including lower 1991 photograph','Rendered differences confined to upper image/oval/caption','Body positions and fonts retained; minimum measured photo clearance exceeds 3.5 mm'],'scope':'No image generation, retouching, full-book assembly or upload.'}
(OUT/'CHECKS.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'output':str(output),'minimumBodyClearanceMm':min(r['clearanceMm'] for r in clear)},indent=2))
