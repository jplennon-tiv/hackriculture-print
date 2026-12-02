"""Native, source-bound integration components; official and frozen PDFs stay unchanged."""
from pathlib import Path
from collections import Counter
import ast,copy,hashlib,importlib.util,io,json,logging,re
import pdfplumber
from pypdf import PdfReader,PdfWriter,PageObject,Transformation
from pypdf.generic import NameObject,FloatObject,ArrayObject,ByteStringObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent;R=D.parents[2];O=R/'output/pdf/interior-refresh-2026-11-29';O.mkdir(parents=True,exist_ok=True)
MM=72/25.4;W=185*MM;H=240*MM
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
base=R/'output/pdf/current/Vegetable-Guru-Interior.pdf';basehash='99f0f0e9e2416d24fc1208089f6f044314e7929e0fadf640be0a248e9bc1f7d8';assert sha(base)==basehash
ledger=[];readers={};docs={}
def source(path,expected=None,approval=None,status='approved'):
 p=R/path;digest=sha(p)
 if expected:assert digest==expected,(path,'source changed')
 if str(path)not in readers:
  readers[str(path)]=PdfReader(p);docs[str(path)]=pdfplumber.open(p)
  ledger.append(dict(path=str(path),sha256=digest,approval=approval,status=status,pages=len(readers[str(path)].pages)))
 return str(path)
baseline=source(str(base.relative_to(R)),basehash,'docs/publication/current-edition/EDITION.json')
sources={f:dict(path=baseline,index=f-1,oldFolio=f,newFolio=f)for f in range(1,175)}
aphidfile='docs/publication/aphid-advice-2026-11-27/APPROVAL.json';a=json.loads((R/aphidfile).read_text())
aphid=source('docs/publication/aphid-advice-2026-11-27/approved/Vegetable-Guru-Aphid-Advice-Review.pdf',a['pdf_sha256'],aphidfile)
for i,f in enumerate(a['folios'][:16]):sources[f].update(path=aphid,index=i)
for name,folios in [('asparagus',[12,13]),('brussels-sprouts',[29]),('celeriac',[38]),('mushroom',[64]),('parsnip',[70]),('sweet-corn-animals',[89])]:
 suffix='copy-revision'if name!='sweet-corn-animals'else'revision';ap=f'docs/publication/{name}-{suffix}-2026-11-28/APPROVAL.json';a=json.loads((R/ap).read_text());assert a['status']=='approved'
 path=source(a['pdf'],a['pdfSha256'],ap)
 for i,f in enumerate(folios):sources[f].update(path=path,index=i)
ap='docs/publication/troubles-combined-review-2026-11-28/APPROVAL.json';a=json.loads((R/ap).read_text())
troubles=source(a['pdf'],a['pdfSha256'],ap)
organic_ap='docs/publication/topic-pages/organic-pest-control/APPROVAL.json';a=json.loads((R/organic_ap).read_text());organic=source(a['proofs'][0]['path'],a['proofs'][0]['sha256'],organic_ap)
appendix=source('output/pdf/appendix-guide-key/Vegetable-Guru-Appendix-Calendar-and-Colours.pdf','d7135c197e8a96e17a9253cfa169cc82aff1f01744c3d04676487f3125bab7cf',None,'draft appendix awaiting author review')
entries=json.loads((R/'docs/publication/troubles-combined-review-2026-11-28/approved/ENTRY-MAP.json').read_text())
groups=json.loads((R/'docs/publication/troubles-combined-review-2026-11-28/approved/SOURCE-MAP.json').read_text())['groups']
spec=importlib.util.spec_from_file_location('native',R/'scripts/interior-six-fixes.py');n=importlib.util.module_from_spec(spec);spec.loader.exec_module(n)
old=R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22';records=json.loads((old/'TEXT-MAP.json').read_text());fonts=PdfReader(old/'before-reading.pdf')
tree=ast.parse((R/'docs/publication/aphid-advice-2026-11-27/approved/build-guides.py').read_text())
helper=ast.Module(body=[f for f in tree.body if isinstance(f,ast.FunctionDef)and f.name in ['find_chars','delete_glyphs']],type_ignores=[])
# Current CMYK sources have flattened transforms. Matching the absolute glyph
# origin is reliable for both these and the original scaled ReportLab sources.
code=ast.unparse(helper).replace(' and abs(fs - size) < 0.01','')
normal=lambda s:re.sub(r'\s+','',s)
tree=ast.parse((R/'docs/publication/troubles-header-navigation-trial-2026-11-26/approved/build.py').read_text());exec(compile(ast.Module(body=[f for f in tree.body if isinstance(f,ast.FunctionDef)and f.name=='mult'],type_ignores=[]),'native-matrix','exec'))
exec(compile(code,'native-glyph-removal','exec'))
writer=PdfWriter();paint=n.Painter(fonts,writer,records);changes=[];provenance=[]
fontdir=R/'docs/publication/artwork-proposals/2026-11-24-section-opener-layered-masters-01/Fonts-Source'
pdfmetrics.registerFont(TTFont('Folio',str(fontdir/'Folio.ttf')))
def layer(draw):
 buf=io.BytesIO();c=canvas.Canvas(buf,pagesize=(W,H));draw(c);c.save();return PdfReader(buf).pages[0]
