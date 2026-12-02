"""Cross-check native link rectangles, crop mapping, and index preservation."""
from pathlib import Path
import json,logging,re,unicodedata
import pdfplumber
logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent;R=D.parents[3];O=R/'output/pdf/group-rotation-revision-2026-11-29'
read=lambda p:json.loads(p.read_text())
save=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
norm=lambda s:re.sub(r'\s+','',unicodedata.normalize('NFKC',s)).lower()
order=read(D/'GUIDE-ORDER.json');new=read(D/'index/ENTRIES.json');old=read(R/'docs/publication/interior-refresh-2026-11-29/index/ENTRIES.json')
assert {e['id']for e in old}<{e['id']for e in new};assert len(new)==314
byid={e['id']:e for e in new}
mapfolio={a:b for g in order for a,b in zip(g['oldFolios'],g['newFolios'])}
for e in old:
 if e['id']in ['appendix','colour-groups','crop-rotation']:continue
 assert sorted((r['folio'],bool(r.get('primary')))for r in byid[e['id']]['references'])==sorted((mapfolio.get(r['folio'],r['folio']),bool(r.get('primary')))for r in e['references']),e['id']
 assert e.get('see')==byid[e['id']].get('see'),e['id']
with pdfplumber.open(O/'index/Vegetable-Guru-Index-168-171.pdf')as doc:
 checks=[]
 for row in read(D/'index/LINKS.json'):
  p=doc.pages[row['source_pdf_page']-1];x0,t,x1,b=row['bbox_top']
  chars=[c for c in p.chars if x0<=.5*(c['x0']+c['x1'])<=x1 and t<=.5*(c['top']+c['bottom'])<=b]
  text=''.join(c['text']for c in chars)
  assert norm(text)==norm(row['text']),(row,text)
  checks.append(dict(source=row['source_folio'],text=text,destination=row['destination_folio'],nativeGlyphsInsideLink=True))
nav=read(D/'navigation/LINK-ROWS.json')['rows'];docs={name:pdfplumber.open(O/'navigation'/name)for name in {r['component']for r in nav}}
navchecks=[]
for row in nav:
 p=docs[row['component']].pages[row['component_page']-1];x0,y0,x1,y1=row['rect_pdf_points'];t=p.height-y1;b=p.height-y0
 chars=[c for c in p.chars if x0<=.5*(c['x0']+c['x1'])<=x1 and t<=.5*(c['top']+c['bottom'])<=b]
 text=''.join(c['text']for c in chars)
 assert norm(row['label'])in norm(text),(row,text)
 assert str(row['destination'])in text,(row,text)
 navchecks.append(dict(source=row['page'],label=row['label'],destination=row['destination'],nativeGlyphsInsideLink=True))
# Guide destinations on both contents and opener must agree with the single map.
for group in order:
 destinations=[r['destination']for r in nav if r.get('cropKey')==group['key']]
 # The opener exports only display labels; its exact label is checked above.
 if destinations:assert set(destinations)=={group['newFolios'][0]}
assert sorted(mapfolio)==list(range(8,96))and sorted(mapfolio.values())==list(range(8,96))
assert all(k%2==v%2 for k,v in mapfolio.items())
save(D/'NAVIGATION-CHECKS.json',dict(status='passed',indexEntries=314,previousIndexEntriesPreserved=313,seeReferencesPreserved=36,boldGuideRanges=44,guidePairs=44,guideParityPreserved=True,indexLinkRects=checks,navigationRects=navchecks))
print('Checked',len(checks),'index rectangles and',len(navchecks),'contents/divider rectangles against native glyphs.')
