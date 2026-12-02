"""Complete native guide and Troubles palette refresh; isolated from all frozen editions.

The source helpers are loaded with output globals redirected BEFORE execution.
Their frozen category map replaces their live-data initialisation. Only colours
and the established category headings change; page geometry/advice stay native.
"""
from pathlib import Path
from collections import Counter
import hashlib, json, re, shutil, sys, types
sys.dont_write_bytecode = True

D=Path(__file__).resolve().parent
R=D.parents[3]
O=R/'output/pdf/interior-refresh-2026-11-30/palette'
O.mkdir(parents=True,exist_ok=True)
OLD=R/'docs/publication/group-rotation-revision-2026-11-29/palette'
OLDOUT=R/'output/pdf/group-rotation-revision-2026-11-29/palette'
PALETTES=R/'docs/publication/interior-revisions-2026-11-30/colour-review/STAGED-PALETTES.json'
FOLIOS=[98,102,104,112,113,119,121,132]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
save=lambda name,value:(D/name).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')
protected_paths=[OLD/'build.py',OLD/'region_masks.py',OLD/'check-preservation.py',OLD/'PAGE-MAP.json',R/'src/print/familyThemes.json',R/'src/print/familyTheme.ts',OLDOUT/'Vegetable-Guru-Seven-Group-Components.pdf',R/'output/pdf/group-rotation-revision-2026-11-29/Vegetable-Guru-Interior-Seven-Groups-2026-11-29.pdf',R/'output/pdf/current/Vegetable-Guru-Interior.pdf',R/'output/pdf/interior-refresh-2026-11-29/Vegetable-Guru-Interior-Refresh-2026-11-29.pdf',PALETTES]
protected={str(p.relative_to(R)):sha(p)for p in protected_paths}

def load_module(name,path,source):
    module=types.ModuleType(name);module.__file__=str(path)
    sys.modules[name]=module
    exec(compile(source,str(path),'exec'),module.__dict__)
    return module

mask_path=OLD/'region_masks.py';mask_source=mask_path.read_text()
old="OUT = R / 'output/pdf/group-rotation-revision-2026-11-29/palette/masks'"
assert mask_source.count(old)==1
mask_source=mask_source.replace(old,"OUT = R / 'output/pdf/interior-refresh-2026-11-30/palette/masks'")
mask_source=mask_source.replace('MASK_VERSION = 3','MASK_VERSION = 4')
mask_source=mask_source.replace("region[~np.all(region==ROLE_COLOURS['paper'],axis=2)]=0", "allowed=np.all(region==ROLE_COLOURS['paper'],axis=2)\n            if why=='calendar':allowed |= np.all(region==ROLE_COLOURS['dark'],axis=2)\n            region[~allowed]=0")
masks=load_module('region_masks',mask_path,mask_source)
cache=OLDOUT/'masks'
if (cache/'image-source-index.json').exists():shutil.copy2(cache/'image-source-index.json',masks.OUT/'image-source-index.json')
original_make_mask=masks.make_mask
def isolated_cached_mask(folio,old_group=None,size=(2256,2906),force=False):
    width,height=map(int,size)
    for suffix in ['png','json']:
        name=f'folio-{folio:03d}-{width}x{height}-roles.{suffix}'
        if not force and not (masks.OUT/name).exists()and(cache/name).exists():shutil.copy2(cache/name,masks.OUT/name)
    return original_make_mask(folio,old_group,size,force)
masks.make_mask=isolated_cached_mask

helper_path=OLD/'build.py';helper_source=helper_path.read_text()
helper_source=helper_source.replace("O=R/'output/pdf/group-rotation-revision-2026-11-29/palette'","O=R/'output/pdf/interior-refresh-2026-11-30/palette'")
helper_source=helper_source.replace("themes={x['group']:x for x in json.loads((R/'src/print/familyThemes.json').read_text())}","themes={x['group']:x for x in json.loads((R/'docs/publication/interior-revisions-2026-11-30/colour-review/STAGED-PALETTES.json').read_text())}")
# Equal source RGB tokens can have a visibly different CMYK rendering. Paint
# every eligible selected flat role, including unchanged paper, so native
# composite fragments and their background stencil use the same exact RGB.
skip=" if all(oldthemes[source['group']][role].lower()==theme[role].lower() for role in ['paper','soft','wash','deep','accent']):\n  paint_cache[key]=None;return None\n"
assert helper_source.count(skip)==1
helper_source=helper_source.replace(skip,'')
skip="  if oldthemes[source['group']][role].lower()==theme[role].lower():continue\n"
assert helper_source.count(skip)==1
helper_source=helper_source.replace(skip,'')
helper_source=helper_source.replace("[(17,4,16,0),(14,3,24,0),(6,14,5,0)]","[(17,4,16,0),(14,3,24,0),(6,14,5,0),(0,7,29,0)]")
helper_source=helper_source.replace("['paper','soft','wash','deep','accent']","['paper','soft','wash','deep','accent','dark']")
start=helper_source.index('guide_order=')
end=helper_source.index('assert len(specs)==129',start)
helper_source=helper_source[:start]+"specs={r['baselineFolio']:{k:r[k]for k in ['baselineFolio','kind','key','category']}for r in json.loads((D/'PAGE-MAP.json').read_text())}\n"+helper_source[end:]
helper=load_module('isolated_palette_helper',helper_path,helper_source)
helper.D=D
assert helper.O==O and masks.OUT==O/'masks'
assert {r['group']:r for r in json.loads(PALETTES.read_text())}==helper.themes

