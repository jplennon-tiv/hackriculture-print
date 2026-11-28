"""Lettuce: six entries on each page; final Lettuce Root Maggot omitted for the trial."""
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
 if page['group']=='lettuce_troubles':
  for e in sorted(page['entries'],key=lambda e:(round(e['bbox'][0]),e['bbox'][1])):
   e=copy.deepcopy(e);x,t,r,b=e['bbox'];e.update(sourceFolio=page['folio'],sourceRect=[x,t+e['shiftY'],r,b+e['shiftY']+e['heightDelta']]);entries[e['key']]=e;original.append(e['key'])
omitted='lettuce_root_maggot'
assert original[-1]==omitted
columns=[
 [['slugs_and_snails','downy_mildew','aphid'],['grey_mould_botrytis','bolting','no_hearts']],
 [['tipburn','root_aphid','cutworm'],['mosaic_virus','eelworm','ring_spot']]
]
sequence=[key for page in columns for col in page for key in col];assert len(sequence)==12 and set(sequence)==set(entries)-{omitted}
expected=[key for key in original if key!=omitted];expected.remove('aphid');expected.insert(expected.index('grey_mould_botrytis'),'aphid');assert sequence==expected
priority=json.loads((D/'SOURCE-PRIORITY.json').read_text())['conditions'];assert set(priority)==set(entries)
rank_difference=priority['grey_mould_botrytis']['rank']-priority['aphid']['rank'];assert rank_difference==1
bg=next(im.image for im in pdf.pages[121-98].images if im.image.width>1000 and im.image.height>1000)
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
for i,f in enumerate(range(121,123)):
 p=overlay(lambda c:(c.setFillColorCMYK(*paper),c.rect(0,0,W,H,fill=1,stroke=0)))
 headerbottom=90 if i==0 else 57
 p.merge_page(region(pdf.pages[f-98],(0,0,W,headerbottom),True));p.merge_page(region(pdf.pages[f-98],(0,645,W,H)))
 if i==1:
  # The native oval extends below the header band. Retain its complete lower
  # curve and existing entry rule, excluding the source entry's lettering.
  p.merge_page(artwork_only(region(pdf.pages[f-98],(256.9453125,57,W,73))))
 cs=[c for c in td.pages[f-98].chars if c['x0']>390 and c['top']<40];cx=(min(c['x0']for c in cs)+max(c['x1']for c in cs))/2
 def sticker(c):
  c.translate(cx,H-34);c.rotate(-4);c.setFillColorCMYK(*cs[0]['non_stroking_color']);c.setFont('Lilita',12);c.drawCentredString(0,-3,f'Page {i+1} of 2')
 p.merge_page(overlay(sticker))
 for col,keys in enumerate(columns[i]):
  x=(48.1875 if f%2 else 22.67578125)+col*234.26953125;y=93 if i==0 else 60
  for key in keys:
   e=entries[key];sx,t,r,b=e['sourceRect'];h=b-t;w=r-sx;src=pdf.pages[e['sourceFolio']-98];reduction=22 if e['featured']else 0
   tagrect=None;clean=False
   if e['featured']:
    # Place the existing badge beside the crop label, retaining its tilt and
    # every native body glyph/image at the original size and relative geometry.
    main=next(im for im in td.pages[e['sourceFolio']-98].images if im['srcsize'][0]>1000 and im['srcsize'][1]>1000)
    raster=next(im.image for im in src.images if im.image.width>1000 and im.image.height>1000)
    px=round((sx+15-main['x0'])/(main['x1']-main['x0'])*raster.width);py=round((t+15-main['top'])/(main['bottom']-main['top'])*raster.height)
    featurepaper=tuple(v/255 for v in raster.getpixel((px,py)))
    def panel(c):
     c.setFillColorCMYK(*featurepaper);c.roundRect(x,H-y-(h-reduction),w,h-reduction,8,fill=1,stroke=0)
    p.merge_page(overlay(panel))
    p.merge_transformed_page(region(src,[sx,t+28,r,b]),Transformation().translate(x-sx,t-y+reduction))
    badge=[c for c in td.pages[e['sourceFolio']-98].chars if sx<c['x0']<r and t<c['top']<t+28]
    tagrect=[min(c['x0']for c in badge)-7,t+4,r-5,t+28]
    p.merge_transformed_page(region(src,tagrect),Transformation().translate(x-sx,t-y))
   else:
    piece,clean=clean_piece(e)
    if i==1 and col==1 and key==keys[0]:piece=transparent_entry_top(piece,e['sourceRect'])
    p.merge_transformed_page(piece,Transformation().translate(x-sx,t-y))
   rec=dict(key=key,sourceFolio=e['sourceFolio'],sourceRect=e['sourceRect'],folio=f,column=col,x=x,y=y,height=h-reduction,headingSpaceRemovedPt=reduction,tagRect=tagrect,footerClearancePt=649.171875-y-(h-reduction),headerFragmentRemoved=clean,rank=priority[key]['rank'],featured=e['featured']);placements.append(rec)
   assert rec['footerClearancePt']>=7.17 and abs(f-e['sourceFolio'])<=1
   y+=h-reduction+6
 pages.append(out.add_page(p));out.set_page_label(i,i,style='/D',start=f);out.add_outline_item(f'Lettuce troubles · {f} · Page {i+1} of 2',i)
