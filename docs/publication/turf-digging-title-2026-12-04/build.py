from pathlib import Path
from io import BytesIO
import hashlib,json,shutil
import numpy as np
import pypdfium2 as pdfium
from pypdf import PdfReader,PdfWriter,Transformation
from pypdf.generic import NameObject,ArrayObject,ByteStringObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
R=Path(__file__).resolve().parents[3]
D=R/'docs/publication/turf-digging-title-2026-12-04'
O=R/'output/pdf/turf-digging-title-2026-12-04';O.mkdir(parents=True,exist_ok=True)
assert not (D/'APPROVAL.json').exists(),'Approved component: create a new revision'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for n in [154,155]:
 target=O/f'baseline-{n}.pdf'
 if not target.exists():shutil.copy2(R/f'tmp/pdfs/turf-digging-title-2026-12-04/baseline-{n}.pdf',target)
assert sha(R/'output/pdf/turf-digging-title-2026-12-04/baseline-154.pdf')=='571f615c84d9d62ee11865fb1d26c9734210c7dc932b267a50c192a5da86b858', 'Baseline changed; rebase before rebuilding'
assert sha(R/'output/pdf/turf-digging-title-2026-12-04/baseline-155.pdf')=='0a8db5af39cef22f7a553d8958641396d3ca7743d714e61bb25986a0c751c561', 'Baseline changed; rebase before rebuilding'
copy_path=R.parent/'hackriculture-resources/summaries/lifting-and-using-turf/copy.json'
copy=json.loads(copy_path.read_text());title=copy['pages'][0]['subtitle']
assert title=='Digging – lifting turf'
fontpath=R/'docs/publication/artwork-proposals/2026-11-25-interior-title-wheelbarrow-layered-07/Layered-Title-Page/Fonts-Source/Lilita.ttf'
pdfmetrics.registerFont(TTFont('TurfLilita',str(fontpath)))
size=22.5131;width=pdfmetrics.stringWidth(title,'TurfLilita',size)*1.00035
assert width<300
# The original heading subset lacks capital D and en dash. Embed the same full
# Lilita One source, retaining the original text matrix, size and CMYK colour.
mem=BytesIO();c=canvas.Canvas(mem);c.setFont('TurfLilita',size);c.drawString(0,0,title);c.save();mem.seek(0)
donor=PdfReader(mem).pages[0];dops=donor.get_contents().operations
fontname=[a[0] for a,op in dops if op==b'Tf'][-1]
encoded=[a[0] for a,op in dops if op==b'Tj'][-1]
raw=encoded if isinstance(encoded,bytes) else encoded.get_original_bytes()
source=PdfReader(O/'baseline-154.pdf').pages[0];oldtext=source.extract_text();assert oldtext.count('Lifting and using turf')==1
w=PdfWriter();w.add_page(source);page=w.pages[0];stream=page.get_contents();ops=stream.operations
assert ops[31][1]==b'Tf' and ops[33][1]==b'TJ' and ops[31][0][0]=='/R2646'
page['/Resources']['/Font'][NameObject('/TurfTitle')]=donor['/Resources']['/Font'][fontname].clone(w)
ops[31][0][0]=NameObject('/TurfTitle');ops[33]=([ArrayObject([ByteStringObject(raw)])],b'TJ');stream.operations=ops;page.replace_contents(stream)
out=O/'Vegetable-Guru-Digging-Lifting-Turf.pdf'
w.add_metadata({'/Title':'The Vegetable Guru — Cultivation: Digging – lifting turf','/Author':'John Lennon','/Subject':'Print title correction; logical folio 154, physical page 156 after new title leaf; both measurement editions'});w.write(out)
result=PdfReader(out).pages[0];assert result.extract_text()==oldtext.replace('Lifting and using turf',title)
for name,ref in source['/Resources']['/XObject'].items():assert ref.get_object()._data==result['/Resources']['/XObject'][name].get_object()._data
for box in ['mediabox','cropbox','trimbox','bleedbox']:assert list(getattr(source,box))==list(getattr(result,box))
def render(path,scale=2):
 d=pdfium.PdfDocument(path);return d[0].render(scale=scale).to_pil().convert('RGB')
before=np.asarray(render(O/'baseline-154.pdf'));after=render(out);diff=np.any(before!=np.asarray(after),axis=2);outside=diff.copy()
outside[110:165,340:970]=False
assert not outside.any(),'Changed pixels outside subtitle'
yy,xx=np.where(diff);assert len(xx)
after.save(O/'page-154.png')
facing=PdfWriter();pw,ph=float(result.mediabox.width),float(result.mediabox.height)
spread=facing.add_blank_page(pw*2,ph);spread.merge_page(result);spread.merge_transformed_page(PdfReader(O/'baseline-155.pdf').pages[0],Transformation().translate(pw,0))
facingpath=O/'Vegetable-Guru-Digging-Lifting-Turf-Facing-Spread.pdf';facing.write(facingpath);render(facingpath,1).save(O/'facing-154-155.png')
report={'date':'2026-12-04','status':'Prepared for John’s review; not approved or assembled','title':'Cultivation · '+title,'logicalFolio':154,'physicalPageAfterNewLeaf':156,'editions':'Both: unit-neutral page','page':{'path':str(out.relative_to(R)),'sha256':sha(out),'bytes':out.stat().st_size},'facing':{'path':str(facingpath.relative_to(R)),'sha256':sha(facingpath),'folios':[154,155]},'copy':{'path':str(copy_path),'sha256':sha(copy_path)},'font':{'path':str(fontpath.relative_to(R)),'sha256':sha(fontpath),'name':'Lilita One','sizePt':size,'subtitleWidthPt':width,'originXPt':175.2891,'baselineYPt':602.2691},'sources':[{'path':str((O/f'baseline-{n}.pdf').relative_to(R)),'sha256':sha(O/f'baseline-{n}.pdf')} for n in [154,155]],'fullBaseline':{'path':'output/pdf/interior-corrected-refresh-2026-11-30/Vegetable-Guru-Interior-Corrected-2026-11-30.pdf','sha256':'6ce7fb8dc59e91136e27c67d45698c4cbe1f04c062793b1f58dc2a86ef97979b'},'checks':['All extracted text unchanged except requested subtitle','All image streams byte-identical','All original page boxes retained','Every rendered pixel outside subtitle unchanged at 144 dpi','Native embedded Lilita One, original size/position/CMYK colour','New subtitle fits the original one-line heading area'],'changedPixelBounds144dpi':[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]}
(O/'CHECKS.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'page':report['page'],'subtitleWidthPt':width,'changedPixelBounds144dpi':report['changedPixelBounds144dpi']},indent=2))
