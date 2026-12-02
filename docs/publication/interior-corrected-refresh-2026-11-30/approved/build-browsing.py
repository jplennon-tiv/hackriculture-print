"""Smaller browsing derivative; native text, layers and links stay intact."""
from pathlib import Path
import hashlib,importlib.util,io,json,copy
from pypdf import PdfReader,PdfWriter,overwrite_configuration
from pypdf.generic import EncodedStreamObject,NameObject,NumberObject,ArrayObject
from PIL import Image
overwrite_configuration(zlib_maximum_output_length=160*1024*1024,image_maximum_buffer_size=160*1024*1024)
D=Path(__file__).resolve().parent;R=D.parents[2];O=R/'output/pdf/interior-corrected-refresh-2026-11-30'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
source=O/'Vegetable-Guru-Interior-Corrected-2026-11-30.pdf';pdf=PdfReader(source)
spec=importlib.util.spec_from_file_location('image_tools',R/'docs/publication/artwork-proposals/2026-11-25-complete-interior-trial-01/review_images.py');imtools=importlib.util.module_from_spec(spec);spec.loader.exec_module(imtools)
def decode(obj):
 if 'DCTDecode' in str(obj.get('/Filter')):
  raw=obj._data if str(obj.get('/Filter'))=='/DCTDecode' else obj.get_data()
  im=Image.open(io.BytesIO(raw));im.load();return im
 # Decode colour samples independently from the alpha mask, without colour
 # conversion. Retain the original ICC colour space in the output object.
 plane=copy.copy(obj);plane.pop('/SMask',None)
 cs=plane.get('/ColorSpace')
 if isinstance(cs,list) and cs and str(cs[0])=='/ICCBased':
  n=int(cs[1].get_object()['/N']);plane[NameObject('/ColorSpace')]=NameObject({1:'/DeviceGray',3:'/DeviceRGB',4:'/DeviceCMYK'}[n])
 return imtools.decode_image(plane)
# The companion changes only stored image sampling/compression. All native
# lettering, links, layer switches, colours and geometry remain present.
writer=PdfWriter(clone_from=pdf);seen=set();compression=[]
for f,page in enumerate(writer.pages,1):
 for ref,obj in list(imtools.image_objects(page['/Resources'])):
  if ref.idnum in seen:continue
  seen.add(ref.idnum)
  if min(int(obj['/Width']),int(obj['/Height']))<200:continue
  # Keep masks, tiny symbols and nonstandard colour-key images untouched.
  if '/Mask'in obj or obj.get('/ImageMask') or int(obj.get('/BitsPerComponent',8))!=8:continue
  im=decode(obj)
  if im is None:continue
  original=im.size
  # For transparent artwork, retain dimensions and the exact original mask.
  # This reduces colour-stream storage without changing the cutout boundary.
  if '/SMask' not in obj and max(im.size)>1600:im.thumbnail((1600,1600),Image.Resampling.LANCZOS)
  buf=io.BytesIO();im.save(buf,format='JPEG',quality=84,subsampling=0,optimize=True)
  new=EncodedStreamObject();new._data=buf.getvalue()
  for k,v in obj.items():
   if k not in ['/Length','/Filter','/DecodeParms','/Decode','/Width','/Height']:new[k]=v
  new[NameObject('/Filter')]=NameObject('/DCTDecode');new[NameObject('/Width')]=NumberObject(im.width);new[NameObject('/Height')]=NumberObject(im.height)
  if im.mode=='CMYK':new[NameObject('/Decode')]=ArrayObject([NumberObject(v)for v in [1,0]*4])
  writer._objects[ref.idnum-1]=new;new.indirect_reference=ref;compression.append(dict(firstFolio=f,original=list(original),browsing=list(im.size),mode=im.mode))
 if f%30==0:print('Browsing companion:',f,'pages',flush=True)
writer.add_metadata({'/Title':'The Vegetable Guru — corrected complete interior — browsing copy','/Subject':'170-page browsing derivative; native text/layers/navigation retained; reduced-resolution images for convenient review. Complete approved edits with revised navigation for review. Not for printing.'})
target=O/'Vegetable-Guru-Interior-Corrected-2026-11-30-Browsing.pdf';writer.write(target)
small=PdfReader(target);assert len(small.pages)==170
assert len(small.trailer['/Root']['/OCProperties']['/OCGs'])==33
for f,(a,b)in enumerate(zip(pdf.pages,small.pages),1):
 assert a.extract_text()==b.extract_text(),(f,'browsing text changed')
 assert len(a.get('/Annots',[]))==len(b.get('/Annots',[])),(f,'browsing links changed')
save(D/'BROWSING-CHECKS.json',dict(pdf=str(target.relative_to(R)),sha256=sha(target),bytes=target.stat().st_size,pages=170,nativeTextUnchangedPages=170,layers=33,linkCountsUnchanged=True,images=compression))
print('Browsing PDF verified.',flush=True)