from pypdf import PdfWriter,PdfReader
from pypdf.generic import NameObject,FloatObject,ContentStream
import pypdfium2 as pdfium
from PIL import Image,ImageDraw,ImageFont

def native_flat_fragments(page,source_page,theme,writer):
    digests={masks.image_digest(obj)for name,obj in masks.image_objects(source_page['/Resources'])}
    proofs=[r for r in helper.paint_records if r['imageSHA256']in digests and r['newGroup']==theme['group']]
    tokens=[]
    for record in proofs:
        for role in record['roles']:
            token=dict(role=role['role'],oldCMYK=role['oldFlatCMYK'],oldGroup=record['oldGroup'],imageSHA256=record['imageSHA256'],newRGB=theme[role['role']])
            if not any(t['role']==token['role']and t['oldCMYK']==token['oldCMYK']for t in tokens):tokens.append(token)
    seen=set();counts=Counter()
    def walk(obj):
        ref=obj.indirect_reference;key=ref.idnum if ref else id(obj)
        if key in seen:return
        seen.add(key)
        stream=obj.get_contents()if hasattr(obj,'get_contents')else ContentStream(obj,writer)
        out=[]
        for args,op in stream.operations:
            original=op
            for index,token in enumerate(tokens):
                values=[v/255 for v in token['oldCMYK']]if op in [b'k',b'K']else helper.hexrgb(helper.oldthemes[token['oldGroup']][token['role']])if op in[b'rg',b'RG']else None
                if values is not None and len(args)==len(values)and max(abs(float(a)-b)for a,b in zip(args,values))<.00006:
                    args=[FloatObject(v)for v in helper.hexrgb(theme[token['role']])]
                    op=b'RG'if original in[b'K',b'RG']else b'rg';counts[(index,original.decode())]+=1;break
            out.append((args,op))
            if op==b'Do':
                child=obj['/Resources']['/XObject'][args[0]].get_object()
                if child.get('/Subtype')=='/Form':walk(child)
        stream.operations=out
        if hasattr(obj,'replace_contents'):obj.replace_contents(stream)
        else:obj.set_data(stream.get_data())
    walk(page)
    return dict(exactTolerance=.00006,mappings=[dict(**tokens[i],operator=op,occurrences=count)for(i,op),count in counts.items()],total=sum(counts.values()))


FOLIOS=sorted(helper.specs)
final=PdfWriter();holders=[];page_map=[]
for f in FOLIOS:
    row=helper.specs[f];theme=helper.themes[row['category']]
    writer=PdfWriter();holders.append(writer)
    page=writer.add_page(helper.reader.pages[f-1]);page.pop('/Annots',None)
    changes=helper.recolour_native_and_images(page,theme,writer)
    changes['nativeFlatFragments']=native_flat_fragments(page,helper.reader.pages[f-1],theme,writer)
    header=helper.replace_header(page,theme,writer,row['kind']=='vegetable' and f%2==0,['Salads & Leafy Crops','Roots & Onions'] if row['key']=='celery_troubles' else None)
    final.add_page(page)
    page_map.append(dict(**row,componentIndex=len(page_map),componentFile=str((O/'Vegetable-Guru-Colour-Components.pdf').relative_to(R)),changes=changes,header=header,theme=theme))
    print(f'Prepared {len(page_map)}/129: folio {f} — {row["category"]}',flush=True)
output=O/'Vegetable-Guru-Colour-Components.pdf'
final.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);final.write(output)
save('PAGE-MAP.json',page_map);save('PAINT-CHECKS.json',helper.paint_records)
assert all(sha(R/p)==h for p,h in protected.items())
save('SOURCE-LEDGER.json',dict(sources=protected,protectedSourcesUnchanged=True,calendarRule='Only dark decorative calendar panel is eligible in calendar bounds; all active/inactive timing signals and Core Needs remain protected by exact colour masks.'))
save('DELIVERY.json',dict(date='2026-11-30',status='BUILT_PENDING_CHECKS',pdf=str(output.relative_to(R)),sha256=sha(output),bytes=output.stat().st_size,pages=len(page_map)))
print('Built all129 native components.',flush=True)
