"""One-page Spinach layout trial; source-bound wording, fonts and diagnostic art."""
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
 if page['group']=='spinach_troubles':
  for e in page['entries']:
   e=copy.deepcopy(e);e['sourceFolio']=page['folio'];e['sourcePage']=page['page'];entries[e['key']]=e
   e['headRefs']=[i for i in e['allBlocks']if i not in e['removeBlocks']]
   e['texts']=[{'label':q['label'],'text':' '.join(l['text']for l in q['lines'])}for q in e['paragraphs']]
current_copy=json.loads((D/'COPY.json').read_text())['conditions']
assert set(entries)==set(current_copy)
for key,e in entries.items():
 for q,field in zip(e['paragraphs'],['description','treatment','prevention']):q['text']=current_copy[key][field]
 # Verify every retained paragraph against actual current PDF glyphs, including
 # the approved manganese rewrite absent from the older geometry plan.
 x,t,r,b=e['bbox'];t+=e['shiftY'];b+=e['shiftY']+e['heightDelta']
 if key=='manganese_deficiency':b=640
 chars=[c for c in td.pages[e['sourceFolio']-98].chars if x-.1<=c['x0']<r and t-.1<=c['top']<b and abs(c['size']-9)<.01]
 actual=''.join(c['text']for c in sorted(chars,key=lambda c:(-round(c['matrix'][5],2),c['x0']))).replace(' ','')
 expected=''.join(q['text']for q in e['paragraphs']).replace(' ','')
 assert actual==expected,(key,'current wording mismatch')
 e['currentBodyBottom']=max(c['bottom']for c in chars)
masks=json.loads((R/'src/print/book/troubleMasks.json').read_text())['groups']['spinach_troubles']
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
  words=q['text'].split();lines=[]
  while words:
   xx=x+(measure(q['label'],q['labelRef'],q['labelSize'],.15)+3 if not lines else 0);right=edge(y);take=[]
   while words and measure(' '.join(take+[words[0]]),q['bodyRef'])<=right-xx+.001:take.append(words.pop(0))
   if not take:raise ValueError((e['key'],words[0],right-xx))
   lines.append(dict(text=' '.join(take),x=xx,baseline=y,right=right));y+=11.25
  result.append(dict(label=q['label'],ref=q['labelRef'],size=q['labelSize'],bodyRef=q['bodyRef'],x=x,lines=lines));y+=3
 return result,y-11.25-3+2.5
def layout(key,x,y,size,image_offset=1.5):
 e=entries[key];oldx,oldt,oldr,oldb=e['bbox'];featured=e['featured'];pad=8.25 if featured else 0;lift=22 if featured else 0
 heads=[]
 for ref in e['headRefs']:
  rr=records[ref];fs=rr['chars'][0]['size']
  if fs>9.2 and fs<10.2:continue
  heads.append((ref,rr['chars'][0]['x0']-oldx+x,H-rr['chars'][0]['matrix'][5]-oldt+y-lift))
 base=e['paragraphs'][0]['baseline']-oldt+y-lift
 ix=x+219.26953125-pad-size;iy=base+image_offset
 paras,end=wrap(e,x+pad,base,edge_for(key,ix,x+219.26953125-pad,iy,size))
 bottom=max(end,iy+size)+(8.25 if featured else 2)
 return dict(key=key,x=x,y=y,width=219.26953125,height=bottom-y,heads=heads,paragraphs=paras,image=dict(x=ix,y=iy,size=size,offset=image_offset),featured=featured)
columns=[['bolting','downy_mildew','new_zealand_spinach_frost_damage'],['spinach_blight','manganese_deficiency','leaf_spot']]
candidates=[]
for size in [101.25,98,96,94,92,90,88]:
 placements=[];ends=[]
 for col,keys in enumerate(columns):
  y=97.5234375;x=48.1875+col*234.26953125
  for key in keys:
   options=[layout(key,x,y,size,offset)for offset in [-4,0,4,8,12,16,20,24,28,32]]
   rec=min(options,key=lambda q:(q['height'],abs(q['image']['offset']-1.5)));placements.append(rec);y+=rec['height']+6
  ends.append(y-6)
 candidates.append(dict(imageSizePt=size,columnEnds=ends))
 if max(ends)<=642:break
print('FIT',json.dumps(candidates),flush=True)
assert max(ends)<=642,('does not fit',ends)
bg=next(im.image for im in src.pages[37].images if im.image.width>1000 and im.image.height>1000)
assert bg.mode=='CMYK';paper=tuple(v/255 for v in bg.getpixel((0,0)));featurepaper=tuple(v/255 for v in bg.getpixel((round(55/W*bg.width),round(115/H*bg.height))))
body=next(c['non_stroking_color']for c in td.pages[37].chars if c['top']>150 and abs(c['size']-9)<.01)
q=entries['bolting']['paragraphs'][0]
label=next(c['non_stroking_color']for c in td.pages[37].chars if abs(c['x0']-q['x'])<.05 and abs(c['matrix'][5]-(H-q['baseline']))<.05)
secondary=next(c['non_stroking_color']for c in td.pages[37].chars if c['top']>300 and abs(c['size']-7.5)<.01)
p=overlay(lambda c:(c.setFillColorCMYK(*paper),c.rect(0,0,W,H,fill=1,stroke=0)))
p.merge_page(region(src.pages[37],(0,0,W,90),True));p.merge_page(region(src.pages[37],(0,645,W,H)))
cs=[c for c in td.pages[37].chars if c['x0']>390 and c['top']<40];cx=(min(c['x0']for c in cs)+max(c['x1']for c in cs))/2
def sticker(c):
 c.translate(cx,H-34);c.rotate(-4);c.setFillColorCMYK(*cs[0]['non_stroking_color']);c.setFont('Lilita',12);c.drawCentredString(0,-3,'Page 1 of 1')
