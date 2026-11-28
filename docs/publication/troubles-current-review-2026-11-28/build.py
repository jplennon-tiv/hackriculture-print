"""Assemble the latest approved Troubles pages for whitespace review, without reflow."""
from pathlib import Path
from collections import Counter, defaultdict
import ast, hashlib, io, json, logging
import pdfplumber, pypdfium2 as pdfium
import numpy as np
from PIL import Image, ImageDraw
from pypdf import PdfReader, PdfWriter, Transformation
from pypdf.generic import FloatObject, NameObject, DictionaryObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent; R=D.parents[2]; P=R/'docs/publication'
W=185*72/25.4; H=240*72/25.4
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
official=R/'output/pdf/current/Vegetable-Guru-Interior.pdf'
official_hash='99f0f0e9e2416d24fc1208089f6f044314e7929e0fadf640be0a248e9bc1f7d8'
assert sha(official)==official_hash
audit=json.loads((P/'troubles-fix-audit-2026-11-27/CHECKS.json').read_text())
base=R/audit['corrected_section']['path']; assert sha(base)==audit['corrected_section']['sha256']
sources={'alignment':base}; selection={f:('alignment',f-98) for f in range(98,145)}
# Later approved derivatives supersede earlier pages; tomato preserves the approved magnesium copy.
for name,folder,filename in [
    ('fix','troubles-fix-extract-2026-11-27','Vegetable-Guru-First-Ten-FIX-Rewrites.pdf'),
    ('tomato','tomato-troubles-grouping-2026-11-27','Vegetable-Guru-Tomato-Troubles-Grouped.pdf'),
    ('aphid','aphid-advice-2026-11-27','Vegetable-Guru-Aphid-Advice-Review.pdf')]:
    approval=json.loads((P/folder/'APPROVAL.json').read_text()); assert approval['status']=='approved'
    path=P/folder/'approved'/filename
    expected=approval.get('pdf_sha256') or approval['frozen_files'][str(path.relative_to(R))]['sha256']
    assert sha(path)==expected
    sources[name]=path
    for i,f in enumerate(approval['folios']):
        if 98<=f<=144: selection[f]=(name,i)
plan=json.loads((P/'whole-book-order-preview/interior-six-fixes-2026-11-22/TROUBLES-REFLOW.json').read_text())
groups=defaultdict(list)
for p in plan: groups[p['group']].append(p['folio'])
theme_source=(R/'src/print/familyTheme.ts').read_text()
mapping=theme_source.split('troubleFamilies:Record<string,string>={',1)[1].split('};',1)[0]
families=dict(__import__('re').findall(r"(\w+):'([^']+)'",mapping))
donors={'Peas & Beans':16,'Root Crops':24,'Brassicas':30,'Stalks & Shoots':40,'Onion Family':60,'Salads & Leaves':82,'Fruiting Crops':88}
helper=P/'troubles-header-navigation-trial-2026-11-26/approved/build.py'
tree=ast.parse(helper.read_text())
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['mult','edit_text']],type_ignores=[]),str(helper),'exec'))
fonts=P/'artwork-proposals/2026-11-25-interior-title-actor-redraw-08/Layered-Title-Page/Fonts-Source'
for n,f in [('Lilita','Lilita.ttf'),('Nunito','Nunito.ttf')]:pdfmetrics.registerFont(TTFont(n,str(fonts/f)))
readers={n:PdfReader(p) for n,p in sources.items()}; textdocs={n:pdfplumber.open(p) for n,p in sources.items()}
native=PdfReader(official); out=PdfWriter(); clones=[]; records=[]; parents={}
for folio in range(98,145):
    group=next(k for k,fs in groups.items() if folio in fs); fs=groups[group]
    label=f'Page {folio-fs[0]+1} of {len(fs)}'; category=families[group].upper()
    name,index=selection[folio]; clone=PdfWriter();clones.append(clone);page=clone.add_page(readers[name].pages[index]);page.pop('/Annots',None)
    edits=None
    if name=='alignment':
        edits=edit_text(page,'trial')
        dw=PdfWriter();clones.append(dw);donor=dw.add_page(native.pages[donors[families[group]]-1]);donor.pop('/Annots',None)
        edit_text(donor,'category');page.merge_transformed_page(donor,Transformation().translate(25.5117 if folio%2 else 0,0))
        # The Cucurbit applicability line reaches x>390 at y=48. Restrict this
        # sample to the tilted sticker itself, preserving its pale ink and centre.
        chars=[c for c in textdocs[name].pages[index].chars if c['x0']>390 and c['top']<40]
        assert chars and all(c['non_stroking_color']==chars[0]['non_stroking_color'] for c in chars)
        assert chars[0]['non_stroking_color'][-1]==0
        cx=(min(c['x0']for c in chars)+max(c['x1']for c in chars))/2
        buf=io.BytesIO();cv=canvas.Canvas(buf,pagesize=(W,H),initialFontName='Nunito')
        cv.translate(cx,H-34);cv.rotate(-4);cv.setFillColorCMYK(*chars[0]['non_stroking_color']);cv.setFont('Lilita',12);cv.drawCentredString(0,-3,label);cv.save();buf.seek(0)
        page.merge_page(PdfReader(buf).pages[0])
    i=len(out.pages);out.add_page(page);out.set_page_label(i,i,style='/D',start=folio)
    if folio==fs[0]:parents[group]=out.add_outline_item(group.replace('_troubles','').replace('_',' ').title()+f' · {fs[0]}–{fs[-1]}',i)
    if folio==fs[-1]:out.add_outline_item(f'Last page · {folio}',i,parent=parents[group])
    records.append(dict(folio=folio,group=group,source=name,source_index=index,category=category,sticker=label,header_applied=edits is not None))
