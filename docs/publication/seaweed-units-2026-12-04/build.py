from pathlib import Path
from io import BytesIO
import json,hashlib,re,subprocess,shutil
import numpy as np
import pypdfium2 as pdfium
from pypdf import PdfReader,PdfWriter,Transformation
from pypdf.generic import ArrayObject,ByteStringObject,FloatObject
R=Path(__file__).resolve().parents[3];D=R/'docs/publication/seaweed-units-2026-12-04';O=R/'output/pdf/seaweed-units-2026-12-04';O.mkdir(parents=True,exist_ok=True)
assert not (D/'APPROVAL.json').exists(),'Approved component: create a new revision.'
for n in [140,141]:
 target=O/f'baseline-{n}.pdf'
 if not target.exists():shutil.copy2(R/f'tmp/pdfs/seaweed-units-2026-12-04/baseline-{n}.pdf',target)
SOURCE=O/'baseline-141.pdf';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();source_hash=sha(SOURCE)
assert source_hash=='df2c2e29bdec781d6247fea867f5778c4df8e17f6370ac15903fe44c17d98a0a', 'Baseline changed: review before rebuilding'
node='/Users/johnlennon/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node'
program="import {readNutrientCycleCopy,nutrientCopyPath} from './scripts/lib/nutrient-cycle-copy.mjs'; import fs from 'node:fs'; import crypto from 'node:crypto'; console.log(JSON.stringify({source:nutrientCopyPath,sha256:crypto.createHash('sha256').update(fs.readFileSync(nutrientCopyPath)).digest('hex'),editions:Object.fromEntries(['imperial','metric'].map(unit=>[unit,readNutrientCycleCopy(unit)]))}));"
resolved=json.loads(subprocess.check_output([node,'--input-type=module','-e',program],cwd=R,text=True))
assert resolved['sha256']=='bfc60b53632cb2b1d7ef11d486439b8ed5698e2681b3e78b90a441cc0ece999d', 'Source copy changed: review and rebase this focused revision'
source=PdfReader(SOURCE).pages[0];font=source['/Resources']['/Font']['/R2434'].get_object();cmap=font['/ToUnicode'].get_object().get_data().decode();decode={}
for lo,hi,value in re.findall(r'<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>',cmap):
 for code in range(int(lo,16),int(hi,16)+1):decode[code]=chr(int(value,16)+code-int(lo,16))
encode={v:k for k,v in decode.items()};ops=source.get_contents().operations
raw=lambda s:bytes(s) if isinstance(s,bytes) else s.get_original_bytes()
def text_at(i):return ''.join(decode[b] for s in ops[i][0][0] if isinstance(s,(str,bytes)) for b in raw(s))
oldline=text_at(226)+text_at(228)
assert oldline=='potassium, trace nutrients and organic matter. Pile it up to 6 inches / 15 cm deep',oldline
# Reuse source-font kerning pairs; no new fonts or raster text are introduced.
pairs={}
for i in range(218,235):
 a,op=ops[i]
 if op!=b'TJ':continue
 last=None;adjust=0
 for atom in a[0]:
  if isinstance(atom,(str,bytes)):
   for byte in raw(atom):
    if last is not None and abs(adjust)<100:pairs[(last,byte)]=adjust
    last=byte;adjust=0
  else:adjust+=float(atom)
def array_for(text):
 codes=[encode[c] for c in text];a=[]
 for i,code in enumerate(codes):
  if i and (kern:=pairs.get((codes[i-1],code),0)):a.append(FloatObject(kern))
  a.append(ByteStringObject(bytes([code])))
 return ArrayObject(a)
def width(text):
 codes=[encode[c] for c in text]
 return (sum(float(font['/Widths'][code-int(font['/FirstChar'])]) for code in codes)-sum(pairs.get(pair,0) for pair in zip(codes,codes[1:])))*9.45/1000

def render(p,scale=2):
 d=pdfium.PdfDocument(p);return d[0].render(scale=scale).to_pil().convert('RGB')
