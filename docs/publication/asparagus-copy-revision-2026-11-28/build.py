"""Two author-specified Asparagus edits, preserving the current native page."""
from pathlib import Path
from collections import Counter
import ast,copy,json,hashlib,importlib.util,re,logging
import pdfplumber,pypdfium2 as pdfium
from PIL import Image
from pypdf import PdfReader,PdfWriter,PageObject
from pypdf.generic import FloatObject,ArrayObject,ByteStringObject
logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent;R=D.parents[2];H=240*72/25.4;W=185*72/25.4
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('native',R/'scripts/interior-six-fixes.py');n=importlib.util.module_from_spec(spec);spec.loader.exec_module(n)
old=R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22';records=json.loads((old/'TEXT-MAP.json').read_text());fonts=PdfReader(old/'before-reading.pdf')
for file,names in [(R/'docs/publication/aphid-advice-2026-11-27/build-troubles.py',['mult']),(R/'docs/publication/aphid-advice-2026-11-27/build-guides.py',['delete_glyphs','find_chars','sig'])]:
 tree=ast.parse(file.read_text());exec(compile(ast.Module(body=[f for f in tree.body if isinstance(f,ast.FunctionDef)and f.name in names],type_ignores=[]),str(file),'exec'))
normal=lambda t:re.sub(r'\s+','',t)
recipe={'date':'2026-11-28','crop':'asparagus','authorisation':'John supplied exact replacement header and care paragraph, and explicitly requested matching updates in hackriculture-data.','title':{'before':'Clear perennial weeds before planting.','after':'Clear perennial weeds first.'},'care':{}}
for unit,measure in [('imperial','1–2 in.'),('metric','2.5–5 cm')]:
 recipe['care'][unit]={'before':f'Each year, mulch established beds with {measure} of compost or well-rotted manure. Tidy and lightly feed with compost before spears appear.','after':f'Each year, pull soil onto established beds to build and keep a low mound or ridge above the plants, and add {measure} of compost or well-rotted manure.'}
(D/'COPY.json').write_text(json.dumps(recipe,indent=2,ensure_ascii=False)+'\n')
refs={}
for kind,needle in [('title','Clear perennial weeds before'),('care','Each year, mulch'),('note','A light-excluding mulch for a whole')]:
 matches=[i for i,r in enumerate(records)if r['folio']==13 and needle in r['text']];assert len(matches)==1,(kind,matches);refs[kind]=matches[0]