p.merge_page(overlay(sticker))
decor=PageObject.create_blank_page(width=W,height=H)
for pp in placements:
 if pp['featured']:paint.rounded(pp['x'],pp['y'],pp['width'],pp['height'],featurepaper,8)
 else:paint.rect(pp['x'],pp['y'],pp['width'],.65,(.25,.055,.18,0))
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
feature=placements[0];ref=entries['bolting']['headRefs'][-1];fs=records[ref]['chars'][0]['size'];ww=measure(txt(ref),ref,fs)+12;xx=feature['x']+feature['width']-ww-8;yy=feature['y']+5
paint.rounded(xx,yy,ww,17,secondary,3);paint.text(txt(ref),ref,fs,xx+6,yy+12,colour=paper)
lettering=PageObject.create_blank_page(width=W,height=H);paint.finish(lettering);p.merge_page(lettering)
writer.add_page(p);writer.set_page_label(0,0,style='/D',start=135);writer.add_outline_item('Spinach troubles — one-page trial',0)
writer.add_metadata({'/Title':'The Vegetable Guru – Spinach one-page trial','/Author':'John Lennon','/Subject':'All six entries retained, including approved manganese advice. Native fonts; no body type reduction. Provisional folio 135.'})
target=R/'output/pdf/spinach-one-page-layout-2026-11-28/Vegetable-Guru-Spinach-One-Page-Trial.pdf';target.parent.mkdir(parents=True,exist_ok=True)
writer.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);writer.write(target)
(D/'PLAN.json').write_text(json.dumps(dict(columns=columns,placements=placements,candidates=candidates),indent=2)+'\n')
with pdfplumber.open(target)as result:
 assert len(result.pages)==1;pg=result.pages[0];assert abs(pg.width-W)<.01 and abs(pg.height-H)<.01
 text=pg.extract_text();assert text.count('IDENTIFICATION')==6 and text.count('PREVENTION')==6 and text.count('FIX')==6
 for pp in placements:
  for q in pp['paragraphs']:
   expected=''.join(l['text']for l in q['lines']).replace(' ','');got=''
   for line in q['lines']:
    chars=sorted([c for c in pg.chars if abs(c['matrix'][5]-(H-line['baseline']))<.01 and abs(c['size']-9)<.01 and line['x']-.01<=c['x0']<line['right']+.01],key=lambda c:c['x0']);got+=''.join(c['text']for c in chars).replace(' ','')
   assert got==expected,(pp['key'],q['label'],got,expected)
 expected=Counter(c for pp in placements for q in pp['paragraphs']for line in q['lines']for c in line['text']if not c.isspace())
 actual=Counter(c['text']for c in pg.chars if c['top']>90 and abs(c['size']-9)<.01 and not c['text'].isspace());assert actual==expected
 assert 'Page 1 of 1'in text and 'SALADS & LEAVES'in text
 manganese=next(pp for pp in placements if pp['key']=='manganese_deficiency')
 manganese_fix=next(q for q in manganese['paragraphs']if q['label']=='FIX')
 assert 'manganese-fortified seaweed extract'in ' '.join(line['text']for line in manganese_fix['lines'])
report=dict(status='Trial awaiting John’s review',source=str(source.relative_to(R)),sourceSha256=sha(source),output=str(target.relative_to(R)),sha256=sha(target),pages=1,previousPages=2,entriesRetained=6,omissions=[],columns=columns,readingOrder=sum(columns,[]),bodySizePt=9,bodyLeadingPt=11.25,bodyTypeSizeChanged=False,wordingChanged=False,currentSourceParagraphsVerified=18,originalImageSizePt=101.25,imageSizePt=size,imageScale=size/101.25,artworkRedrawn=False,paragraphGapPt=3,entryGapPt=6,columnEnds=ends,footerClearancePt=649.171875-max(ends),canonicalDataChanged=False,officialInteriorChanged=False,units='All retained copy is unit-neutral. No measurements or conversions introduced.',pagination='Provisional folio 135. Reconcile cumulative savings, page parity, margins and references at the next complete assembly.')
(D/'CHECKS.json').write_text(json.dumps(report,indent=2)+'\n')
renders=D/'renders';renders.mkdir(exist_ok=True);doc=pdfium.PdfDocument(target);bm=doc[0].render(scale=2);bm.to_pil().save(renders/'spinach-one-page.png');bm.close()
print(target,flush=True)
