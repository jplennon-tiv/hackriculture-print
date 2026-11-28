"""Apply the exact approved header treatment to the eight revised proof pages."""
from pathlib import Path
from collections import Counter
import ast, hashlib, io, json, logging
import numpy as np
import pdfplumber, pypdfium2 as pdfium
from PIL import Image, ImageDraw
from pypdf import PdfReader, PdfWriter, Transformation
from pypdf.generic import FloatObject, NameObject, DictionaryObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent; R=D.parents[2]
MM=72/25.4; W=185*MM; H=240*MM
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
official=R/'output/pdf/current/Vegetable-Guru-Interior.pdf'
expected='99f0f0e9e2416d24fc1208089f6f044314e7929e0fadf640be0a248e9bc1f7d8'
assert sha(official)==expected
source=D/'body-revision.pdf'
c=json.loads((D/'CHECKS.json').read_text()); folios=c['pages']
plan=json.loads((R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22/TROUBLES-REFLOW.json').read_text())
categories={'beetroot_troubles':('ROOT CROPS',24),'brassica_troubles':('BRASSICAS',30),'potato_troubles':('ROOT CROPS',24),'spinach_troubles':('SALADS & LEAVES',82),'tomato_troubles':('FRUITING CROPS',88)}
approved=R/'docs/publication/troubles-header-navigation-trial-2026-11-26/approved/build.py'
# Reuse only the frozen pure text-transform functions, never execute its trial builder.
tree=ast.parse(approved.read_text())
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['mult','edit_text']],type_ignores=[]),str(approved),'exec'))
fonts=R/'docs/publication/artwork-proposals/2026-11-25-interior-title-actor-redraw-08/Layered-Title-Page/Fonts-Source'
pdfmetrics.registerFont(TTFont('Lilita',str(fonts/'Lilita.ttf')))
pdfmetrics.registerFont(TTFont('Nunito',str(fonts/'Nunito.ttf')))
body=PdfReader(source); native=PdfReader(official); out=PdfWriter(); clones=[]; results=[]
with pdfplumber.open(source) as pl:
 for idx,folio in enumerate(folios):
  group=next(p['group']for p in plan if p['folio']==folio)
  group_folios=[p['folio']for p in plan if p['group']==group]
  category,donor_folio=categories[group]
  clone=PdfWriter();clones.append(clone);page=clone.add_page(body.pages[idx]);page.pop('/Annots',None)
  edits=edit_text(page,'trial')
  dw=PdfWriter();clones.append(dw);donor=dw.add_page(native.pages[donor_folio-1]);donor.pop('/Annots',None)
  edit_text(donor,'category')
  page.merge_transformed_page(donor,Transformation().translate(25.5117 if folio%2 else 0,0))
  white=[ch for ch in pl.pages[idx].chars if ch['x0']>390 and ch['top']<49]
  cx=(min(ch['x0']for ch in white)+max(ch['x1']for ch in white))/2
  label=f'Page {folio-min(group_folios)+1} of {len(group_folios)}'
  buf=io.BytesIO();cv=canvas.Canvas(buf,pagesize=(W,H),initialFontName='Nunito')
  cv.translate(cx,H-34);cv.rotate(-4);cv.setFillColorCMYK(*white[0]['non_stroking_color'])
  cv.setFont('Lilita',12);cv.drawCentredString(0,-3,label);cv.save();buf.seek(0)
  page.merge_page(PdfReader(buf).pages[0]);out.add_page(page)
  out.set_page_label(idx,idx,style='/D',start=folio)
  out.add_outline_item(f'Folio {folio} · {label}',idx)
  results.append({'folio':folio,'group':group,'category':category,'donor':donor_folio,'sticker':label,**edits})
folder=R/'output/pdf/troubles-fix-revision-2026-11-27';folder.mkdir(exist_ok=True)
target=folder/'Vegetable-Guru-First-Ten-FIX-Rewrites.pdf'
out.add_metadata({'/Title':'The Vegetable Guru – revised FIX advice and approved headers','/Author':'John Lennon','/Subject':'Eight-page review proof: manganese-fortified seaweed option; approved category and Page x of y navigation.'})
out.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);out.write(target)
def render(doc,i,scale=1.6):
 p=doc[i];b=p.render(scale=scale);im=b.to_pil().convert('RGB').copy();b.close();p.close();return im
orig=pdfium.PdfDocument(source);final=pdfium.PdfDocument(target)
sig=lambda ch:(ch['text'],round(ch['x0'],3),round(ch['top'],3),round(ch['size'],3),str(ch['non_stroking_color']))
with pdfplumber.open(source)as a,pdfplumber.open(target)as b:
 for i,rec in enumerate(results):
  assert Counter(sig(ch)for ch in a.pages[i].chars if ch['top']>50)==Counter(sig(ch)for ch in b.pages[i].chars if ch['top']>50),(rec,'body glyphs changed')
  text=''.join(ch['text']for ch in b.pages[i].chars).replace(' ','')
  assert rec['category'].replace(' ','')in text and rec['sticker'].replace(' ','')in text
  assert not any(ch['text']=='V'and ch['x0']>390 and ch['top']<50 for ch in b.pages[i].chars)
  ia=render(orig,i);ib=render(final,i)
  diff=int(np.count_nonzero(np.asarray(ia)[88:]!=np.asarray(ib)[88:]));assert diff==0,(rec,diff)
  ib.save(D/'renders'/f'folio-{rec["folio"]}.png')
  rec.update(body_glyphs_preserved=True,body_pixel_channels_changed=diff)
assert sha(official)==expected
c.update(pdf=str(target.relative_to(R)),sha256=sha(target),bodyProofSha256=sha(source),headerChecks=results,approvedHeaderSourceSha256=sha(approved),officialSourceSha256=expected,officialPdfChanged=False)
(D/'CHECKS.json').write_text(json.dumps(c,indent=2)+'\n')
sheet=Image.new('RGB',(1600,2200),'#cccccc')
for i,f in enumerate(folios):
 im=render(final,i,1);im.thumbnail((390,1020));x=i%4*400;y=i//4*1100
 # Two rows of full pages, with labels above each image.
 sheet.paste(im,(x,y+28));ImageDraw.Draw(sheet).text((x+6,y+7),str(f),fill='black')
sheet.crop((0,0,1600,1650)).save(D/'renders/final-contact.png')
print('All eight approved headers applied. Body glyphs and pixels unchanged by header pass.')
print(target)
