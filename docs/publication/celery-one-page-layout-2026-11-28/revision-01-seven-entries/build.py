"""One-page celery layout trial; source-bound wording, fonts and diagnostic art."""
from pathlib import Path
import ast,copy,hashlib,importlib.util,io,json,logging,math,re
from collections import Counter
import numpy as np
from PIL import Image,ImageDraw
import pdfplumber,pypdfium2 as pdfium
from pypdf import PdfReader,PdfWriter,PageObject,Transformation
from pypdf.generic import NameObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent;R=D.parents[2];W=185*72/25.4;H=240*72/25.4
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22'
plan=json.loads((old/'TROUBLES-REFLOW.json').read_text());records=json.loads((old/'TEXT-MAP.json').read_text())
baseline=json.loads((R/'docs/publication/troubles-current-review-2026-11-28/CHECKS.json').read_text())
source=R/baseline['output'];assert sha(source)==baseline['sha256']
src=PdfReader(source);td=pdfplumber.open(source);native=PdfReader(old/'before-reading.pdf');writer=PdfWriter()
spec=importlib.util.spec_from_file_location('native',R/'scripts/interior-six-fixes.py');n=importlib.util.module_from_spec(spec);spec.loader.exec_module(n)
paint=n.Painter(native,writer,records)
clones=[]
for file,names in [(R/'docs/publication/troubles-header-navigation-trial-2026-11-26/approved/build.py',['mult']), (R/'docs/publication/brassica-five-page-layout-2026-11-28/build.py',['region','overlay'])]:
 tree=ast.parse(file.read_text());exec(compile(ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name in names],type_ignores=[]),str(file),'exec'))
# region's stream class is supplied explicitly without executing another builder.
from pypdf.generic import DecodedStreamObject
fonts=R/'docs/publication/artwork-proposals/2026-11-25-interior-title-actor-redraw-08/Layered-Title-Page/Fonts-Source'
for name,f in [('Lilita','Lilita.ttf'),('Nunito','Nunito.ttf')]:pdfmetrics.registerFont(TTFont(name,str(fonts/f)))
entries={}
for page in plan:
 if page['group']=='celery_troubles':
  for e in page['entries']:
   e=copy.deepcopy(e);e['sourceFolio']=page['folio'];e['sourcePage']=page['page'];entries[e['key']]=e
   e['headRefs']=[i for i in e['allBlocks']if i not in e['removeBlocks']]
   e['texts']=[{'label':q['label'],'text':' '.join(l['text']for l in q['lines'])}for q in e['paragraphs']]
masks=json.loads((R/'src/print/book/troubleMasks.json').read_text())['groups']['celery_troubles']
def measure(text,ref,size=9,tracking=0):
 sig=n.u.font_signature(n.font_at(native,records[ref]));width=sum(paint.choose(ref,c)[2].get(c,500)*size/1000 for c in text)
 return width+sum(paint.kerns.get((sig,a+b),0)*size/1000+tracking for a,b in zip(text,text[1:]))
def txt(ref):return ''.join(c['text']for c in records[ref]['chars'])
def edge_for(key,x,right,y,size):
 mask=next(m for m in masks if m['key']==key);svg=(R/mask['url'].lstrip('/')).read_text()
 # Registered shape has a 108 by 126 px canvas; the image itself is square.
 points=[tuple(float(v)*size/108 for v in pair.split(','))for pair in re.search(r'points="([^"]+)"',svg)[1].split()]
 bm=Image.new('1',(math.ceil(size*4)+1,math.ceil(size*126/108*4)+1));ImageDraw.Draw(bm).polygon([(round(a*4),round(b*4))for a,b in points],fill=1)
 arr=np.asarray(bm);left=[float(np.flatnonzero(row)[0])/4 if row.any()else math.inf for row in arr]
 cy=y-size*(126/108-1)/2;radius=5
 def edge(base):
  top=base-9;bottom=base+2.25;bound=right
  for iy in range(max(0,int((top-cy-radius)*4)),min(len(left),int((bottom-cy+radius)*4)+1)):
   yy=cy+iy/4;dy=max(top-yy,yy-bottom,0)
   if dy<=radius:bound=min(bound,x+left[iy]-math.sqrt(radius*radius-dy*dy))
  return bound
 return edge
