from pathlib import Path
from itertools import combinations
from functools import lru_cache
import json
D=Path(__file__).resolve().parent;R=D.parents[2]
source=json.loads((D/'SOURCE-PRIORITY.json').read_text());meta={e['key']:e for e in source}
old=json.loads((R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22/TROUBLES-REFLOW.json').read_text())
entries=[]
for pg in old:
 if pg['group']!='brassica_troubles':continue
 for e in sorted(pg['entries'],key=lambda e:(round(e['bbox'][0]),e['bbox'][1])):
  x,t,r,b=e['bbox'];t+=e['shiftY'];b+=e['shiftY']+e['heightDelta']
  entries.append(dict(**meta[e['key']],sourceFolio=pg['folio'],sourceRect=[x,t,r,b],height=b-t,index=len(entries)))
heights=[e['height']for e in entries];ranks=[e['rank']for e in entries];N=len(entries)
full=(1<<N)-1
assert N==29 and [e['key']for e in entries[:2]]==['club_root_finger_and_toe','cabbage_caterpillars']
tops=[110.484375]*2+[64.0]*8;bottom=642.;gap=6.

@lru_cache(None)
def search(col,mask):
 if col==10:return ()if mask==full else None
 remaining=[i for i in range(N)if not(mask>>i&1)];folio=104+col//2
 if any(entries[i]['sourceFolio']<folio-1 for i in remaining):return None
 if sum(heights[i]for i in remaining)+gap*(len(remaining)-(10-col))>sum(bottom-t for t in tops[col:])+.001:return None
 candidates=[i for i in remaining if abs(entries[i]['sourceFolio']-folio)<=1 and (not entries[i]['featured']or folio<=105)]
 options=[]
 for comb in combinations(candidates,3):
  if sum(heights[i]for i in comb)+2*gap>bottom-tops[col]+.001:continue
  later=[i for i in remaining if i not in comb]
  if later and max(ranks[i]for i in later)-min(ranks[i]for i in comb)>2:continue
  seq=tuple(sorted(comb,key=lambda i:(-ranks[i],i)))
  inversions=sum(max(0,ranks[j]-ranks[i])for i in comb for j in later)
  moves=sum(abs(entries[i]['sourceFolio']-folio)for i in comb)
  options.append(((inversions,moves,sum(comb)),seq))
 for _,seq in sorted(options):
  m=mask
  for i in seq:m|=1<<i
  tail=search(col+1,m)
  if tail is not None:return (seq,)+tail
 return None

solution=search(1,3)
if solution is None:raise RuntimeError(f'No five-page solution with retained dimensions and bounded order; {search.cache_info()}')
columns=[(0,1),*solution];placements=[]
for col,indices in enumerate(columns):
 folio=104+col//2;y=tops[col];x=(48.1875 if folio%2 else 22.67578125)+(234.26953125 if col%2 else 0)
 for i in indices:
  e=entries[i];placements.append(dict(**e,folio=folio,column=col%2,x=x,y=y));y+=e['height']+gap
 print(folio,col%2,round(y-gap,2),[(entries[i]['key'],ranks[i])for i in indices])
order=[p['key']for p in placements]
inversions=[dict(earlier=a['key'],earlierRank=a['rank'],later=b['key'],laterRank=b['rank'],difference=b['rank']-a['rank'])for i,a in enumerate(placements)for b in placements[i+1:]if b['rank']>a['rank']]
result=dict(status='Five-page layout trial; all 29 retained',folios=list(range(104,109)),columnTops=tops,bottomLimit=bottom,entryGap=gap,placements=placements,rankInversions=inversions,maxRankReversal=max(x['difference']for x in inversions),maxPageMove=max(abs(p['folio']-p['sourceFolio'])for p in placements),sourceOrder=[e['key']for e in entries],newOrder=order,sourceEntryCount=29,retainedEntryCount=29,omissions=[])
(D/'PLAN.json').write_text(json.dumps(result,indent=2)+'\n')
print(search.cache_info())
