"""Source-vector masks for bounded category-colour changes in saved PDF artwork.

This module does not recolour the book. It identifies visible category fills in
the pre-flattening source, while excluding image pixels and instructional widgets.
The caller must additionally match the actual old CMYK colour before replacement.
"""
from __future__ import annotations

from pathlib import Path
import copy, hashlib, io, json, math, zlib
from collections import Counter

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import pypdfium2 as pdfium
from pypdf import PdfReader, PdfWriter, PageObject, Transformation
from pypdf.generic import ArrayObject, FloatObject, NameObject, NumberObject, EncodedStreamObject, ContentStream
from pypdf._text_extraction import mult

D = Path(__file__).resolve().parent
R = D.parents[3]
OUT = R / 'output/pdf/group-rotation-revision-2026-11-29/palette/masks'
OUT.mkdir(parents=True, exist_ok=True)
RGB_SOURCE = R / 'output/pdf/whole-book-order-preview/the-vegetable-guru-order-preview.pdf'
OFFICIAL_SOURCE = R / 'output/pdf/current/Vegetable-Guru-Interior.pdf'
MM = 72 / 25.4
W, H = 185 * MM, 240 * MM
BW, BH = 191 * MM, 246 * MM
ROLES = {'paper': 32, 'soft': 64, 'wash': 96, 'deep': 128, 'accent': 160, 'ink': 192, 'dark': 224}
ROLE_COLOURS = {'paper': (255,255,255), 'soft': (255,0,0), 'wash': (0,255,0),
                'deep': (0,0,255), 'accent': (255,255,0), 'ink': (255,0,255), 'dark': (0,255,255)}
COLOUR_BY_ROLE = {ROLES[name]: colour for name,colour in ROLE_COLOURS.items()}
MASK_VERSION = 3
_rgb_reader = None
_official_reader = None
_original_groups = None
_old_themes = json.loads((D / 'PRIOR-PALETTES.json').read_text())
_theme_by_group = {x['group']: x for x in _old_themes}

def infer_original_group(folio):
    """Resolve the frozen source's category, independent of destination layout."""
    global _official_reader, _original_groups
    if _original_groups is None:
        legacy_troubles = {
            'bean_and_pea_troubles':'Peas & Beans', 'beetroot_troubles':'Root Crops',
            'brassica_troubles':'Brassicas', 'carrot_and_parsnip_troubles':'Root Crops',
            'celery_troubles':'Stalks & Shoots', 'florence_fennel_troubles':'Stalks & Shoots',
            'cucurbit_troubles':'Fruiting Crops', 'lettuce_troubles':'Salads & Leaves',
            'oriental_leaves_troubles':'Salads & Leaves', 'onion_and_leek_troubles':'Onion Family',
            'potato_troubles':'Root Crops', 'spinach_troubles':'Salads & Leaves',
            'tomato_troubles':'Fruiting Crops', 'turnip_swede_radish_troubles':'Root Crops'}
        source_map=json.loads((R/'docs/publication/troubles-combined-review-2026-11-28/approved/SOURCE-MAP.json').read_text())
        _original_groups={f:legacy_troubles[g['group']] for g in source_map['groups'] for f in g['oldFolios']}
    if folio not in _original_groups:
        if not 8<=folio<=95:raise KeyError('No frozen category for original folio '+str(folio))
        if _official_reader is None:_official_reader=PdfReader(OFFICIAL_SOURCE)
        lines={line.strip()for line in (_official_reader.pages[folio-1].extract_text()or'').splitlines()}
        groups=[theme['group'] for theme in _old_themes if theme['group'].upper()in lines]
        if len(groups)!=1:raise ValueError(('Ambiguous original guide category',folio,groups))
        _original_groups[folio]=groups[0]
    return _original_groups[folio]

