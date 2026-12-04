from pathlib import Path
from io import BytesIO
import json,hashlib
import numpy as np
import pypdfium2 as pdfium
from pypdf import PdfReader,PdfWriter,Transformation
from pypdf.generic import NameObject,TextStringObject,RectangleObject
R=Path(__file__).resolve().parents[3]
SOURCE=R/'output/pdf/channel-portrait-search-2026-12-04/baseline-introduction.pdf'
MASTER=R/'docs/publication/artwork-proposals/2026-11-25-introduction-oval-layout-01/Vegetable-Guru-Introduction-Oval-Trial.pdf'
OUT=R/'output/pdf/introduction-respectable-2026-12-04';OUT.mkdir(parents=True,exist_ok=True)
OLD='labelled or put in a special section; organic is mainstream'
NEW='labelled or put in a special section; organic is respectable'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (Path(__file__).parent/'APPROVAL.json').exists(), 'Approved component: create a new revision.'
source_hash=sha(SOURCE);master_hash=sha(MASTER)
assert source_hash=='dc62e57cd7b4bbe2da32cc622d60ea1a8d8841467c06bac2404d59eb77b0d918'
assert master_hash=='9a3d6eabfdff06d0b546b9b18a67fce4815e9dec097ec5e52445a159019326a5'
source=PdfReader(SOURCE).pages[0];writer=PdfWriter(clone_from=MASTER);page=writer.pages[0]
assert page.get_contents().operations==source.get_contents().operations
for box in ['cropbox','trimbox','bleedbox']:setattr(page,box,RectangleObject(getattr(source,box)))
for name,ref in source['/Resources']['/XObject'].items():page['/Resources']['/XObject'][name]=ref.clone(writer)
stream=page.get_contents();ops=stream.operations;matches=[i for i,(a,o) in enumerate(ops) if o==b'Tj' and a==[OLD]];assert len(matches)==1
ops[matches[0]]=([TextStringObject(NEW)],b'Tj');stream.operations=ops;page.replace_contents(stream)
writer.add_metadata({'/Title':'The Vegetable Guru - Introduction - respectable gardening','/Author':'John Lennon','/Subject':'Requested wording correction, original tomato portrait retained. Focused review component.'})
buf=BytesIO();writer.write(buf);native=PdfReader(buf);clean=PdfWriter();clean.add_page(native.pages[0]);clean.root_object[NameObject('/OCProperties')]=native.trailer['/Root']['/OCProperties'].clone(clean);clean.add_metadata(dict(writer.metadata))
output=OUT/'Vegetable-Guru-Introduction-Respectable-Gardening.pdf';clean.write(output)
result=PdfReader(output).pages[0];assert result.extract_text()==source.extract_text().replace(OLD,NEW)
for name,ref in source['/Resources']['/XObject'].items():assert ref.get_object()._data==result['/Resources']['/XObject'][name].get_object()._data
assert 'gardening is mainstream. Nowadays a book of organic' in result.extract_text()
def render(p,scale=2):
 d=pdfium.PdfDocument(p);return d[0].render(scale=scale).to_pil().convert('RGB')
a=np.asarray(render(SOURCE));after=render(output);diff=np.any(a!=np.asarray(after),axis=2);outside=diff.copy();outside[600:660,:]=False;assert not outside.any();yy,xx=np.where(diff);after.save(OUT/'introduction-preview.png')
facing=PdfWriter();w,h=float(page.mediabox.width),float(page.mediabox.height);spread=facing.add_blank_page(w*2,h);spread.merge_transformed_page(result,Transformation().translate(w,0));facing.write(OUT/'Facing-Blank-and-Introduction.pdf');render(OUT/'Facing-Blank-and-Introduction.pdf',1).save(OUT/'facing-spread.png')
assert sha(SOURCE)==source_hash and sha(MASTER)==master_hash
report={'date':'2026-12-04','status':'User-requested one-word correction prepared for next print assembly','oldPhrase':'organic is mainstream gardening now, and the world is a better place for it.','newPhrase':'organic is respectable gardening now, and the world is a better place for it.','unchangedEarlierSentence':'Now organic gardening is mainstream.','portraitDecision':'John retained the original tomato portrait, accepting its duplication on the rear cover; all 4 December replacement trials are closed and not selected.','logicalFolio':5,'physicalPageAfterApprovedNewTitleLeaf':7,'sourcePage':{'path':str(SOURCE.relative_to(R)),'sha256':source_hash},'layeredMaster':{'path':str(MASTER.relative_to(R)),'sha256':master_hash},'output':{'path':str(output.relative_to(R)),'sha256':sha(output)},'changedPixelBoundsAt144dpi':[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())],'checks':['Exact extracted text differs only in the requested word','Earlier mainstream sentence preserved','All source image streams identical, including original tomato portrait and lower 1991 photograph','Rendered differences confined to the changed line','Original page geometry, native fonts, captions, photo clips and body positions retained','Protected source hashes unchanged'],'scope':'Print component only; both units share this measurement-neutral page. No full-book rebuild, Kindle re-upload, supplier upload or order.'}
(OUT/'CHECKS.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(json.dumps(report['output']|{'changedPixelBoundsAt144dpi':report['changedPixelBoundsAt144dpi']},indent=2))
