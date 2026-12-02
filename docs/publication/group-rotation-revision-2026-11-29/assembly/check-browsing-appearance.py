"""Detect broad colour/alpha regressions in every browsing page and render samples."""
from pathlib import Path
import hashlib,json
import numpy as np
import pypdfium2 as pdfium
from PIL import Image,ImageDraw
D=Path(__file__).resolve().parent;R=D.parents[3];O=R/'output/pdf/group-rotation-revision-2026-11-29';out=O/'renders'
a=O/'Vegetable-Guru-Interior-Seven-Groups-2026-11-29.pdf';b=O/'Vegetable-Guru-Interior-Seven-Groups-2026-11-29-Browsing.pdf'
docs=[pdfium.PdfDocument(p)for p in [a,b]]
def render(doc,i,scale=.8):
 page=doc[i];bm=page.render(scale=scale);im=bm.to_pil().convert('RGB').copy();bm.close();page.close();return im
checks=[]
for i in range(172):
 x,y=[np.asarray(render(doc,i),dtype=np.int16)for doc in docs];err=np.abs(x-y);mae=float(err.mean());p99=float(np.quantile(err,.99))
 checks.append(dict(folio=i+1,meanAbsoluteChannelDifference=round(mae,4),percentile99Difference=p99))
 assert mae<5.5,(i+1,mae,p99)
 if (i+1)%40==0:print('Compared browsing appearance through',i+1,flush=True)
selection=[1,7,60,86,112,128,142,165,166];sheet=Image.new('RGB',(1080,1455),'#ddd');d=ImageDraw.Draw(sheet)
for i,f in enumerate(selection):
 im=render(docs[1],f-1,1);im.thumbnail((350,450));x=i%3*360+5;y=i//3*485+25;sheet.paste(im,(x,y));d.text((x,y-18),f'Browsing folio {f}',fill='black')
sheet.save(out/'browsing-contact.jpg',quality=90)
for f in [60,112]:render(docs[1],f-1,1.45).save(out/f'browsing-{f:03d}.jpg',quality=90)
report=dict(status='passed',fullPdfSha256=hashlib.sha256(a.read_bytes()).hexdigest(),browsingPdfSha256=hashlib.sha256(b.read_bytes()).hexdigest(),pagesCompared=172,method='Rendered RGB comparison at0.8scale; measures compression difference, not print colour accuracy.',maximumMeanAbsoluteChannelDifference=max(x['meanAbsoluteChannelDifference']for x in checks),checks=checks)
(D/'BROWSING-APPEARANCE-CHECKS.json').write_text(json.dumps(report,indent=2)+'\n');print('All browsing pages passed broad colour/alpha comparison.',flush=True)
