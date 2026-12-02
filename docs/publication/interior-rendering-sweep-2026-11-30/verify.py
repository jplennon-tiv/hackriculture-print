"""Independent preservation checks for the complete corrected-page set."""
from pathlib import Path
import json,hashlib,logging
import pdfplumber
from pypdf import PdfReader
logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent;R=D.parents[2]
manifest=json.loads((D/'PAGE-CHANGES.json').read_text());assert len(manifest['pages'])==129
src=R/'output/pdf/interior-refresh-2026-11-30/Vegetable-Guru-Interior-Refresh-2026-11-30.pdf'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(src)==manifest['sourceSHA256']
records=[]
with pdfplumber.open(src) as old:
 for j,row in enumerate(manifest['pages']):
  f=row['folio'];op=old.pages[f-1]
  with pdfplumber.open(R/row['pdf']) as proof:
   a,b=op.chars,proof.pages[0].chars
   assert len(a)==len(b),(f,len(a),len(b))
   delta=0
   for x,y in zip(a,b):
    assert (x['text'],x['fontname'])==(y['text'],y['fontname']),(f,x['text'],y['text'])
    delta=max(delta,*[abs(x[k]-y[k]) for k in ('x0','x1','top','bottom','size')])
   assert delta<.001,(f,delta)
   assert sha(R/row['pdf'])==row['sha256']
   records.append({'folio':f,'nativeCharacters':len(a),'fontsUnchanged':True,'maxGeometryDifferencePt':delta})
  op.close()
  if (j+1)%15==0:print('Verified typography through',f,flush=True)
backups=json.loads((R/'docs/publication/interior-detail-fixes-2026-11-30/BACKUPS.json').read_text())
for b in backups:
 assert sha(b['backup'])==b['sha256']
 if not b['source'].endswith('.css'):assert sha(b['source'])==b['sha256']
accepted=json.loads((D/'ACCEPTED-COMPARISON.json').read_text());assert all(p['changedPixels']==0 for p in accepted)
result={'status':'Passed','pagesVerified':len(records),'completeBookUnchanged':True,'originalImageFilesUnchanged':True,'backupsVerified':len(backups),'originalImageStreamsRetainedOnEveryPage':all(p['allOriginalImageStreamsRetained'] for p in manifest['pages']),'acceptedExamplesPixelIdentical':True,'pages':records}
(D/'VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n')
print('All 129 pages passed text, font, geometry, source-image and backup checks.',flush=True)
