"""Approved rendering method: rebuild background compositing from original PDF graphics.

No full-book entry point. Original artwork samples and native current text stay
unchanged. Colour changes are applied to native vector fills before compositing,
not through eroded pixel masks. Source category resolution and image identity checks guard the wider sweep.
"""
from pathlib import Path
import io,json,hashlib,zlib,copy,logging
import numpy as np
from PIL import Image,ImageFilter
from pypdf import PdfReader,PdfWriter,PageObject,Transformation,overwrite_configuration
from pypdf.generic import NameObject,NumberObject,FloatObject,ArrayObject,DictionaryObject,DecodedStreamObject,EncodedStreamObject,ContentStream
import pypdfium2 as pdfium
logging.getLogger('pdfminer').setLevel(logging.ERROR)
overwrite_configuration(zlib_maximum_output_length=256*1024*1024,image_maximum_buffer_size=256*1024*1024)
D=Path(__file__).resolve().parent;R=D.parents[2];O=R/'output/pdf/interior-rendering-sweep-2026-11-30';O.mkdir(exist_ok=True,parents=True)
SRC=R/'output/pdf/interior-refresh-2026-11-30/Vegetable-Guru-Interior-Refresh-2026-11-30.pdf'
RGB=R/'output/pdf/whole-book-order-preview/the-vegetable-guru-order-preview.pdf'
MM=72/25.4;W=185*MM;H=240*MM;BW=191*MM;BH=246*MM
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source_sha=sha(SRC);rgb_sha=sha(RGB)
old={v['group']:v for v in json.loads((R/'docs/publication/group-rotation-revision-2026-11-29/palette/PRIOR-PALETTES.json').read_text())}
specs={v['baselineFolio']:v for v in json.loads((R/'docs/publication/interior-refresh-2026-11-30/palette/PAGE-MAP.json').read_text())}
index=json.loads((R/'output/pdf/interior-refresh-2026-11-30/palette/masks/image-source-index.json').read_text())
rgb_reader=PdfReader(RGB);current=PdfReader(SRC);checks=[]
hexrgb=lambda h:tuple(int(h[i:i+2],16)/255 for i in (1,3,5))

def stream(data):
 s=DecodedStreamObject();s.set_data(data);return s

def opacity_mask(a,writer):
 s=EncodedStreamObject();s.update({NameObject('/Type'):NameObject('/XObject'),NameObject('/Subtype'):NameObject('/Image'),NameObject('/Width'):NumberObject(a.shape[1]),NameObject('/Height'):NumberObject(a.shape[0]),NameObject('/BitsPerComponent'):NumberObject(8),NameObject('/ColorSpace'):NameObject('/DeviceGray'),NameObject('/Filter'):NameObject('/FlateDecode')});s._data=zlib.compress(a.tobytes(),9);return writer._add_object(s)

# Source identity comes from the original header, or the original palette's
# unique deep/ink colours on Troubles pages. Never infer from the new category.
from collections import Counter
season_hashes={hashlib.sha256(Image.open(R/f'public/images/header_chars/season_{n}.png').convert('RGB').tobytes()).hexdigest() for n in ('spring','summer','autumn','winter')}
group_records={}
def source_group(f):
 if f in group_records:return group_records[f]['group']
 page=rgb_reader.pages[f+1];text=page.extract_text();matches=[g for g in old if g.upper() in text]
 counts=Counter();seen=set()
 def collect(obj):
  key=obj.indirect_reference.idnum
  if key in seen:return
  seen.add(key);cs=obj.get_contents() if hasattr(obj,'get_contents') else ContentStream(obj,rgb_reader)
  for a,op in cs.operations:
   if op==b'rg':counts[tuple(round(float(v),4) for v in a)]+=1
  for r in obj.get('/Resources',{}).get('/XObject',{}).values():
   c=r.get_object()
   if c.get('/Subtype')=='/Form':collect(c)
 collect(page)
 scores={g:sum(n*(4 if role=='deep' else 1) for c,n in counts.items() for role in ('deep','ink') if max(abs(a-b) for a,b in zip(c,hexrgb(pal[role])))<.0002) for g,pal in old.items()}
 ranked=sorted(scores,key=scores.get,reverse=True)
 if f<96 and len(matches)==1:group=matches[0];method='original category header'
 else:
  assert scores[ranked[0]]>scores[ranked[1]]*1.5,(f,scores)
  group=ranked[0];method='dominant original deep/ink palette'
 group_records[f]={'group':group,'method':method,'scores':scores}
 return group


