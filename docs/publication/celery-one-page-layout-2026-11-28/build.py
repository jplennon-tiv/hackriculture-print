"""Six-entry Celery trial: exact native body regions, standard two columns."""
from pathlib import Path
from collections import Counter
import hashlib,io,json,logging,ast,copy
import pdfplumber,pypdfium2 as pdfium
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
for file,names in [(R/'docs/publication/troubles-header-navigation-trial-2026-11-26/approved/build.py',['mult']), (R/'docs/publication/brassica-five-page-layout-2026-11-28/build.py',['region','overlay'])]:
 tree=ast.parse(file.read_text());exec(compile(ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name in names],type_ignores=[]),str(file),'exec'))
fonts=R/'docs/publication/artwork-proposals/2026-11-25-interior-title-actor-redraw-08/Layered-Title-Page/Fonts-Source'
for name,f in [('Lilita','Lilita.ttf'),('Nunito','Nunito.ttf')]:pdfmetrics.registerFont(TTFont(name,str(fonts/f)))
oldplan=json.loads((R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22/TROUBLES-REFLOW.json').read_text())
entries={}
for page in oldplan:
 if page['group']=='celery_troubles':
  for e in page['entries']:
   e=copy.deepcopy(e);x,t,r,b=e['bbox'];e.update(sourceFolio=page['folio'],sourceRect=[x,t+e['shiftY'],r,b+e['shiftY']+e['heightDelta']]);entries[e['key']]=e
columns=[['slugs_and_snails','damping_off','bolting'],['celery_leaf_spot_blight','celery_fly_leaf_miner','splitting']]
paper=tuple(v/255 for v in (17,4,16,0))
bg=next(im.image for im in pdf.pages[15].images if im.image.width>1000 and im.image.height>1000)
featurepaper=tuple(v/255 for v in bg.getpixel((round(55/W*bg.width),round(115/H*bg.height))))
p=overlay(lambda c:(c.setFillColorCMYK(*paper),c.rect(0,0,W,H,fill=1,stroke=0)))
p.merge_page(region(pdf.pages[15],(0,0,W,90),True));p.merge_page(region(pdf.pages[15],(0,645,W,H)))
cs=[c for c in td.pages[15].chars if c['x0']>390 and c['top']<40];cx=(min(c['x0']for c in cs)+max(c['x1']for c in cs))/2
def sticker(c):
 c.translate(cx,H-34);c.rotate(-4);c.setFillColorCMYK(*cs[0]['non_stroking_color']);c.setFont('Lilita',12);c.drawCentredString(0,-3,'Page 1 of 1')
p.merge_page(overlay(sticker))
placements=[];ends=[];checks=[]
def chars_in(page,rect):
 x,t,r,b=rect;return [c for c in page.chars if x-.2<=c['x0']<r and t-.5<=c['top']<b]
for col,keys in enumerate(columns):
 x=48.1875 if col==0 else 282.45703125;y=93
 for key in keys:
  e=entries[key];sx,t,r,b=e['sourceRect'];w=r-sx;h=b-t;src=pdf.pages[e['sourceFolio']-98]
  reduction=22 if e['featured']else 0
  if e['featured']:
   # Put the existing Common Pest badge beside the crop label instead of
   # reserving a separate line above it. All body geometry stays native.
   def panel(c):
    c.setFillColorCMYK(*featurepaper);c.roundRect(x,H-y-(h-reduction),w,h-reduction,8,fill=1,stroke=0)
   p.merge_page(overlay(panel))
   bodyrect=[sx,t+28,r,b];p.merge_transformed_page(region(src,bodyrect),Transformation().translate(x-sx,t-y+reduction))
   tagrect=[190,t+4,r-5,t+28]
   p.merge_transformed_page(region(src,tagrect),Transformation().translate(x-sx,t-y))
   checks.extend([dict(key=key,rect=bodyrect,dx=x-sx,dy=t-y+reduction),dict(key=key+' badge',rect=tagrect,dx=x-sx,dy=t-y)])
  else:
   p.merge_transformed_page(region(src,e['sourceRect']),Transformation().translate(x-sx,t-y))
   checks.append(dict(key=key,rect=e['sourceRect'],dx=x-sx,dy=t-y))
  placements.append(dict(key=key,sourceFolio=e['sourceFolio'],sourceRect=e['sourceRect'],x=x,y=y,height=h-reduction,column=col,headingSpaceRemovedPt=reduction))
  y+=h-reduction+6
 ends.append(y-6)
assert max(ends)<=642,(ends,'footer collision')
out=PdfWriter();out.add_page(p);out.set_page_label(0,0,style='/D',start=113);out.add_outline_item('Celery troubles — six-entry trial',0)
out.add_metadata({'/Title':'The Vegetable Guru – Celery six-entry layout trial','/Author':'John Lennon','/Subject':'Two columns of three. Celery Heart Rot omitted at John’s request. All retained native text, wrapping and illustration sizes unchanged. Provisional folio 113.'})
target=R/'output/pdf/celery-one-page-layout-2026-11-28/Vegetable-Guru-Celery-One-Page-Trial.pdf';target.parent.mkdir(parents=True,exist_ok=True)
out.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);out.write(target)
with pdfplumber.open(target)as result:
 pg=result.pages[0];assert len(result.pages)==1 and abs(pg.width-W)<.01 and abs(pg.height-H)<.01
 for c in checks:
  key=c['key'].split(' badge')[0];e=entries[key];x,t,r,b=c['rect'];before=chars_in(td.pages[e['sourceFolio']-98],c['rect']);after=chars_in(pg,[x+c['dx'],t-c['dy'],r+c['dx'],b-c['dy']])
  # The badge and body share a horizontal band after the header adjustment.
  if key=='slugs_and_snails'and not c['key'].endswith(' badge'):after=[a for a in after if not(190<=a['x0']<r-5 and a['top']<117)]
  assert len(before)==len(after),(c['key'],len(before),len(after))
  err=[]
  for a,z in zip(before,after):
   assert (a['text'],a['fontname'],a['non_stroking_color'])==(z['text'],z['fontname'],z['non_stroking_color']),(c['key'],'glyph mismatch')
   err.append(max(abs(a['x0']+c['dx']-z['x0']),abs(a['top']-c['dy']-z['top']),abs(a['size']-z['size'])))
  assert max(err,default=0)<.002,(c['key'],max(err));c['nativeGlyphsVerified']=len(before);c['maxGeometryErrorPt']=max(err,default=0)
 expected=Counter(c['text']for key in sum(columns,[])for c in chars_in(td.pages[entries[key]['sourceFolio']-98],entries[key]['sourceRect']))
 actual=Counter(c['text']for c in pg.chars if 92<=c['top']<645)
 assert actual==expected,(actual-expected,expected-actual)
 text=pg.extract_text();assert text.count('IDENTIFICATION')==6 and text.count('PREVENTION')==6 and text.count('FIX')==6
 assert 'Celery Heart Rot'not in text and 'Page 1 of 1'in text
report=dict(status='Revised trial awaiting review',source=str(source.relative_to(R)),sourceSha256=sha(source),output=str(target.relative_to(R)),sha256=sha(target),revision=2,pages=1,entries=6,omissions=[{'key':'celery_heart_rot','name':'Celery Heart Rot','reason':'John explicitly requested removal of the last entry after rejecting the crowded seven-entry trial.'}],columns=columns,placements=placements,nativeChecks=checks,bodyTypeSizeChanged=False,bodyWrappingChanged=False,retainedWordingChanged=False,artworkScaled=False,imageSizePt=101.25,entryGapPt=6,columnEnds=ends,footerClearancePt=649.171875-max(ends),canonicalDataChanged=False,officialInteriorChanged=False,unitHandling='Native regions reused verbatim, including all measurements and relative geometry; no unit-sensitive changes.',pagination='Provisional folio 113; reconcile cumulative page savings, parity and references during later full-book assembly.')
(D/'CHECKS.json').write_text(json.dumps(report,indent=2)+'\n');(D/'PLAN.json').write_text(json.dumps(dict(columns=columns,placements=placements),indent=2)+'\n')
renders=D/'renders';renders.mkdir(exist_ok=True);doc=pdfium.PdfDocument(target);bm=doc[0].render(scale=2);bm.to_pil().save(renders/'celery-six-entry.png');bm.close()
print(target);print('Six entries; unchanged native body text, wrapping and image scale. Ends:',ends)
