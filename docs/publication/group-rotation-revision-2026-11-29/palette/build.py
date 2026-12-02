"""Seven-group native PDF components; bounded colour stencils, no artwork rewrite."""
from pathlib import Path
from collections import Counter
import argparse,copy,hashlib,importlib.util,io,json,logging,re,zlib
import numpy as np
from PIL import Image
from pypdf import PdfReader,PdfWriter,PageObject,Transformation,overwrite_configuration
from pypdf.generic import NameObject,NumberObject,FloatObject,EncodedStreamObject,ContentStream,DictionaryObject
from pypdf._text_extraction import mult
import pypdfium2 as pdfium
import region_masks as masks
logging.getLogger('pdfminer').setLevel(logging.ERROR)
overwrite_configuration(zlib_maximum_output_length=200*1024*1024,image_maximum_buffer_size=200*1024*1024)
D=Path(__file__).resolve().parent;R=D.parents[3];O=R/'output/pdf/group-rotation-revision-2026-11-29/palette';O.mkdir(parents=True,exist_ok=True)
SRC=R/'output/pdf/interior-refresh-2026-11-29/Vegetable-Guru-Interior-Refresh-2026-11-29.pdf'
EXPECTED='b7406140e4ad2e4032704c6a42186c5f96f105bb8a12fdbf7cf46c1e88d3bd8d'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(SRC)==EXPECTED
oldthemes={x['group']:x for x in json.loads((D/'PRIOR-PALETTES.json').read_text())}
themes={x['group']:x for x in json.loads((R/'src/print/familyThemes.json').read_text())}
guide_order=json.loads((D.parent/'assembly/GUIDE-ORDER.json').read_text())
nav=json.loads((R.parent/'hackriculture-data/vegetable_groups.json').read_text())
newgroup={name:group for group,names in nav.items()for name in names}
specs={f:dict(baselineFolio=f,kind='vegetable',key=row['key'],category=newgroup[row['name']])for row in guide_order for f in row['oldFolios']}
source_groups=json.loads((R/'docs/publication/troubles-combined-review-2026-11-28/approved/SOURCE-MAP.json').read_text())['groups']
troublemap=dict(re.findall(r"(\w+):'([^']+)'",(R/'src/print/familyTheme.ts').read_text().split('export const troubleFamilies')[1].split('};')[0]))
for row in source_groups:
 for f in row['newFolios']:specs[f]=dict(baselineFolio=f,kind='trouble',key=row['group'],category=troublemap[row['group']])
assert len(specs)==129
MM=72/25.4;W=185*MM;H=240*MM
hexrgb=lambda c:tuple(int(c[i:i+2],16)/255 for i in [1,3,5])
rgbbytes=lambda c:tuple(int(c[i:i+2],16)for i in [1,3,5])
reader=PdfReader(SRC);image_index=masks.build_image_index();paint_cache={};paint_records=[]
oldroot=R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22'
records=json.loads((oldroot/'TEXT-MAP.json').read_text());fontdonors=PdfReader(oldroot/'before-reading.pdf')
s=importlib.util.spec_from_file_location('native',R/'scripts/interior-six-fixes.py');native=importlib.util.module_from_spec(s);s.loader.exec_module(native)

def native_tokens():
 donors={'Root Crops':24,'Brassicas':30,'Peas & Beans':16,'Salads & Leaves':22,'Onion Family':54,'Fruiting Crops':14,'Stalks & Shoots':8,'Other':64}
 found={}
 for category,f in donors.items():
  state={'fill':None};stack=[];values={}
  def before(op,args,cm,tm):
   if op==b'q':stack.append(state['fill'])
   elif op==b'Q':state['fill']=stack.pop()if stack else None
   elif op in [b'rg',b'k',b'g']:state['fill']=(op,[float(v)for v in args])
  def text(t,cm,tm,font,size):
   if t.strip()==category.upper():values['deep']=state['fill']
   elif 'Quick facts' in t:values['ink']=state['fill']
  reader.pages[f-1].extract_text(visitor_operand_before=before,visitor_text=text)
  assert set(values)=={'deep','ink'},(category,values)
  found[category]=values
 return found
native_colours=native_tokens()
painter_template=native.Painter(fontdonors,PdfWriter(),records)

def image_stream(data,width,height,channels,writer):
 obj=EncodedStreamObject();obj[NameObject('/Type')]=NameObject('/XObject');obj[NameObject('/Subtype')]=NameObject('/Image')
 obj[NameObject('/Width')]=NumberObject(width);obj[NameObject('/Height')]=NumberObject(height);obj[NameObject('/BitsPerComponent')]=NumberObject(8)
 obj[NameObject('/ColorSpace')]=NameObject('/DeviceRGB'if channels==3 else'/DeviceGray');obj[NameObject('/Filter')]=NameObject('/FlateDecode')
 obj._data=zlib.compress(data,6);return obj