def native_background(folio,theme,writer,record):
 p=writer.add_page(rgb_reader.pages[folio+1]);p.pop('/Annots',None)
 oldgroup=source_group(folio)
 prior=old[oldgroup];records=[]
 imgs={im.indirect_reference.idnum:im for im in p.images}
 # Only PDF compositing masks change; all original encoded RGB samples remain.
 for refnum,im in imgs.items():
  obj=im.indirect_reference.get_object()
  if im.image.size==(200,200) and hashlib.sha256(im.image.convert('RGB').tobytes()).hexdigest() in season_hashes:
   a=np.array(im.image.convert('RGB'))
   dark=(a.min(2)<180)
   support=np.array(Image.fromarray(dark.astype('uint8')*255).filter(ImageFilter.MaxFilter(5)))>0
   # The original symbol uses black/grey samples. White and the faint square
   # frame have zero coverage; retained symbol samples are byte-identical.
   alpha=(support.astype('uint8')*255)
   obj[NameObject('/SMask')]=opacity_mask(alpha,writer)
   records.append({'image':im.name,'change':'PDF coverage mask removes pale square frame; original symbol samples retained'})
  elif folio==111 and im.name=='Image0.png':
   a=np.array(im.image.convert('RGB'))
   # Checkerboard is baked into neutral RGB pixels in the inset. Colour-key
   # only its pale neutral backdrop, protect two source pixels around all
   # coloured/dark illustration strokes. No colour samples are rewritten.
   yy,xx=np.indices(a.shape[:2]);ring=((xx-834)**2+(yy-831)**2)<164**2
   neutral=(a.min(2)>=238)&((a.max(2).astype('int16')-a.min(2))<=3)
   ink=ring&~neutral
   protected=np.array(Image.fromarray(ink.astype('uint8')*255).filter(ImageFilter.MaxFilter(5)))>0
   alpha=np.full(a.shape[:2],255,dtype='uint8');alpha[ring&neutral&~protected]=0
   obj[NameObject('/SMask')]=opacity_mask(alpha,writer)
   records.append({'image':im.name,'change':'PDF inset backdrop coverage only; neutral checkerboard keyed out, coloured/dark strokes and 2-pixel guard preserved','transparentPixels':int((alpha==0).sum())})
 seen=set()
 def rewrite(obj):
  key=obj.indirect_reference.idnum
  if key in seen:return
  seen.add(key);cs=obj.get_contents() if hasattr(obj,'get_contents') else ContentStream(obj,writer);ops=[];intext=False
  for args,op in cs.operations:
   if op==b'BT':intext=True;continue
   if op==b'ET':intext=False;continue
   if intext:continue
   if op in (b'rg',b'RG') and len(args)==3:
    role=next((k for k in ['paper','soft','wash','deep','accent','dark','ink'] if max(abs(float(a)-b) for a,b in zip(args,hexrgb(prior[k])))<.0002),None)
    # Harvest orange has semantic meaning; it happens to equal the old Root
    # Crops accent. Keep it on the guide-front calendar rather than remapping it.
    semantic_harvest=folio<96 and max(abs(float(a)-b) for a,b in zip(args,hexrgb('#ff781f')))<.0002
    # The original browser canvas extends 0.75 pt beyond the paper rectangle.
    # Its grey-green sliver becomes visible after the margin shift. Match this
    # top-level page backdrop to paper; never key this colour in illustration data.
    canvas_backdrop=obj is p and max(abs(float(a)-b) for a,b in zip(args,(.902,.9098,.8745)))<.0002
    if canvas_backdrop:args=[FloatObject(c) for c in hexrgb(theme['paper'])]
    elif role and not semantic_harvest:args=[FloatObject(c) for c in hexrgb(theme[role])]
    # Existing hard-coded warm table rules and softened accent Troubles rules.
    elif any(max(abs(float(a)-b) for a,b in zip(args,c))<.0002 for c in [(219/255,213/255,198/255),(.8353,.8549,.7686),tuple(.3*a+.7*b for a,b in zip(hexrgb(prior['accent']),hexrgb(prior['paper'])))]):
     args=[FloatObject(.22*d+.78*p) for d,p in zip(hexrgb(theme['deep']),hexrgb(theme['paper']))]
   ops.append((args,op))
  cs.operations=ops
  if hasattr(obj,'replace_contents'):obj.replace_contents(cs)
  else:obj.set_data(cs.get_data())
  for ref in obj.get('/Resources',{}).get('/XObject',{}).values():
   child=ref.get_object()
   if child.get('/Subtype')=='/Form':rewrite(child)
 rewrite(p)
 # The old CMYK page image used a 3 mm bleed around original trim. Recreate
 # exactly the same unit-square XObject, retaining native graphics and images.
 bleed=PageObject.create_blank_page(width=BW,height=BH)
 paper=' '.join(map(str,hexrgb(theme['paper'])))
 bleed[NameObject('/Contents')]=stream(f'{paper} rg 0 0 {BW} {BH} re f\n'.encode())
 bleed.merge_transformed_page(p,Transformation().translate(3*MM,3*MM))
 form=stream(bleed.get_contents().get_data());form[NameObject('/Type')]=NameObject('/XObject');form[NameObject('/Subtype')]=NameObject('/Form');form[NameObject('/BBox')]=ArrayObject([FloatObject(v) for v in (0,0,BW,BH)]);form[NameObject('/Matrix')]=ArrayObject([FloatObject(v) for v in (1/BW,0,0,1/BH,0,0)]);form[NameObject('/Resources')]=bleed['/Resources']
 record['backgroundSources'].append({'originalFolio':folio,'oldCategory':oldgroup,'originalImageSamplesPreserved':True,'coverageCorrections':records})
 return writer._add_object(form)

