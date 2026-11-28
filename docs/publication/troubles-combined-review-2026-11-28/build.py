"""Assemble all approved Troubles changes; repaginate 98–138 with mirrored margins."""
from pathlib import Path
from collections import Counter
import ast,copy,hashlib,io,json,logging
import pdfplumber,pypdfium2 as pdfium
from PIL import Image,ImageDraw
from pypdf import PdfReader,PdfWriter,Transformation
from pypdf.generic import NameObject,DecodedStreamObject,FloatObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent;R=D.parents[2];W=185*72/25.4;H=240*72/25.4
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
plan=json.loads((D/'SOURCE-MAP.json').read_text());rows=plan['pages'];entrymap=json.loads((D/'ENTRY-MAP.json').read_text())
official=R/'output/pdf/current/Vegetable-Guru-Interior.pdf';official_hash='99f0f0e9e2416d24fc1208089f6f044314e7929e0fadf640be0a248e9bc1f7d8';assert sha(official)==official_hash
basecheck=json.loads((R/'docs/publication/troubles-current-review-2026-11-28/CHECKS.json').read_text());base=R/basecheck['output'];assert sha(base)==basecheck['sha256']
readers={};texts={};hashes={}
for group in plan['groups']:
 path=group['source'];assert sha(R/path)==group['sha256'];hashes[path]=group['sha256']
 readers.setdefault(path,PdfReader(R/path));texts.setdefault(path,pdfplumber.open(R/path))
 if group['approval']:
  approval=json.loads((R/group['approval']).read_text());assert approval['status']=='approved';assert (approval.get('pdfSha256')or approval['pdf_sha256'])==group['sha256']
basepdf=PdfReader(base);basetext=pdfplumber.open(base)
old=R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22';geometry=json.loads((old/'TROUBLES-REFLOW.json').read_text());oldpages={p['folio']:p['page']for p in geometry};native=pdfplumber.open(old/'before-reading.pdf')
clones=[]
for file,names in [(R/'docs/publication/troubles-header-navigation-trial-2026-11-26/approved/build.py',['mult']),(R/'docs/publication/brassica-five-page-layout-2026-11-28/build.py',['region','overlay'])]:
 tree=ast.parse(file.read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in names],type_ignores=[]),str(file),'exec'))
fonts=R/'docs/publication/artwork-proposals/2026-11-25-interior-title-actor-redraw-08/Layered-Title-Page/Fonts-Source'
pdfmetrics.registerFont(TTFont('Nunito',str(fonts/'Nunito.ttf')))
def text_only(piece,colour=None):
 stream=piece.get_contents();ops=[]
 for a,o in stream.operations:
  if o in [b'Do',b're',b'W',b'W*',b'n',b'f',b'f*',b'S',b's',b'B',b'B*',b'b',b'b*']:continue
  if colour is not None and o in [b'Tj',b'TJ',b"'",b'"']:ops.append(([FloatObject(v)for v in colour],b'k'))
  ops.append((a,o))
 stream.operations=ops;piece[NameObject('/Contents')]=stream;return piece
def colour_at(folio,x,y):
 src=basepdf.pages[folio-98];im=next(i.image for i in src.images if i.image.width>1000 and i.image.height>1000)
 box=next(i for i in basetext.pages[folio-98].images if i['srcsize'][0]>1000 and i['srcsize'][1]>1000)
 px=int((x-box['x0'])/(box['x1']-box['x0'])*im.width);py=int((y-box['top'])/(box['bottom']-box['top'])*im.height)
 assert im.mode=='CMYK';return tuple(v/255 for v in im.getpixel((px,py)))
def native_curve(c,curve,dx):
 p=c.beginPath()
 for op,*points in curve['path']:
  pts=[(x+dx,H-y)for x,y in points]
  if op=='m':p.moveTo(*pts[0])
  elif op=='l':p.lineTo(*pts[0])
  elif op=='c':p.curveTo(*(v for pt in pts for v in pt))
  elif op=='h':p.close()
  else:raise ValueError(op)
 return p
def in_poly(x,y,pts):
 inside=False;j=len(pts)-1
 for i,(xi,yi)in enumerate(pts):
  xj,yj=pts[j]
  if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi:inside=not inside
  j=i
 return inside
