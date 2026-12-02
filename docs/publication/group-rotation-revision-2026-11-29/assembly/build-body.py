"""Number native reordered guide components and correct two greenhouse cross-references.

No reflow, artwork recreation, source overwrite or further colour conversion.
Run after the palette component and its authoritative page map are ready.
"""
from pathlib import Path
from collections import Counter
import argparse,ast,hashlib,importlib.util,json,logging,re
import pdfplumber
from pypdf import PdfReader,PdfWriter,PageObject,overwrite_configuration
from pypdf.generic import NameObject,FloatObject,ArrayObject,ByteStringObject
overwrite_configuration(zlib_maximum_output_length=160*1024*1024,image_maximum_buffer_size=160*1024*1024)
logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent;R=D.parents[3];O=R/'output/pdf/group-rotation-revision-2026-11-29';O.mkdir(parents=True,exist_ok=True)
W=185*72/25.4;H=240*72/25.4
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
base=R/'output/pdf/interior-refresh-2026-11-29/Vegetable-Guru-Interior-Refresh-2026-11-29.pdf'
assert sha(base)=='b7406140e4ad2e4032704c6a42186c5f96f105bb8a12fdbf7cf46c1e88d3bd8d'
parser=argparse.ArgumentParser();parser.add_argument('--test-baseline',action='store_true');args=parser.parse_args()
palette=O/'palette/Vegetable-Guru-Seven-Group-Components.pdf'
mapfile=R/'docs/publication/group-rotation-revision-2026-11-29/palette/PAGE-MAP.json'
if args.test_baseline:
 palette=base;pm=[dict(baselineFolio=f,componentIndex=f-1,kind='guide')for f in range(8,96)]
else:
 pm=json.loads(mapfile.read_text());pm=pm['pages']if isinstance(pm,dict)else pm
 assert len(pm)==129
byold={r['baselineFolio']:r for r in pm}
order=json.loads((D/'GUIDE-ORDER.json').read_text())
override=O/'Oriental-Leaves-Rotation-Note.pdf'
if not args.test_baseline:
 assert override.exists(),'Root Oriental Leaves note component required'
 assert sha(override)=='cc7c3a8aae829eb21510f07e265cbf02bba0b5304b6c7b771885aa7f544dd5a7'
 assert sha(palette)=='cdbea9fa1d939c7c8d9ae9482558481475248be8d9efcb6b3240f9d1b5bc6b4f'
inputs={str(p):sha(p)for p in [base,palette]+([]if args.test_baseline else[override])}
reader=PdfReader(palette);original=PdfReader(base);docs={str(palette):pdfplumber.open(palette),str(base):pdfplumber.open(base)}
spec=importlib.util.spec_from_file_location('native',R/'scripts/interior-six-fixes.py');n=importlib.util.module_from_spec(spec);spec.loader.exec_module(n)
old=R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22';records=json.loads((old/'TEXT-MAP.json').read_text());fonts=PdfReader(old/'before-reading.pdf')
tree=ast.parse((R/'docs/publication/aphid-advice-2026-11-27/approved/build-guides.py').read_text())
helper=ast.Module(body=[f for f in tree.body if isinstance(f,ast.FunctionDef)and f.name in ['find_chars','delete_glyphs']],type_ignores=[])
code=ast.unparse(helper).replace(' and abs(fs - size) < 0.01','')
normal=lambda s:re.sub(r'\s+','',s)
tree=ast.parse((R/'docs/publication/troubles-header-navigation-trial-2026-11-26/approved/build.py').read_text())
exec(compile(ast.Module(body=[f for f in tree.body if isinstance(f,ast.FunctionDef)and f.name=='mult'],type_ignores=[]),'native-matrix','exec'))
exec(compile(code,'native-glyph-removal','exec'))
if not args.test_baseline:override_reader=PdfReader(override);override_doc=pdfplumber.open(override)
writer=PdfWriter();paint=n.Painter(fonts,writer,records);changes=[];provenance=[];checks=[]
def sig(c):return(c['text'],round(c['x0'],3),round(c['top'],3),round(c['size'],3),c['fontname'],tuple(c['non_stroking_color'])if isinstance(c['non_stroking_color'],(list,tuple))else c['non_stroking_color'])
def patch(page,cs,before,after,ref,folio,kind,right_align=False):
 targets=find_chars(cs,before);delete_glyphs(page,targets);size=targets[0]['size'];x=targets[0]['x0'];baseline=H-targets[0]['matrix'][5]
 if right_align:
  _,_,width=paint.choose(ref,after);x=max(c['x1']for c in targets)-sum(width[c]*size/1000 for c in after)
 paint.text(after,ref,size,x,baseline,colour=targets[0]['non_stroking_color'])
 overlay=PageObject.create_blank_page(width=W,height=H);paint.finish(overlay);page.merge_page(overlay)
 changes.append(dict(folio=folio,kind=kind,before=before,after=after,x=x,baseline=baseline,size=size,rightAligned=right_align))
 return targets
