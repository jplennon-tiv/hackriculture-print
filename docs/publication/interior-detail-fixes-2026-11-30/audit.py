"""Read-only whole-book rendering sweep and review-contact generation."""
from pathlib import Path
import io,json,hashlib,math
import numpy as np
from PIL import Image,ImageDraw
from pypdf import PdfReader
from pypdf.generic import ContentStream
from pypdf._text_extraction import mult
import pypdfium2 as pdfium
D=Path(__file__).resolve().parent;R=D.parents[2];O=R/'output/pdf/interior-detail-fixes-2026-11-30/audit';O.mkdir(parents=True,exist_ok=True)
SRC=R/'output/pdf/interior-refresh-2026-11-30/Vegetable-Guru-Interior-Refresh-2026-11-30.pdf';RGB=R/'output/pdf/whole-book-order-preview/the-vegetable-guru-order-preview.pdf'
full=PdfReader(SRC);orig=PdfReader(RGB);doc=pdfium.PdfDocument(SRC);W,H=185*72/25.4,240*72/25.4;BW,BH=191*72/25.4,246*72/25.4;B=3*72/25.4
index=json.loads((R/'output/pdf/interior-refresh-2026-11-30/palette/masks/image-source-index.json').read_text())
specs={r['baselineFolio']:r for r in json.loads((R/'docs/publication/interior-refresh-2026-11-30/palette/PAGE-MAP.json').read_text())}

def placements(obj,m=(1,0,0,1,0,0),resources=None):
 resources=obj.get('/Resources',resources);cs=obj.get_contents() if hasattr(obj,'get_contents') else ContentStream(obj,obj.indirect_reference.pdf);stack=[];found=[]
 if cs is None:return []
 for args,op in cs.operations:
  if op==b'q':stack.append(m)
  elif op==b'Q':m=stack.pop()
  elif op==b'cm':m=mult(tuple(map(float,args)),m)
  elif op==b'Do':
   child=resources['/XObject'][args[0]].get_object()
   if child.get('/Subtype')=='/Image':found.append((str(args[0]),child,m))
   elif child.get('/Subtype')=='/Form':found.extend(placements(child,mult(tuple(map(float,child.get('/Matrix',[1,0,0,1,0,0]))),m),resources))
 return found

def point(x,y,m):return (x*m[0]+y*m[2]+m[4],x*m[1]+y*m[3]+m[5])
def box(m):
 ps=[point(x,y,m) for x,y in [(0,0),(1,0),(1,1),(0,1)]];xs,ys=zip(*ps);return [min(xs),H-max(ys),max(xs),H-min(ys)]
sourcepos={};records=[];crops=[];pageimages={}
for f in range(1,171):
 pg=doc[f-1];bm=pg.render(scale=1.75);im=bm.to_pil().convert('RGB').copy();bm.close();pg.close();im.save(O/f'page-{f:03d}.jpg',quality=92)
 placements_current=placements(full.pages[f-1]);art=[];seen=set();strips=[]
 for name,obj,m in placements_current:
  width,height=int(obj['/Width']),int(obj['/Height'])
  if width>4000 and height<100 or height>4000 and width<100:strips.append({'name':name,'bounds':box(m)})
  if name.startswith('/PalettePaint'):continue
  digest=hashlib.sha256(obj._data).hexdigest()
  if digest not in index:continue
  of=index[digest]['folios'][0]
  if of not in sourcepos:sourcepos[of]=placements(orig.pages[of+1])
  for n,o,sm in sourcepos[of]:
   # Raster illustrations and season symbols: native source dimensions stay.
   sm=mult(sm,(1/BW,0,0,1/BH,B/BW,B/BH));dest=mult(sm,m);b=box(dest)
   if b[2]-b[0]<12 or b[3]-b[1]<12:continue
   if b[2]<0 or b[0]>W or b[3]<0 or b[1]>H:continue
   k=tuple(round(v,1) for v in b)
   if k in seen:continue
   seen.add(k);bb=[max(0,b[0]-1),max(0,b[1]-1),min(W,b[2]+1),min(H,b[3]+1)]
   if bb[2]<=bb[0] or bb[3]<=bb[1]:continue
   crop=im.crop(tuple(round(v*1.75) for v in bb));crop.thumbnail((224,224))
   target=O/f'art-{f:03d}-{len(art)+1:02d}.png';crop.save(target)
   item={'folio':f,'originalFolio':of,'sourceImage':n,'sourceSize':[int(o['/Width']),int(o['/Height'])],'bounds':b,'file':target.name};art.append(item);crops.append(item)
 records.append({'folio':f,'category':specs.get(f,{}).get('category'),'imageRegions':art,'bleedStrips':strips,'paletteConverted':f in specs})
 if f%20==0:print('Audited through',f,flush=True)
# Enlarged image-only contacts, including all placements rather than one example.
for start in range(0,len(crops),20):
 items=crops[start:start+20];sheet=Image.new('RGB',(1200,1040),'#dedede');dr=ImageDraw.Draw(sheet)
 for j,it in enumerate(items):
  x=j%5*240;y=j//5*260;im=Image.open(O/it['file']);sheet.paste(im,(x+(240-im.width)//2,y+28));dr.text((x+8,y+7),f"p{it['folio']} {it['sourceImage']}",fill='black')
 sheet.save(O/f'images-{start//20+1:02d}.jpg',quality=94)
# Six enlarged page details per category, automatically include every category.
for f in specs:
 im=Image.open(O/f'page-{f:03d}.jpg');im.crop((0,0,im.width,round(im.height*.25))).save(O/f'header-{f:03d}.jpg',quality=94)
(D/'AUDIT-INVENTORY.json').write_text(json.dumps({'source':str(SRC),'sourceSHA256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'renderedPages':170,'palettePages':len(specs),'artRegions':len(crops),'pages':records},indent=2)+'\n')
print('Completed 170-page read-only sweep; image regions',len(crops),flush=True)