out=PdfWriter();parents={};records=[]
for i,row in enumerate(rows):
 path=row['source'];src=readers[path].pages[row['sourceIndex']];before=texts[path].pages[row['sourceIndex']];oldfolio=row['sourceFolio'];folio=row['folio'];dx=row['dx']
 paper=colour_at(oldfolio,5,600)
 page=overlay(lambda c:(c.setFillColorCMYK(*paper),c.rect(0,0,W,H,fill=1,stroke=0)))
 body=region(src,(0,0,W,645));bodytext=None
 if row['restoreOvalBelowPt'] is not None:
  # Keep all native lettering above the restored decorative background,
  # including long tomato crop labels that overlap the oval's lower curve.
  bodytext=text_only(region(src,(0,0,W,645)))
  stream=body.get_contents();stream.operations=[(a,o)for a,o in stream.operations if o not in [b'Tj',b'TJ',b"'",b'"']];body[NameObject('/Contents')]=stream
 page.merge_transformed_page(body,Transformation().translate(dx,0))
 # Restore only the uncovered outer edge after a leftward parity shift, and
 # the older component builders' clipped lower oval curves. The exact
 # original Bezier path is reused with the current native CMYK fill.
 patches=[]
 if dx<0:patches.append((W+dx,0,W,74))
 if row['restoreOvalBelowPt'] is not None:patches.append((0,row['restoreOvalBelowPt'],W,74))
 if patches:
  curve=next(c for c in native.pages[oldpages[oldfolio]].curves if c['top']<0 and 60<c['bottom']<80 and c['width']>190)
  soft=colour_at(oldfolio,410+(25.51171875 if oldfolio%2 else 0),5)
  # Record lettering needing the foreground pass after curve restoration.
  covered=[]
  for ch in before.chars:
   if row['restoreOvalBelowPt'] is None or ch['bottom']<row['restoreOvalBelowPt'] or ch['top']>74:continue
   for xx,yy in [(ch['x0'],ch['top']),(ch['x1'],ch['top']),(ch['x0'],ch['bottom']),(ch['x1'],ch['bottom']),((ch['x0']+ch['x1'])/2,(ch['top']+ch['bottom'])/2)]:
    if yy>=row['restoreOvalBelowPt'] and in_poly(xx,yy,curve['pts']):covered.append(ch['text']);break
  assert not covered or bodytext is not None,(folio,'oval would cover text',covered)
  def draw_patches(c):
   for x,t,r,b in patches:
    c.saveState();clip=c.beginPath();clip.rect(x,H-b,r-x,b-t);c.clipPath(clip,stroke=0,fill=0);c.setFillColorCMYK(*soft);c.drawPath(native_curve(c,curve,dx),fill=1,stroke=0);c.restoreState()
  page.merge_page(overlay(draw_patches))
 if bodytext is not None:page.merge_transformed_page(bodytext,Transformation().translate(dx,0))
 # The target-folio baseline supplies native footer glyphs at the correct
 # mirrored positions. Only its text is reused, in this group's original ink.
 footerchars=[c for c in before.chars if c['top']>=645];assert footerchars
 footcolour=footerchars[0]['non_stroking_color'];assert len(footcolour)==4
 page.merge_page(text_only(region(basepdf.pages[folio-98],(0,645,W,H)),footcolour))
 out.add_page(page);out.set_page_label(i,i,style='/D',start=folio)
 group=next(g for g in plan['groups']if g['group']==row['group'])
 if row['groupPage']==1:
  title=row['group'].replace('_troubles','').replace('_',' ').title();parents[row['group']]=out.add_outline_item(f'{title} · {group["newFolios"][0]}–{group["newFolios"][-1]}',i)
 if row['groupPage']==row['groupPages']:out.add_outline_item(f'Last page · {folio}',i,parent=parents[row['group']])
 records.append(dict(**row,ovalPatchRects=patches,entryCount=sum(q['folio']==folio for q in entrymap)))
 if (i+1)%10==0:print(f'Assembled {i+1}/41',flush=True)
