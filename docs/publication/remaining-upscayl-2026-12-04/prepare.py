from pathlib import Path
import json,hashlib
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject
from PIL import Image,ImageOps,ImageDraw
R=Path('/Users/johnlennon/Documents/web_site/hackriculture-print');O=R/'output/pdf/remaining-upscayl-2026-12-04';T=Path(__file__).resolve().parent;A=R/'docs/publication/artwork-proposals'
for name in ['input','upscaled','before','components','previews','logs']:(O/name).mkdir(parents=True,exist_ok=True)
base=R/'output/pdf/interior-corrected-refresh-2026-11-30/Vegetable-Guru-Interior-Corrected-2026-11-30.pdf';front=R/'output/pdf/cover-print-resolution-review/Vegetable-Guru-Front-Print-Resolution-Proposal.pdf'
readers={'interior':PdfReader(base),'front':PdfReader(front)};jobs=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
items=[('Contents-2',2,'interior',None,3,A/'2026-11-24-vegetable-guides-opener-05-shortlist/selected-panels/20.png'),('Contents-3',3,'interior',None,3,A/'2026-11-24-vegetable-guides-opener-05-shortlist/selected-panels/25.png'),('Vegetable-Guides-7',7,'interior',None,3,A/'2026-11-24-section-opener-layered-masters-01/guides-007/Background.png'),('Vegetable-Troubles-97',97,'interior',None,3,A/'2026-11-24-section-opener-layered-masters-01/troubles-097/Background.png'),('Growing-Techniques-139',139,'interior',None,3,A/'2026-11-24-growing-techniques-jeans-12/assets/Background-Old-Jeans.png'),('Cover-Upper',1,'front','/x15',2,None),('Cover-Lower',1,'front','/x20',2,None)]
for name,folio,kind,key,scale,source in items:
 reader=readers[kind];p=reader.pages[folio-1]
 if key is None:key=str(next(k for k,v in p['/Resources']['/XObject'].items() if v.get_object().get('/Subtype')=='/Image'))
 native=p.images[key].image
 if source:
  im=Image.open(source).convert('RGB');assert im.size==native.size,(name,im.size,native.size);assert im.tobytes()==native.convert('RGB').tobytes(),name
 else:im=native.convert('RGB')
 inputfile=O/'input'/f'{name}.png';assert not inputfile.exists();im.save(inputfile)
 alpha=None
 if 'A' in native.getbands():
  alpha=O/'input'/f'{name}-Alpha.png';native.getchannel('A').save(alpha)
 bfile=O/'before'/f'{name}.pdf'
 if kind=='interior':
  w=PdfWriter();w.add_page(p,excluded_keys=['/Annots']);w._root_object[NameObject('/OCProperties')]=reader.trailer['/Root']['/OCProperties'].clone(w);w.write(bfile);assert len(PdfReader(bfile).pages)==1
 else:
  bfile=front
 placements=json.loads((T/f'{kind}-placements.json').read_text());rec=next(x for x in placements['images'] if x['folio']==folio and x['resourcePath']==key)
 jobs.append({'name':name,'folio':folio,'kind':kind,'resource':key,'scale':scale,'pixels':list(im.size),'ppiBefore':rec['ppi'],'matrix':rec['matrix'],'source':str(source.relative_to(R)) if source else str(front.relative_to(R))+'#'+key,'sourcePixelMatch':bool(source),'input':str(inputfile.relative_to(R)),'inputSha256':sha(inputfile),'alpha':str(alpha.relative_to(R)) if alpha else None,'before':str(bfile.relative_to(R)),'beforeSha256':sha(bfile),'output':str((O/'upscaled'/f'{name}-High-Fidelity-{scale}x.png').relative_to(R))})
(O/'PREPARED-JOBS.json').write_text(json.dumps(jobs,indent=2)+'\n')
board=Image.new('RGB',(1260,600),'#eeeeee');d=ImageDraw.Draw(board)
for i,j in enumerate(jobs):
 im=Image.open(R/j['input']);thumb=ImageOps.contain(im,(170,510));x=10+i*180;board.paste(thumb,(x,45));d.text((x,10),j['name'],fill='black')
board.save(O/'previews/Inputs-Contact-Sheet.png')
print(json.dumps([{'name':j['name'],'pixels':j['pixels'],'ppi':j['ppiBefore'],'scale':j['scale'],'sourcePixelMatch':j['sourcePixelMatch'],'alpha':bool(j['alpha'])} for j in jobs],indent=2))
