"""Bounded stable regrouping of the exact current tomato entries; no source writes."""
from pathlib import Path
from collections import Counter
import ast, copy, hashlib, io, json, logging
import pdfplumber, pypdfium2 as pdfium
from pypdf import PdfReader, PdfWriter, Transformation
from pypdf.generic import FloatObject, NameObject, DictionaryObject, DecodedStreamObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image, ImageDraw

logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent; R=D.parents[2]
W=185*72/25.4; H=240*72/25.4
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
official=R/'output/pdf/current/Vegetable-Guru-Interior.pdf'
aligned=R/'output/pdf/troubles-fix-audit-2026-11-27/Vegetable-Guru-Troubles-FIX-Alignment.pdf'
approved=R/'output/pdf/troubles-fix-extract-2026-11-27/Vegetable-Guru-First-Ten-FIX-Rewrites.pdf'
assert sha(official)=='99f0f0e9e2416d24fc1208089f6f044314e7929e0fadf640be0a248e9bc1f7d8'
assert sha(approved)=='d681862ec0a3cd30ee45bd61325054b91e197a31a6e854e6f5dca2ea7a9d974d'
sources={str(p.relative_to(R)):sha(p)for p in [official,aligned,approved]}
plan=json.loads((R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22/TROUBLES-REFLOW.json').read_text())
groups=[('Leaves & shoots','potato_blight aphids tomato_leaf_mould greenhouse_whitefly virus magnesium_deficiency leaf_roll verticillium_wilt hormone_damage'),('Fruit & flowers','split_fruit blossom_drop potato_blight_2 blossom_end_rot blotchy_ripening greenback slugs dry_set sun_scald tomato_moth hollow_fruit ghost_spot buckeye_rot'),('Stems & roots','grey_mould_botrytis root_rot foot_rot stem_rot_didymella cutworm eelworm')]
groups=[(n,ks.split())for n,ks in groups]
entries={};oldorder=[]
for p in plan:
 if p['group']!='tomato_troubles':continue
 for e in p['entries']:
  e=copy.deepcopy(e);e['folio']=p['folio'];entries[e['key']]=e
 # Explicit down-left, then down-right reading order, independent of JSON object order.
 oldorder.extend(e['key']for e in sorted(p['entries'],key=lambda e:(round(e['bbox'][0]),e['bbox'][1])))
neworder=[k for _,ks in groups for k in ks]
assert Counter(oldorder)==Counter(neworder) and len(set(neworder))==28
for _,ks in groups:assert [k for k in oldorder if k in ks]==ks
helper=R/'docs/publication/troubles-header-navigation-trial-2026-11-26/approved/build.py'
tree=ast.parse(helper.read_text())
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in ['mult','edit_text']],type_ignores=[]),str(helper),'exec'))
fonts=R/'docs/publication/artwork-proposals/2026-11-25-interior-title-actor-redraw-08/Layered-Title-Page/Fonts-Source'
for n,f in [('Lilita','Lilita.ttf'),('Nunito','Nunito.ttf')]:pdfmetrics.registerFont(TTFont(n,str(fonts/f)))
readers=[PdfReader(aligned),PdfReader(approved),PdfReader(official)]
pls=[pdfplumber.open(aligned),pdfplumber.open(approved)]
clones=[]
def source(folio):return (readers[1].pages[7],pls[1].pages[7])if folio==139 else(readers[0].pages[folio-98],pls[0].pages[folio-98])
def clone(page):
 w=PdfWriter();clones.append(w);p=w.add_page(page);p.pop('/Annots',None);return p
