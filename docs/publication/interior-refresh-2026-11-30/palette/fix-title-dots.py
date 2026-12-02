"""Recolour only the isolated native terminal dot on each guide opening title."""
from pathlib import Path
import hashlib,json
from pypdf import PdfReader,PdfWriter
from pypdf.generic import FloatObject
from pypdf._text_extraction import mult
import pypdfium2 as pdfium

D=Path(__file__).resolve().parent;R=D.parents[3];O=R/'output/pdf/interior-refresh-2026-11-30/palette'
rows=json.loads((D/'PAGE-MAP.json').read_text());path=R/rows[0]['componentFile']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before=sha(path);themes={x['group']:x for x in json.loads((R/'docs/publication/interior-revisions-2026-11-30/colour-review/STAGED-PALETTES.json').read_text())}
reader=PdfReader(path);writer=PdfWriter();writer.append(reader);changes=[]
for row in rows:
 if row['kind']!='vegetable' or row['baselineFolio']%2:continue
 page=writer.pages[row['componentIndex']];targets=[]
 def visit(text,cm,tm,font,size):
  x,y=mult(tm,cm)[4:]
  if text.strip()=='.' and size>20 and y>580 and 'LilitaOne'in str((font or {}).get('/BaseFont','')):
   targets.append(dict(text=text,x=x,y=y,font=str(font.get('/BaseFont')),size=size))
 page.extract_text(visitor_text=visit)
 assert len(targets)==1,(row['key'],targets)
 target=targets[0];stream=page.get_contents();out=[];cm=[1,0,0,1,0,0];tm=cm[:];stack=[];block=None;points=[];font_size=0;found=0
 colour=themes[row['category']]['accent'];rgb=[FloatObject(int(colour[i:i+2],16)/255)for i in (1,3,5)]
 for args,op in stream.operations:
  if op==b'BT':block=[];points=[];tm=[1,0,0,1,0,0]
  if block is not None:block.append((args,op))
  else:out.append((args,op))
  if op==b'q':stack.append(cm[:])
  elif op==b'Q':cm=stack.pop()
  elif op==b'cm':cm=mult(list(map(float,args)),cm)
  elif op==b'Tm':tm=list(map(float,args))
  elif op==b'Tf':font_size=float(args[1])
  elif op in [b'Td',b'TD']:tm=mult([1,0,0,1,float(args[0]),float(args[1])],tm)
  elif op in [b'Tj',b'TJ']:points.append((*mult(tm,cm)[4:],font_size))
  elif op==b'ET':
   matches=[p for p in points if abs(p[0]-target['x'])<.001 and abs(p[1]-target['y'])<.001 and abs(p[2]-target['size'])<.001]
   if matches:
    assert len(points)==1 and len(matches)==1,(row['key'],points)
    found+=1;out.append(([],b'q'))
    for a,o in block:
     if o in [b'Tj',b'TJ']:out.append((rgb,b'rg'))
     out.append((a,o))
    out.append(([],b'Q'))
   else:out.extend(block)
   block=None
 assert found==1,(row['key'],found)
 stream.operations=out;page.replace_contents(stream)
 row['changes']['terminalTitleDotAccent']=colour
 changes.append(dict(baselineFolio=row['baselineFolio'],componentIndex=row['componentIndex'],key=row['key'],category=row['category'],newAccent=colour,target=target,nativeGlyphRetained=True))
assert len(changes)==44
tmp=path.with_name(path.stem+'-dots.pdf');writer.write(tmp);tmp.replace(path)
(D/'PAGE-MAP.json').write_text(json.dumps(rows,indent=2)+'\n')
(D/'TITLE-DOT-CHECKS.json').write_text(json.dumps(dict(beforeSHA256=before,afterSHA256=sha(path),scope='Only isolated title-terminal native dot text blocks; font, glyph, size, text matrix and page position unchanged.',changes=changes),indent=2)+'\n')
delivery=json.loads((D/'DELIVERY.json').read_text());delivery.update(sha256=sha(path),bytes=path.stat().st_size,terminalTitleDotFolios=[x['baselineFolio']for x in changes]);(D/'DELIVERY.json').write_text(json.dumps(delivery,indent=2)+'\n')
doc=pdfium.PdfDocument(path)
for row in changes:
 pg=doc[row['componentIndex']];bm=pg.render(scale=1.5);bm.to_pil().save(O/f'after-{row["baselineFolio"]}.png');bm.close();pg.close()
print(json.dumps({'pages':len(changes),'sha256':sha(path),'bytes':path.stat().st_size}))