out.page_layout='/TwoPageRight'
out.add_metadata({'/Title':'The Vegetable Guru – Lettuce two-page trial','/Author':'John Lennon','/Subject':'Final Lettuce Root Maggot entry omitted at John’s request; remaining 12 entries arranged six per page. Native body typography and complete original-size artwork retained. Provisional folios 121–122.'})
target=R/'output/pdf/lettuce-two-page-layout-2026-11-28/Vegetable-Guru-Lettuce-Two-Page-Trial.pdf';target.parent.mkdir(parents=True,exist_ok=True)
out.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);out.write(target)
def chars_in(page,rect):
 x,t,r,b=rect;return [c for c in page.chars if x-.2<=c['x0']<r and t-.5<=c['top']<b]
with pdfplumber.open(target)as result:
 assert len(result.pages)==2
 for rec in placements:
  x,t,r,b=rec['sourceRect'];pg=result.pages[rec['folio']-121];before=chars_in(td.pages[rec['sourceFolio']-98],rec['sourceRect']);after=chars_in(pg,[rec['x'],rec['y'],rec['x']+r-x,rec['y']+rec['height']])
  expected=[]
  for a in before:
   z=dict(a);z['x0']=a['x0']-x+rec['x'];z['top']=a['top']-t+rec['y']-(rec['headingSpaceRemovedPt']if a['top']>=t+28 else 0);expected.append(z)
  sortkey=lambda c:(round(c['top'],2),round(c['x0'],2),c['text'])
  before=sorted(expected,key=sortkey);after=sorted(after,key=sortkey)
  assert len(before)==len(after),(rec['key'],len(before),len(after));errors=[]
  for a,z in zip(before,after):
   assert (a['text'],a['fontname'],a['non_stroking_color'])==(z['text'],z['fontname'],z['non_stroking_color']),(rec['key'],'glyph/style mismatch')
   errors.append(max(abs(a['x0']-z['x0']),abs(a['top']-z['top']),abs(a['size']-z['size'])))
  rec['maxGeometryErrorPt']=max(errors,default=0);rec['nativeGlyphsVerified']=len(before);assert rec['maxGeometryErrorPt']<.002
 for i,pg in enumerate(result.pages):
  assert abs(pg.width-W)<.01 and abs(pg.height-H)<.01
  txt=pg.extract_text();assert 'SALADS & LEAVES'in txt and f'Page {i+1} of 2'in txt
  expected=Counter(c['text']for rec in placements if rec['folio']==121+i for c in chars_in(td.pages[rec['sourceFolio']-98],rec['sourceRect']))
  actual=Counter(c['text']for c in pg.chars if (92 if i==0 else 59)<=c['top']<645)
  assert expected==actual,(i,actual-expected,expected-actual)
 assert sum((pg.extract_text()or'').count('IDENTIFICATION')for pg in result.pages)==12
features=[p for p in placements if p['featured']];assert len(features)==2
assert abs(sequence.index(features[0]['key'])-sequence.index(features[1]['key']))>1
# Sharing a page is allowed by BOOK-PRINT-STYLE; featured panels must not be
# directly opposite. These occupy staggered, non-overlapping vertical bands.
assert features[0]['folio']==features[1]['folio'] and features[0]['y']+features[0]['height']<features[1]['y']
report=dict(status='Trial awaiting John’s review',source=str(source.relative_to(R)),sourceSha256=sha(source),output=str(target.relative_to(R)),sha256=sha(target),pages=2,previousPages=3,entryCounts=[6,6],entriesRetained=12,omissions=[dict(key=omitted,name='Lettuce Root Maggot',reason='John requested dropping the final entry for this two-page trial; canonical record retained.')],newFirstPageEntries=['bolting','no_hearts'],columns=columns,placements=placements,orderChange='Aphid passes Grey Mould (rank difference 1); other retained relative ordering unchanged.',maxRankReversal=rank_difference,maxPageMove=max(abs(p['sourceFolio']-p['folio'])for p in placements),openingBodyTopPt=93,featuredHeadingSpaceRemovedPt=22,bodyTypeSizeChanged=False,bodyWrappingChanged=False,artworkScaled=False,wordingChanged=False,entryGapPt=6,minFooterClearancePt=min(p['footerClearancePt']for p in placements),canonicalDataChanged=False,officialInteriorChanged=False,unitHandling='Native paragraphs, measurements and unit pairs reused with identical geometry; no conversion or rewrapping.',pagination='Provisional folios 121–122; reconcile cumulative page savings, parity, margins and references in the next complete assembly.')
(D/'CHECKS.json').write_text(json.dumps(report,indent=2)+'\n');(D/'PLAN.json').write_text(json.dumps(dict(columns=columns,placements=placements),indent=2)+'\n')
renders=D/'renders';renders.mkdir(exist_ok=True);doc=pdfium.PdfDocument(target)
def render(i,scale=1.7):
 pp=doc[i];bm=pp.render(scale=scale);im=bm.to_pil().convert('RGB').copy();bm.close();pp.close();return im
for i in range(2):render(i).save(renders/f'folio-{121+i}.png')
a=render(0);b=render(1);spread=Image.new('RGB',(a.width+b.width,a.height),'white');spread.paste(a,(0,0));spread.paste(b,(a.width,0));spread.save(renders/'review-two-pages.png')
print(target);print('12 entries retained; 6/6 across two pages. Minimum footer clearance:',report['minFooterClearancePt'])
