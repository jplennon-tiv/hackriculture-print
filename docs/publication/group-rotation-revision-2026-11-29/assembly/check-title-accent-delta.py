"""Prove the final reassembly only changes the intended guide-title accents."""
from pathlib import Path
import hashlib,json
import numpy as np
import pypdfium2 as pdfium
D=Path(__file__).resolve().parent;R=D.parents[3];O=R/'output/pdf/group-rotation-revision-2026-11-29'
old=O/'pre-title-accent-correction/Vegetable-Guru-Interior-Seven-Groups-2026-11-29.pdf';new=O/'Vegetable-Guru-Interior-Seven-Groups-2026-11-29.pdf'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='213cb4242fd2f20c74e317f8809004f72fb526ead1f266732a9e14890e057338'
order=json.loads((D/'GUIDE-ORDER.json').read_text());remap={a:b for g in order for a,b in zip(g['oldFolios'],g['newFolios'])}
changes=json.loads((D.parent/'palette/TITLE-DOT-CHECKS.json').read_text())['changes'];targets={remap[c['baselineFolio']]:c['target']for c in changes};assert len(targets)==44
H=240*72/25.4;scale=.8;docs=[pdfium.PdfDocument(p)for p in [old,new]]
def render(doc,i):
 p=doc[i];bm=p.render(scale=scale);array=np.asarray(bm.to_pil().convert('RGB')).copy();bm.close();p.close();return array
rows=[]
for i in range(172):
 a,b=[render(doc,i)for doc in docs];diff=np.any(a!=b,axis=2);ys,xs=np.where(diff);f=i+1
 if len(xs):
  assert f in targets,(f,'unexpected changed page')
  t=targets[f];x=t['x'];y=H-t['y'];size=t['size'];bounds=[int((x-6)*scale),int((y-size*1.3-6)*scale),int((x+size*1.5+6)*scale),int((y+size*.4+6)*scale)]
  observed=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
  assert observed[0]>=bounds[0]and observed[1]>=bounds[1]and observed[2]<=bounds[2]and observed[3]<=bounds[3],(f,observed,bounds)
  rows.append(dict(folio=f,changedPixels=int(len(xs)),boundingBoxPixels=observed,onlyTitleDotRegionChanged=True))
 else:rows.append(dict(folio=f,pixelIdentical=True))
 if f%40==0:print('Checked title-accent delta through',f,flush=True)
report=dict(status='passed',beforeSha256=hashlib.sha256(old.read_bytes()).hexdigest(),afterSha256=hashlib.sha256(new.read_bytes()).hexdigest(),pagesCompared=172,expectedTitleDotTargets=44,changedPageCount=sum('changedPixels'in r for r in rows),allOtherPagePixelsIdentical=True,changes=rows)
(D/'TITLE-ACCENT-DELTA-CHECKS.json').write_text(json.dumps(report,indent=2)+'\n');print('Final reassembly differs only in bounded title-dot colour regions.',flush=True)