checks=[]
# The active book and requested literal wording use Traditional measurements.
for unit in ['imperial']:
 source=R/('output/pdf/current/Vegetable-Guru-Interior.pdf'if unit=='imperial'else'output/pdf/reader-edit-pass/guides/asparagus-metric-clean.pdf')
 if unit=='imperial':assert sha(source)=='99f0f0e9e2416d24fc1208089f6f044314e7929e0fadf640be0a248e9bc1f7d8'
 reader=PdfReader(source);writer=PdfWriter();paint=n.Painter(fonts,writer,records)
 indices=[11,12]if unit=='imperial'else[0,1]
 with pdfplumber.open(source)as doc:
  p=doc.pages[indices[1]];cs=p.chars
  title=find_chars(cs,recipe['title']['before']);care=find_chars(cs,recipe['care'][unit]['before']);note=find_chars(cs,'A light-excluding mulch for a whole season is worthwhile on badly infested ground.')
  groups={'title':title,'care':care,'note':note};positions={}
  for kind,chars in groups.items():
   positions[kind]={'x':min(c['x0']for c in chars),'baselines':sorted({round(H-c['matrix'][5],5)for c in chars}),'size':chars[0]['size'],'colour':chars[0]['non_stroking_color']}
  def width(t,kind):
   ref=refs[kind];size=positions[kind]['size'];s=n.u.font_signature(n.font_at(fonts,records[ref]));return sum(paint.choose(ref,ch)[2].get(ch,500)*size/1000 for ch in t)+sum(paint.kerns.get((s,a+b),0)*size/1000 for a,b in zip(t,t[1:]))
  # Keep the current column width; the numbering glyph and adjacent content stay put.
  right=max(c['x1']for c in cs if c['x0']>positions['care']['x']-1 and 175<c['top']<450)
  right=min(right+1,501.7265625 if unit=='imperial'else W-10*72/25.4)
  words=recipe['care'][unit]['after'].split();lines=[]
  while words:
   take=[]
   while words and width(' '.join(take+[words[0]]),'care')<=right-positions['care']['x']+.02:take.append(words.pop(0))
   assert take;lines.append(' '.join(take))
  assert len(lines)<=len(positions['care']['baselines']),(unit,'Care needs more room',lines,positions)
  assert width(recipe['title']['after'],'title')<143,(unit,'Title must fit one line')
  for j in indices:writer.add_page(reader.pages[j]).pop('/Annots',None)
  page=writer.pages[1];delete_glyphs(page,title+care+note)
  for kind,text in [('title',recipe['title']['after'])]:
   q=positions[kind];paint.text(text,refs[kind],q['size'],q['x'],q['baselines'][0],colour=q['colour'])
  q=positions['care']
  for j,line in enumerate(lines):paint.text(line,refs['care'],q['size'],q['x'],q['baselines'][j],colour=q['colour'])
  # Reuse every note glyph at exactly the same x, moved up by the removed title line.
  lift=positions['title']['baselines'][1]-positions['title']['baselines'][0]
  for c in note:paint.text(c['text'],refs['note'],c['size'],c['x0'],H-c['matrix'][5]-lift,colour=c['non_stroking_color'])
  overlay=PageObject.create_blank_page(width=W,height=H);paint.finish(overlay);page.merge_page(overlay)
  changed_ids={id(c)for c in title+care+note};kept=Counter(sig(c)for c in cs if id(c)not in changed_ids)
  writer.page_layout='/TwoPageLeft';writer.add_metadata({'/Title':'The Vegetable Guru – Asparagus wording revision','/Author':'John Lennon','/Subject':'Author-requested header and annual mound/ridge care text; all other content preserved.'})
  if unit=='imperial':
   writer.set_page_label(0,1,style='/D',start=12);target=R/'output/pdf/asparagus-copy-revision-2026-11-28/Vegetable-Guru-Asparagus-Review.pdf'
  else:target=D/'asparagus-metric-check.pdf'
  target.parent.mkdir(parents=True,exist_ok=True);writer.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);writer.write(target)
  with pdfplumber.open(target)as after:
   actual=Counter(sig(c)for c in after.pages[1].chars);assert not(kept-actual),(unit,'Other text changed',kept-actual)
   assert Counter(sig(c)for c in doc.pages[indices[0]].chars)==Counter(sig(c)for c in after.pages[0].chars)
   content=normal(''.join(c['text']for c in after.pages[1].chars))
   assert normal(recipe['title']['after'])in content and normal(recipe['care'][unit]['after'])in content
   assert normal(recipe['title']['before'])not in content and normal(recipe['care'][unit]['before'])not in content
  record={'unit':unit,'source':str(source.relative_to(R)),'sourceSha256':sha(source),'output':str(target.relative_to(R)),'sha256':sha(target),'pages':2,'newCareLines':lines,'nativeCareSize':positions['care']['size'],'oldCareLines':len(positions['care']['baselines']),'titleLines':1,'noteMovedUpPt':lift,'unaffectedNativeGlyphsPreserved':sum(kept.values()),'firstPageTextUnchanged':True,'artworkUnchanged':True,'noOtherReflow':True}
  checks.append(record)
  pdf=pdfium.PdfDocument(str(target));pics=[pg.render(scale=1.65).to_pil().convert('RGB')for pg in pdf]
  spread=Image.new('RGB',(pics[0].width+pics[1].width,pics[0].height),'white');spread.paste(pics[0],(0,0));spread.paste(pics[1],(pics[0].width,0));spread.save(D/f'{unit}-spread.png');pics[1].save(D/f'{unit}-page.png')
  print(unit,lines,'checked',flush=True)
(D/'CHECKS.json').write_text(json.dumps({'date':'2026-11-28','copySha256':sha(D/'COPY.json'),'units':checks,'officialInteriorChanged':False},indent=2)+'\n')
