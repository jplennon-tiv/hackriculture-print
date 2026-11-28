"""Five-page Brassica trial using complete, unchanged native entry regions."""
from pathlib import Path
from collections import Counter
import hashlib,io,json,logging,ast,copy
import pdfplumber,pypdfium2 as pdfium
from PIL import Image,ImageDraw
from pypdf import PdfReader,PdfWriter,Transformation
from pypdf.generic import NameObject,DecodedStreamObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent;R=D.parents[2];W=185*72/25.4;H=240*72/25.4
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
plan=json.loads((D/'PLAN.json').read_text());placements=plan['placements']
baseline=R/'docs/publication/troubles-current-review-2026-11-28/CHECKS.json';checks=json.loads(baseline.read_text())
source=R/checks['output'];source_hash=checks['sha256'];assert sha(source)==source_hash
pdf=PdfReader(source);textdoc=pdfplumber.open(source);clones=[]
helper=R/'docs/publication/tomato-troubles-grouping-2026-11-27/approved/build.py'
tree=ast.parse(helper.read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='mult'],type_ignores=[]),str(helper),'exec'))
# mult is supplied to that builder by its header helper rather than defined there.
if 'mult' not in globals():
 helper=R/'docs/publication/troubles-header-navigation-trial-2026-11-26/approved/build.py';tree=ast.parse(helper.read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='mult'],type_ignores=[]),str(helper),'exec'))
fonts=R/'docs/publication/artwork-proposals/2026-11-25-interior-title-actor-redraw-08/Layered-Title-Page/Fonts-Source'
for n,f in [('Lilita','Lilita.ttf'),('Nunito','Nunito.ttf')]:pdfmetrics.registerFont(TTFont(n,str(fonts/f)))
def region(page,rect,remove_sticker=False,clean_header_fragment=False):
 writer=PdfWriter();clones.append(writer);p=writer.add_page(page);p.pop('/Annots',None)
 stream=p.get_contents();cm=[1,0,0,1,0,0];tm=cm[:];stack=[];leading=0;out=[];x0,t,x1,b=rect
 def inside():
  x,y=mult(tm,cm)[4:]
  return x0-.2<=x<x1 and t-.2<=H-y<b+.2 and not(remove_sticker and x>390 and H-y<52)
 for args,op in stream.operations:
  if op==b'q':stack.append((cm[:],leading))
  elif op==b'Q':cm,leading=stack.pop()
  elif op==b'cm':cm=mult(list(map(float,args)),cm)
  elif op==b'BT':tm=[1,0,0,1,0,0]
  elif op==b'Tm':tm=list(map(float,args))
  elif op==b'TL':leading=float(args[0])
  elif op in [b'Td',b'TD']:
   tm=mult([1,0,0,1,float(args[0]),float(args[1])],tm)
   if op==b'TD':leading=-float(args[1])
  elif op in [b'T*',b"'"]:tm=mult([1,0,0,1,0,-leading],tm)
  if op in [b'Tj',b'TJ']and not inside():continue
  if op==b"'"and not inside():out.append(([],b'T*'));continue
  assert op!=b'"'
  out.append((args,op))
 assert not stack
 stream.operations=out;data=stream.get_data()
 if clean_header_fragment:
  # A small portion of the page's header oval lies behind these first
  # right-column entries. It is page decoration, not diagnostic artwork.
  art=copy.copy(stream);art.operations=[(a,o)for a,o in out if o not in [b'Tj',b'TJ',b"'",b'"']]
  textonly=copy.copy(stream);textonly.operations=[(a,o)for a,o in out if o not in [b'Do',b're',b'W',b'W*',b'n',b'f',b'f*',b'S',b's',b'B',b'B*',b'b',b'b*']]
  patch=f'q 0 {7/255:.9f} {29/255:.9f} 0 k {x0:.8f} {H-t-13:.8f} {x1-x0:.8f} 13 re f Q\n'.encode()
  data=art.get_data()+b'\n'+patch+textonly.get_data()
 s=DecodedStreamObject()
 s.set_data(f'q {x0:.8f} {H-b:.8f} {x1-x0:.8f} {b-t:.8f} re W n\n'.encode()+data+b'\nQ\n')
 p[NameObject('/Contents')]=s;return p
