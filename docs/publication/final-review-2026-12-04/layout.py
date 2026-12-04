from prepare import *
from collections import defaultdict,Counter
import math
W=185*72/25.4;H=240*72/25.4
original_signature=u.font_signature
def safe_signature(font):
 if font.get('/Subtype')=='/Type3' and '/FontDescriptor'not in font:
  return ('/Type3','Unlabelled-native-'+str(font.indirect_reference.idnum),None,())
 return original_signature(font)
u.font_signature=safe_signature
def load_records():
 raw=json.loads((T/'TEXT-MAP.json').read_text());records=list(raw.values());index={int(k):i for i,k in enumerate(raw)}
 return records,index
def make_painter(pdf,writer,records):
 painter=native.Painter(pdf,writer,records);donor=PdfReader(T/'Font-Donors.pdf');painter.donor=donor
 donors=[]
 for f in donor.pages[0]['/Resources']['/Font'].values():
  f=f.get_object();painter.pool[u.font_signature(f)].append(f);donors.append(f)
 seen=set()
 for r in records:
  if not r.get('chars'):continue
  font=native.font_at(pdf,r)
  if font.get('/Subtype')not in ['/Type3','/TrueType','/Type0']:continue
  sig=u.font_signature(font)
  for a,b in zip(r['chars'],r['chars'][1:]):
   if len(a['text'])==len(b['text'])==1 and abs(a['matrix'][5]-b['matrix'][5])<.1:
    gap=(b['x0']-a['x1'])/a['size']*1000
    if abs(gap)<250:painter.kerns[(sig,a['text']+b['text'])]=gap
  if id(font)in seen or '/FontDescriptor'in font or font.get('/Subtype')!='/Type3':continue
  seen.add(id(font));_,fw=u.font_codec(font);matches=[]
  for q in donors:
   _,qw=u.font_codec(q);common={c for c in set(fw)&set(qw)if c.isalpha()}
   if len(common)>=5 and max(abs(fw[c]-qw[c])for c in common)<.01:matches.append(q)
  names={u.font_signature(q)[1]for q in matches}
  if len(names)==1:painter.pool[sig].extend(q for q in donors if u.font_signature(q)[1]in names)
 return painter
