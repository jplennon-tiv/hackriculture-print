"""Turnip, Swede & Radish: five entries on the opening page, all 11 in two pages."""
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
baseline=json.loads((R/'docs/publication/troubles-current-review-2026-11-28/CHECKS.json').read_text())
source=R/baseline['output'];assert sha(source)==baseline['sha256']
pdf=PdfReader(source);td=pdfplumber.open(source);clones=[]
# Load pure helpers only; do not execute prior builders or replay their work.
for file,names in [(R/'docs/publication/troubles-header-navigation-trial-2026-11-26/approved/build.py',['mult']), (R/'docs/publication/brassica-five-page-layout-2026-11-28/build.py',['region','overlay'])]:
 tree=ast.parse(file.read_text());exec(compile(ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name in names],type_ignores=[]),str(file),'exec'))
fonts=R/'docs/publication/artwork-proposals/2026-11-25-interior-title-actor-redraw-08/Layered-Title-Page/Fonts-Source'
for name,f in [('Lilita','Lilita.ttf'),('Nunito','Nunito.ttf')]:pdfmetrics.registerFont(TTFont(name,str(fonts/f)))
oldplan=json.loads((R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22/TROUBLES-REFLOW.json').read_text())
entries={};original=[]
for page in oldplan:
 if page['group']=='turnip_swede_radish_troubles':
  for e in sorted(page['entries'],key=lambda e:(round(e['bbox'][0]),e['bbox'][1])):
   e=copy.deepcopy(e);x,t,r,b=e['bbox'];e.update(sourceFolio=page['folio'],sourceRect=[x,t+e['shiftY'],r,b+e['shiftY']+e['heightDelta']]);entries[e['key']]=e;original.append(e['key'])
columns=[
 [['woody_hollow_or_soft_radish_roots','flea_beetle'],['checked_growth_poor_root_quality','boron_deficiency_brown_heart','bolting_winter_radish']],
 [['cabbage_root_fly','bird_damage','soft_rot'],['caterpillars','black_rot','turnip_mosaic_virus']]
]
sequence=[key for page in columns for col in page for key in col];assert len(sequence)==11 and set(sequence)==set(entries)
# Only two local relative-order swaps: bolting before root fly, soft rot before caterpillars.
expected=original[:];expected.remove('bolting_winter_radish');expected.insert(expected.index('cabbage_root_fly'),'bolting_winter_radish')
expected.remove('soft_rot');expected.insert(expected.index('caterpillars'),'soft_rot');assert sequence==expected
priority=json.loads((D/'SOURCE-PRIORITY.json').read_text())['conditions'];assert set(priority)==set(entries)
rank_difference=priority['cabbage_root_fly']['rank']-priority['bolting_winter_radish']['rank'];assert rank_difference==2
assert priority['soft_rot']['rank']==priority['caterpillars']['rank']
bg=next(im.image for im in pdf.pages[142-98].images if im.image.width>1000 and im.image.height>1000)
assert bg.mode=='CMYK';paper=tuple(v/255 for v in bg.getpixel((0,0)))
def clean_piece(e):
 rect=e['sourceRect'];x,t,r,b=rect;src=pdf.pages[e['sourceFolio']-98];piece=region(src,rect)
 clean=x>250 and abs(t-60)<.02
 if clean:
  # Remove inherited page-header oval behind first right-column entries.
  # The upper 13 pt contains lettering/decoration only, never diagnostic art.
  stream=piece.get_contents();ops=stream.operations
  art=copy.copy(stream);art.operations=[(a,o)for a,o in ops if o not in [b'Tj',b'TJ',b"'",b'"']]
  textonly=copy.copy(stream);textonly.operations=[(a,o)for a,o in ops if o not in [b'Do',b're',b'W',b'W*',b'n',b'f',b'f*',b'S',b's',b'B',b'B*',b'b',b'b*']]
  patch=('q '+' '.join(f'{v:.9f}'for v in paper)+f' k {x:.8f} {H-t-13:.8f} {r-x:.8f} 13 re f Q\n').encode()
  data=art.get_data()+b'\n'+patch+textonly.get_data();s=DecodedStreamObject();s.set_data(f'q {x:.8f} {H-b:.8f} {r-x:.8f} {b-t:.8f} re W n\n'.encode()+data+b'\nQ\n');piece[NameObject('/Contents')]=s
  # Use an unobstructed native separator from a normal entry on this page.
  donor=next(z for z in entries.values()if z['sourceFolio']==e['sourceFolio']and not z['featured']and (z['sourceRect'][1]>100 or z['sourceRect'][0]<250))
  dx,dt,dr,db=donor['sourceRect'];strip=region(src,[dx,dt,dr,dt+1.5]);piece.merge_transformed_page(strip,Transformation().translate(x-dx,dt-t))
 return piece,clean
def artwork_only(piece):
 stream=piece.get_contents();stream.operations=[(a,o)for a,o in stream.operations if o not in [b'Tj',b'TJ',b"'",b'"']]
 piece[NameObject('/Contents')]=stream
 return piece
def transparent_entry_top(piece,rect,height=13):
 # Preserve the destination page's continuous header oval behind native text.
 # The first 13 pt contains only the entry rule/crop heading, not an illustration.
 x,t,r,b=rect;stream=piece.get_contents();ops=stream.operations
 art=copy.copy(stream);art.operations=[(a,o)for a,o in ops if o not in [b'Tj',b'TJ',b"'",b'"']]
 textonly=copy.copy(stream);textonly.operations=[(a,o)for a,o in ops if o not in [b'Do',b're',b'W',b'W*',b'n',b'f',b'f*',b'S',b's',b'B',b'B*',b'b',b'b*']]
 content=f'q {x:.8f} {H-b:.8f} {r-x:.8f} {b-t-height:.8f} re W n\n'.encode()+art.get_data()+b'\nQ\n'+textonly.get_data()
 s=DecodedStreamObject();s.set_data(content);piece[NameObject('/Contents')]=s
 return piece
out=PdfWriter();pages=[];placements=[]
for i,f in enumerate(range(142,144)):
 p=overlay(lambda c:(c.setFillColorCMYK(*paper),c.rect(0,0,W,H,fill=1,stroke=0)))
 headerbottom=90 if i==0 else 57
 p.merge_page(region(pdf.pages[f-98],(0,0,W,headerbottom),True));p.merge_page(region(pdf.pages[f-98],(0,645,W,H)))
 if i==1:
  # The native oval extends below the header band. Retain its complete lower
  # curve and existing entry rule, excluding the source entry's lettering.
  p.merge_page(artwork_only(region(pdf.pages[f-98],(282.45703125,57,W,73))))
 cs=[c for c in td.pages[f-98].chars if c['x0']>390 and c['top']<40];cx=(min(c['x0']for c in cs)+max(c['x1']for c in cs))/2
 def sticker(c):
  c.translate(cx,H-34);c.rotate(-4);c.setFillColorCMYK(*cs[0]['non_stroking_color']);c.setFont('Lilita',12);c.drawCentredString(0,-3,f'Page {i+1} of 2')
 p.merge_page(overlay(sticker))
 for col,keys in enumerate(columns[i]):
  x=(48.1875 if f%2 else 22.67578125)+col*234.26953125;y=97.5234375 if i==0 else 60
  for key in keys:
   e=entries[key];sx,t,r,b=e['sourceRect'];piece,clean=clean_piece(e)
   if i==1 and col==1 and key==keys[0]:piece=transparent_entry_top(piece,e['sourceRect'])
   p.merge_transformed_page(piece,Transformation().translate(x-sx,t-y))
   rec=dict(key=key,sourceFolio=e['sourceFolio'],sourceRect=e['sourceRect'],folio=f,column=col,x=x,y=y,height=b-t,footerClearancePt=649.171875-y-(b-t),headerFragmentRemoved=clean,rank=priority[key]['rank'],featured=e['featured']);placements.append(rec)
   assert rec['footerClearancePt']>=6.9 and abs(f-e['sourceFolio'])<=1
   y+=b-t+6
 pages.append(out.add_page(p));out.set_page_label(i,i,style='/D',start=f);out.add_outline_item(f'Turnip, Swede & Radish troubles · {f} · Page {i+1} of 2',i)
out.page_layout='/TwoPageLeft'
out.add_metadata({'/Title':'The Vegetable Guru – Turnip, Swede & Radish two-page trial','/Author':'John Lennon','/Subject':'Final two entries absorbed into earlier pages. All 11 entries retained, native typography/wrapping and complete artwork at unchanged sizes. Provisional folios 142–143.'})
target=R/'output/pdf/turnip-swede-radish-two-page-layout-2026-11-28/Vegetable-Guru-Turnip-Swede-Radish-Two-Page-Trial.pdf';target.parent.mkdir(parents=True,exist_ok=True)
out.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);out.write(target)
def chars_in(page,rect):
 x,t,r,b=rect;return [c for c in page.chars if x-.2<=c['x0']<r and t-.5<=c['top']<b]
with pdfplumber.open(target)as result:
 assert len(result.pages)==2
 for rec in placements:
  x,t,r,b=rec['sourceRect'];pg=result.pages[rec['folio']-142];before=chars_in(td.pages[rec['sourceFolio']-98],rec['sourceRect']);after=chars_in(pg,[rec['x'],rec['y'],rec['x']+r-x,rec['y']+b-t])
  assert len(before)==len(after),(rec['key'],len(before),len(after));errors=[]
  for a,z in zip(before,after):
   assert (a['text'],a['fontname'],a['non_stroking_color'])==(z['text'],z['fontname'],z['non_stroking_color']),(rec['key'],'glyph/style mismatch')
   errors.append(max(abs(a['x0']-x+rec['x']-z['x0']),abs(a['top']-t+rec['y']-z['top']),abs(a['size']-z['size'])))
  rec['maxGeometryErrorPt']=max(errors,default=0);rec['nativeGlyphsVerified']=len(before);assert rec['maxGeometryErrorPt']<.002
 for i,pg in enumerate(result.pages):
  assert abs(pg.width-W)<.01 and abs(pg.height-H)<.01
  txt=pg.extract_text();assert 'ROOT CROPS'in txt and f'Page {i+1} of 2'in txt
  expected=Counter(c['text']for rec in placements if rec['folio']==142+i for c in chars_in(td.pages[rec['sourceFolio']-98],rec['sourceRect']))
  actual=Counter(c['text']for c in pg.chars if (93 if i==0 else 59)<=c['top']<645)
  assert expected==actual,(i,actual-expected,expected-actual)
 assert sum((pg.extract_text()or'').count('IDENTIFICATION')for pg in result.pages)==11
features=[p for p in placements if p['featured']];assert len(features)==2 and features[0]['folio']!=features[1]['folio']
assert not(features[0]['folio']%2==0 and features[0]['column']==1 and features[1]['folio']==features[0]['folio']+1 and features[1]['column']==0)
report=dict(status='Trial awaiting John’s review',source=str(source.relative_to(R)),sourceSha256=sha(source),output=str(target.relative_to(R)),sha256=sha(target),pages=2,previousPages=3,entryCounts=[5,6],entriesRetained=11,omissions=[],newFirstPageEntry='bolting_winter_radish',columns=columns,placements=placements,orderChange='Bolting Winter Radish passes Cabbage Root Fly (rank difference 2); Soft Rot passes Caterpillars (same rank). All other relative ordering unchanged.',maxRankReversal=rank_difference,maxPageMove=max(abs(p['sourceFolio']-p['folio'])for p in placements),bodyTypeSizeChanged=False,bodyWrappingChanged=False,artworkScaled=False,wordingChanged=False,entryGapPt=6,minFooterClearancePt=min(p['footerClearancePt']for p in placements),canonicalDataChanged=False,officialInteriorChanged=False,unitHandling='Native paragraphs, measurements and unit pairs reused with identical geometry; no conversion or rewrapping.',pagination='Provisional folios 142–143; reconcile cumulative page savings, parity, margins and references in the next complete assembly.')
(D/'CHECKS.json').write_text(json.dumps(report,indent=2)+'\n');(D/'PLAN.json').write_text(json.dumps(dict(columns=columns,placements=placements),indent=2)+'\n')
renders=D/'renders';renders.mkdir(exist_ok=True);doc=pdfium.PdfDocument(target)
def render(i,scale=1.7):
 pp=doc[i];bm=pp.render(scale=scale);im=bm.to_pil().convert('RGB').copy();bm.close();pp.close();return im
for i in range(2):render(i).save(renders/f'folio-{142+i}.png')
a=render(0);b=render(1);spread=Image.new('RGB',(a.width+b.width,a.height),'white');spread.paste(a,(0,0));spread.paste(b,(a.width,0));spread.save(renders/'spread-142-143.png')
print(target);print('All 11 entries retained; 5/6 entries across two pages. Minimum footer clearance:',report['minFooterClearancePt'])
