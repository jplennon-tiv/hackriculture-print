"""Authorised correction sweep. Writes independent pages, not a full book."""
from pathlib import Path
import json,hashlib,time
from pypdf import PdfWriter,PdfReader
from pypdf.generic import ContentStream
import pypdfium2 as pdfium
import engine as e

O=e.O;D=e.D;P=O/'pages';P.mkdir(exist_ok=True);V=O/'renders';V.mkdir(exist_ok=True)
def images(obj,seen=None):
 seen=set() if seen is None else seen;found=set()
 key=obj.indirect_reference.idnum
 if key in seen:return found
 seen.add(key)
 for ref in obj.get('/Resources',{}).get('/XObject',{}).values():
  c=ref.get_object()
  if c.get('/Subtype')=='/Image':found.add(hashlib.sha256(c._data).hexdigest())
  elif c.get('/Subtype')=='/Form':found.update(images(c,seen))
 return found

def sources(obj,seen=None):
 seen=set() if seen is None else seen;out=set();key=obj.indirect_reference.idnum
 if key in seen:return out
 seen.add(key)
 cs=obj.get_contents() if hasattr(obj,'get_contents') else ContentStream(obj,e.current)
 xs=obj.get('/Resources',{}).get('/XObject',{})
 for a,op in cs.operations:
  if op!=b'Do' or str(a[0]).startswith('/PalettePaint'):continue
  c=xs[a[0]].get_object()
  if c.get('/Subtype')=='/Form':out.update(sources(c,seen))
  elif c.get('/Subtype')=='/Image' and int(c['/Width'])>2000 and int(c['/Height'])>2500:
   digest=hashlib.sha256(c._data).hexdigest();assert digest in e.index,('Unmapped background',digest)
   out.add(e.index[digest]['folios'][0])
 return out

source_map={f:sorted(sources(e.current.pages[f-1])) for f in e.specs}
assert all(source_map.values())
for f in sorted(set(x for v in source_map.values() for x in v)):e.source_group(f)
(D/'SOURCE-MAP.json').write_text(json.dumps({'currentToOriginal':source_map,'sourceCategories':e.group_records},indent=2)+'\n')
print('Preflight:',len(source_map),'pages;',len(e.group_records),'original page sources resolved.',flush=True)
original_hashes={f:images(e.rgb_reader.pages[f+1]) for f in e.group_records}
records=[];start=time.time();before=pdfium.PdfDocument(e.SRC)
for j,f in enumerate(sorted(e.specs)):
 w=PdfWriter();p=w.add_page(e.current.pages[f-1]);p.pop('/Annots',None)
 record={'folio':f,'category':e.specs[f]['category'],'backgroundSources':[]}
 e.correct(p,e.specs[f]['theme'],w,record)
 out=PdfWriter();out.add_page(p);target=P/f'folio-{f:03d}.pdf';out.write(target)
 proof=PdfReader(target)
 assert proof.pages[0].extract_text()==e.current.pages[f-1].extract_text(),('Text changed',f)
 expected=set().union(*(original_hashes[s] for s in source_map[f]));actual=images(proof.pages[0])
 assert expected<=actual,('Missing original image stream',f,len(expected-actual))
 doc=pdfium.PdfDocument(target)
 for which,d,index in [('before',before,f-1),('after',doc,0)]:
  pg=d[index];bm=pg.render(scale=2.5);bm.to_pil().convert('RGB').save(V/f'{which}-{f:03d}.jpg',quality=95,subsampling=0);bm.close();pg.close()
 doc.close()
 record.update({'pdf':str(target.relative_to(e.R)),'sha256':e.sha(target),'nativeTextUnchanged':True,'allOriginalImageStreamsRetained':True,'originalImageStreams':len(expected)})
 records.append(record)
 (D/'PAGE-CHANGES.json').write_text(json.dumps({'status':'Building' if j+1<len(e.specs) else 'Pages corrected; validation/review follows','sourceSHA256':e.source_sha,'pages':records},indent=2)+'\n')
 print(f'{j+1}/{len(e.specs)}: folio {f}, {record["category"]} ({time.time()-start:.0f}s)',flush=True)
assert e.sha(e.SRC)==e.source_sha and e.sha(e.RGB)==e.rgb_sha
print('Complete: original complete book and RGB sources unchanged.',flush=True)