out.page_layout='/TwoPageLeft';out.page_mode='/UseOutlines'
out.add_metadata({'/Title':'The Vegetable Guru – all approved Troubles changes, 28 November 2026','/Author':'John Lennon','/Subject':'41 pages, folios 98–138; all approved advice and layouts, 218 retained entries. Celery Heart Rot and Lettuce Root Maggot omitted by author. Review section; full book and supplier files unchanged.'})
target=R/'output/pdf/troubles-combined-review-2026-11-28/Vegetable-Guru-Troubles-Current-Review.pdf';target.parent.mkdir(parents=True,exist_ok=True)
out.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);out.write(target)
sortkey=lambda c:(round(c['top'],2),round(c['x0'],2),c['text'])
with pdfplumber.open(target)as final:
 assert len(final.pages)==41
 for i,row in enumerate(records):
  before=texts[row['source']].pages[row['sourceIndex']];after=final.pages[i];expected=[]
  for c in before.chars:
   if c['top']<645:
    z=dict(c);z['x0']+=row['dx'];expected.append(z)
  a=sorted(expected,key=sortkey);b=sorted([c for c in after.chars if c['top']<645],key=sortkey)
  assert len(a)==len(b),(row['folio'],'glyph count',len(a),len(b));error=0
  for x,y in zip(a,b):
   assert (x['text'],x['fontname'],x['non_stroking_color'])==(y['text'],y['fontname'],y['non_stroking_color']),(row['folio'],'glyph/style')
   error=max(error,abs(x['x0']-y['x0']),abs(x['top']-y['top']),abs(x['size']-y['size']))
  assert error<.002,(row['folio'],error)
  text=after.extract_text()or'';assert f'Page {row["groupPage"]} of {row["groupPages"]}'in text
  assert text.count('IDENTIFICATION')==row['entryCount'],(row['folio'],row['entryCount'])
  footer=[c for c in after.chars if c['top']>=645];ftext=''.join(c['text']for c in footer).replace(' ','');assert ftext=='VEGETABLETROUBLES'+str(row['folio']),(row['folio'],ftext)
  left=48.1875 if row['folio']%2 else 22.67578125;right=left+453.5390625
  assert all(c['x0']>=left-.5 and c['x1']<=right+.7 for c in after.chars),(row['folio'],'text outside mirrored margins')
  assert abs(after.width-W)<.01 and abs(after.height-H)<.01
  row.update(nativeGlyphsVerified=len(a),maxGeometryErrorPt=error,mirroredMarginsVerified=True)
  if (i+1)%10==0:print(f'Checked {i+1}/41',flush=True)
 combined=' '.join(pg.extract_text()or''for pg in final.pages)
 assert combined.count('IDENTIFICATION')==218 and combined.count('FIX')==215
 assert 'Celery Heart Rot'not in combined and 'Lettuce Root Maggot'not in combined
report=dict(date='2026-11-28',status='Consolidated approved Troubles review; not installed in the full interior',output=str(target.relative_to(R)),sha256=sha(target),bytes=target.stat().st_size,pages=41,previousPages=47,pagesSaved=6,folios=[98,138],groups=14,conditionEntries=218,fixParagraphs=215,omissions=[dict(group='celery_troubles',key='celery_heart_rot',canonicalRecordRetained=True),dict(group='lettuce_troubles',key='lettuce_root_maggot',canonicalRecordRetained=True)],parityChanges=sum(r['dx']!=0 for r in records),nativeBodySizesChanged=False,bodyWrappingChanged=False,sourceArtworkRescaled=False,wordingChanged=False,sourceHashes=hashes,checks=records,canonicalDataChanged=False,officialInteriorChanged=False,externalReferences='Full-book contents, index, guide cross-references and section-divider mini-contents need these new folios during complete-interior integration; no printed body page references occur inside this section.')
assert sha(official)==official_hash
for path,h in hashes.items():assert sha(R/path)==h
(D/'CHECKS.json').write_text(json.dumps(report,indent=2)+'\n')
print(target,flush=True);print(f'{target.stat().st_size} bytes; 41 pages / 218 entries / 215 FIX paragraphs verified.',flush=True)
renders=D/'renders';renders.mkdir(exist_ok=True);doc=pdfium.PdfDocument(target)
def render(i,scale=1.2):
 pg=doc[i];bm=pg.render(scale=scale);im=bm.to_pil().convert('RGB').copy();bm.close();pg.close();return im
for start in range(0,41,8):
 sheet=Image.new('RGB',(1400,980),'#ddd');draw=ImageDraw.Draw(sheet)
 for k,i in enumerate(range(start,min(start+8,41))):
  im=render(i);im.thumbnail((334,450));x=k%4*350+8;y=k//4*490;sheet.paste(im,(x,y+25));draw.text((x,y+7),f'{98+i} · {records[i]["entryCount"]} entries',fill='black')
 sheet.save(renders/f'contact-{start+98}-{min(start+7,40)+98}.png')
for folio in [105,109,110,112,119,120,121,122,131,132,137,138]:render(folio-98,1.7).save(renders/f'folio-{folio}.png')
for left in [108,112,118,120,130,132,136]:
 a=render(left-98,1.3);b=render(left-97,1.3);sheet=Image.new('RGB',(a.width+b.width,a.height),'white');sheet.paste(a,(0,0));sheet.paste(b,(a.width,0));sheet.save(renders/f'spread-{left}-{left+1}.png')