def layout_edits(pdf,writer,edits,records,index):
 painter=make_painter(pdf,writer,records);result=[];errors=[]
 for e in edits:
  cs=[records[index[r]]['chars'][c] for r,c in e['picks']]
  # A numeric-only subset cannot identify the weight. Choose the same run's
  # richest native alphabet subset for complete, correctly weighted metrics.
  candidates=list(dict.fromkeys(r for r,c in e['picks']))
  rid=max(candidates,key=lambda k:sum(c.isalpha()for c in u.font_codec(native.font_at(pdf,records[index[k]]))[0]))
  ref=index[rid];r=records[ref]
  if e.get('glyphPreserve'):
   result.append({**e,'ref':ref,'glyphs':[{'text':ch,'x':c['matrix'][4],'baseline':H-c['matrix'][5],'size':c['size'],'colour':c['non_stroking_color']}for ch,c in zip(e['new'],cs)]});continue
  size=cs[0]['size'];baselines=sorted({round(c['matrix'][5],2)for c in cs},reverse=True)
  # Equal-baseline glyphs may differ by tiny export rounding; combine within .4 pt.
  ys=[]
  for y in baselines:
   if not ys or abs(y-ys[-1])>.4:ys.append(y)
  rows=[[c for c in cs if abs(c['matrix'][5]-y)<.41] for y in ys]
  left=min(c['x0']for line in rows[1:]for c in line)if len(rows)>1 else min(c['x0']for c in cs);firstleft=min(c['x0']for c in rows[0]);right=max(c['x1']for c in cs)
  widths={}
  for char in set(e['new']):widths[char]=painter.choose(ref,char)[2][char]
  font=native.font_at(pdf,r)
  try:sig=u.font_signature(font)
  except KeyError:
   print('FONT ISSUE',e['folio'],e['old'],r['fontname']if 'fontname'in r else r['fonts'],font.get('/Subtype'),flush=True);raise
  tracking=-.15 if e['folio']==13 and e['old'].startswith('Each year')else 0
  def width(text):return sum(widths[c]*size/1000 for c in text)+sum(painter.kerns.get((sig,a+b),0)*size/1000 for a,b in zip(text,text[1:]))+tracking*max(0,len(text)-1)
  widths_old=right-left
  # Single-line facts/headings use their available space, not the old short text width.
  if len(ys)==1:
   limit=W-22.5
   other=[];picked={tuple(x)for x in e['picks']}
   for rr in records:
    if rr['folio']!=e['folio']:continue
    for c in rr.get('chars',[]):
     if abs(c['matrix'][5]-ys[0])<.5 and c['x0']>right+1:other.append(c['x0'])
   if other:limit=min(limit,min(other)-2)
   right=max(right,min(limit,left+width(e['new'])+.5))
  else:right+=1.0
  # Actual field/column edges on the approved pages, inspected in the proof.
  overrides={11:(500,'Earth up'),13:(501.7,'Each year'),15:(501.7,'2. Under cover'),19:(260,'Wait for warm'),35:(260,'Wait if'),44:(260,'Indoors:'),48:(493,'2 ft between'),56:(112,'6 in. between seed'),66:(495,'Salad onions'),68:(495,'Baby leaves:'),72:(116,'About 2 in.'),75:(259,'Early crops')}
  if e['folio']in overrides:
   edge,start=overrides[e['folio']]
   if e['old'].startswith(start):right=max(right,edge)
  def wrap(edge):
   lines=[];s='';x=firstleft
   for word in e['new'].split():
    test=(s+' '+word).strip()
    if width(test)>edge-x+.05 and s:lines.append(s);s=word;x=left
    else:s=test
   if s:lines.append(s)
   return lines
  lines=wrap(right)
  leading=(ys[0]-ys[-1])/(len(ys)-1)if len(ys)>1 else size*1.3
  if len(lines)>len(ys) and len(ys)>1:
   # A one-point tolerance handles browser kerning and layout rounding only.
   lines=wrap(right+1);right+=1
  if len(lines)>len(ys):
   last=ys[0]-(len(lines)-1)*leading
   other=[];selected={tuple(x)for x in e['picks']}
   for rrid,i in index.items():
    rr=records[i]
    if rr['folio']!=e['folio']:continue
    for ci,c in enumerate(rr.get('chars',[])):
     if (rrid,ci)in selected:continue
     if c['x1']>left and c['x0']<right and c['matrix'][5]<ys[-1]-.5:other.append(c['matrix'][5])
   gap=ys[-1]-max(other)if other else 100
   if len(lines)-len(ys)>1 or last-(max(other)if other else 0)<leading*.85:
    errors.append({'folio':e['folio'],'old':e['old'],'new':e['new'],'oldLines':len(ys),'newLines':len(lines),'gap':gap,'right':right,'left':left,'size':size})
  if len(lines)==1 and e['folio']==1 and 'edition' in e['old']:
   firstleft=left+(max(c['x1']for c in cs)-left-width(lines[0]))/2
  mixed=sorted(set(re.sub(r'^[A-Z]{6}\+','',c['fontname']) for c in cs if c['text'].strip()))
  if len(mixed)>1:errors.append({'folio':e['folio'],'mixedFonts':mixed,'old':e['old']})
  result.append({**e,'ref':ref,'fontSize':size,'tracking':tracking,'firstX':firstleft,'left':left,'right':right,'baseline':H-ys[0],'leading':leading,'lines':lines,'oldLineCount':len(ys),'colour':cs[0]['non_stroking_color']})
 return painter,result,errors
if __name__=='__main__':
 pdf=PdfReader(O/'Selected-Components.pdf');w=PdfWriter();records,index=load_records();plans=json.loads((T/'EDIT-PLAN.json').read_text())
 out={};errs={}
 for name in ['traditional','metric']:
  p,ed,errors=layout_edits(pdf,w,plans[name],records,index);out[name]=ed;errs[name]=errors
 save(T/'LAYOUT.json',out);save(T/'LAYOUT-ISSUES.json',errs)
 print(json.dumps({'edits':{k:len(v)for k,v in out.items()},'issues':errs},ensure_ascii=False,indent=2),flush=True)
