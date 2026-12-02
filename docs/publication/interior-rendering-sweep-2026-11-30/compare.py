"""Paired page and image review, respecting the source-page clipping rectangles."""
from pathlib import Path
import json,hashlib,collections,math,html
from PIL import Image,ImageDraw
from pypdf import PdfReader
from pypdf.generic import ContentStream
from pypdf._text_extraction import mult
import pypdfium2 as pdfium
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3,landscape
from reportlab.lib.utils import ImageReader

D=Path(__file__).resolve().parent;R=D.parents[2];O=R/'output/pdf/interior-rendering-sweep-2026-11-30'
I=O/'image-pairs';I.mkdir(exist_ok=True);C=O/'comparison-packs';C.mkdir(exist_ok=True)
change=json.loads((D/'PAGE-CHANGES.json').read_text());assert len(change['pages'])==129
SRC=R/'output/pdf/interior-refresh-2026-11-30/Vegetable-Guru-Interior-Refresh-2026-11-30.pdf'
RGB=R/'output/pdf/whole-book-order-preview/the-vegetable-guru-order-preview.pdf'
current=PdfReader(SRC);original=PdfReader(RGB);before=pdfium.PdfDocument(SRC)
index=json.loads((R/'output/pdf/interior-refresh-2026-11-30/palette/masks/image-source-index.json').read_text())
W,H=185*72/25.4,240*72/25.4;B=3*72/25.4;BW,BH=W+2*B,H+2*B;ID=(1,0,0,1,0,0)
def point(x,y,m):return (x*m[0]+y*m[2]+m[4],x*m[1]+y*m[3]+m[5])
def rect(r,m=ID):
 ps=[point(x,y,m) for x,y in [(r[0],r[1]),(r[0],r[3]),(r[2],r[1]),(r[2],r[3])]]
 xs,ys=zip(*ps);return (min(xs),min(ys),max(xs),max(ys))
def intersect(a,b):return (max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3]))
def nonempty(r):return r[2]>r[0] and r[3]>r[1]
def placed(obj,m=ID,clip=(0,0,W,H),depth=0):
 assert depth<30
 stack=[];points=[];pending=False;found=[];resources=obj.get('/Resources',{})
 cs=obj.get_contents() if hasattr(obj,'get_contents') else ContentStream(obj,obj.indirect_reference.pdf)
 if cs is None:return found
 for a,op in cs.operations:
  if op==b'q':stack.append((m,clip))
  elif op==b'Q':m,clip=stack.pop()
  elif op==b'cm':m=mult(tuple(map(float,a)),m)
  elif op==b're':
   x,y,w,h=map(float,a);r=rect((x,y,x+w,y+h),m);points.extend([(r[0],r[1]),(r[2],r[3])])
  elif op in (b'm',b'l',b'c',b'v',b'y'):
   for j in range(0,len(a),2):points.append(point(float(a[j]),float(a[j+1]),m))
  elif op in (b'W',b'W*'):pending=True
  elif op in (b'n',b'f',b'f*',b'F',b'S',b's',b'B',b'B*',b'b',b'b*'):
   if pending and points:
    xs,ys=zip(*points);clip=intersect(clip,(min(xs),min(ys),max(xs),max(ys)))
   points=[];pending=False
  elif op==b'Do' and nonempty(clip):
   child=resources['/XObject'][a[0]].get_object()
   if child.get('/Subtype')=='/Image':found.append((str(a[0]),child,m,clip))
   elif child.get('/Subtype')=='/Form':
    cm=mult(tuple(map(float,child.get('/Matrix',ID))),m)
    subclip=intersect(clip,rect(tuple(map(float,child['/BBox'])),cm)) if '/BBox' in child else clip
    found.extend(placed(child,cm,subclip,depth+1))
 return found
def raster(doc,idx,scale=4):
 p=doc[idx];b=p.render(scale=scale);im=b.to_pil().convert('RGB').copy();b.close();p.close();return im

