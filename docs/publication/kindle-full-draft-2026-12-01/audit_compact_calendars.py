from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as E,json,hashlib
import sys
P=Path(__file__).resolve().parents[3];out=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else P/'output/kindle/full-draft-2026-12-03-compact-layout-v6'
report=json.loads((out/'BUILD-CHECKS.json').read_text());ns={'x':'http://www.w3.org/1999/xhtml'};count=0;states=0;multis=0
with ZipFile(P/report['sourceEpub']['path']) as a,ZipFile(P/report['epub']['path']) as b:
 for n in a.namelist():
  if not n.endswith('.xhtml'):continue
  ar=E.fromstring(a.read(n));br=E.fromstring(b.read(n))
  assert [e.attrib for e in ar.findall('.//x:a',ns)]==[e.attrib for e in br.findall('.//x:a',ns)],n
  assert [(e.get('src'),e.get('alt')) for e in ar.findall('.//x:img',ns)]==[(e.get('src'),e.get('alt')) for e in br.findall('.//x:img',ns)],n
  at=[t for t in ar.findall('.//x:table',ns) if 'months' in t.get('class','')];bt=[t for t in br.findall('.//x:table',ns) if 'months' in t.get('class','')];assert len(at)==len(bt)
  for old,new in zip(at,bt):
   oldrows=old.findall('x:tbody/x:tr',ns);newrows=new.findall('x:tbody/x:tr',ns)
   monthlabels=[''.join(t.itertext()) for t in old.findall('x:thead/x:tr/x:th',ns)[1:]]
   tasklabels=[''.join(list(row)[0].itertext()) for row in oldrows]
   assert [''.join(list(row)[0].itertext()) for row in newrows]==monthlabels
   assert len(new.findall('x:thead/x:tr/x:th',ns))==3 and len(newrows)==6
   assert all(list(row)[0].get('scope')=='row' for row in newrows)
   for i,row in enumerate(newrows):
    cells=list(row); jobs=cells[1]
    assert ''.join(cells[2].itertext())==''.join(list(oldrows[-1])[i+1].itertext())
    if len(oldrows)==2:assert ''.join(jobs.itertext())==''.join(list(oldrows[0])[i+1].itertext())
    else:
     active={e.get('data-task'):e.get('data-mark') for e in jobs};multis+=1
     for label,oldrow in zip(tasklabels[:-1],oldrows[:-1]):assert active.get(label,'–')==''.join(list(oldrow)[i+1].itertext())
     assert jobs.get('aria-label')=='; '.join(label+': '+list(oldrow)[i+1].get('aria-label','') for label,oldrow in zip(tasklabels[:-1],oldrows[:-1]))
    states+=len(oldrows)
   old.clear();new.clear();count+=1
  assert list(ar.itertext())==list(br.itertext()),n
 print(json.dumps({'calendarsVerified':count,'taskMonthStatesPreserved':states,'combinedTaskCells':multis,'allNonCalendarTextAndLinksAndAltPreserved':True}))
