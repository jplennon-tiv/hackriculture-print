from layout import *
import unicodedata,numpy as np
import pypdfium2 as pdfium
from PIL import Image,ImageDraw
sys.path.insert(0,'/Users/johnlennon/.cache/uv/archive-v0/JuIbAXJjzPQM_MMr');import pymupdf
def norm(s):return ''.join(unicodedata.normalize('NFKC',s).replace('’',"'").split())
def main(edition):
 path=O/f'The-Vegetable-Guru-{edition}-Final-Review-2026-12-04.pdf';final=pymupdf.open(path);base=pymupdf.open(O/'Selected-Components.pdf');plans=json.loads((T/'LAYOUT.json').read_text());records,index=load_records()
 edits=plans['traditional']if edition=='Traditional'else[e for e in plans['traditional']if e['folio']not in [118,121]]+plans['metric'];by=defaultdict(list)
 pixelbase=pdfium.PdfDocument(O/'Selected-Components.pdf');pixelfinal=pdfium.PdfDocument(path)
 for e in edits:by[e['folio']].append(e)
 assert len(final)==172;outside=[];texts=[];residual=[]
 seaweed=pymupdf.open(R/'output/pdf/seaweed-units-2026-12-04/Vegetable-Guru-Nutrient-Cycles-Metric.pdf')
 for f in range(1,171):
  page=final[f+1];before=base[f-1];expected=Counter(norm(before.get_text()))
  if edition=='Metric'and f==141:expected=Counter(norm(seaweed[0].get_text()))
  for e in by[f]:expected.subtract(norm(e['old']));expected.update(norm(e['new']))
  actual=Counter(norm(page.get_text()));delta=expected-actual;extra=actual-expected
  if delta or extra:texts.append({'folio':f,'missing':dict(delta),'extra':dict(extra)})
  assert abs(page.rect.width-W)<.02 and abs(page.rect.height-H)<.02
  if edition=='Metric':
   s=' '.join(page.get_text().split())
   for m in re.finditer(r'(?<![A-Za-z])\d[\d .–/−-]*(?:inches|inch|in\b\.?|ft\b|lb\b|oz\b)|\d[\d –-]*°\s*F',s):residual.append({'folio':f,'text':s[max(0,m.start()-20):m.end()+35]})
  if f not in by or not by[f]:continue
  a=np.asarray(pixelbase[f-1].render().to_pil().convert('RGB'));b=np.asarray(pixelfinal[f+1].render().to_pil().convert('RGB'));diff=np.any(a!=b,axis=2)
  for e in by[f]:
   cs=[records[index[r]]['chars'][c]for r,c in e['picks']];boxes=[(min(c['x0']for c in cs),min(c['top']for c in cs),max(c['x1']for c in cs),max(c['bottom']for c in cs))]
   if e.get('glyphPreserve'):boxes.extend((g['x'],g['baseline']-g['size'],g['x']+g['size'],g['baseline']+3)for g in e['glyphs'])
   else:boxes.append((min(e['firstX'],e['left']),e['baseline']-e['fontSize']*1.25,e['right']+3,e['baseline']+(len(e['lines'])-1)*e['leading']+e['fontSize']*.4))
   for x0,y0,x1,y1 in boxes:diff[max(0,int(y0)-3):int(y1)+4,max(0,int(x0)-3):int(x1)+4]=False
  if diff.any():outside.append({'folio':f,'pixels':int(diff.sum())})
  if f%20==0:print(edition,'checked through folio',f,flush=True)
 reader=PdfReader(path);ids={p.indirect_reference.idnum:i for i,p in enumerate(reader.pages)};links=[]
 for i,p in enumerate(reader.pages):
  for ref in p.get('/Annots',[]):
   a=ref.get_object();d=a.get('/Dest')or a.get('/A',{}).get('/D')
   if d:assert d[0].idnum in ids;links.append((i,ids[d[0].idnum]))
 assert len(links)==677
 assert all(not final[i].get_text().strip()for i in [1,5,7,97,171])
 browse=path.with_name(path.stem+'-Browsing.pdf')
 if browse.exists()and(T/(edition+'-BROWSING.json')).exists():
  bd=pymupdf.open(browse);assert len(bd)==172
  assert all(norm(p.get_text())==norm(q.get_text())for p,q in zip(final,bd))
 assert edition+' measurements edition'in final[0].get_text()
 assert edition+' measurements edition'in final[2].get_text()
 report={'edition':edition,'pages':172,'linksChecked':len(links),'changedFolios':sorted(f for f,v in by.items()if v),'textDifferences':texts,'pixelsOutsideEditAreas':outside,'residualImperialMeasurements':residual,'browsingNativeTextMatched':browse.exists(),'status':'passed'if not texts and not outside and not residual else'needs review'};save(T/(edition+'-CHECKS.json'),report);print(json.dumps(report,indent=2),flush=True)
 # All-page contact sheets for actual visual inspection, 24 pages per sheet.
 for start in range(0,172,24):
  if (T/f'{edition}-Contact-{start//24+1}.jpg').exists():continue
  sheet=Image.new('RGB',(6*265,4*370),'#999');draw=ImageDraw.Draw(sheet)
  for i in range(start,min(start+24,172)):
   im=final[i].get_pixmap(matrix=pymupdf.Matrix(.48,.48)).pil_image();x=(i-start)%6*265;y=(i-start)//6*370;sheet.paste(im,(x,y+22));draw.text((x+8,y+5),f'Physical {i+1} / folio {i-1 if i>=2 else "prelim"}',fill='white')
  sheet.save(T/f'{edition}-Contact-{start//24+1}.jpg',quality=90)
if __name__=='__main__':main(sys.argv[1])