source_positions={};pages=[];groups=collections.OrderedDict()
for j,row in enumerate(change['pages']):
 f=row['folio'];items=[];seen=set()
 for name,obj,m,clip in placed(current.pages[f-1]):
  if name.startswith('/PalettePaint'):continue
  digest=hashlib.sha256(obj._data).hexdigest()
  if digest not in index:continue
  sf=index[digest]['folios'][0]
  if sf not in source_positions:source_positions[sf]=placed(original.pages[sf+1])
  source_to_page=mult((1/BW,0,0,1/BH,B/BW,B/BH),m)
  for sn,so,sm,sc in source_positions[sf]:
   dest=mult(sm,source_to_page);whole=rect((0,0,1,1),dest)
   visible=intersect(intersect(whole,clip),rect(sc,source_to_page))
   if not nonempty(visible) or min(visible[2]-visible[0],visible[3]-visible[1])<10:continue
   ratio=(visible[2]-visible[0])*(visible[3]-visible[1])/((whole[2]-whole[0])*(whole[3]-whole[1]))
   if ratio<.15:continue
   bb=(visible[0],H-visible[3],visible[2],H-visible[1]);key=tuple(round(v,1) for v in bb)
   if key in seen:continue
   seen.add(key);items.append({'originalFolio':sf,'sourceImage':sn,'bounds':bb,'visibleFraction':ratio})
 old=raster(before,f-1);newdoc=pdfium.PdfDocument(R/row['pdf']);new=raster(newdoc,0);newdoc.close()
 for k,it in enumerate(items):
  x0,y0,x1,y1=it['bounds'];box=(max(0,x0-1),max(0,y0-1),min(W,x1+1),min(H,y1+1))
  for side,im in [('before',old),('after',new)]:
   scale=im.width/W;crop=im.crop(tuple(round(v*scale) for v in box));path=I/f'{f:03d}-{k+1:02d}-{side}.png';crop.save(path);it[side]=str(path.relative_to(O))
  it['label']=f'Page {f}, image {k+1}'
 row=dict(row);row['images']=items;pages.append(row);groups.setdefault(row['category'],[]).append(row)
 if (j+1)%10==0:print('Paired images through folio',f,flush=True)
(D/'COMPARISONS.json').write_text(json.dumps({'pages':pages,'pagePairs':len(pages),'imagePairs':sum(len(p['images']) for p in pages),'coverage':'Visible raster placements, using intersected clipping bounds. Whole-page pairs cover all page graphics and any smaller/excluded placements.'},indent=2)+'\n')

PW,PH=landscape(A3)
def draw_picture(pdf,path,x,y,w,h):
 im=Image.open(path);s=min(w/im.width,h/im.height);dw,dh=im.width*s,im.height*s
 # Keep the existing JPEG stream for page previews; detail PNGs stay lossless.
 pdf.drawImage(str(path) if Path(path).suffix.lower() in ('.jpg','.jpeg') else ImageReader(im),x+(w-dw)/2,y+(h-dh)/2,dw,dh)
packs=[]
for number,(category,rows) in enumerate(groups.items(),1):
 slug=category.lower().replace('&','and').replace(',','').replace(' ','-')
 path=C/f'{number:02d}-{slug}-comparisons.pdf';pdf=canvas.Canvas(str(path),pagesize=(PW,PH));pdf.setTitle(category+' - rendering comparison')
 def head(title,sub):
  pdf.setFillColorRGB(.09,.24,.17);pdf.setFont('Helvetica-Bold',18);pdf.drawString(26,PH-30,title)
  pdf.setFont('Helvetica',10);pdf.drawString(26,PH-47,sub)
  pdf.setFont('Helvetica',8);pdf.drawString(26,14,'30 November 2026 | Separate correction proofs | Existing complete book retained')
 for row in rows:
  f=row['folio'];head(f'Page {f} - {category}','Before (left) / corrected (right). Original lettering and source illustration data retained.')
  draw_picture(pdf,O/f'renders/before-{f:03d}.jpg',24,27,PW/2-36,PH-91)
  draw_picture(pdf,O/f'renders/after-{f:03d}.jpg',PW/2+12,27,PW/2-36,PH-91);pdf.showPage()
  for start in range(0,len(row['images']),4):
   head(f'Page {f} - image comparisons','Before (left) / corrected (right) in every pair. Zoom in for fine edges.')
   for j,it in enumerate(row['images'][start:start+4]):
    col=j%2;rr=j//2;x=24+col*(PW/2);y=PH-400-rr*375;cw=PW/2-48
    pdf.setFont('Helvetica-Bold',11);pdf.drawString(x,y+317,it['label'])
    for side,dx in [('before',0),('after',cw/2+6)]:draw_picture(pdf,O/it[side],x+dx,y,cw/2-8,305)
   pdf.showPage()
 pdf.save();packs.append({'category':category,'pages':[r['folio'] for r in rows],'path':str(path.relative_to(O)),'bytes':path.stat().st_size})
 print('Saved',path.name,flush=True)