def wrap(e,x,baseline,edge):
 result=[];y=baseline
 for q in e['paragraphs']:
  words=' '.join(l['text']for l in q['lines']).split();lines=[]
  while words:
   xx=x+(measure(q['label'],q['labelRef'],q['labelSize'],.15)+3 if not lines else 0);right=edge(y);take=[]
   while words and measure(' '.join(take+[words[0]]),q['bodyRef'])<=right-xx+.001:take.append(words.pop(0))
   if not take:raise ValueError((e['key'],words[0],right-xx))
   lines.append(dict(text=' '.join(take),x=xx,baseline=y,right=right));y+=11.25
  result.append(dict(label=q['label'],ref=q['labelRef'],size=q['labelSize'],bodyRef=q['bodyRef'],x=x,lines=lines));y+=2
 return result,y-11.25-2+2.5
def layout(key,x,y,width,size,wide=False):
 e=entries[key];heads=e['headRefs'];sym=next((r for r in heads if 7.3<records[r]['chars'][0]['size']<7.7),None)
 if wide:
  ix=x+5;iy=y+4;tx=x+size+15;head=[(heads[0],tx,y+10),(heads[1],tx,y+27)];base=y+40;edge=lambda b:x+width-8
 else:
  ix=x+width-size;iy=y+25;tx=x;head=[(heads[0],x,y+7),(heads[1],x,y+22)]
  if sym:
   sx=x+width-measure(txt(sym),sym,7.5)
   assert sx-x-measure(txt(heads[0]),heads[0],7.0425,.15)>6
   head.append((sym,sx,y+7))
  base=y+33;edge=edge_for(key,ix,x+width,iy,size)
 paras,end=wrap(e,tx,base,edge);bottom=max(end,iy+size)+(3 if wide else 2)
 return dict(key=key,x=x,y=y,width=width,height=bottom-y,heads=head,paragraphs=paras,image=dict(x=ix,y=iy,size=size),wide=wide)
left=48.1875;cw=219.26953125;right=282.45703125
# The printed sequence is preserved: featured item, then down the left and right columns.
order=['damping_off','bolting','celery_leaf_spot_blight','celery_fly_leaf_miner','splitting','celery_heart_rot']
feature=layout('slugs_and_snails',left,97.5234375,453.5390625,101.25,True)
candidates=[]
for size in [101.25,96,92,88,84,80,76]:
 placements=[feature];ends=[]
 for col,keys in enumerate([order[:3],order[3:]]):
  y=feature['y']+feature['height']+7
  for key in keys:
   p=layout(key,left if col==0 else right,y,cw,size);placements.append(p);y+=p['height']+6
  ends.append(y-6)
 candidates.append(dict(imageSizePt=size,columnEnds=ends))
 if max(ends)<=642:break
print('FIT',json.dumps(candidates),flush=True)
assert max(ends)<=642,('does not fit',ends)
paper=tuple(v/255 for v in (17,4,16,0));featurepaper=tuple(v/255 for v in (19,5,25,0))
body=next(c['non_stroking_color']for c in td.pages[15].chars if c['top']>150 and abs(c['size']-9)<.01)
label=next(c['non_stroking_color']for c in td.pages[15].chars if c['top']>150 and abs(c['size']-7.0425)<.002 and c['text']=='I')
secondary=next(c['non_stroking_color']for c in td.pages[15].chars if c['top']>250 and abs(c['size']-7.5)<.01)
# Exact printed feature fill from its already colour-managed background.
bg=next(im.image for im in src.pages[15].images if im.image.width>1000 and im.image.height>1000)
featurepaper=tuple(v/255 for v in bg.getpixel((round(55/W*bg.width),round(115/H*bg.height))))
p=overlay(lambda c:(c.setFillColorCMYK(*paper),c.rect(0,0,W,H,fill=1,stroke=0)))
p.merge_page(region(src.pages[15],(0,0,W,90),True));p.merge_page(region(src.pages[15],(0,645,W,H)))
cs=[c for c in td.pages[15].chars if c['x0']>390 and c['top']<40];cx=(min(c['x0']for c in cs)+max(c['x1']for c in cs))/2
def sticker(c):
 c.translate(cx,H-34);c.rotate(-4);c.setFillColorCMYK(*cs[0]['non_stroking_color']);c.setFont('Lilita',12);c.drawCentredString(0,-3,'Page 1 of 1')
