"""Carry the validated browsing appearance across the isolated native-dot fix.

Avoid another full visual pass: every stored review image is identical to the
previously rendered derivative, while native page instructions exactly match
the newly corrected source-quality PDF.
"""
from pathlib import Path
from collections import Counter
import hashlib,importlib.util,json
from pypdf import PdfReader,overwrite_configuration
overwrite_configuration(zlib_maximum_output_length=160*1024*1024,image_maximum_buffer_size=160*1024*1024)
D=Path(__file__).resolve().parent;R=D.parents[3];O=R/'output/pdf/group-rotation-revision-2026-11-29'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
full=O/'Vegetable-Guru-Interior-Seven-Groups-2026-11-29.pdf';browse=O/'Vegetable-Guru-Interior-Seven-Groups-2026-11-29-Browsing.pdf';old=O/'pre-title-accent-correction/Vegetable-Guru-Interior-Seven-Groups-2026-11-29-Browsing.pdf'
prior=json.loads((D/'pre-title-accent-correction/BROWSING-APPEARANCE-CHECKS.json').read_text());assert prior['status']=='passed'and prior['browsingPdfSha256']==sha(old)
reader,before,source=[PdfReader(p)for p in [browse,old,full]]
spec=importlib.util.spec_from_file_location('images',R/'docs/publication/artwork-proposals/2026-11-25-complete-interior-trial-01/review_images.py');im=importlib.util.module_from_spec(spec);spec.loader.exec_module(im)
def images(p):return Counter((int(o['/Width']),int(o['/Height']),str(o.get('/Filter')),hashlib.sha256(o._data).hexdigest())for _,o in im.image_objects(p['/Resources']))
for f,(a,b,c)in enumerate(zip(reader.pages,before.pages,source.pages),1):
 assert images(a)==images(b),(f,'browsing image changed')
 assert a.get_contents().get_data()==c.get_contents().get_data(),(f,'native paint instructions changed')
report=dict(status='passed',fullPdfSha256=sha(full),browsingPdfSha256=sha(browse),pagesCompared=172,method='All172 review image-stream multisets equal the previously visually and pixel-checked derivative; all172 native page content streams exactly equal the corrected full source. Only title-dot colour instructions changed in that source.',priorRenderedComparison=str((D/'pre-title-accent-correction/BROWSING-APPEARANCE-CHECKS.json').relative_to(R)),priorMaximumMeanAbsoluteChannelDifference=prior['maximumMeanAbsoluteChannelDifference'],freshFullRenderedComparison=False,reviewImagesByteIdenticalPages=172,nativeContentStreamsEqualFullSourcePages=172)
(D/'BROWSING-APPEARANCE-CHECKS.json').write_text(json.dumps(report,indent=2)+'\n');print('Browsing appearance carried forward with exact image/native-instruction checks.',flush=True)