# Contact sheets for visual review of every corrected page, 12 per sheet.
T=O/'contacts';T.mkdir(exist_ok=True)
for start in range(0,len(pages),12):
 sheet=Image.new('RGB',(1600,1690),'#e1e1dd');draw=ImageDraw.Draw(sheet)
 for j,row in enumerate(pages[start:start+12]):
  x=j%4*400;y=j//4*560;im=Image.open(O/f'renders/after-{row["folio"]:03d}.jpg');im.thumbnail((385,520));sheet.paste(im,(x+(400-im.width)//2,y+27));draw.text((x+8,y+6),f'Page {row["folio"]}',fill='black')
 sheet.save(T/f'pages-{start//12+1:02d}.jpg',quality=95)

data=[{'folio':r['folio'],'category':r['category'],'pdf':f'pages/folio-{r["folio"]:03d}.pdf','images':r['images']} for r in pages]
template='''<!doctype html><html lang="en"><meta charset="utf-8"><title>Vegetable Guru - rendering corrections</title>
<style>body{font:17px system-ui;margin:0;background:#f6f5f0;color:#173e2c}header,main{max-width:1450px;margin:auto;padding:24px}header{position:sticky;top:0;background:#f6f5f0ee;z-index:2;border-bottom:1px solid #d2d7ca}h1{font-size:27px;margin:0 0 10px}p{margin:8px 0}button,select,a{font:inherit}button,select{padding:7px;margin:3px}a{color:#286347}.pair{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin:16px 0 40px}.pair img{width:100%;height:auto}.detail img{height:370px;object-fit:contain}.labels{display:grid;grid-template-columns:1fr 1fr;font-weight:650}.small{font-size:14px;color:#465246}details{margin:15px 0}summary{cursor:pointer}.links{display:flex;gap:18px;flex-wrap:wrap}</style>
<header><h1>Vegetable Guru - rendering corrections</h1><p>Before and after pairs. Original images and complete book retained.</p><div><button id="prev">Previous page</button><select id="page" aria-label="Book page"></select><button id="next">Next page</button><a id="proof" target="_blank">Open corrected page PDF</a></div></header>
<main><details><summary>Recovery and comparison packs</summary><p>The existing complete book remains unchanged in <code>../interior-refresh-2026-11-30/</code>. Backups are in <code>../interior-detail-fixes-2026-11-30/backups-before-corrections/</code>.</p><div class="links">PACK_LINKS</div><p class="small">These are visual review proofs. No full-book refresh or printer upload has been made. Text, font/position and original image-stream checks are recorded alongside the source scripts.</p></details><h2 id="heading"></h2><div class="labels"><span>Before</span><span>Corrected</span></div><div class="pair" id="whole"></div><h2>Image comparisons</h2><p class="small">Source drawings are preserved. Each pair shows the same visible page region; contextual lettering may appear around the illustration.</p><div id="images"></div></main>
<script>const pages=PAGE_DATA;const sel=document.querySelector('#page');pages.forEach((p,i)=>sel.add(new Option('Page '+p.folio+' — '+p.category,i)));function show(){let p=pages[+sel.value];document.querySelector('#heading').textContent='Page '+p.folio+' — '+p.category;document.querySelector('#proof').href=p.pdf;document.querySelector('#whole').innerHTML=['before','after'].map(s=>'<img alt="'+s+' page '+p.folio+'" src="renders/'+s+'-'+String(p.folio).padStart(3,'0')+'.jpg">').join('');document.querySelector('#images').innerHTML=p.images.map(it=>'<h3>'+it.label+'</h3><div class="labels"><span>Before</span><span>Corrected</span></div><div class="pair detail">'+['before','after'].map(s=>'<img loading="lazy" alt="'+s+' '+it.label+'" src="'+it[s]+'">').join('')+'</div>').join('');history.replaceState(null,'','#'+p.folio)}sel.onchange=show;document.querySelector('#prev').onclick=()=>{sel.value=Math.max(0,+sel.value-1);show()};document.querySelector('#next').onclick=()=>{sel.value=Math.min(pages.length-1,+sel.value+1);show()};let initial=pages.findIndex(p=>p.folio===+location.hash.slice(1));sel.value=Math.max(initial,0);show();</script></html>'''
links=''.join(f'<a href="{p["path"]}">{html.escape(p["category"])} PDF</a>' for p in packs)
(O/'Rendering-Review.html').write_text(template.replace('PACK_LINKS',links).replace('PAGE_DATA',json.dumps(data)))
(D/'PACKS.json').write_text(json.dumps(packs,indent=2)+'\n')
print('Complete:',len(pages),'page pairs;',sum(len(p['images']) for p in pages),'image pairs.',flush=True)