def patch(page,cs,before,after,ref,folio,kind):
 targets=find_chars(cs,before);delete_glyphs(page,targets);size=targets[0]['size'];x=targets[0]['x0'];baseline=H-targets[0]['matrix'][5]
 paint.text(after,ref,size,x,baseline,colour=targets[0]['non_stroking_color'])
 overlay=PageObject.create_blank_page(width=W,height=H);paint.finish(overlay);page.merge_page(overlay)
 changes.append(dict(folio=folio,kind=kind,before=before,after=after,x=x,baseline=baseline,size=size))
 return targets
def new_trouble_range(match):
 nums=[int(x)for x in re.findall(r'\d+',match)];start=nums[0];end=nums[-1]
 vals=sorted({e['folio']for e in entries if start<=e['originalFolio']<=end})
 if not vals:
  group=next(g for g in groups if start in g['oldFolios']);vals=group['newFolios']
 return str(vals[0])if vals[0]==vals[-1]else f'{vals[0]}–{vals[-1]}'
def tech_folio(f):return f-6 if f<=166 else f-5
def guide_patches(page,cs,folio):
 footer=[c for c in cs if c['top']>640];text=''.join(c['text']for c in footer);removed=[]
 for label,fun in [('Vegetable Troubles',new_trouble_range),('Growing Techniques',lambda t:re.sub(r'\d+',lambda m:str(tech_folio(int(m[0]))),t))]:
  mt=re.search(label+r'\s+([\d–·\s]+)',text)
  if not mt:continue
  # Folio is the final independent run; only select numeric words in the
  # established reference band, not the right-hand page-number column.
  band=[c for c in footer if 132<c['x0']<475]
  bt=''.join(c['text']for c in band);m=re.search(label+r'\s+([\d–·\s]+)',bt)
  assert m,(folio,label,bt)
  segment=m[1].strip()
  for oldref in re.findall(r'\d+(?:–\d+)?',segment):
   newref=fun(oldref)
   if newref==oldref:continue
   # Restrict by this labelled span to avoid repeated identical numbers.
   allchars=find_chars(band,label+' '+segment);targets=find_chars(allchars,oldref)
   removed+=patch(page,targets,oldref,newref,1150,folio,label)
 return removed
