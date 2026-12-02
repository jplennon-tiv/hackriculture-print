"""Replace three proven legacy paper fills in native composite-page vectors."""
from pathlib import Path
from collections import Counter
import hashlib,json
from pypdf import PdfReader,PdfWriter
from pypdf.generic import ContentStream,FloatObject
import pypdfium2 as pdfium

D=Path(__file__).resolve().parent;R=D.parents[3];O=R/'output/pdf/group-rotation-revision-2026-11-29/palette'
rows=json.loads((D/'PAGE-MAP.json').read_text());path=R/rows[0]['componentFile']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before=sha(path);reader=PdfReader(path);writer=PdfWriter();writer.append(reader)
# These are independently observed flat paper codes from source-vector masks
# matched against the current CMYK images, not a range of light colours.
tokens={'Stalks & Shoots':(17,4,16,0),'Salads & Leaves':(14,3,24,0),'Onion Family':(6,14,5,0)}
old_rgb={'Stalks & Shoots':(241,246,242),'Salads & Leaves':(244,247,237),'Onion Family':(250,243,246)}
proof=Counter()
for image in json.loads((D/'PAINT-CHECKS.json').read_text()):
 for role in image['roles']:
  if role['role']=='paper':
   assert tuple(role['oldFlatCMYK'])==tokens[image['oldGroup']]
   proof[image['oldGroup']]+=1
assert set(proof)==set(tokens)
seen=set();changes=[]
def walk(obj,counts):
 ref=obj.indirect_reference;key=ref.idnum if ref else id(obj)
 if key in seen:return
 seen.add(key);stream=obj.get_contents()if hasattr(obj,'get_contents')else ContentStream(obj,writer);out=[]
 for args,op in stream.operations:
  if op in [b'k',b'rg']:
   for name,colour in (tokens.items()if op==b'k'else old_rgb.items()):
    if len(args)==len(colour)and max(abs(float(v)-c/255)for v,c in zip(args,colour))<.00006:
     args=[FloatObject(v/255)for v in (255,248,233)];op=b'rg';counts[name]+=1;break
  out.append((args,op))
  if op==b'Do':
   child=obj['/Resources']['/XObject'][args[0]].get_object()
   if child.get('/Subtype')=='/Form':walk(child,counts)
 stream.operations=out
 if hasattr(obj,'replace_contents'):obj.replace_contents(stream)
 else:obj.set_data(stream.get_data())
for row in rows:
 counts=Counter();walk(writer.pages[row['componentIndex']],counts)
 if counts:
  row['changes']['nativePaperFills']=dict(counts);changes.append(dict(baselineFolio=row['baselineFolio'],componentIndex=row['componentIndex'],fills=dict(counts)))
tmp=path.with_name(path.stem+'-paper.pdf');writer.write(tmp);tmp.replace(path)
(D/'PAGE-MAP.json').write_text(json.dumps(rows,indent=2)+'\n')
(D/'NATIVE-PAPER-CHECKS.json').write_text(json.dumps(dict(beforeSHA256=before,afterSHA256=sha(path),explicitSourceTokens={k:list(v)for k,v in tokens.items()},sourceImageConfirmations=dict(proof),tolerance=.00006,newPaperRGB='#fff8e9',changedPages=changes),indent=2)+'\n')
delivery=json.loads((D/'DELIVERY.json').read_text());delivery.update(sha256=sha(path),bytes=path.stat().st_size,nativePaperCorrectedFolios=[x['baselineFolio']for x in changes]);(D/'DELIVERY.json').write_text(json.dumps(delivery,indent=2)+'\n')
doc=pdfium.PdfDocument(path)
for row in changes:
 pg=doc[row['componentIndex']];bm=pg.render(scale=1.5);bm.to_pil().save(O/f'after-{row["baselineFolio"]}.png');bm.close();pg.close()
print(json.dumps(changes,indent=2))