before=np.asarray(render(SOURCE));reports=[];combined=PdfWriter()
for units,copy in resolved['editions'].items():
 depth=copy['measurements']['seaweedDepth'][units];body=next(e['text'] for e in copy['examples'] if e['key']=='seaweed')
 assert 'Pile it up to '+depth+' deep' in body and '{' not in body
 line=oldline.replace('6 inches / 15 cm',depth);assert width(line)<348
 writer=PdfWriter();writer.add_page(source);page=writer.pages[0];stream=page.get_contents();newops=stream.operations;assert newops[226][1]==newops[228][1]==b'TJ'
 newops[226]=([array_for(line)],b'TJ');newops[228]=([ArrayObject()],b'TJ');stream.operations=newops;page.replace_contents(stream)
 label='Traditional' if units=='imperial' else 'Metric';out=O/f'Vegetable-Guru-Nutrient-Cycles-{label}.pdf';writer.add_metadata({'/Title':f'The Vegetable Guru - Nutrient cycles - {label}','/Author':'John Lennon','/Subject':f'Seaweed depth resolved from source JSON: {depth}. Folio 141; staged print correction.'});writer.write(out)
 result=PdfReader(out).pages[0];actual=result.extract_text();expected=source.extract_text().replace(oldline,line);assert actual==expected,(units,actual[-1300:])
 assert '6 inches / 15 cm' not in actual
 other='15 cm' if units=='imperial' else '6 inches';assert other not in actual
 assert result['/Resources']['/Font']['/R2434']['/ToUnicode'].get_data()==font['/ToUnicode'].get_data()
 for name,ref in source['/Resources']['/XObject'].items():assert ref.get_object()._data==result['/Resources']['/XObject'][name].get_object()._data
 after=render(out);diff=np.any(before!=np.asarray(after),axis=2);outside=diff.copy();outside[1185:1230,300:1015]=False;assert not outside.any(),units
 yy,xx=np.where(diff);after.save(O/f'{units}.png');combined.append(out,outline_item=label+' - '+depth)
 facing=PdfWriter();w,h=float(page.mediabox.width),float(page.mediabox.height);spread=facing.add_blank_page(w*2,h);spread.merge_page(PdfReader(O/'baseline-140.pdf').pages[0]);spread.merge_transformed_page(result,Transformation().translate(w,0));fp=O/f'facing-{units}.pdf';facing.write(fp);render(fp,1).save(O/f'facing-{units}.png')
 reports.append({'units':units,'label':label,'depth':depth,'pdf':str(out.relative_to(R)),'sha256':sha(out),'bytes':out.stat().st_size,'line':line,'lineWidthPt':width(line),'changedPixelBoundsAt144dpi':[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]})
review=O/'Vegetable-Guru-Nutrient-Cycles-Both-Editions.pdf';combined.add_metadata({'/Title':'The Vegetable Guru - Seaweed measurement correction - Traditional then Metric','/Author':'John Lennon'});combined.write(review)
assert sha(SOURCE)==source_hash;assert sha(Path(resolved['source']))==resolved['sha256']
report={'date':'2026-12-04','status':'Both-edition source-linked corrections prepared; page review pending','folio':141,'physicalPageAfterApprovedNewTitleLeaf':143,'sourceCopy':{'path':resolved['source'],'sha256':resolved['sha256']},'baseline':{'path':str(SOURCE.relative_to(R)),'sha256':source_hash,'fullBookPath':'output/pdf/interior-corrected-refresh-2026-11-30/Vegetable-Guru-Interior-Corrected-2026-11-30.pdf','fullBookSha256':'6ce7fb8dc59e91136e27c67d45698c4cbe1f04c062793b1f58dc2a86ef97979b'},'editions':reports,'review':{'path':str(review.relative_to(R)),'sha256':sha(review)},'checks':['Both native text outputs match their source-resolved depth','No dual depth or unresolved token in either page','Only the target line changes; all other rendered pixels match the original','All image streams unchanged; original embedded font and its encoding retained','Original header, photos, colours, native type, folio and corrected rotation reference remain','Both pages retain original line breaks and fit the body column'],'scope':'Staged native print components only; full book and submitted Kindle files unchanged'}
(O/'CHECKS.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(json.dumps({'review':report['review'],'editions':reports},indent=2))
