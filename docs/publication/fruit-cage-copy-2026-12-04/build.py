from pathlib import Path
from io import BytesIO
import hashlib,json,shutil,unicodedata
import numpy as np
import pypdfium2 as pdfium
from pypdf import PdfReader,PdfWriter,Transformation
from pypdf.generic import NameObject,ArrayObject,ByteStringObject,FloatObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
R=Path(__file__).resolve().parents[3];D=R/'docs/publication/fruit-cage-copy-2026-12-04';O=R/'output/pdf/fruit-cage-copy-2026-12-04';O.mkdir(parents=True,exist_ok=True)
assert not (D/'APPROVAL.json').exists(),'Approved component: make a new revision'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
EXPECTED_BASELINES={'156': '8e7483deef49522a37b573d4e77b377ef20b7375250f9a75dea3570cdd138731', '157': '00e37e4d0de63dd370dc6a7b8c313a3018ddb0b6f893e88faef6c5eaa686ff5a'}
for n in [156,157]:
 p=O/f'baseline-{n}.pdf'
 if not p.exists():shutil.copy2(R/f'tmp/pdfs/fruit-cage-copy-2026-12-04/baseline-{n}.pdf',p)
 assert sha(p)==EXPECTED_BASELINES[str(n)],'Baseline changed; review before rebuilding'
copy_path=R.parent/'hackriculture-resources/summaries/plant-protection-supports/netting-copy.json';copy=json.loads(copy_path.read_text());text=copy['pages'][0]['cageText']
assert sha(copy_path)=='c7b26c3168fa1edb66261debb096fbb3fcae1d6048582f5c440e2faa1170ff04','Source copy changed; review before rebuilding'
old_sentence='Set sturdy timber posts into the ground, join them with rails and brace the corners.'
new_sentence='Build a box or cage using timber rails and brace the corners.'
assert text.count(new_sentence)==1 and old_sentence not in text
old_paragraph=text.replace(new_sentence,old_sentence)
fontpath=R/'docs/publication/artwork-proposals/2026-11-25-interior-title-wheelbarrow-layered-07/Layered-Title-Page/Fonts-Source/Nunito.ttf'
pdfmetrics.registerFont(TTFont('CageNunito',str(fontpath)))
size=9.45549;scale=1.00035;leading=12.7574;maxwidth=212.36
width=lambda s:pdfmetrics.stringWidth(s,'CageNunito',size)*scale
lines=[];line=''
for word in text.split():
 candidate=(line+' '+word).strip()
 if line and width(candidate)>maxwidth:lines.append(line);line=word
 else:line=candidate
lines.append(line);assert len(lines)==9 and ' '.join(lines)==text
# Same full Nunito Sans source as the existing subset; all tested metrics match.
# The existing subset lacks capital B, so embed that source for this paragraph.
mem=BytesIO();c=canvas.Canvas(mem);c.setFont('CageNunito',size)
for i,line in enumerate(lines):c.drawString(0,800-i*leading,line)
c.save();mem.seek(0);donor=PdfReader(mem).pages[0];dops=donor.get_contents().operations
fname=[a[0] for a,op in dops if op==b'Tf'][-1]
encoded=[]
for a,op in dops:
 if op==b'Tj':encoded.append(a[0] if isinstance(a[0],bytes) else a[0].get_original_bytes())
assert len(encoded)==len(lines)
source=PdfReader(O/'baseline-156.pdf').pages[0]
norm=lambda s:' '.join(unicodedata.normalize('NFKC',s).split())
assert norm(old_paragraph) in norm(source.extract_text())
f=source['/Resources']['/Font']['/R2684']
for ch,code in [('A',1),('a',62),('b',70),('e',75),('f',80),(' ',170)]:assert float(f['/Widths'][code-int(f['/FirstChar'])])==pdfmetrics.stringWidth(ch,'CageNunito',1000)
w=PdfWriter();w.add_page(source);page=w.pages[0];stream=page.get_contents();ops=stream.operations
assert ops[145][1]==b'Tf' and ops[145][0][0]=='/R2684' and ops[169][1]==b'ET'
page['/Resources']['/Font'][NameObject('/CageBody')]=donor['/Resources']['/Font'][fname].clone(w)
ops[145][0][0]=NameObject('/CageBody')
# Keep original text matrix, size and CMYK colour. Reflow only the paragraph.
replacement=[([FloatObject(leading)],b'TL')]
for i,raw in enumerate(encoded):
 if i:replacement.append(([],b'T*'))
 replacement.append(([ArrayObject([ByteStringObject(raw)])],b'TJ'))
