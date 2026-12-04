from prepare import *
import unicodedata
from collections import defaultdict
def norm(s):return ''.join(unicodedata.normalize('NFKC',s).replace('’',"'").split())
records=json.loads((T/'TEXT-MAP.json').read_text());by_page=defaultdict(list)
for rid,r in records.items():
 for ci,c in enumerate(r.get('chars',[])):
  for ch in norm(c['text']):by_page[r['folio']].append((ch,int(rid),ci))
def find(old,folios,used):
 matches=[];needle=norm(old)
 for f in folios:
  rows=by_page[f];hay=''.join(x[0]for x in rows);start=0
  while True:
   i=hay.find(needle,start)
   if i<0:break
   picks=list(dict.fromkeys((rid,ci) for _,rid,ci in rows[i:i+len(needle)]))
   if not any(p in used for p in picks):matches.append((f,picks))
   start=i+1
 return matches
def include_spaces(picks):
 # Include the exact intervening whitespace in each selected text show.
 by=defaultdict(list)
 for r,c in picks:by[r].append(c)
 result=[]
 for r,cs in by.items():result.extend((r,c)for c in range(min(cs),max(cs)+1))
 # Whitespace-only text shows between the selected native operations.
 first,last=min(by),max(by)
 for rid in range(first+1,last):
  r=records.get(str(rid))
  if r and r.get('chars') and not norm(r['text']):result.extend((rid,c)for c in range(len(r['chars'])))
 return sorted(set(result))
def add(plan,old,new,folios,used,source,all_matches=False):
 matches=find(old,folios,used)
 if not matches:return False
 for f,picks in matches if all_matches else matches[:1]:
  picks=include_spaces(picks);used.update(picks)
  plan.append({'folio':f,'old':old.strip(),'new':new.strip(),'picks':picks,'source':source})
 return True
traditional=[];used=set()
for old,new,folios in [
 ('PERENNIALS & MUSHROOMS','PERENNIAL CROPS',[8,9,10,11,12,13,64,65,78,79]),
 ('Perennials & Mushrooms','Perennial crops',[165]),
 ('Perennials & mushrooms','Perennial crops',[168]),
 ('Lifting and using turf','Digging – lifting turf',[3,139])]:
 assert add(traditional,old,new,folios,used,'Approved title/category change',True),(old,folios)
metric=[];used=set();missing=[]
manifest=json.loads((R/'docs/publication/kindle-full-draft-2026-12-01/metric-measurements-2026-12-03.json').read_text())
for i,row in enumerate(manifest['nodes']):
 if row['slot']=='alt' or 'technique-141' in row['file']:continue
 f=int(re.search(r'-(\d+)\.xhtml',row['file']).group(1));folios=[f,f+1]if '/guide-' in row['file']else([f,f+1,f+2]if '/troubles-' in row['file']else[f])
 old=row['old'].replace('every 12 in. Pinch','every 12 in.. Pinch') if i==226 else row['old']
 replacement=row['new']
 if old=='2. Under cover, use one plant per 12 in. pot or two per':
  old+=' standard growing bag; avoid cold, sodden roots.';replacement+=' standard growing bag; avoid cold, sodden roots.'
 if not add(metric,old,replacement,folios,used,{'manifestNode':i,'file':row['file'],'tokens':row['tokens']}):missing.append({'node':i,**row})
assert add(metric,'6 in. outwards','15 cm outwards',[161],used,'Native unit-specific rabbit-fence diagram')
assert add(metric,'Traditional measurements edition','Metric measurements edition',[1],used,'Edition identity')
for f,old in [(118,'A 5 cm / 2 in compost mulch can help.'),(121,'Badly damaged leeks may regrow if cut about 5 cm / 2 in above soil; remove the debris.')]:
 assert add(metric,old,old.replace('5 cm / 2 in','5 cm'),[f],used,'Select the existing Metric half of a dual measurement')
 assert add(traditional,old,old.replace('5 cm / 2 in','2 in'),[f],set(),'Select the existing Traditional half of a dual measurement')
temperatures={15:[('70°F','21°C','aubergine')],33:[('65–70°F','18–21°C','capsicum'),('70°F','21°C','capsicum')],43:[('50–59°F','10–15°C','chicory')],47:[('70°F','21°C','cucumber_greenhouse')],49:[('70°F','21°C','cucumber_outdoor')],55:[('86°F','30°C','garlic')],65:[('61–64°F','16–18°C','mushroom')],85:[('50–59°F','10–15°C','squash_pumpkin')],91:[('64°F','18°C','tomato_greenhouse'),('50°F','10°C','tomato_greenhouse')]}
for f,values in temperatures.items():
 for old,new,key in values:
  source=R.parent/'hackriculture-data/vegetables'/key/(key+'.json');owner={'canonicalRecord':str(source),'sha256':sha(source),'imperial':old,'metric':new}
  changed=False
  for e in metric:
   if e['folio']==f and old in e['old'] and new in e['new']:e.setdefault('temperatureSources',[]).append(owner);changed=True
   if e['folio']==f and old in e['new']:e['new']=e['new'].replace(old,new);e.setdefault('temperatureSources',[]).append(owner);changed=True
  for _,picks in find(old,[f],used):
   assert len(picks)==len(new);used.update(picks);metric.append({'folio':f,'old':old,'new':new,'picks':picks,'source':owner,'glyphPreserve':True});changed=True
  assert changed,(f,old)
save(T/'EDIT-PLAN.json',{'traditional':traditional,'metric':metric,'missing':missing})
print(json.dumps({'traditional':len(traditional),'metric':len(metric),'missing':[(r['node'],r['file'],r['old'])for r in missing]},ensure_ascii=False,indent=2))