def source_palette_for_image(obj,index=None):
    index=index if index is not None else build_image_index()
    record=index.get(image_digest(obj))
    if not record:raise KeyError('No original full-page image source: '+image_digest(obj))
    groups={infer_original_group(f)for f in record['folios']}
    if len(groups)!=1:raise ValueError(('Shared source image has mixed categories',record))
    return _theme_by_group[groups.pop()]

def hex_rgb(value):
    return tuple(int(value[i:i+2], 16) / 255 for i in (1, 3, 5))

def _role(args, palette):
    if len(args) != 3 or any(not isinstance(x, (int, float)) for x in args):
        return 0
    for name, number in ROLES.items():
        if max(abs(float(v)-p) for v,p in zip(args, hex_rgb(palette[name]))) < 0.00015:
            return number
    return 0

def image_objects(resources, seen=None):
    """Yield images through Forms, once per indirect image object."""
    seen = seen if seen is not None else set()
    for name, ref in resources.get('/XObject', {}).items():
        obj = ref.get_object()
        key = (id(ref.pdf), ref.idnum) if hasattr(ref, 'idnum') else id(obj)
        if key in seen:
            continue
        seen.add(key)
        if obj.get('/Subtype') == '/Image':
            yield name, obj
        elif obj.get('/Subtype') == '/Form':
            yield from image_objects(obj.get('/Resources', {}), seen)

def image_digest(obj):
    return hashlib.sha256(obj._data).hexdigest()

def build_image_index(force=False):
    """Map full-page encoded image bytes to original 174-page book folios."""
    target = OUT / 'image-source-index.json'
    if target.exists() and not force:
        return json.loads(target.read_text())
    reader = PdfReader(OFFICIAL_SOURCE)
    index = {}
    for folio in list(range(8, 96)) + list(range(98, 145)):
        for name, obj in image_objects(reader.pages[folio-1]['/Resources']):
            width, height = int(obj['/Width']), int(obj['/Height'])
            if width > 2000 and height > 2500:
                digest = image_digest(obj)
                record = index.setdefault(digest, {'folios': [], 'width': width, 'height': height})
                if folio not in record['folios']:
                    record['folios'].append(folio)
    target.write_text(json.dumps(index, indent=2)+'\n')
    return index

def _point(x, y, matrix):
    a,b,c,d,e,f = matrix
    return (float(x)*a + float(y)*c + e, float(x)*b + float(y)*d + f)

def _object_key(obj):
    ref=obj if hasattr(obj,'idnum') else getattr(obj,'indirect_reference',None)
    return (id(ref.pdf),ref.idnum) if ref else id(obj)

def _image_blend_modes(page):
    modes={}
    def walk(obj,resources,bm='/Normal',depth=0):
        if depth>20:raise ValueError('Unexpected form depth')
        stream=obj.get_contents()if hasattr(obj,'get_contents')else ContentStream(obj,obj.indirect_reference.pdf)
        stack=[]
        for args,op in stream.operations:
            if op==b'q':stack.append(bm)
            elif op==b'Q':
                if stack:bm=stack.pop()
            elif op==b'gs':
                gs=resources.get('/ExtGState',{}).get(args[0])
                if gs:bm=str(gs.get_object().get('/BM',bm))
            elif op==b'Do':
                ref=resources['/XObject'][args[0]];child=ref.get_object()
                if child.get('/Subtype')=='/Image':modes.setdefault(_object_key(ref),set()).add(bm)
                elif child.get('/Subtype')=='/Form':walk(child,child.get('/Resources',resources),bm,depth+1)
    walk(page,page['/Resources'])
    return modes