ops[147:169]=replacement;stream.operations=ops;page.replace_contents(stream)
out=O/'Vegetable-Guru-Netting-Fruit-Cage.pdf';w.add_metadata({'/Title':'The Vegetable Guru — Netting: permanent fruit cage correction','/Author':'John Lennon','/Subject':'John’s exact replacement paragraph; folio 156 / physical 158 after new title leaf; unit-neutral'});w.write(out)
result=PdfReader(out).pages[0]
assert norm(result.extract_text())==norm(source.extract_text()).replace(norm(old_paragraph),norm(text))
for name,ref in source['/Resources']['/XObject'].items():assert ref.get_object()._data==result['/Resources']['/XObject'][name].get_object()._data
for box in ['mediabox','cropbox','trimbox','bleedbox']:assert list(getattr(source,box))==list(getattr(result,box))
def render(path,scale=2):
 d=pdfium.PdfDocument(path);return d[0].render(scale=scale).to_pil().convert('RGB')
before=np.asarray(render(O/'baseline-156.pdf'));after=render(out);diff=np.any(before!=np.asarray(after),axis=2);outside=diff.copy();outside[920:1200,520:960]=False;assert not outside.any(),'Changes outside target paragraph'
yy,xx=np.where(diff);assert len(xx);after.save(O/'page-156.png')
facing=PdfWriter();pw,ph=float(result.mediabox.width),float(result.mediabox.height);spread=facing.add_blank_page(pw*2,ph);spread.merge_page(result);spread.merge_transformed_page(PdfReader(O/'baseline-157.pdf').pages[0],Transformation().translate(pw,0));facingpath=O/'Vegetable-Guru-Netting-Fruit-Cage-Facing-Spread.pdf';facing.write(facingpath);render(facingpath,1).save(O/'facing-156-157.png')
report={'date':'2026-12-04','status':'Prepared for John’s review; not approved or assembled','logicalFolio':156,'physicalPageAfterNewLeaf':158,'editions':'Both; unit-neutral text and page','copy':{'path':str(copy_path),'sha256':sha(copy_path),'field':'pages[0].cageText','oldSentence':old_sentence,'newSentence':new_sentence,'newParagraph':text},'page':{'path':str(out.relative_to(R)),'sha256':sha(out),'bytes':out.stat().st_size},'facing':{'path':str(facingpath.relative_to(R)),'sha256':sha(facingpath),'folios':[156,157]},'font':{'path':str(fontpath.relative_to(R)),'sha256':sha(fontpath),'sizePt':size,'xScale':scale,'leadingPt':leading,'availableWidthPt':maxwidth,'maxLineWidthPt':max(map(width,lines)),'lineCount':len(lines),'lines':lines},'sources':[{'path':str((O/f'baseline-{n}.pdf').relative_to(R)),'sha256':sha(O/f'baseline-{n}.pdf')} for n in [156,157]],'fullBaseline':{'path':'output/pdf/interior-corrected-refresh-2026-11-30/Vegetable-Guru-Interior-Corrected-2026-11-30.pdf','sha256':'6ce7fb8dc59e91136e27c67d45698c4cbe1f04c062793b1f58dc2a86ef97979b'},'checks':['Exact user-supplied paragraph, naturally reflowed','All other text unchanged, comparing normalised whitespace and ligatures','Original Nunito Sans size, text origin and CMYK colour retained','All image streams byte-identical','Page boxes unchanged','Every pixel outside the target paragraph identical at 144 dpi'],'changedPixelBounds144dpi':[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]}
(O/'CHECKS.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(json.dumps({'page':report['page'],'lines':lines,'changedPixelBounds144dpi':report['changedPixelBounds144dpi']},indent=2))