def overlay(draw):
 buf=io.BytesIO();c=canvas.Canvas(buf,pagesize=(W,H),initialFontName='Nunito');draw(c);c.save();buf.seek(0);return PdfReader(buf).pages[0]
paper=(0,7/255,29/255,0)
out=PdfWriter();pages=[]
for i,f in enumerate(range(104,109)):
 p=overlay(lambda c:(c.setFillColorCMYK(*paper),c.rect(0,0,W,H,fill=1,stroke=0)))
 src=pdf.pages[f-98];header_bottom=104 if i==0 else 60
 p.merge_page(region(src,(0,0,W,header_bottom),True));p.merge_page(region(src,(0,645,W,H)))
 cs=[ch for ch in textdoc.pages[f-98].chars if ch['x0']>390 and ch['top']<40]
 cx=(min(ch['x0']for ch in cs)+max(ch['x1']for ch in cs))/2
 def sticker(c):
  c.translate(cx,H-34);c.rotate(-4);c.setFillColorCMYK(*cs[0]['non_stroking_color']);c.setFont('Lilita',12);c.drawCentredString(0,-3,f'Page {i+1} of 5')
 p.merge_page(overlay(sticker));pages.append(out.add_page(p))
for rec in placements:
 x,t,r,b=rec['sourceRect'];src=pdf.pages[rec['sourceFolio']-98]
 clean=x>250 and abs(t-66.01171875)<.02
 piece=region(src,rec['sourceRect'],clean_header_fragment=clean)
 if clean:
  # Restore the exact native separator strip from the matching left column,
  # where there is no header oval. No diagnostic image or text is changed.
  left=48.1875 if rec['sourceFolio']%2 else 22.67578125
  piece.merge_transformed_page(region(src,(left,t,left+r-x,t+1.5)),Transformation().translate(x-left,0))
 rec['inheritedHeaderFragmentRemoved']=clean
 pages[rec['folio']-104].merge_transformed_page(piece,Transformation().translate(rec['x']-x,t-rec['y']))
for i,f in enumerate(range(104,109)):
 out.set_page_label(i,i,style='/D',start=f);out.add_outline_item(f'Brassica troubles · {f} · Page {i+1} of 5',i)
out.page_layout='/TwoPageLeft'
out.add_metadata({'/Title':'The Vegetable Guru – Brassicas in five pages','/Author':'John Lennon','/Subject':'Layout trial. All 29 troubles retained at existing text and image sizes; no advice cuts. Folios 104–108 are provisional.'})
target=R/'output/pdf/brassica-five-page-layout-2026-11-28/Vegetable-Guru-Brassicas-Five-Page-Trial.pdf';target.parent.mkdir(parents=True,exist_ok=True)
out.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);out.write(target)
def chars_in(p,rect):
 x,t,r,b=rect;return [c for c in p.chars if x-.2<=c['x0']<r and t-.5<=c['top']<b]
