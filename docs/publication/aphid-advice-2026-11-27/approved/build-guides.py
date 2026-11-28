"""Replace only the sixteen visible aphid control cells in current crop guides."""
from pathlib import Path
from collections import Counter
import ast,importlib.util,json,re,hashlib,logging
import pdfplumber
from pypdf import PdfReader,PdfWriter,PageObject
from pypdf.generic import FloatObject,ArrayObject,ByteStringObject

logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent;R=D.parents[2];MM=72/25.4;H=240*MM
spec=importlib.util.spec_from_file_location('native',R/'scripts/interior-six-fixes.py');n=importlib.util.module_from_spec(spec);spec.loader.exec_module(n)
old=R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22'
records=json.loads((old/'TEXT-MAP.json').read_text());fonts=PdfReader(old/'before-reading.pdf')
source=R/'output/pdf/current/Vegetable-Guru-Interior.pdf'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='99f0f0e9e2416d24fc1208089f6f044314e7929e0fadf640be0a248e9bc1f7d8'
src=PdfReader(source);writer=PdfWriter();paint=n.Painter(fonts,writer,records)
tree=ast.parse((D/'build-troubles.py').read_text());exec(compile(ast.Module(body=[f for f in tree.body if isinstance(f,ast.FunctionDef)and f.name in ['mult','delete_glyphs']],type_ignores=[]),str(D/'build-troubles.py'),'exec'))
copy=json.loads((D/'COPY.json').read_text())['guides'];checks=[];kept={}
normal=lambda s:re.sub(r'\s+','',s)
def delete_glyphs(page,targets):
 # Guide rows can combine several cells in one TJ run. Remove just the
 # selected glyphs, preserving all retained glyphs and every advance.
 coords=[(c['matrix'][4],c['matrix'][5],c['size'])for c in targets]
 expected=Counter(c['text']for c in targets);removed=Counter()
 stream=page.get_contents();cm=[1,0,0,1,0,0];tm=cm[:];tlm=tm[:];stack=[];fs=0;font=None;leading=0;tc=0;tw=0;hscale=1;out=[]
 fonts=page['/Resources']['/Font']
 for args,op in stream.operations:
  if op==b"'":tlm=mult([1,0,0,1,0,-leading],tlm);tm=tlm[:]
  if op in [b'Tj',b'TJ',b"'"]:
   vals=args[0]if op==b'TJ'else[args[0]];enc,width=n.u.font_codec(font);parts=[]
   if op==b"'":out.append(([],b'T*'))
   for v in vals:
    if isinstance(v,(str,bytes)):
     for ch in n.u.decode(v,font):
      point=mult(tm,cm);advance=(width[ch]*fs/1000+tc+(tw if ch==' 'else 0))*hscale
      hit=any(abs(point[4]-x)<.04 and abs(point[5]-y)<.04 and abs(fs-size)<.01 for x,y,size in coords)
      if hit:removed[ch]+=1;parts.append(FloatObject(-advance*1000/(fs*hscale)))
      else:parts.append(ByteStringObject(enc[ch]))
      tm=mult([1,0,0,1,advance,0],tm)
    else:
     parts.append(v);tm=mult([1,0,0,1,-float(v)*fs/1000*hscale,0],tm)
   out.append(([ArrayObject(parts)],b'TJ'));continue
  out.append((args,op))
  if op==b'BT':tm=[1,0,0,1,0,0];tlm=tm[:]
  elif op==b'q':stack.append((cm[:],fs,font,leading,tc,tw,hscale))
  elif op==b'Q':cm,fs,font,leading,tc,tw,hscale=stack.pop()
  elif op==b'cm':cm=mult(list(map(float,args)),cm)
  elif op==b'Tm':tm=list(map(float,args));tlm=tm[:]
  elif op==b'Tf':fs=float(args[1]);font=fonts[args[0]].get_object()
  elif op==b'TL':leading=float(args[0])
  elif op==b'Tc':tc=float(args[0])
  elif op==b'Tw':tw=float(args[0])
  elif op==b'Tz':hscale=float(args[0])/100
  elif op in [b'Td',b'TD']:
   tlm=mult([1,0,0,1,float(args[0]),float(args[1])],tlm);tm=tlm[:]
   if op==b'TD':leading=-float(args[1])
  elif op==b'T*':tlm=mult([1,0,0,1,0,-leading],tlm);tm=tlm[:]
 assert removed==expected,('text removal mismatch',removed-expected,expected-removed)
 stream.operations=out;page.replace_contents(stream)