def _multiply_background_alpha(image):
    """Only edge-connected near-white pixels of an opaque Multiply image.

    Isolated white details, coloured pixels and a one-source-pixel boundary
    around them remain protected. This changes the mask, never the source image.
    """
    if image.mode!='RGB':return None
    a=np.array(image)
    pale=(a.min(axis=2)>=248)&((a.max(axis=2).astype(np.int16)-a.min(axis=2))<=6)
    if not pale.any():return None
    marked=Image.fromarray(pale.astype(np.uint8)).copy();w,h=marked.size
    seeds=[(0,0),(w-1,0),(0,h-1),(w-1,h-1),(w//2,0),(w//2,h-1),(0,h//2),(w-1,h//2)]
    for seed in seeds:
        if marked.getpixel(seed)==1:ImageDraw.floodfill(marked,seed,2,thresh=0)
    background=Image.fromarray(np.uint8(np.array(marked)==2)*255).filter(ImageFilter.MinFilter(3))
    return Image.fromarray(255-np.array(background))

def _large_calendar_bounds(page, palette):
    """Find filled dark, large rounded panels in complete page coordinates.

    Browser-produced paths are recursively transformed, so the result remains
    valid when the calendar is inside several forms and production transforms.
    """
    found = []
    def walk(obj, ctm, resources, fill=(0,0,0), depth=0):
        if depth > 20:
            raise ValueError('Unexpected form depth')
        stream = obj.get_contents() if hasattr(obj, 'get_contents') else ContentStream(obj, obj.indirect_reference.pdf)
        stack, points = [], []
        for args, op in stream.operations:
            if op == b'q':
                stack.append((ctm, fill))
            elif op == b'Q':
                if stack: ctm, fill = stack.pop()
            elif op == b'cm':
                ctm = mult(list(map(float,args)), ctm)
            elif op == b'rg':
                fill = tuple(map(float,args))
            elif op == b'g':
                fill = (float(args[0]),)*3
            elif op == b'k':
                fill = (-1,-1,-1)
            elif op == b're':
                x,y,w,h = map(float,args)
                points += [_point(x,y,ctm),_point(x+w,y,ctm),_point(x+w,y+h,ctm),_point(x,y+h,ctm)]
            elif op in (b'm',b'l'):
                points.append(_point(args[0],args[1],ctm))
            elif op in (b'c',b'v',b'y'):
                points += [_point(args[i],args[i+1],ctm) for i in range(0,len(args),2)]
            elif op in (b'f',b'f*',b'B',b'B*',b'b',b'b*'):
                if points and _role(fill,palette)==ROLES['dark']:
                    xs,ys = zip(*points); box = (min(xs),min(ys),max(xs),max(ys))
                    if 140 < box[2]-box[0] < 300 and 30 < box[3]-box[1] < 180:
                        found.append(box)
                points=[]
            elif op in (b'n',b'S',b's'):
                points=[]
            elif op == b'Do':
                child = resources['/XObject'][args[0]].get_object()
                if child.get('/Subtype')=='/Form':
                    matrix=list(map(float,child.get('/Matrix',[1,0,0,1,0,0])))
                    walk(child,mult(matrix,ctm),child.get('/Resources',resources),fill,depth+1)
    walk(page,[1,0,0,1,0,0],page['/Resources'])
    return found

def _make_role_page(folio, palette):
    global _rgb_reader
    if _rgb_reader is None:
        _rgb_reader=PdfReader(RGB_SOURCE)
    src=_rgb_reader.pages[folio+1]  # original folio f -> physical RGB page f+2
    widget_bounds = _large_calendar_bounds(src,palette)
    writer=PdfWriter(); page=writer.add_page(src); page.pop('/Annots',None)
    modes=_image_blend_modes(page)
    multiply_images={_object_key(im.indirect_reference):im.image for im in page.images
                     if modes.get(_object_key(im.indirect_reference))=={'/Multiply'} and im.image.mode=='RGB'
                     and '/SMask' not in im.indirect_reference.get_object()}
    seen=set()
    def rewrite(obj):
        ref=getattr(obj,'indirect_reference',None)
        key=(id(ref.pdf),ref.idnum) if ref else id(obj)
        if key in seen:return
        seen.add(key)
        resources=obj.get('/Resources',{})
        stream=obj.get_contents() if hasattr(obj,'get_contents') else ContentStream(obj,writer)
        output=[];in_text=False
        for args,op in stream.operations:
            if op==b'BT':in_text=True;continue
            if op==b'ET':in_text=False;continue
            if in_text:continue
            if op in (b'rg',b'RG',b'sc',b'SC',b'scn',b'SCN'):
                colour=COLOUR_BY_ROLE.get(_role(args,palette),(0,0,0))
                output.append(([FloatObject(value/255)for value in colour],b'RG' if op in (b'RG',b'SC',b'SCN') else b'rg'))
            elif op in (b'g',b'G',b'k',b'K'):
                output.append(([FloatObject(0)]*3,b'RG' if op in (b'G',b'K') else b'rg'))
            else:
                output.append((args,op))
        stream.operations=output
        if hasattr(obj,'replace_contents'):
            obj.replace_contents(stream)
        else:
            obj.set_data(stream.get_data())
        xobjects=resources.get('/XObject',{})
        for name, ref in list(xobjects.items()):
            child=ref.get_object()
            if child.get('/Subtype')=='/Form':rewrite(child)
            elif child.get('/Subtype')=='/Image':
                # Black source image with its original transparency retained.
                width,height=int(child['/Width']),int(child['/Height'])
                black=EncodedStreamObject()
                for field in ['/Type','/Subtype','/Width','/Height','/SMask','/Interpolate']:
                    if field in child:black[NameObject(field)]=child[field]
                black[NameObject('/Type')]=NameObject('/XObject')
                black[NameObject('/Subtype')]=NameObject('/Image')
                black[NameObject('/ColorSpace')]=NameObject('/DeviceRGB')
                black[NameObject('/BitsPerComponent')]=NumberObject(8)
                black[NameObject('/Filter')]=NameObject('/FlateDecode')
                black._data=zlib.compress(bytes(width*height*3),9)
                original=multiply_images.get(_object_key(ref))
                if original is not None:
                    alpha=_multiply_background_alpha(original)
                    if alpha is not None:
                        smask=EncodedStreamObject()
                        smask.update({NameObject('/Type'):NameObject('/XObject'),NameObject('/Subtype'):NameObject('/Image'),
                                      NameObject('/Width'):NumberObject(width),NameObject('/Height'):NumberObject(height),
                                      NameObject('/ColorSpace'):NameObject('/DeviceGray'),NameObject('/BitsPerComponent'):NumberObject(8),
                                      NameObject('/Filter'):NameObject('/FlateDecode')})
                        smask._data=zlib.compress(alpha.tobytes(),9)
                        black[NameObject('/SMask')]=writer._add_object(smask)
                xobjects[name]=writer._add_object(black)
    rewrite(page)
    # A new bleed canvas avoids stretching the original path geometry.
    bleed=PageObject.create_blank_page(width=BW,height=BH)
    from pypdf.generic import DecodedStreamObject
    stream=DecodedStreamObject();stream.set_data(f'1 1 1 rg 0 0 {BW} {BH} re f\n'.encode())
    bleed[NameObject('/Contents')]=stream
    bleed.merge_transformed_page(page,Transformation().translate(3*MM,3*MM))
    final=PdfWriter();final.add_page(bleed);buf=io.BytesIO();final.write(buf)
    return buf.getvalue(),widget_bounds

def make_mask(folio, old_group=None, size=(2256,2906), force=False):
    """Return a uint8 RGB role raster at the native background image pixel size.

    Only exact role values are eligible; uncertain/antialiased edges are zero.
    One-pixel erosion makes the result conservative at illustration boundaries.
    """
    width,height=map(int,size)
    actual_group=infer_original_group(folio)
    if old_group is None:old_group=actual_group
    elif old_group!=actual_group:raise ValueError(('Source palette mismatch',folio,old_group,actual_group))
    target=OUT/f'folio-{folio:03d}-{width}x{height}-roles.png'
    meta=target.with_suffix('.json')
    if target.exists() and meta.exists() and not force:
        cached=Image.open(target)
        if cached.mode=='RGB' and json.loads(meta.read_text()).get('maskVersion')==MASK_VERSION:return np.array(cached)
    if old_group not in _theme_by_group:raise KeyError(old_group)
    data,widgets=_make_role_page(folio,_theme_by_group[old_group])
    doc=pdfium.PdfDocument(data);pg=doc[0]
    bitmap=pg.render(scale=width/BW)
    raw=bitmap.to_pil().convert('RGB').copy()
    bitmap.close();pg.close();doc.close()
    if raw.size!=(width,height):
        # The target source was rasterised at 300 dpi with integer dimensions.
        # Nearest-neighbour preserves discrete IDs across sub-pixel rounding.
        raw=raw.resize((width,height),Image.Resampling.NEAREST)
    values=np.array(raw)
    # Pixel boundaries close to an image or another fill stay wholly untouched.
    clean=np.zeros_like(values)
    for colour in ROLE_COLOURS.values():
        binary=Image.fromarray(np.uint8(np.all(values==colour,axis=2))*255)
        eligible=np.array(binary.filter(ImageFilter.MinFilter(3)))==255
        clean[eligible]=colour
    exclusions=[]
    for x0,y0,x1,y1 in widgets:
        # Full calendar rectangle; for adjacent Core Needs retain only paper.
        for box,why in [((x0-1,y0-1,x1+1,y1+1),'calendar'),
                        ((x1+4,y0-5,W-18,y1+9),'Core Needs')]:
            a,b,c,d=box
            left=max(0,math.floor((a+3*MM)/BW*width));right=min(width,math.ceil((c+3*MM)/BW*width))
            top=max(0,math.floor((BH-(d+3*MM))/BH*height));bottom=min(height,math.ceil((BH-(b+3*MM))/BH*height))
            region=clean[top:bottom,left:right]
            region[~np.all(region==ROLE_COLOURS['paper'],axis=2)]=0
            exclusions.append(dict(reason=why,rectPt=list(box),pixels=[left,top,right,bottom]))
    Image.fromarray(clean).save(target)
    record={'maskVersion':MASK_VERSION,'source':str(RGB_SOURCE.relative_to(R)),'originalFolio':folio,'rgbSourcePage':folio+2,
            'oldGroup':old_group,'size':[width,height],'roles':ROLE_COLOURS,
            'rolePixels':{k:int(np.sum(np.all(clean==v,axis=2)))for k,v in ROLE_COLOURS.items()},
            'widgetExclusions':exclusions,'illustrations':'Black image pixels with original SMask; exclusively Multiply opaque RGB pictures also allow only flood-connected near-white background (min channel248, spread<=6), eroded one source pixel. Exact role IDs only, then one output-pixel erosion.',
            'scope':'Eligibility only: actual old-palette colour must also match before replacement.'}
    meta.write_text(json.dumps(record,indent=2)+'\n')
    return clean

def mask_for_image(obj, old_group=None, index=None):
    """Resolve an encoded full-page background image to its source-based mask."""
    index=index if index is not None else build_image_index()
    record=index.get(image_digest(obj))
    if not record:raise KeyError('No original full-page image source: '+image_digest(obj))
    folio=record['folios'][0]
    return make_mask(folio,old_group,(int(obj['/Width']),int(obj['/Height'])))

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--folio',type=int,required=True);ap.add_argument('--group',required=True);ap.add_argument('--force',action='store_true')
    args=ap.parse_args();mask=make_mask(args.folio,args.group,force=args.force)
    print(json.dumps({'folio':args.folio,'rolePixels':{k:int(np.sum(np.all(mask==v,axis=2)))for k,v in ROLE_COLOURS.items()},'output':str(OUT)},indent=2))