def image_pixels(obj):
 width,height=int(obj['/Width']),int(obj['/Height']);filters=obj.get('/Filter')
 if filters=='/DCTDecode':
  im=Image.open(io.BytesIO(obj._data));im.load()
  # Pillow honours the Adobe CMYK JPEG marker; the PDF Decode inversion
  # describes the same representation, not a second inversion for Pillow.
  assert im.mode=='CMYK';return np.array(im)
 data=obj.get_data();assert obj.get('/ColorSpace')=='/DeviceCMYK'
 return np.frombuffer(data,dtype=np.uint8).reshape((height,width,4))

def paint_for_image(obj,theme,writer):
 digest=masks.image_digest(obj);key=(digest,theme['group'])
 if key in paint_cache:
  cached=paint_cache[key]
  return (cached.clone(writer).indirect_reference if cached else None)
 width,height=int(obj['/Width']),int(obj['/Height'])
 if width<2000 or height<2500:
  paint_cache[key]=None;return None
 source=masks.source_palette_for_image(obj,index=image_index);source={**source,'originalFolio':image_index[digest]['folios'][0]}
 if all(oldthemes[source['group']][role].lower()==theme[role].lower() for role in ['paper','soft','wash','deep','accent']):
  paint_cache[key]=None;return None
 mask=masks.make_mask(source['originalFolio'],source['group'],(width,height))
 pixels=image_pixels(obj);pixels16=pixels.astype(np.int16);rgb=np.zeros((height,width,3),dtype=np.uint8);alpha=np.zeros((height,width),dtype=np.uint8)
 role_records=[]
 for role in ['paper','soft','wash','deep','accent']:
  if oldthemes[source['group']][role].lower()==theme[role].lower():continue
  eligible=np.all(mask==masks.ROLE_COLOURS[role],axis=2)
  count=int(eligible.sum())
  if count<200:continue
  # Match only the dominant flat CMYK fill inside the original vector mask.
  selected=pixels[eligible];packed=np.ascontiguousarray(selected).view(np.uint32).reshape(-1)
  values,counts=np.unique(packed,return_counts=True);mode=np.array([values[counts.argmax()]],dtype=np.uint32).view(np.uint8)
  match=eligible & (np.max(np.abs(pixels16-mode.astype(np.int16)),axis=2)<=5)
  rgb[match]=rgbbytes(theme[role]);alpha[match]=255
  role_records.append(dict(role=role,eligiblePixels=count,paintedPixels=int(match.sum()),oldFlatCMYK=list(map(int,mode)),newRGB=theme[role]))
 if not np.any(alpha):paint_cache[key]=None;return None
 out=image_stream(rgb.tobytes(),width,height,3,writer);am=image_stream(alpha.tobytes(),width,height,1,writer)
 out[NameObject('/SMask')]=writer._add_object(am);ref=writer._add_object(out)
 # Cache a detached self-contained object for later writers; clone retains
 # its alpha mask and the original CMYK image is never mutated.
 paint_cache[key]=out
 np.savez_compressed(O/f'mask-{digest[:12]}-{theme["id"]}.npz',alpha=alpha)
 paint_records.append(dict(imageSHA256=digest,originalFolio=source['originalFolio'],oldGroup=source['group'],newGroup=theme['group'],size=[width,height],paintedPixels=int((alpha>0).sum()),roles=role_records,originalImageBytesUnchanged=True))
 return ref

def recolour_native_and_images(page,theme,writer):
 seen=set();counts=Counter()
 def walk(obj):
  key=obj.indirect_reference.idnum if obj.indirect_reference else id(obj)
  if key in seen:return
  seen.add(key);resources=obj['/Resources'] if '/Resources' in obj else {};xobjects=resources['/XObject'] if '/XObject' in resources else {}
  stream=obj.get_contents()if hasattr(obj,'get_contents')else ContentStream(obj,writer)
  output=[]
  for args,op in stream.operations:
   if op in [b'k',b'K',b'rg',b'RG']:
    role=None
    for oldcat,roles in native_colours.items():
     for name,(oldop,values)in roles.items():
      if len(args)==len(values)and max(abs(float(a)-b)for a,b in zip(args,values))<.00006:role=name;break
     if role:break
    if role is None and op in [b'rg',b'RG']:
     for old in oldthemes.values():
      for name in ['ink','deep','paper']:
       if max(abs(float(a)-b)for a,b in zip(args,hexrgb(old[name])))<.00015:role=name;break
      if role:break
    # Proven legacy composite-page paper fills. These exact CMYK codes were
    # independently observed in 42 source-image paper masks; see the audit.
    if role is None and op in [b'k',b'K']:
     for paper in [(17,4,16,0),(14,3,24,0),(6,14,5,0)]:
      if max(abs(float(a)-b/255)for a,b in zip(args,paper))<.00006:role='paper';break
    if role:
     args=[FloatObject(v)for v in hexrgb(theme[role])];op=b'RG'if op in [b'K',b'RG']else b'rg';counts['nativeColourOperators']+=1
     if role=='paper':counts['nativePaperColourOperators']+=1
   output.append((args,op))
   if op==b'Do':
    child=xobjects[args[0]].get_object()
    if child.get('/Subtype')=='/Form':walk(child)
    elif child.get('/Subtype')=='/Image':
     painted=paint_for_image(child,theme,writer)
     if painted:
      name=NameObject('/PalettePaint'+str(len(xobjects)));xobjects[name]=painted
      output.append(([name],b'Do'));counts['categoryPaintStencils']+=1
  stream.operations=output
  if hasattr(obj,'replace_contents'):obj.replace_contents(stream)
  else:obj.set_data(stream.get_data())
 walk(page);return dict(counts)

