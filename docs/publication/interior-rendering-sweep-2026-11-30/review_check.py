"""Check comparison coverage, paired files, PDF counts and document identity."""
from pathlib import Path
import json, hashlib, math, re
from pypdf import PdfReader

D=Path(__file__).resolve().parent
R=D.parents[2]
O=R/'output/pdf/interior-rendering-sweep-2026-11-30'
data=json.loads((D/'COMPARISONS.json').read_text())
packs=json.loads((D/'PACKS.json').read_text())
expected=list(range(8,96))+list(range(98,139))
assert [p['folio'] for p in data['pages']]==expected
assert sum(len(p['images']) for p in data['pages'])==684
refs=[]
for p in data['pages']:
 f=p['folio']
 refs.extend([O/f'pages/folio-{f:03d}.pdf',O/f'renders/before-{f:03d}.jpg',O/f'renders/after-{f:03d}.jpg'])
 for im in p['images']:
  refs.extend([O/im['before'],O/im['after']])
for p in refs: assert p.is_file() and p.stat().st_size>0, str(p)
records=[]
for pack in packs:
 path=O/pack['path']
 count=sum(1+math.ceil(len(p['images'])/4) for p in data['pages'] if p['folio'] in pack['pages'])
 pdf=PdfReader(path)
 assert len(pdf.pages)==count,(path,len(pdf.pages),count)
 records.append({**pack,'pdfPages':count,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
html=(O/'Rendering-Review.html').read_text()
for ref in re.findall(r'href="([^"]+)"',html):
 assert (O/ref).is_file(),ref
out={'status':'Passed','pagePairs':129,'imagePlacementPairs':684,'localFilesChecked':len(refs),'packs':records,'visualReview':{'allCorrectedPages':'11 contact sheets','enlargedExamples':[10,17,27,71,81,105,110,112],'comparisonPdfLayoutChecked':True},'interactiveBrowserCheck':{'status':'Blocked','reason':'Chromium launch denied by macOS sandbox MachPortRendezvousServer permission; static references checked instead'},'remainingLimits':['Original near-white paper textures retained where selective removal could damage illustration details.','No final print colour/DPI certification; no full-book refresh.']}
(D/'REVIEW-CHECKS.json').write_text(json.dumps(out,indent=2)+'\n')
delivery={'date':'2026-11-30','status':'Local deliverables complete; online save failed before transfer','reason':'DNS during service discovery','remoteFilesCreated':False,'localReview':str(O/'Rendering-Review.html'),'comparisonPacks':records}
(D/'DELIVERY.json').write_text(json.dumps(delivery,indent=2)+'\n')
print(json.dumps({'status':'Passed','pagePairs':129,'imagePlacementPairs':684,'packPages':[p['pdfPages'] for p in records],'filesChecked':len(refs)}))