def signature(c,x,t):return(c['text'],c['fontname'],round(c['x0']-x,2),round(c['top']-t,2),round(c['size'],3),str(c['non_stroking_color']))
with pdfplumber.open(target)as final:
 for rec in placements:
  x,t,r,b=rec['sourceRect'];before=chars_in(textdoc.pages[rec['sourceFolio']-98],rec['sourceRect']);after=chars_in(final.pages[rec['folio']-104],(rec['x'],rec['y'],rec['x']+r-x,rec['y']+b-t))
  assert len(before)==len(after),(rec['key'],len(before),len(after))
  errors=[]
  for a,b in zip(before,after):
   assert (a['text'],a['fontname'],a['non_stroking_color'])==(b['text'],b['fontname'],b['non_stroking_color']),(rec['key'],'native glyph/style mismatch')
   errors.append(max(abs((a['x0']-x)-(b['x0']-rec['x'])),abs((a['top']-t)-(b['top']-rec['y'])),abs(a['size']-b['size'])))
  rec['maxGeometryErrorPt']=max(errors,default=0)
  assert rec['maxGeometryErrorPt']<.002,(rec['key'],'geometry mismatch',rec['maxGeometryErrorPt'])
  rec['nativeGlyphsPreserved']=len(before);rec['footerClearancePt']=649.171875-rec['y']-rec['height']
  assert rec['footerClearancePt']>=7.17
 # Exact total body identity also catches cropped or duplicated hidden runs.
 expected=Counter(c['text']for rec in placements for c in chars_in(textdoc.pages[rec['sourceFolio']-98],rec['sourceRect']))
 actual=Counter(c['text']for i,p in enumerate(final.pages)for c in p.chars if (104 if i==0 else 60)<=c['top']<645)
 assert actual==expected,(actual-expected,expected-actual)
 for i,p in enumerate(final.pages):
  assert abs(p.width-W)<.01 and abs(p.height-H)<.01
  text=p.extract_text();assert f'Page {i+1} of 5'in text and 'BRASSICAS'in text
 alltext=' '.join(p.extract_text()or''for p in final.pages);assert alltext.count('IDENTIFICATION')==29
 # Text has no changed wrapping or measurements; native geometry is unit-neutral.
 # Verify the two featured panels remain apart on both pages and the facing spread.
 featured=[p for p in placements if p['featured']]
 assert len(featured)==2 and featured[0]['folio']!=featured[1]['folio']
 assert not(featured[0]['folio']%2==0 and featured[0]['column']==1 and featured[1]['folio']==featured[0]['folio']+1 and featured[1]['column']==0)
assert sha(source)==source_hash
report=dict(status='Layout trial for John; not approved or installed',source=str(source.relative_to(R)),sourceSha256=source_hash,output=str(target.relative_to(R)),sha256=sha(target),pages=5,previousPages=6,entriesRetained=29,omissions=[],placements=placements,rankInversions=plan['rankInversions'],maxRankReversal=plan['maxRankReversal'],maxPageMove=plan['maxPageMove'],entryGapPt=6,continuationBodyTopPt=64,previousContinuationBodyTopPt=66.01171875,bodyTypeSizeChanged=False,artworkScaled=False,wordingChanged=False,unitHandling='Verbatim native entries with identical glyph sizes and relative geometry; no unit conversion or wrapping change.',pagination='Standalone trial with provisional folios 104–108. Full-book pagination and references unchanged.',officialInteriorChanged=False,canonicalDataChanged=False)
(D/'CHECKS.json').write_text(json.dumps(report,indent=2)+'\n')
renders=D/'renders';renders.mkdir(exist_ok=True);doc=pdfium.PdfDocument(target)
def render(i,scale=1.7):
 p=doc[i];b=p.render(scale=scale);im=b.to_pil().convert('RGB').copy();b.close();p.close();return im
for i in range(5):render(i).save(renders/f'folio-{104+i}.png')
sheet=Image.new('RGB',(1750,500),'#ddd');draw=ImageDraw.Draw(sheet)
for i in range(5):
 im=render(i,1);im.thumbnail((340,450));sheet.paste(im,(i*350+5,26));draw.text((i*350+8,8),f'{104+i} — {sum(p["folio"]==104+i for p in placements)} entries',fill='black')
sheet.save(renders/'contact.png')
for a,b in [(0,1),(2,3)]:
 left=render(a);right=render(b);spread=Image.new('RGB',(left.width+right.width,left.height),'white');spread.paste(left,(0,0));spread.paste(right,(left.width,0));spread.save(renders/f'spread-{104+a}-{104+b}.png')
print(target);print('29 entries retained on five pages; all native entry glyphs and styles unchanged.',flush=True)