def find_chars(cs,text):
 norm='';indices=[]
 for i,c in enumerate(cs):
  for ch in c['text']:
   if not ch.isspace():norm+=ch;indices.append(i)
 target=normal(text);at=norm.find(target)
 assert at>=0 and norm.find(target,at+1)<0,('Text match absent or ambiguous',text)
 return cs[indices[at]:indices[at+len(target)-1]+1]
def sig(c):return(c['text'],round(c['x0'],3),round(c['top'],3),round(c['size'],3),c['fontname'],str(c['non_stroking_color']))
with pdfplumber.open(source)as doc:
 for i,item in enumerate(copy):
  f=item['folio'];cs=doc.pages[f-1].chars;targets=find_chars(cs,item['before']);size=targets[0]['size'];colour=targets[0]['non_stroking_color']
  assert all(abs(c['size']-size)<.001 for c in targets)
  refs=[j for j,r in enumerate(records)if r['folio']==f and r.get('chars')and abs(r['chars'][0]['size']-size)<.01 and normal(r['text']).startswith(normal(item['before'])[:25])]
  assert len(refs)==1,(f,'Font source',refs)
  ref=refs[0];fontsig=n.u.font_signature(n.font_at(fonts,records[ref]))
  def width(t):return sum(paint.choose(ref,ch)[2].get(ch,500)*size/1000 for ch in t)+sum(paint.kerns.get((fontsig,a+b),0)*size/1000 for a,b in zip(t,t[1:]))
  baselines=sorted({round(H-c['matrix'][5],4)for c in targets});start=baselines[0];leading=baselines[1]-baselines[0]if len(baselines)>1 else 10.3125
  x=min(c['x0']for c in targets);right=501.7265625-4.5;words=item['print'].split();lines=[]
  while words:
   take=[]
   while words and width(' '.join(take+[words[0]]))<=right-x+.02:take.append(words.pop(0))
   assert take,(f,'Word does not fit');lines.append(' '.join(take))
  checks.append(dict(folio=f,record=item['record'],before=item['before'],after=item['print'],oldLines=len(baselines),newLines=len(lines),fontSize=size,x=x,right=right,baselines=baselines,lines=lines))
  print(f,len(baselines),'->',len(lines),lines,flush=True)
  assert len(lines)<=len(baselines),(f,'Would enlarge table row')
  page=writer.add_page(src.pages[f-1]);page.pop('/Annots',None);delete_glyphs(page,targets)
  for j,line in enumerate(lines):paint.text(line,ref,size,x,start+j*leading,colour=colour)
  overlay=PageObject.create_blank_page(width=185*MM,height=H);paint.finish(overlay);page.merge_page(overlay)
  removed={id(c)for c in targets};kept[f]=Counter(sig(c)for c in cs if id(c)not in removed)
  writer.set_page_label(i,i,style='/D',start=f)
target=D/'guide-revision.pdf';writer.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);writer.write(target)
with pdfplumber.open(target)as doc:
 for i,item in enumerate(copy):
  cs=doc.pages[i].chars;actual=Counter(sig(c)for c in cs)
  assert not(kept[item['folio']]-actual),(item['folio'],'Other native text changed')
  assert normal(item['print'])in normal(''.join(c['text']for c in cs)),(item['folio'],'Replacement missing')
(D/'GUIDE-CHECKS.json').write_text(json.dumps(dict(source=str(source.relative_to(R)),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),pages=[x['folio']for x in copy],entries=checks,otherNativeGlyphsUnchanged=True,tableRowHeightsUnchanged=True),indent=2)+'\n')
print('Verified sixteen revised guide cells; all other native text unchanged.')