for group in order:
 for oldfolio,newfolio in zip(group['oldFolios'],group['newFolios']):
  source_index=byold[oldfolio]['componentIndex'];src=reader.pages[source_index];cs=docs[str(palette)].pages[source_index].chars
  source_path=palette
  if oldfolio==68 and not args.test_baseline:src=override_reader.pages[0];cs=override_doc.pages[0].chars;source_path=override;source_index=0
  page=writer.add_page(src);page.pop('/Annots',None);removed=[]
  if oldfolio!=newfolio:
   feet=[c for c in cs if c['top']>645 and c['x0']>450 and abs(c['size']-7.0425)<.02]
   removed=patch(page,feet,str(oldfolio),str(newfolio),13711,newfolio,'guide folio',True)
  assert oldfolio%2==newfolio%2
  provenance.append(dict(newFolio=newfolio,baselineFolio=oldfolio,path=str(source_path.relative_to(R)),sourcePage=source_index+1,componentIndex=len(provenance),guideKey=group['key'],subsection=group['subsection'],dx=0))
  removed_ids={id(c)for c in removed};checks.append(dict(folio=newfolio,sourceIndex=source_index,kept=[sig(c)for c in cs if id(c)not in removed_ids]))
  if len(provenance)%22==0:print('Prepared',len(provenance),'guide pages',flush=True)
# Only the two printed vegetable-guide references move on the last greenhouse page.
cs=docs[str(base)].pages[163].chars;page=writer.add_page(original.pages[163]);page.pop('/Annots',None);removed=[]
ref=next(i for i,r in enumerate(records)if r['folio']==169 and '62–63'in r['text'] and '68–69'in r['text'])
for before,after in [('62–63','56–57'),('68–69','60–61')]:removed+=patch(page,[c for c in cs if c['top']<645],before,after,ref,164,'greenhouse guide cross-reference')
removed_ids={id(c)for c in removed};checks.append(dict(folio=164,sourceIndex=163,kept=[sig(c)for c in cs if id(c)not in removed_ids]))
provenance.append(dict(newFolio=164,baselineFolio=164,path=str(base.relative_to(R)),sourcePage=164,componentIndex=len(provenance),dx=0))
prefix='TEST-'if args.test_baseline else''
target=O/(prefix+'Native-Reordered-Body-Components.pdf');writer.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);writer.write(target)
with pdfplumber.open(target)as final:
 for i,check in enumerate(checks):
  actual=Counter(sig(c)for c in final.pages[i].chars);expected=Counter(tuple(c)for c in check.pop('kept'))
  assert not(expected-actual),(check['folio'],'retained native glyph changed',list((expected-actual).items())[:4])
  check.update(retainedNativeGlyphs=sum(expected.values()),allRetainedGlyphsUnchanged=True)
  feet=[c for c in final.pages[i].chars if c['top']>645 and c['x0']>450 and abs(c['size']-7.0425)<.02]
  assert ''.join(c['text']for c in feet)==str(check['folio']),(check['folio'],'footer',feet)
for p,digest in inputs.items():assert sha(Path(p))==digest
save(D/(prefix+'BODY-PAGE-MAP.json'),provenance);save(D/(prefix+'BODY-CHANGES.json'),changes)
save(D/(prefix+'BODY-CHECKS.json'),dict(output=str(target.relative_to(R)),sha256=sha(target),pages=len(provenance),nativeBodyReflowed=False,artworkRegenerated=False,guidesRetainParity=True,checks=checks,sourceHashes=inputs))
print('Verified',len(provenance),'native pages;',len(changes),'bounded footer/reference changes.',flush=True)