def replace_header(page,theme,writer,opening,category_labels=None):
 stream=page.get_contents();cm=[1,0,0,1,0,0];tm=cm[:];stack=[];out=[];block=None;points=[];sizes=[];font=0;removed=[]
 for args,op in stream.operations:
  if op==b'BT':block=[];points=[];sizes=[];tm=[1,0,0,1,0,0]
  if block is not None:block.append((args,op))
  else:out.append((args,op))
  if op==b'q':stack.append(cm[:])
  elif op==b'Q':cm=stack.pop()
  elif op==b'cm':cm=mult(list(map(float,args)),cm)
  elif op==b'Tm':tm=list(map(float,args))
  elif op==b'Tf':font=float(args[1])
  elif op in [b'Td',b'TD']:tm=mult([1,0,0,1,float(args[0]),float(args[1])],tm)
  elif op in [b'Tj',b'TJ']:points.append(mult(tm,cm)[4:]);sizes.append(font)
  elif op==b'ET':
   if points and all(15<x<350 and 21<H-y<29 for x,y in points)and all(9.8<s<10.2 for s in sizes):removed.append(points)
   else:out.extend(block)
   block=None
 assert removed,(theme['group'],'category block not found')
 stream.operations=out;page.replace_contents(stream)
 x=min(p[0]for ps in removed for p in ps);y=removed[0][0][1]
 paint=copy.copy(painter_template);paint.writer=writer;paint.fonts={};paint.font_defs={};paint.ops=[];paint.serial=0;paint.images={}
 labels=category_labels or [theme['group']];label=' / '.join(labels).upper();width=0
 for index,part in enumerate(labels):
  if index:width+=paint.text(' / ',2101,10,x+width,H-y,colour=hexrgb(theme['ink']),tracking=.15)
  width+=paint.text(part.upper(),2101,10,x+width,H-y,colour=hexrgb(themes[part]['deep']),tracking=.15)
 overlay=PageObject.create_blank_page(width=W,height=H);paint.finish(overlay)
 maxwidth=174 if opening else 400
 scale=min(1,maxwidth/width)
 if scale<1:page.merge_transformed_page(overlay,Transformation().scale(scale,1).translate(x*(1-scale),0))
 else:page.merge_page(overlay)
 return dict(label=label,categories=labels,x=x,baseline=y,fontSize=10,horizontalScale=scale,nativeBlackFont=True,removedBlocks=len(removed))

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--folios',nargs='*',type=int);args=ap.parse_args();folios=args.folios or sorted(specs)
 output=O/('Pilot.pdf'if args.folios else'Vegetable-Guru-Seven-Group-Components.pdf')
 final=PdfWriter();page_map=[];holders=[]
 for f in folios:
  row=specs[f];theme=themes[row['category']];writer=PdfWriter();holders.append(writer);page=writer.add_page(reader.pages[f-1]);page.pop('/Annots',None)
  changes=recolour_native_and_images(page,theme,writer);header=replace_header(page,theme,writer,row['kind']=='vegetable'and f%2==0,['Salads & Leafy Crops','Roots & Onions']if row['key']=='celery_troubles'else None)
  final.add_page(page);page_map.append(dict(**row,componentIndex=len(page_map),componentFile=str(output.relative_to(R)),changes=changes,header=header))
  print(f'Prepared {len(page_map)}/{len(folios)} baseline {f}: {row["category"]}',flush=True)
 final.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);final.write(output)
 prefix='PILOT-'if args.folios else''
 (D/(prefix+'PAGE-MAP.json')).write_text(json.dumps(page_map,indent=2)+'\n');(D/(prefix+'PAINT-CHECKS.json')).write_text(json.dumps(paint_records,indent=2)+'\n')
 doc=pdfium.PdfDocument(output)
 for i,row in enumerate(page_map):
  if args.folios or row['baselineFolio']in [8,14,24,25,40,48,54,55,58,64,65,68,84,98,112,113,121,124,126,128,137]:
   pg=doc[i];bm=pg.render(scale=1.5);bm.to_pil().save(O/f'after-{row["baselineFolio"]}.png');bm.close();pg.close()
 assert sha(SRC)==EXPECTED
 (D/(prefix+'DELIVERY.json')).write_text(json.dumps(dict(pdf=str(output.relative_to(R)),sha256=sha(output),bytes=output.stat().st_size,pages=len(page_map),baseline=str(SRC.relative_to(R)),baselineSHA256=EXPECTED,sourcePreserved=True,approval='Review only'),indent=2)+'\n')
 print(output,flush=True)
if __name__=='__main__':main()
