"""Apply approved Troubles headers and assemble only the 23 affected proof pages."""
from pathlib import Path
from collections import Counter
import ast,hashlib,io,json,logging
import pdfplumber,pypdfium2 as pdfium
from PIL import Image,ImageDraw
from pypdf import PdfReader,PdfWriter,Transformation
from pypdf.generic import FloatObject,NameObject,DictionaryObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent;R=D.parents[2];W=185*72/25.4;H=240*72/25.4
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
official=R/'output/pdf/current/Vegetable-Guru-Interior.pdf';assert sha(official)=='99f0f0e9e2416d24fc1208089f6f044314e7929e0fadf640be0a248e9bc1f7d8'
body=PdfReader(D/'body-revision.pdf');guides=PdfReader(D/'guide-revision.pdf');native=PdfReader(official);out=PdfWriter();clones=[]
c=json.loads((D/'COPY.json').read_text());fs=[e['folio']for e in c['entries']];gs=[e['folio']for e in c['guides']]
plan=json.loads((R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22/TROUBLES-REFLOW.json').read_text())
helper=R/'docs/publication/troubles-header-navigation-trial-2026-11-26/approved/build.py';tree=ast.parse(helper.read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in ['mult','edit_text']],type_ignores=[]),str(helper),'exec'))
fonts=R/'docs/publication/artwork-proposals/2026-11-25-interior-title-actor-redraw-08/Layered-Title-Page/Fonts-Source'
for n,f in [('Lilita','Lilita.ttf'),('Nunito','Nunito.ttf')]:pdfmetrics.registerFont(TTFont(n,str(fonts/f)))
cats={'bean_and_pea_troubles':('PEAS & BEANS',16),'brassica_troubles':('BRASSICAS',30),'carrot_and_parsnip_troubles':('ROOT CROPS',24),'lettuce_troubles':('SALADS & LEAVES',82),'potato_troubles':('ROOT CROPS',24)}
header_checks=[]
for i,f in enumerate(gs):out.add_page(guides.pages[i]);out.set_page_label(i,i,style='/D',start=f);out.add_outline_item(f'Crop guide · folio {f}',i)
with pdfplumber.open(D/'body-revision.pdf')as pl:
 for i,f in enumerate(fs):
  clone=PdfWriter();clones.append(clone);page=clone.add_page(body.pages[i]);page.pop('/Annots',None)
  if f!=137:
   group=next(p['group']for p in plan if p['folio']==f);seq=[p['folio']for p in plan if p['group']==group];category,donorfolio=cats[group]
   edits=edit_text(page,'trial');dw=PdfWriter();clones.append(dw);donor=dw.add_page(native.pages[donorfolio-1]);edit_text(donor,'category');page.merge_transformed_page(donor,Transformation().translate(25.5117 if f%2 else 0,0))
   cs=[ch for ch in pl.pages[i].chars if ch['x0']>390 and ch['top']<49];cx=(min(ch['x0']for ch in cs)+max(ch['x1']for ch in cs))/2
   label=f'Page {f-min(seq)+1} of {len(seq)}';buf=io.BytesIO();cv=canvas.Canvas(buf,pagesize=(W,H),initialFontName='Nunito');cv.translate(cx,H-34);cv.rotate(-4);cv.setFillColorCMYK(*cs[0]['non_stroking_color']);cv.setFont('Lilita',12);cv.drawCentredString(0,-3,label);cv.save();buf.seek(0);page.merge_page(PdfReader(buf).pages[0]);header_checks.append(dict(folio=f,category=category,sticker=label,**edits))
  idx=len(out.pages);out.add_page(page);out.set_page_label(idx,idx,style='/D',start=f);out.add_outline_item(f'Troubles · folio {f}',idx)
target=R/'output/pdf/aphid-advice-2026-11-27/Vegetable-Guru-Aphid-Advice-Review.pdf';target.parent.mkdir(exist_ok=True)
out.add_metadata({'/Title':'The Vegetable Guru – aphid water-control advice','/Author':'John Lennon','/Subject':'23 affected pages for review. Hose/rinsing options; no household-detergent recommendation. Approved tomato grouping retained.'});out.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);out.write(target)
sig=lambda ch:(ch['text'],round(ch['x0'],3),round(ch['top'],3),round(ch['size'],3),str(ch['non_stroking_color']))
with pdfplumber.open(D/'body-revision.pdf')as a,pdfplumber.open(target)as b:
 for i,f in enumerate(fs):
  assert Counter(sig(c)for c in a.pages[i].chars if c['top']>55)==Counter(sig(c)for c in b.pages[len(gs)+i].chars if c['top']>55),(f,'Body changed in header pass')
 for p in b.pages:assert abs(p.width-W)<.01 and abs(p.height-H)<.01
assert len(out.pages)==23
checks=dict(status='Draft for John’s review; not installed',output=str(target.relative_to(R)),sha256=sha(target),folios=gs+fs,pages=23,cropGuideCells=16,troublesFixParagraphs=7,headerChecks=header_checks,tomatoSource='Approved heading-free five-page proof, frozen 27 November',officialInteriorChanged=False,canonicalDataChanged=False,washingUpLiquidAdded=False,units='Both: unchanged unit-neutral replacement copy and original layouts.')
(D/'FINAL-CHECKS.json').write_text(json.dumps(checks,indent=2)+'\n')
renders=D/'renders';renders.mkdir(exist_ok=True);doc=pdfium.PdfDocument(target)
for i,f in enumerate(gs+fs):
 p=doc[i];b=p.render(scale=1.6);im=b.to_pil().convert('RGB').copy();b.close();p.close();im.save(renders/f'folio-{f}.png')
gc=json.loads((D/'GUIDE-CHECKS.json').read_text())['entries']
sheet=Image.new('RGB',(1200,960),'#eee');draw=ImageDraw.Draw(sheet)
for i,e in enumerate(gc):
 im=Image.open(renders/f'folio-{e["folio"]}.png');box=(int((e['x']-2)*1.6),int((e['baselines'][0]-10)*1.6),int((e['right']+2)*1.6),int((e['baselines'][-1]+5)*1.6));im=im.crop(box);im=im.resize((int(im.width*1.25),int(im.height*1.25)))
 x=(i%2)*600;y=(i//2)*120;draw.text((x+10,y+10),f'{e["folio"]} · {e["record"]}',fill='black');sheet.paste(im,(x+10,y+32))
sheet.save(renders/'guide-cells.png')
sheet=Image.new('RGB',(1680,950),'#ddd');draw=ImageDraw.Draw(sheet)
for i,f in enumerate(fs):
 im=Image.open(renders/f'folio-{f}.png');im.thumbnail((410,530));x=i%4*420;y=i//4*460;im.thumbnail((340,435));draw.text((x+6,y+6),str(f),fill='black');sheet.paste(im,(x,y+22))
sheet.save(renders/'troubles-contact.png')
print(target);print('23 affected pages; body text preserved through approved header pass.')