def correct(page,theme,writer,record):
 seen=set();cache={}
 def walk(obj):
  key=obj.indirect_reference.idnum
  if key in seen:return
  seen.add(key);resources=obj.get('/Resources',{});resources=resources.get_object() if hasattr(resources,'get_object') else resources;xs=resources.get('/XObject',{});xs=xs.get_object() if hasattr(xs,'get_object') else xs;cs=obj.get_contents() if hasattr(obj,'get_contents') else ContentStream(obj,writer);ops=[]
  for args,op in cs.operations:
   if op==b'Do':
    name=args[0];child=xs[name].get_object()
    if str(name).startswith('/PalettePaint'):continue
    if child.get('/Subtype')=='/Form':walk(child)
    elif child.get('/Subtype')=='/Image':
     width,height=int(child['/Width']),int(child['/Height']);digest=hashlib.sha256(child._data).hexdigest()
     if (width>4000 and height<100) or (height>4000 and width<100):
      record.setdefault('obsoleteBleedStripsRemoved',[]).append(str(name));continue
     if width>2000 and height>2500:
      original=index[digest]['folios'][0]
      if digest not in cache:cache[digest]=native_background(original,theme,writer,record)
      xs[name]=cache[digest]
   ops.append((args,op))
  cs.operations=ops
  if hasattr(obj,'replace_contents'):obj.replace_contents(cs)
  else:obj.set_data(cs.get_data())
 walk(page)
