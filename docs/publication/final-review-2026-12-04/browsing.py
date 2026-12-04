from prepare import *
import io,copy
from PIL import Image
from pypdf.generic import EncodedStreamObject,ArrayObject
spec=importlib.util.spec_from_file_location('image_tools',R/'docs/publication/artwork-proposals/2026-11-25-complete-interior-trial-01/review_images.py');imtools=importlib.util.module_from_spec(spec);spec.loader.exec_module(imtools)
def decode(obj):
 if 'DCTDecode'in str(obj.get('/Filter')):
  raw=obj._data if str(obj.get('/Filter'))=='/DCTDecode'else obj.get_data();im=Image.open(io.BytesIO(raw));im.load();return im
 plane=copy.copy(obj);plane.pop('/SMask',None);cs=plane.get('/ColorSpace')
 if isinstance(cs,list)and cs and str(cs[0])=='/ICCBased':plane[NameObject('/ColorSpace')]=NameObject({1:'/DeviceGray',3:'/DeviceRGB',4:'/DeviceCMYK'}[int(cs[1].get_object()['/N'])])
 return imtools.decode_image(plane)
def main(edition):
 source=O/f'The-Vegetable-Guru-{edition}-Final-Review-2026-12-04.pdf';pdf=PdfReader(source);w=PdfWriter(clone_from=pdf);seen=set();count=0
 for f,p in enumerate(w.pages,1):
  for ref,obj in list(imtools.image_objects(p.get('/Resources',{}))):
   if ref.idnum in seen:continue
   seen.add(ref.idnum)
   if min(int(obj['/Width']),int(obj['/Height']))<200 or '/Mask'in obj or obj.get('/ImageMask')or int(obj.get('/BitsPerComponent',8))!=8:continue
   im=decode(obj)
   if im is None:continue
   if '/SMask'not in obj and max(im.size)>1600:im.thumbnail((1600,1600),Image.Resampling.LANCZOS)
   b=io.BytesIO();im.save(b,format='JPEG',quality=86,subsampling=0,optimize=True)
   new=EncodedStreamObject();new._data=b.getvalue()
   for k,v in obj.items():
    if k not in ['/Length','/Filter','/DecodeParms','/Decode','/Width','/Height']:new[k]=v
   new[NameObject('/Filter')]=NameObject('/DCTDecode');new[NameObject('/Width')]=NumberObject(im.width);new[NameObject('/Height')]=NumberObject(im.height)
   if im.mode=='CMYK':new[NameObject('/Decode')]=ArrayObject([NumberObject(v)for v in [1,0]*4])
   w._objects[ref.idnum-1]=new;new.indirect_reference=ref;count+=1
  if f%40==0:print(edition,'browsing',f,flush=True)
 target=source.with_name(source.stem+'-Browsing.pdf');w.add_metadata({'/Title':f'The Vegetable Guru — {edition} — final review, browsing copy','/Subject':'172-page reduced-image-size review copy. Native text and navigation retained. Not for printing.'});w.write(target)
 save(T/(edition+'-BROWSING.json'),{'path':str(target.relative_to(R)),'sha256':sha(target),'bytes':target.stat().st_size,'compressedImages':count,'source':str(source.relative_to(R))});print(edition,'browsing saved',target.stat().st_size,flush=True)
if __name__=='__main__':main(sys.argv[1])