def region(page,rect,remove_header_fragment=False):
 """Retain native text runs only in the crop, plus clipped original artwork."""
 p=clone(page);stream=p.get_contents();cm=[1,0,0,1,0,0];tm=cm[:];stack=[];leading=0;out=[]
 x0,t,x1,b=rect
 def inside():
  x,y=mult(tm,cm)[4:];return x0-.2<=x<x1 and t-.2<=H-y<b+.2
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
  elif op in [b'T*',b"'"]:
   tm=mult([1,0,0,1,0,-leading],tm)
  if op in [b'Tj',b'TJ']and not inside():continue
  if op==b"'"and not inside():out.append(([],b'T*'));continue
  assert op!=b'"','Unhandled quote operator'
  out.append((args,op))
 assert not stack
 stream.operations=out
 data=stream.get_data()
 if remove_header_fragment:
  # The full-page background includes the header oval below y=60. It is
  # page decoration, not part of the first right-column diagnostic entry.
  # Separate exact native text from art so only that background fragment is removed.
  art=copy.copy(stream);art.operations=[(a,o)for a,o in out if o not in [b'Tj',b'TJ',b"'",b'"']]
  textonly=copy.copy(stream);textonly.operations=[(a,o)for a,o in out if o not in [b'Do',b're',b'W',b'W*',b'n',b'f',b'f*',b'S',b's',b'B',b'B*',b'b',b'b*']]
  patch=f'q 0 {7/255:.9f} {29/255:.9f} 0 k {x0:.8f} {H-t-13:.8f} {x1-x0:.8f} 13 re f {16/255:.9f} {68/255:.9f} {74/255:.9f} {1/255:.9f} K 0.5 w {x0:.8f} {H-t-.75:.8f} m {x1:.8f} {H-t-.75:.8f} l S Q\n'.encode()
  data=art.get_data()+b'\n'+patch+textonly.get_data()
 s=DecodedStreamObject();s.set_data(f'q {x0:.8f} {H-b:.8f} {x1-x0:.8f} {b-t:.8f} re W n\n'.encode()+data+b'\nQ\n')
 p[NameObject('/Contents')]=s
 return p
def overlay(draw):
 buf=io.BytesIO();c=canvas.Canvas(buf,pagesize=(W,H),initialFontName='Nunito');draw(c);c.save();buf.seek(0);return PdfReader(buf).pages[0]
green=(.898438,.286377,.839844,.748047)
paper=(0,7/255,29/255,0)
def base(i):
 folio=137+i;orig,pl=source(folio);header=clone(orig)
 if folio!=139:edit_text(header,'trial')
 else:
  # Existing approved sticker replaced with the same label for this five-page proof.
  pass
 p=overlay(lambda c:(c.setFillColorCMYK(*paper),c.rect(0,0,W,H,fill=1,stroke=0)))
 top=97.5234375 if i==0 else 55
 p.merge_page(region(header,(0,0,W,top)))
 p.merge_page(region(orig,(0,645,W,H)))
 if folio!=139:
  donor=clone(readers[2].pages[87]);edit_text(donor,'category')
  p.merge_transformed_page(donor,Transformation().translate(25.5117 if folio%2 else 0,0))
  white=[ch for ch in pl.chars if ch['x0']>390 and ch['top']<49]
  cx=(min(ch['x0']for ch in white)+max(ch['x1']for ch in white))/2
  def sticker(c):
   c.translate(cx,H-34);c.rotate(-4);c.setFillColorCMYK(*white[0]['non_stroking_color']);c.setFont('Lilita',12);c.drawCentredString(0,-3,f'Page {i+1} of 5')
  p.merge_page(overlay(sticker))
 return p

# Whole-entry flow: never swap entries to fit, never shrink or stretch their contents.
placements=[];col=0;y=97.5234375
for group,ks in groups:
 for j,k in enumerate(ks):
  e=entries[k];x0,t,x1,b=e['bbox'];t+=e['shiftY'];b+=e['shiftY']+e['heightDelta'];height=b-t
  if y+height>642:
   col+=1;y=97.5234375 if col==1 else 60
  folio=137+col//2;x=(48.1875 if folio%2 else 22.67578125)+(234.26953125 if col%2 else 0)
  placements.append(dict(key=k,group=group,sourceFolio=e['folio'],sourceRect=[x0,t,x1,b],folio=folio,column=col%2,x=x,y=y,height=height))
  y+=height+6
assert col<10,'Pagination changed; requires review'
out=PdfWriter();pages=[out.add_page(base(i))for i in range(5)]
for r in placements:
 p=pages[r['folio']-137];orig,_=source(r['sourceFolio']);x0,t,x1,b=r['sourceRect']
 clean_fragment=abs(t-60)<.01 and x0>250
 p.merge_transformed_page(region(orig,r['sourceRect'],clean_fragment),Transformation().translate(r['x']-x0,t-r['y']))
 r['inheritedHeaderFragmentRemoved']=clean_fragment
for i in range(5):
 out.set_page_label(i,i,style='/D',start=137+i);out.add_outline_item(f'Tomato troubles · {137+i}',i)
target=R/'output/pdf/tomato-troubles-grouping-2026-11-27/Vegetable-Guru-Tomato-Troubles-Grouped.pdf'
out.add_metadata({'/Title':'The Vegetable Guru – tomato troubles grouped by plant part','/Author':'John Lennon','/Subject':'Five-page review proof. Exact prior order retained within leaves/shoots, fruit/flowers, stems/roots.'})
out.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);out.write(target)

