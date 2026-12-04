from pathlib import Path
import json,hashlib,importlib.util,math
from PIL import Image
from pypdf import PdfReader,PdfWriter
from pypdf.generic import DecodedStreamObject,NameObject,NumberObject
R=Path('/Users/johnlennon/Documents/web_site/hackriculture-print');T=R/'docs/publication/remaining-upscayl-2026-12-04';O=R/'output/pdf/opener-soft-focus-correction-2026-12-04'
jobs=json.loads((O/'JOBS.json').read_text())
spec=importlib.util.spec_from_file_location('placements',T/'audit-placements.py');audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ocgs(r):return [str(x.get_object()['/Name']) for x in r.trailer['/Root'].get('/OCProperties',{}).get('/OCGs',[])]
def fonts(p):
 ans={}
 for k,v in p['/Resources'].get('/Font',{}).items():
  f=v.get_object();d=f.get('/FontDescriptor')
  if d:
   for tag in ['/FontFile','/FontFile2','/FontFile3']:
    if tag in d.get_object():ans[str(k)+tag]=hashlib.sha256(d.get_object()[tag].get_data()).hexdigest()
 return ans
def image_stream(im,colour):
 s=DecodedStreamObject();s.set_data(im.tobytes())
 for k,v in {'/Type':NameObject('/XObject'),'/Subtype':NameObject('/Image'),'/ColorSpace':NameObject(colour),'/BitsPerComponent':NumberObject(8),'/Width':NumberObject(im.width),'/Height':NumberObject(im.height)}.items():s[NameObject(k)]=v
 return s
components=[]
groups=[[j] for j in jobs]
(O/'components').mkdir(exist_ok=True)
for group in groups:
 j=group[0];before=R/j['before'];assert sha(before)==j['beforeSha256'];reader=PdfReader(before);p=reader.pages[0];w=PdfWriter(clone_from=reader);wp=w.pages[0];name=j['name'] if j['kind']=='interior' else 'Front-Cover';out=O/'components'/f'Vegetable-Guru-{name}-Soft-Focus-Corrected.pdf';assert not out.exists()
 for j in group:
  assert sha(R/j['input'])==j['inputSha256'];im=Image.open(R/j['output']).convert('RGB');assert list(im.size)==[n*j['scale'] for n in j['pixels']]
  old=p['/Resources']['/XObject'][j['resource']].get_object();new=image_stream(im,'/DeviceRGB')
  for k in ['/Intent','/Interpolate']:
   if k in old:new[NameObject(k)]=old[k]
  if j['alpha']:
   alpha=Image.open(R/j['alpha']).convert('L').resize(im.size,Image.Resampling.LANCZOS);mask=image_stream(alpha,'/DeviceGray');oldmask=old['/SMask'].get_object()
   for k in ['/Interpolate','/Matte']:
    if k in oldmask:mask[NameObject(k)]=oldmask[k]
   new[NameObject('/SMask')]=w._add_object(mask.flate_encode());rgba=im.copy();rgba.putalpha(alpha);rgba.save(O/'upscaled'/f"{j['name']}-High-Fidelity-{j['scale']}x-RGBA.png")
  wp['/Resources']['/XObject'][NameObject(j['resource'])]=w._add_object(new.flate_encode())
 w.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);w.write(out);check=PdfReader(out);cp=check.pages[0]
 assert len(check.pages)==1;assert cp.get_contents().get_data()==p.get_contents().get_data();assert cp.extract_text()==p.extract_text();assert fonts(cp)==fonts(p);assert ocgs(check)==ocgs(reader)
 for box in ['mediabox','cropbox','trimbox','bleedbox','artbox']:assert list(getattr(cp,box))==list(getattr(p,box))
 changed={j['resource'] for j in group}
 for k,v in p['/Resources'].get('/XObject',{}).items():
  if k in changed:continue
  old=v.get_object();new=cp['/Resources']['/XObject'][k].get_object();assert old.get_data()==new.get_data(),k
  if '/SMask' in old:assert old['/SMask'].get_data()==new['/SMask'].get_data()
 report=audit.audit(out);images=[]
 for j in group:
  row=next(v for v in report['images'] if v['resourcePath']==j['resource']);assert min(row['ppi'])>=300;assert all(abs(a-b)<1e-6 for a,b in zip(row['matrix'],j['matrix']));im=Image.open(R/j['output']).convert('RGB');assert cp.images[j['resource']].image.convert('RGB').tobytes()==im.tobytes()
  images.append({**j,'upscaledSha256':sha(R/j['output']),'pixelsAfter':row['pixels'],'ppiAfter':row['ppi'],'alphaPolicy':'Original alpha, Lanczos resized by the same integer scale; no AI mask generation' if j['alpha'] else 'None; original native PDF clipping retained'})
 rec={'name':name,'path':str(out.relative_to(R)),'sha256':sha(out),'bytes':out.stat().st_size,'folio':group[0]['folio'] if group[0]['kind']=='interior' else None,'images':images,'checks':{'nativeContentBytesIdentical':True,'nativeTextIdentical':True,'fontProgramsIdentical':True,'layerNamesIdentical':True,'pageBoxesIdentical':True,'placementMatricesIdentical':True,'untouchedImagesAndSoftMasksIdentical':True,'newRgbPixelsExact':True,'minimumArtworkPpi':min(min(i['ppiAfter']) for i in images)},'before':str(before.relative_to(R)),'beforeSha256':sha(before)}
 components.append(rec);print(name,'complete',rec['checks']['minimumArtworkPpi'],flush=True)
(O/'COMPONENTS.json').write_text(json.dumps(components,indent=2)+'\n')