def sig(c,dx=0):return(c['text'],round(c['x0']+dx,3),round(c['top'],3),round(c['size'],3))
checks=[]
for oldfolio in list(range(8,96))+list(range(146,170)):
 row=sources[oldfolio];newfolio=oldfolio if oldfolio<98 else tech_folio(oldfolio);row['newFolio']=newfolio
 src=readers[row['path']].pages[row['index']];before=docs[row['path']].pages[row['index']];cs=before.chars
 page=writer.add_page(src);page.pop('/Annots',None);removed=[];dx=0
 if oldfolio<98:removed+=guide_patches(page,cs,newfolio)
 else:
  feet=[c for c in cs if c['top']>645 and c['x0']>450];removed+=patch(page,feet,str(oldfolio),str(newfolio),13711,newfolio,'folio')
  if oldfolio==147:
   targets=find_chars([c for c in cs if c['top']<645],'148–149')
   refs=[i for i,r in enumerate(records)if r['folio']==147 and '148–149'in r['text']]
   assert refs;removed+=patch(page,targets,'148–149','142–143',refs[0],newfolio,'body cross-reference')
  if oldfolio>=167:
   dx=(-1 if newfolio%2==0 else 1)*25.51171875
   # Extend the source's uniform CMYK paper behind the translated native body.
   im=next(i.image for i in src.images if i.image.width>1000 and i.image.height>1000)
   assert im.mode=='CMYK';paper=tuple(v/255 for v in im.getpixel((5,im.height-10)))
   background=layer(lambda c:(c.setFillColorCMYK(*paper),c.rect(0,0,W,H,fill=1,stroke=0)))
   page.add_transformation(Transformation().translate(dx,0));page.merge_page(background,over=False)
 row.update(componentIndex=len(provenance),dx=dx);provenance.append(copy.deepcopy(row))
 targets={id(c)for c in removed};checks.append(dict(folio=newfolio,source=row['path'],sourceIndex=row['index'],dx=dx,kept=[sig(c,dx)for c in cs if id(c)not in targets]))
 if len(provenance)%20==0:print('Prepared',len(provenance),'native pages',flush=True)
for path,folio in [(organic,161),(appendix,165)]:
 src=readers[path].pages[0];before=docs[path].pages[0];page=writer.add_page(src);page.pop('/Annots',None)
 targets=find_chars(before.chars,'TRIAL');delete_glyphs(page,targets)
 # Use the same full Folio/Nunito Bold font as the source; only the footer changes.
 size=targets[0]['size'];right=max(c['x1']for c in targets);y=targets[0]['matrix'][5];colour=targets[0]['non_stroking_color']
 def draw(c):
  c.setFont('Folio',size)
  (c.setFillColorRGB if len(colour)==3 else c.setFillColorCMYK)(*colour)
  c.drawRightString(right,y,str(folio))
 page.merge_page(layer(draw));provenance.append(dict(path=path,index=0,oldFolio=None,newFolio=folio,componentIndex=len(provenance),dx=0))
 removed={id(c)for c in targets};checks.append(dict(folio=folio,source=path,sourceIndex=0,dx=0,kept=[sig(c)for c in before.chars if id(c)not in removed]))
 changes.append(dict(folio=folio,kind='trial footer',before='TRIAL',after=str(folio),size=size))
target=O/'Native-Updated-Body-Components.pdf';writer.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);writer.write(target)
with pdfplumber.open(target)as final:
 for i,check in enumerate(checks):
  actual=Counter(sig(c)for c in final.pages[i].chars);expected=Counter(tuple(c)for c in check.pop('kept'))
  assert not(expected-actual),(check['folio'],'retained glyph moved',list((expected-actual).items())[:4])
  check['retainedNativeGlyphs']=sum(expected.values());check['allRetainedGlyphsUnchanged']=True
  if check['dx'] or check['folio']in [161,165]:assert all(c['x0']>=21 and c['x1']<=503 for c in final.pages[i].chars),(check['folio'],'margin overflow')
  if check['folio']>=140:
   footer=''.join(c['text']for c in final.pages[i].chars if c['top']>645)
   assert str(check['folio'])in footer and 'TRIAL'not in footer,(check['folio'],footer)
save(D/'SOURCE-LEDGER.json',ledger);save(D/'BODY-PAGE-MAP.json',provenance);save(D/'BODY-CHANGES.json',changes)
save(D/'BODY-CHECKS.json',dict(output=str(target.relative_to(R)),sha256=sha(target),pages=len(provenance),nativeBodyReflowed=False,artworkRegenerated=False,checks=checks))
for s in ledger:assert sha(R/s['path'])==s['sha256']
print('Verified',len(provenance),'native pages;',len(changes),'bounded reference/footer updates.',flush=True)