# Compare every native glyph in each moved entry, including fonts, size, colour and geometry.
def chars_in(pg,rect):
 x,t,r,b=rect
 return [c for c in pg.chars if x-.2<=c['x0']<r and t-.5<=c['top']<b]
def sig(c,x,t):return(c['text'],round(c['x0']-x,2),round(c['top']-t,2),round(c['size'],2),str(c['non_stroking_color']),c['fontname'])
with pdfplumber.open(target)as final:
 for r in placements:
  _,sp=source(r['sourceFolio']);a=chars_in(sp,r['sourceRect']);x,t,_,_=r['sourceRect']
  b=chars_in(final.pages[r['folio']-137],(r['x'],r['y'],r['x']+219.26953125,r['y']+r['height']))
  assert len(a)==len(b),(r['key'],len(a),len(b))
  maxerr=0
  for ca,cb in zip(a,b):
   assert (ca['text'],ca['fontname'],ca['non_stroking_color'])==(cb['text'],cb['fontname'],cb['non_stroking_color']),(r['key'],'glyph or style changed')
   err=max(abs((ca['x0']-x)-(cb['x0']-r['x'])),abs((ca['top']-t)-(cb['top']-r['y'])),abs(ca['size']-cb['size']))
   maxerr=max(maxerr,err)
  assert maxerr<.002,(r['key'],'geometry',maxerr)
  r['maxNativeGeometryErrorPt']=maxerr
  r['nativeGlyphsPreserved']=len(a)
  r['footerClearancePt']=649.171875-r['y']-r['height']
 for i,p in enumerate(final.pages):
  s=p.extract_text();assert f'Page {i+1} of 5'in s and 'FRUITING CROPS'in s
  assert abs(p.width-W)<.01 and abs(p.height-H)<.01
  assert all(name not in s for name,_ in groups),'Unrequested group heading remains'
  # Hidden out-of-crop body text would break this whole-document count.
 expected=Counter(c['text']for r in placements for c in chars_in(source(r['sourceFolio'])[1],r['sourceRect']))
 actual=Counter(c['text']for i,p in enumerate(final.pages)for c in p.chars if (97.5234375 if i==0 else 55)<=c['top']<645)
 assert actual==expected,('Unexpected or missing body text',actual-expected,expected-actual)
for p,h in sources.items():assert sha(R/p)==h
checks=dict(status='Draft for John’s review; not installed',sources=sources,output=str(target.relative_to(R)),outputSha256=sha(target),pages=5,folios=list(range(137,142)),originalOrder=oldorder,groups=[dict(title=n,keys=ks)for n,ks in groups],placements=placements,exactStablePartition=True,all28EntriesRetained=True,canonicalDataChanged=False,officialInteriorChanged=False,units='Both: all entry copy and typography reused verbatim; no unit-specific changes.')
checks['groupHeadingsDisplayed']=False
previous=json.loads((D/'previous-with-headings/CHECKS.json').read_text())
assert [p['key']for p in placements]==[p['key']for p in previous['placements']]
checks['groupedOrderUnchangedFromPreviousProof']=True
(D/'CHECKS.json').write_text(json.dumps(checks,indent=2)+'\n')
doc=pdfium.PdfDocument(target)
for i in range(5):
 p=doc[i];b=p.render(scale=1.7);im=b.to_pil().convert('RGB').copy();b.close();p.close();im.save(D/'renders'/f'folio-{137+i}.png')
sheet=Image.new('RGB',(1400,950),'#ddd')
for i in range(5):
 im=Image.open(D/'renders'/f'folio-{137+i}.png');im.thumbnail((270,900));sheet.paste(im,(i*280,30));ImageDraw.Draw(sheet).text((i*280+10,10),str(137+i),fill='black')
sheet.crop((0,0,1400,400)).save(D/'renders/contact.png')
for left,right in [(138,139),(140,141)]:
 a=Image.open(D/'renders'/f'folio-{left}.png');b=Image.open(D/'renders'/f'folio-{right}.png')
 spread=Image.new('RGB',(a.width+b.width,a.height),'white');spread.paste(a,(0,0));spread.paste(b,(a.width,0));spread.save(D/'renders'/f'spread-{left}-{right}.png')
adj=pdfium.PdfDocument(approved);p=adj[6];b=p.render(scale=1.7);a=b.to_pil().convert('RGB').copy();b.close();p.close()
b=Image.open(D/'renders/folio-137.png');spread=Image.new('RGB',(a.width+b.width,a.height),'white');spread.paste(a,(0,0));spread.paste(b,(a.width,0));spread.save(D/'renders/spread-136-137.png')
print(target);print('28 entries / 5 pages; native entry glyphs and all source files preserved.')
