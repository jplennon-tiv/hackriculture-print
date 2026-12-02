"""Bound browsing-copy changes to image compression and inspect all rendered pages."""
from pathlib import Path
import json,numpy as np
import pypdfium2 as pdfium
from pypdf import PdfReader
D=Path(__file__).resolve().parent;R=D.parents[2];O=R/'output/pdf/interior-corrected-refresh-2026-11-30'
a=O/'Vegetable-Guru-Interior-Corrected-2026-11-30.pdf';b=O/'Vegetable-Guru-Interior-Corrected-2026-11-30-Browsing.pdf'
ra,rb=PdfReader(a),PdfReader(b);da,db=pdfium.PdfDocument(a),pdfium.PdfDocument(b)
assert len(ra.pages)==len(rb.pages)==170
rows=[]
for f,(pa,pb) in enumerate(zip(ra.pages,rb.pages),1):
 assert pa.get_contents().get_data()==pb.get_contents().get_data(),(f,'native content')
 assert pa.extract_text()==pb.extract_text(),(f,'native text')
 images=[]
 for d in [da,db]:
  p=d[f-1];bm=p.render(scale=1);images.append(np.asarray(bm.to_pil().convert('RGB')).astype('int16'));bm.close();p.close()
 diff=np.abs(images[0]-images[1]);mean=float(diff.mean());bad=float((diff.max(2)>70).mean())
 assert mean<4 and bad<.02,(f,mean,bad)
 rows.append({'folio':f,'meanChannelDifference':mean,'fractionPixelsOver70':bad,'nativeContentUnchanged':True})
 if f%30==0:print('Browsing appearance checked',f,flush=True)
(D/'BROWSING-VISUAL-CHECKS.json').write_text(json.dumps({'status':'Passed','pages':170,'nativeContentUnchanged':True,'maximumMeanDifference':max(r['meanChannelDifference'] for r in rows),'pagesChecked':rows},indent=2)+'\n')
print('All browsing pages checked.',flush=True)