target=R/'output/pdf/troubles-current-review-2026-11-28/Vegetable-Guru-Troubles-Current-Review.pdf';target.parent.mkdir(parents=True,exist_ok=True)
out.page_layout='/TwoPageLeft';out.page_mode='/UseOutlines'
out.add_metadata({'/Title':'The Vegetable Guru – current Troubles review, 28 November 2026','/Author':'John Lennon','/Subject':'Folios 98–144 with all current approved Troubles changes. Existing entry layout and whitespace retained for review.'})
out.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);out.write(target)

def render(doc,i,scale=1):
    page=doc[i];bitmap=page.render(scale=scale);im=bitmap.to_pil().convert('RGB').copy();bitmap.close();page.close();return im
sig=lambda c:(c['text'],round(c['x0'],3),round(c['top'],3),round(c['size'],3),str(c['non_stroking_color']))
image_sources={n:pdfium.PdfDocument(p)for n,p in sources.items()};final=pdfium.PdfDocument(target)
with pdfplumber.open(target)as proof:
    assert len(proof.pages)==47
    for i,rec in enumerate(records):
        before=textdocs[rec['source']].pages[rec['source_index']];after=proof.pages[i]
        assert abs(after.width-W)<.01 and abs(after.height-H)<.01
        cutoff=55 if rec['header_applied'] else 0
        assert Counter(sig(c)for c in before.chars if c['top']>cutoff)==Counter(sig(c)for c in after.chars if c['top']>cutoff),(rec['folio'],'glyph mismatch')
        text=''.join(c['text']for c in after.chars).replace(' ','')
        assert rec['category'].replace(' ','')in text and rec['sticker'].replace(' ','')in text,(rec['folio'],'header mismatch')
        a=np.asarray(render(image_sources[rec['source']],rec['source_index']));b=np.asarray(render(final,i))
        assert a.shape==b.shape
        diff=int(np.count_nonzero(a[cutoff:]!=b[cutoff:]));assert diff==0,(rec['folio'],'pixels changed',diff)
        rec.update(native_body_preserved=True,body_pixel_channels_changed=diff)
        if (i+1)%10==0: print(f'Checked {i+1}/47 pages',flush=True)
    combined=' '.join(p.extract_text()or''for p in proof.pages)
    assert combined.count('IDENTIFICATION')==220,combined.count('IDENTIFICATION')
    assert combined.count('FIX')==217,combined.count('FIX')
assert sha(official)==official_hash
ends=[fs[-1]for fs in groups.values()]
renders=D/'renders';renders.mkdir(exist_ok=True)
for setindex,subset in enumerate([ends[:7],ends[7:]]):
    sheet=Image.new('RGB',(1680,1000),'#ddd');draw=ImageDraw.Draw(sheet)
    for j,f in enumerate(subset):
        im=render(final,f-98,1.5);im.thumbnail((365,474));x=j%4*420;y=j//4*500
        draw.text((x+8,y+7),f'Folio {f}',fill='black');sheet.paste(im,(x+8,y+25))
    sheet.save(renders/f'section-ends-{setindex+1}.png')
for f in [114,120,127,129,141,144]:render(final,f-98,1.6).save(renders/f'folio-{f}.png')
checks=dict(date='2026-11-28',status='Consolidated review output; entry layouts unchanged; not installed in full interior',output=str(target.relative_to(R)),sha256=sha(target),bytes=target.stat().st_size,pages=47,folios=[98,144],condition_entries=220,fix_paragraphs=217,section_ends=ends,sources={n:dict(path=str(p.relative_to(R)),sha256=sha(p))for n,p in sources.items()},pages_with_new_header_rollout=sum(r['header_applied']for r in records),checks=records,official_interior_unchanged=True,canonical_data_changed=False)
(D/'CHECKS.json').write_text(json.dumps(checks,indent=2)+'\n')
print(target);print(f'{target.stat().st_size} bytes; all 47 pages verified against their exact selected sources.',flush=True)
