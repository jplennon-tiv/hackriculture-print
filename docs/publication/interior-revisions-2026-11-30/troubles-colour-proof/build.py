"""Eight-page native Troubles palette proof; isolated from all frozen editions.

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
O=R/'output/pdf/troubles-colour-proof-2026-11-30'
O.mkdir(parents=True,exist_ok=True)
OLD=R/'docs/publication/group-rotation-revision-2026-11-29/palette'
OLDOUT=R/'output/pdf/group-rotation-revision-2026-11-29/palette'
PALETTES=D.parent/'colour-review/STAGED-PALETTES.json'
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
mask_source=mask_source.replace(old,"OUT = R / 'output/pdf/troubles-colour-proof-2026-11-30/masks'")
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
helper_source=helper_source.replace("O=R/'output/pdf/group-rotation-revision-2026-11-29/palette'","O=R/'output/pdf/troubles-colour-proof-2026-11-30'")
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

final=PdfWriter();holders=[];page_map=[]
for f in FOLIOS:
    row=helper.specs[f];assert row['kind']=='trouble'
    theme=helper.themes[row['category']]
    writer=PdfWriter();holders.append(writer)
    page=writer.add_page(helper.reader.pages[f-1]);page.pop('/Annots',None)
    changes=helper.recolour_native_and_images(page,theme,writer)
    changes['nativeFlatRoleFragments']=native_flat_fragments(page,helper.reader.pages[f-1],theme,writer)
    labels=['Salads & Leafy Crops','Roots & Onions']if row['key']=='celery_troubles'else None
    header=helper.replace_header(page,theme,writer,False,labels)
    final.add_page(page)
    page_map.append(dict(**row,componentIndex=len(page_map),pageNumber=len(page_map)+1,changes=changes,header=header,theme=theme))
    print(f'Prepared {len(page_map)}/8: folio {f} — {row["category"]}',flush=True)

final.add_metadata({'/Title':'The Vegetable Guru — Troubles colour proof — 30 November 2026','/Author':'John Lennon','/Subject':'Focused eight-page palette comparison. Native type and original artwork preserved. Existing book folios retained; no full-interior refresh.'})
final.page_layout='/SinglePage';final.page_mode='/UseOutlines'
for i,row in enumerate(page_map):
    final.add_outline_item(f'{row["baselineFolio"]} — {row["key"].replace("_"," ").title()}',i)
    final.set_page_label(i,i,style='/D',start=row['baselineFolio'])
output=O/'Vegetable-Guru-Troubles-Colour-Proof.pdf'
final.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True)
final.write(output)
save('PAGE-MAP.json',page_map);save('PAINT-CHECKS.json',helper.paint_records)

check_path=OLD/'check-preservation.py'
checks=load_module('isolated_preservation',check_path,check_path.read_text())
after=PdfReader(output);results=[]
for row in page_map:
    source=helper.reader.pages[row['baselineFolio']-1];target=after.pages[row['componentIndex']]
    a,ah=checks.body_runs(source);b,bh=checks.body_runs(target)
    missing=list((Counter(a)-Counter(b)).elements());extra=list((Counter(b)-Counter(a)).elements())
    ai=checks.image_records(source);bi=checks.image_records(target)
    sig=lambda i:(i['sha256'],i['width'],i['height'],i['colourSpace'],i['decode'])
    lost=list((Counter(map(sig,ai))-Counter(map(sig,bi))).elements())
    added=[i for i in bi if i['sha256']not in{x['sha256']for x in ai}]
    unexpected=[i for i in added if not i['name'].startswith('/PalettePaint')]
    body=' '.join(target.extract_text().split())
    sticker=re.search(r'Page\s+\d+\s+of\s+\d+',body)
    source_sticker=re.search(r'Page\s+\d+\s+of\s+\d+',' '.join(source.extract_text().split()))
    passed=not(missing or extra or lost or unexpected)and sticker and source_sticker and sticker.group()==source_sticker.group()
    results.append(dict(folio=row['baselineFolio'],passed=bool(passed),nativeBodyRuns=len(a),originalImages=len(ai),addedStencils=len(added),sourceHeaders=ah,proofHeaders=bh,sticker=sticker.group()if sticker else None,missing=missing,extra=extra,lostImageStreams=lost,unexpectedImages=unexpected))
    print('Preservation',row['baselineFolio'],'PASS'if passed else'FAIL',flush=True)
assert len(after.pages)==8
report=dict(passed=all(r['passed']for r in results),pages=8,sourceSHA256=helper.EXPECTED,pdfSHA256=sha(output),criteria=['All non-header native text, geometry, size and font preserved exactly.','All executed original image bytes, dimensions, colour space and Decode settings retained.','Only category-colour stencils added; no image regeneration or recompression.','Page x of y sticker text retained.','Existing page trim and folios retained.'],pagesChecked=results)
save('PRESERVATION-CHECKS.json',report)
assert report['passed']

doc=pdfium.PdfDocument(output);previews=[]
for i,row in enumerate(page_map):
    pg=doc[i];bm=pg.render(scale=2);im=bm.to_pil().convert('RGB').copy()
    preview=O/f'folio-{row["baselineFolio"]:03d}.png';im.save(preview)
    previews.append((row,im));bm.close();pg.close()
doc.close()
fontpath='/System/Library/Fonts/Supplemental/Arial.ttf'
font=ImageFont.truetype(fontpath,25);small=ImageFont.truetype(fontpath,20)
contacts=[]
for board in range(2):
    cardw=840;cardh=1130;gap=36;top=116
    sheet=Image.new('RGB',(gap+2*(cardw+gap),top+2*(cardh+gap)),(245,245,241));draw=ImageDraw.Draw(sheet)
    draw.text((gap,24),f'Troubles colour proof — {board+1} of 2',font=font,fill='#173e2c')
    draw.text((gap,62),'New palette preview on existing pages; original folios retained.',font=small,fill='#44564b')
    for j,(row,im)in enumerate(previews[board*4:board*4+4]):
        x=gap+(j%2)*(cardw+gap);y=top+(j//2)*(cardh+gap)
        label=f'{row["baselineFolio"]}  {row["key"].replace("_troubles","").replace("_"," ").title()}'
        draw.text((x,y),label,font=font,fill='#173e2c')
        thumb=im.copy();thumb.thumbnail((cardw,cardh-45),Image.Resampling.LANCZOS)
        sheet.paste(thumb,(x,y+42))
    path=O/f'Contact-Sheet-{board+1}.jpg';sheet.save(path,quality=94);contacts.append(str(path.relative_to(R)))

assert all(sha(R/p)==h for p,h in protected.items())
save('SOURCE-LEDGER.json',dict(sources=protected,helperInitialisationChanges=['Both output directories redirected before loading helper modules.','Frozen29Nov PAGE-MAP replaces live canonical category reads.','Exact staged palette replaces live palette input.','Existing source masks copied into isolated output cache before use; no old cache writes.','Equality skips removed for selected flat roles so equal RGB token names cannot leave CMYK/RGB paper fragments.','Exact legacy cream CMYK paper token (0,7,29,0)/255 added to destination-specific native-paper matching.','A second exact-token pass applies measured source CMYK/RGB role fills to native composite fragments, preserving paths; counts/mappings are in PAGE-MAP.','Other implementation functions reused unchanged.'],protectedSourcesUnchanged=True))
delivery=dict(date='2026-11-30',status='BUILT_PENDING_VISUAL_REVIEW',pdf=str(output.relative_to(R)),sha256=sha(output),bytes=output.stat().st_size,pages=8,folios=FOLIOS,previews=[str((O/f'folio-{f:03d}.png').relative_to(R))for f in FOLIOS],contactSheets=contacts,sourcePreservationChecksPassed=True,selectedPaletteSource=str(PALETTES.relative_to(R)),selectedPaletteSHA256=sha(PALETTES),livePaletteChanged=False,canonicalDataChanged=False,fullBookRebuilt=False,perennialsNote='Perennials & Mushrooms has no dedicated Troubles section, so its selected warm-earth palette does not appear in this proof.',limitations=['A focused screen proof does not establish final printed colour.','Large-image source pixels and native text preserved; colour stencils are conservative at image boundaries.'])
save('DELIVERY.json',delivery)
print(json.dumps(delivery,indent=2),flush=True)
