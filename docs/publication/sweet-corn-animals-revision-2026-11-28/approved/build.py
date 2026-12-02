"""Author's Sweet Corn animals table revision, preserving native type and layout."""
from pathlib import Path
from collections import Counter
import ast,json,hashlib,importlib.util,re,logging,unicodedata
import pdfplumber,pypdfium2 as pdfium,numpy as np
from PIL import Image
from pypdf import PdfReader,PdfWriter,PageObject,Transformation
from pypdf.generic import FloatObject,ArrayObject,ByteStringObject,NameObject,DecodedStreamObject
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
clones=[]
helper=R/'docs/publication/brassica-five-page-layout-2026-11-28/build.py'
tree=ast.parse(helper.read_text());exec(compile(ast.Module(body=[f for f in tree.body if isinstance(f,ast.FunctionDef)and f.name=='region'],type_ignores=[]),str(helper),'exec'))
recipe=json.loads((D/'COPY.json').read_text())
source=R/'output/pdf/current/Vegetable-Guru-Interior.pdf';assert sha(source)=='99f0f0e9e2416d24fc1208089f6f044314e7929e0fadf640be0a248e9bc1f7d8'
reader=PdfReader(source);writer=PdfWriter();paint=n.Painter(fonts,writer,records)
with pdfplumber.open(source) as doc:
 cs=doc.pages[88].chars;label=find_chars(cs,recipe['label_before']);signs=find_chars(cs,recipe['before']['signs']);control=find_chars(cs,recipe['before']['control'])
 refs=[next(i for i,v in enumerate(records)if v['folio']==89 and v['text'].startswith(prefix))for prefix in ['Badgers','Plants flattened']]
 size=signs[0]['size'];right=min(c['x0']for c in control)-9;x=min(c['x0']for c in signs);ref=refs[1];fontsig=n.u.font_signature(n.font_at(fonts,records[ref]))
 def width(t):return sum(paint.choose(ref,ch)[2].get(ch,500)*size/1000 for ch in t)+sum(paint.kerns.get((fontsig,a+b),0)*size/1000 for a,b in zip(t,t[1:]))
 words=recipe['after']['signs'].split();lines=[]
 while words:
  take=[]
  while words and width(' '.join(take+[words[0]]))<=right-x+.02:take.append(words.pop(0))
  assert take;lines.append(' '.join(take))
 assert len(lines)==3,lines
 # Add one native 10.5 pt line to the row. Share the extra height between
 # the gap above the table and the gaps around Final tips; retain all type sizes.
 top_shift=-4.5;row_extra=10.5;lower_shift=top_shift+row_extra;tips_shift=3.0
 temp=PdfWriter();src=temp.add_page(reader.pages[88]);clones.append(temp);delete_glyphs(src,label+signs)
 page=PageObject.create_blank_page(width=W,height=H);bg=DecodedStreamObject();bg.set_data(f'q 0 {7/255} {29/255} 0 k 0 0 {W} {H} re f Q'.encode());page[NameObject('/Contents')]=bg
 page.merge_page(region(src,(0,0,W,400)))
 page.merge_transformed_page(region(src,(0,400,W,552)),Transformation().translate(0,-top_shift))
 # Extend the existing solid row fill using its native colour and width.
 fill=PageObject.create_blank_page(width=W,height=H);st=DecodedStreamObject();st.set_data(f'q {6/255} {21/255} {31/255} 0 k 48.1875 {H-(552+lower_shift)} {501.7265625-48.1875} {row_extra+.1} re f Q'.encode());fill[NameObject('/Contents')]=st;page.merge_page(fill)
 page.merge_transformed_page(region(src,(0,552,W,594)),Transformation().translate(0,-lower_shift))
 page.merge_transformed_page(region(src,(0,596,W,642)),Transformation().translate(0,-tips_shift))
 page.merge_page(region(src,(0,647,W,H)))
 baseline=min(H-c['matrix'][5]for c in signs)+top_shift
 for i,line in enumerate(lines):paint.text(line,refs[1],size,x,baseline+i*10.5,colour=signs[0]['non_stroking_color'])
 paint.text(recipe['label_after'],refs[0],label[0]['size'],min(c['x0']for c in label),min(H-c['matrix'][5]for c in label)+top_shift,colour=label[0]['non_stroking_color'])
 overlay=PageObject.create_blank_page(width=W,height=H);paint.finish(overlay);page.merge_page(overlay);writer.add_page(page);writer.set_page_label(0,0,style='/D',start=89)
 writer.add_metadata({'/Title':'The Vegetable Guru – Sweet Corn revision','/Author':'John Lennon','/Subject':'Folio 89: Animals label and expanded identification. Existing control and type sizes preserved.'})
 target=R/'output/pdf/sweet-corn-animals-revision-2026-11-28/Vegetable-Guru-Sweet-Corn-Review.pdf';target.parent.mkdir(parents=True,exist_ok=True);writer.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);writer.write(target)
 removed={id(c)for c in label+signs}
 def shift(c):return top_shift if 400<=c['top']<552 else lower_shift if 552<=c['top']<594 else tips_shift if 596<=c['top']<642 else 0
 def signature(c,dy=0):return(c['text'],round(c['x0'],2),round(c['top']+dy,2),round(c['size'],3),str(c['non_stroking_color']))
 kept=Counter(signature(c,shift(c))for c in cs if id(c)not in removed)
 with pdfplumber.open(target)as pdf:
  after=pdf.pages[0].chars;actual=Counter(signature(c)for c in after);assert not(kept-actual),('Other text changed',list((kept-actual).items())[:8]);text=normal(''.join(c['text']for c in after));assert normal(recipe['after']['signs'])in text;assert normal(recipe['before']['control'])in text
beforepdf=pdfium.PdfDocument(str(source));afterpdf=pdfium.PdfDocument(str(target));scale=2
original=np.asarray(beforepdf[88].render(scale=scale).to_pil().convert('RGB'));updated=np.asarray(afterpdf[0].render(scale=scale).to_pil().convert('RGB'));mask=np.zeros(original.shape[:2],dtype=bool);mask[int(395*scale):int(646*scale),:]=True
outside=int(np.count_nonzero(np.any(original!=updated,axis=2)&~mask));assert outside==0,outside
afterpdf[0].render(scale=1.7).to_pil().save(D/'revised-page.png');left=beforepdf[87].render(scale=1.4).to_pil();rightim=afterpdf[0].render(scale=1.4).to_pil();spread=Image.new('RGB',(left.width+rightim.width,max(left.height,rightim.height)),'white');spread.paste(left,(0,0));spread.paste(rightim,(left.width,0));spread.save(D/'spread-check.png')
report={'date':'2026-11-28','folio':89,'pages':1,'source':str(source.relative_to(R)),'sourceSha256':sha(source),'pdf':str(target.relative_to(R)),'sha256':sha(target),'copySha256':sha(D/'COPY.json'),'fontSize':size,'lines':lines,'oldLines':2,'newLines':3,'tableUpperShiftPt':top_shift,'lowerRowsShiftPt':lower_shift,'finalTipsShiftPt':tips_shift,'changedPixelsOutsideAdjustedRegion':outside,'otherNativeTextPreserved':True,'controlUnchanged':True,'fullInteriorChanged':False}
(D/'CHECKS.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
