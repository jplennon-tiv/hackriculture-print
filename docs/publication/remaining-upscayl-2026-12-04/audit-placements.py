from pathlib import Path
import json,math
from pypdf import PdfReader
from pypdf.generic import ContentStream
R=Path(__file__).resolve().parents[3]
def mul(a,b):
 return [a[0]*b[0]+a[1]*b[2],a[0]*b[1]+a[1]*b[3],a[2]*b[0]+a[3]*b[2],a[2]*b[1]+a[3]*b[3],a[4]*b[0]+a[5]*b[2]+b[4],a[4]*b[1]+a[5]*b[3]+b[5]]
I=[1,0,0,1,0,0]
def walk(stream,res,pdf,base=I,route='',depth=0):
 assert depth<30;ctm=list(base);stack=[]
 for args,op in ContentStream(stream,pdf).operations:
  if op==b'q':stack.append(ctm.copy())
  elif op==b'Q':ctm=stack.pop()
  elif op==b'cm':ctm=mul([float(x) for x in args],ctm)
  elif op==b'Do':
   key=args[0];obj=res['/XObject'][key].get_object();path=route+'/'+str(key)[1:]
   if obj.get('/Subtype')=='/Form':
    yield from walk(obj,obj.get('/Resources',res),pdf,mul([float(x) for x in obj.get('/Matrix',I)],ctm),path,depth+1)
   elif obj.get('/Subtype')=='/Image':
    width=math.hypot(ctm[0],ctm[1]);height=math.hypot(ctm[2],ctm[3]);w,h=int(obj['/Width']),int(obj['/Height'])
    yield {'resourcePath':path,'objectId':obj.indirect_reference.idnum if obj.indirect_reference else None,'pixels':[w,h],'ppi':[round(w*72/width,3) if width else 0,round(h*72/height,3) if height else 0],'placedMm':[round(width*25.4/72,2),round(height*25.4/72,2)],'matrix':ctm,'mask':bool(obj.get('/ImageMask')),'hasSoftMask':'/SMask' in obj}
def audit(path):
 pdf=PdfReader(path);out=[]
 for i,p in enumerate(pdf.pages):
  for row in walk(p.get_contents(),p['/Resources'],pdf):row['folio']=i+1;out.append(row)
 return {'source':str(Path(path).relative_to(R)),'pages':len(pdf.pages),'placements':len(out),'images':out}
if __name__=='__main__':
 paths={'interior':'output/pdf/interior-corrected-refresh-2026-11-30/Vegetable-Guru-Interior-Corrected-2026-11-30.pdf','front':'output/pdf/cover-print-resolution-review/Vegetable-Guru-Front-Print-Resolution-Proposal.pdf','rear':'output/pdf/print-metadata-corrections-2026-12-04/Vegetable-Guru-Rear-1599-No-Barcode.pdf'}
 for name,path in paths.items():
  r=audit(R/path);(R/f'tmp/pdfs/remaining-upscayl-2026-12-04/{name}-placements.json').write_text(json.dumps(r,indent=2)+'\n');low=[x for x in r['images'] if 0<min(x['ppi'])<299.5];print(name,'placements',r['placements'],'below 299.5',len(low))
  for x in low:print({k:v for k,v in x.items() if k!='matrix'})
