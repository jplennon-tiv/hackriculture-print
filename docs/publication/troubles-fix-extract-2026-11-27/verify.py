from pathlib import Path
import json,hashlib,logging
logging.getLogger("pdfminer").setLevel(logging.ERROR)
import numpy as np
import pdfplumber,pypdfium2 as pdfium
from PIL import Image,ImageDraw
R=Path('/Users/johnlennon/Documents/web_site/hackriculture-print')
D=R/'docs/publication/troubles-fix-extract-2026-11-27'
c=json.loads((D/'CHECKS.json').read_text());fols=c['pages']
src=R/c['source'];out=R/c['pdf']
a=pdfium.PdfDocument(src);b=pdfium.PdfDocument(out)
plan=json.loads((R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22/TROUBLES-REFLOW.json').read_text())
pixel=[]
def render(doc,i,scale=1.6):
 p=doc[i];bm=p.render(scale=scale);im=bm.to_pil().convert('RGB').copy();bm.close();p.close();return im
with pdfplumber.open(src) as x,pdfplumber.open(out) as y:
 for idx,f in enumerate(fols):
  assert len(x.pages[f-98].images)==len(y.pages[idx].images)
  ia=render(a,f-98);ib=render(b,idx);aa=np.asarray(ia);bb=np.asarray(ib)
  mask=np.zeros(aa.shape[:2],dtype=bool)
  mask[:88,:]=True
  p=next(p for p in plan if p['folio']==f)
  for check in c['entries']:
   if check['folio']!=f:continue
   e=next(e for e in p['entries'] if e['key']==check['key'])
   fix=next(q for q in e['paragraphs'] if q['label']=='FIX')
   prev=next(q for q in e['paragraphs'] if q['label']=='PREVENTION')
   top=fix['baseline']+e['shiftY']-11
   bottom=max(prev['lines'][-1]['baseline']+e['shiftY'],prev['lines'][-1]['baseline']+e['shiftY']+max(0,check['preventionMovedPt']))+7
   x0=e['bbox'][0]-1;x1=e['bbox'][2]+1
   mask[int(top*1.6):int(bottom*1.6)+2,int(x0*1.6):int(x1*1.6)+2]=True
  diff=int(np.count_nonzero((aa!=bb)[~mask]));assert diff==0,(f,diff)
  pixel.append({'folio':f,'changedPixelChannelsOutsideAdviceAndHeader':diff,'imageCountUnchanged':True})
# Physical-facing-pair inspection sheets. Only include the unchanged neighbour where needed.
official=pdfium.PdfDocument(R/'output/pdf/current/Vegetable-Guru-Interior.pdf')
pairs=[(102,103),(106,107),(108,109),(132,133),(136,137),(138,139)]
for row,pair in enumerate(pairs):
 sheet=Image.new('RGB',(1100,750),'#d5d5d5')
 for col,f in enumerate(pair):
  im=render(b,fols.index(f),1.1) if f in fols else render(official,f-1,1.1)
  im.thumbnail((540,720));sheet.paste(im,(col*550,25))
  ImageDraw.Draw(sheet).text((col*550+8,5),str(f),fill='black')
 sheet.save(D/'renders'/f'spread-{pair[0]}-{pair[1]}.png')
c['pixelChecks']=pixel
c['officialSourceSha256']=hashlib.sha256((R/'output/pdf/current/Vegetable-Guru-Interior.pdf').read_bytes()).hexdigest()
assert c['officialSourceSha256']=='99f0f0e9e2416d24fc1208089f6f044314e7929e0fadf640be0a248e9bc1f7d8'
c['unitCoverage']='The ten replacement paragraphs are unit-neutral strings; identical advice and geometry apply in either measurement edition. No full metric book was regenerated.'
(D/'CHECKS.json').write_text(json.dumps(c,indent=2)+'\n')
print('Eight page advice/header pixel checks passed; source PDF unchanged. Six physical facing spreads prepared.')