p.merge_page(overlay(sticker))
# Build decoration before merging full unchanged source image rectangles.
decor=PageObject.create_blank_page(width=W,height=H)
paint.rounded(feature['x'],feature['y'],feature['width'],feature['height'],featurepaper,8)
for pp in placements[1:]:paint.rect(pp['x'],pp['y'],cw,.65,(.25,.055,.18,0))
paint.finish(decor);p.merge_page(decor)
for pp in placements:
 e=entries[pp['key']];im=e['image'];shift=e['shiftY'];rect=[im['x0'],im['top']+shift,im['x1'],im['bottom']+shift]
 art=region(src.pages[e['sourceFolio']-98],rect);s=art.get_contents();s.operations=[(a,o)for a,o in s.operations if o not in [b'Tj',b'TJ',b"'",b'"']];art.replace_contents(s)
 scale=pp['image']['size']/im['width'];ix=pp['image']['x'];iy=pp['image']['y'];bottom=H-iy-pp['image']['size']
 p.merge_transformed_page(art,Transformation().scale(scale).translate(ix-rect[0]*scale,bottom-(H-rect[3])*scale))
 for ref,x,y in pp['heads']:
  fs=records[ref]['chars'][0]['size'];paint.text(txt(ref),ref,fs,x,y,colour=secondary if 7.3<fs<7.7 else body,tracking=.15 if fs<7.2 else 0)
 for q in pp['paragraphs']:
  paint.text(q['label'],q['ref'],q['size'],q['x'],q['lines'][0]['baseline'],colour=label,tracking=.15)
  for line in q['lines']:paint.text(line['text'],q['bodyRef'],9,line['x'],line['baseline'],colour=body)
# Keep the native Common Pest lettering at its existing size.
ref=entries['slugs_and_snails']['headRefs'][-1];fs=records[ref]['chars'][0]['size'];ww=measure(txt(ref),ref,fs)+12;xx=feature['x']+feature['width']-ww-8;yy=feature['y']+5
paint.rounded(xx,yy,ww,17,secondary,3);paint.text(txt(ref),ref,fs,xx+6,yy+12,colour=paper)
lettering=PageObject.create_blank_page(width=W,height=H);paint.finish(lettering);p.merge_page(lettering)
outpage=writer.add_page(p);writer.set_page_label(0,0,style='/D',start=113);writer.add_outline_item('Celery troubles — one-page layout trial',0)
writer.add_metadata({'/Title':'The Vegetable Guru – Celery one-page trial','/Author':'John Lennon','/Subject':'All seven entries retained. Native type and wording preserved; layout reflowed. Provisional folio 113.'})
target=R/'output/pdf/celery-one-page-layout-2026-11-28/Vegetable-Guru-Celery-One-Page-Trial.pdf';target.parent.mkdir(parents=True,exist_ok=True)
writer.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);writer.write(target)
(D/'PLAN.json').write_text(json.dumps(dict(placements=placements,candidates=candidates),indent=2)+'\n')
with pdfplumber.open(target)as check:
 assert len(check.pages)==1
 pg=check.pages[0];text=pg.extract_text();assert text.count('IDENTIFICATION')==7 and text.count('PREVENTION')==7 and text.count('FIX')==7
 # Each body paragraph survives verbatim; no omitted, duplicated or changed glyphs.
 for pp in placements:
  for q in pp['paragraphs']:
   expected=''.join(l['text']for l in q['lines']).replace(' ','');got=''
   for line in q['lines']:
    chars=sorted([c for c in pg.chars if abs(c['matrix'][5]-(H-line['baseline']))<.01 and abs(c['size']-9)<.01 and line['x']-.01<=c['x0']<line['right']+.01],key=lambda c:c['x0'])
    got+=''.join(c['text']for c in chars).replace(' ','')
   assert got==expected,(pp['key'],q['label'],got,expected)
 assert 'Page 1 of 1'in text and 'STALKS & SHOOTS'in text
report=dict(status='Trial awaiting John’s review',source=str(source.relative_to(R)),sourceSha256=sha(source),output=str(target.relative_to(R)),sha256=sha(target),pages=1,previousPages=2,entries=7,omissions=[],bodySizePt=9,bodyLeadingPt=11.25,bodyTypeSizeChanged=False,wordingChanged=False,sourceArtworkRedrawn=False,featuredImageSizePt=101.25,otherImagesSizePt=size,otherImagesScale=size/101.25,footerClearancePt=649.171875-max(ends),columnEnds=ends,readingOrder=['slugs_and_snails']+order,canonicalDataChanged=False,officialInteriorChanged=False,pagination='Provisional folio 113 matches the current review. Reconcile all saved pages, parity, contents and index at next complete assembly.',units='All retained text is unit-neutral. No measurements or conversions introduced.')
(D/'CHECKS.json').write_text(json.dumps(report,indent=2)+'\n')
renders=D/'renders';renders.mkdir(exist_ok=True);doc=pdfium.PdfDocument(target);bm=doc[0].render(scale=2);bm.to_pil().save(renders/'celery-one-page.png');bm.close()
print(target,flush=True)
