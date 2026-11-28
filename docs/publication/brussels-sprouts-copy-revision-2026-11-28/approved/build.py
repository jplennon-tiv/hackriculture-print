"""Author's Brussels Sprouts wording addition, at unchanged native type size."""
from pathlib import Path
from collections import Counter
import ast,json,hashlib,importlib.util,re,logging,unicodedata
import pdfplumber,pypdfium2 as pdfium,numpy as np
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
normal=lambda t:re.sub(r'\s+','',unicodedata.normalize('NFKC',t))
def find_chars(cs,text):
 norm='';indices=[]
 for i,c in enumerate(cs):
  for ch in unicodedata.normalize('NFKC',c['text']):
   if not ch.isspace():norm+=ch;indices.append(i)
 target=normal(text);at=norm.find(target)
 assert at>=0 and norm.find(target,at+1)<0,('Text absent or ambiguous',text)
 return cs[indices[at]:indices[at+len(target)-1]+1]
recipe={'date':'2026-11-28','crop':'brussels_sprouts','folio':29,'before':'After button cropping, use tender shoots and leafy tops. Chop finished stems for compost by late spring.','after':'After button cropping, use tender shoots and leafy tops as a cabbage substitute. Chop finished stems for compost by late spring.','authorisation':'John requested this exact addition to the page and matching hackriculture-data, and asked to see the revised page.'}
(D/'COPY.json').write_text(json.dumps(recipe,indent=2)+'\n')
source=R/'output/pdf/current/Vegetable-Guru-Interior.pdf';assert sha(source)=='99f0f0e9e2416d24fc1208089f6f044314e7929e0fadf640be0a248e9bc1f7d8'
reader=PdfReader(source);writer=PdfWriter();paint=n.Painter(fonts,writer,records)
ref=next(i for i,r in enumerate(records)if r['folio']==29 and r['text'].startswith('After button cropping'))
with pdfplumber.open(source)as doc:
 p=doc.pages[28];cs=p.chars;targets=find_chars(cs,recipe['before']);size=targets[0]['size'];colour=targets[0]['non_stroking_color'];x=min(c['x0']for c in targets);baselines=sorted({round(H-c['matrix'][5],5)for c in targets});fontsig=n.u.font_signature(n.font_at(fonts,records[ref]))
 def width(t):return sum(paint.choose(ref,c)[2].get(c,500)*size/1000 for c in t)+sum(paint.kerns.get((fontsig,a+b),0)*size/1000 for a,b in zip(t,t[1:]))
 words=recipe['after'].split();lines=[]
 while words:
  take=[]
  while words and width(' '.join(take+[words[0]]))<=501.7265625-x+.02:take.append(words.pop(0))
  assert take;lines.append(' '.join(take))
 leading=11.25;last=baselines[0]+(len(lines)-1)*leading;limit=min(c['top']for c in cs if c['top']>max(c['bottom']for c in targets)+4 and c['size']>12)
 assert last+2.25<limit-6,(lines,last,limit)
 page=writer.add_page(reader.pages[28]);page.pop('/Annots',None);delete_glyphs(page,targets)
 for i,line in enumerate(lines):paint.text(line,ref,size,x,baselines[0]+i*leading,colour=colour)
 overlay=PageObject.create_blank_page(width=W,height=H);paint.finish(overlay);page.merge_page(overlay)
 writer.set_page_label(0,0,style='/D',start=29);writer.add_metadata({'/Title':'The Vegetable Guru – Brussels Sprouts revision','/Author':'John Lennon','/Subject':'Folio 29: tender shoots and leafy tops as a cabbage substitute. All other text, artwork and layout preserved.'})
 target=R/'output/pdf/brussels-sprouts-copy-revision-2026-11-28/Vegetable-Guru-Brussels-Sprouts-Review.pdf';target.parent.mkdir(parents=True,exist_ok=True);writer.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);writer.write(target)
 excluded={id(c)for c in targets};kept=Counter(sig(c)for c in cs if id(c)not in excluded)
 with pdfplumber.open(target)as check:
  actual=Counter(sig(c)for c in check.pages[0].chars);assert not(kept-actual),'Other text changed';s=normal(''.join(c['text']for c in check.pages[0].chars));assert normal(recipe['after'])in s;assert normal(recipe['before'])not in s
beforepdf=pdfium.PdfDocument(str(source));afterpdf=pdfium.PdfDocument(str(target));scale=2
original=np.asarray(beforepdf[28].render(scale=scale).to_pil().convert('RGB'));updated=np.asarray(afterpdf[0].render(scale=scale).to_pil().convert('RGB'));mask=np.zeros(original.shape[:2],dtype=bool)
rect=[x-1,min(c['top']for c in targets)-1,503,max(last+3,max(c['bottom']for c in targets))+1];l,t,r,b=rect;mask[int(t*scale):int(b*scale)+2,int(l*scale):int(r*scale)+2]=True
outside=int(np.count_nonzero(np.any(original!=updated,axis=2)&~mask));assert outside==0
pageimg=afterpdf[0].render(scale=1.7).to_pil().convert('RGB');pageimg.save(D/'revised-page.png');left=beforepdf[27].render(scale=1.4).to_pil().convert('RGB');right=afterpdf[0].render(scale=1.4).to_pil().convert('RGB');spread=Image.new('RGB',(left.width+right.width,max(left.height,right.height)),'white');spread.paste(left,(0,0));spread.paste(right,(left.width,0));spread.save(D/'spread-check.png')
report={'date':'2026-11-28','source':str(source.relative_to(R)),'sourceSha256':sha(source),'pdf':str(target.relative_to(R)),'sha256':sha(target),'copySha256':sha(D/'COPY.json'),'folio':29,'pages':1,'before':recipe['before'],'after':recipe['after'],'lines':lines,'oldLineCount':len(baselines),'newLineCount':len(lines),'fontSize':size,'nextContentClearancePt':limit-last-2.25,'unaffectedNativeGlyphsPreserved':sum(kept.values()),'changedPixelsOutsideParagraph':outside,'artworkUnchanged':True,'otherCopyUnchanged':True,'fullInteriorChanged':False}
(D/'CHECKS.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:report[k]for k in ['lines','fontSize','nextContentClearancePt','changedPixelsOutsideParagraph']},indent=2))
