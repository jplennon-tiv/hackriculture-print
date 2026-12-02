"""Bind the explicit navigation references in the new explanations."""
from pathlib import Path
import hashlib,json,re,unicodedata,logging
import pdfplumber
logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent;R=D.parents[3];O=R/'output/pdf/group-rotation-revision-2026-11-29'
contracts=[
 ('Vegetable-Guru-Rotation-and-Planning.pdf',1,143,'pages 50–51',50),
 ('Vegetable-Guru-Rotation-and-Planning.pdf',1,143,'page 142',142),
 ('Vegetable-Guru-Rotation-and-Planning.pdf',1,143,'pages 165–167',165),
 ('Vegetable-Guru-Appendix-Groups-and-Rotation.pdf',0,165,'next page',166),
 ('Vegetable-Guru-Appendix-Groups-and-Rotation.pdf',2,167,'page 166',166),
 ('Vegetable-Guru-Appendix-Groups-and-Rotation.pdf',2,167,'pages 142–143',142),
 ('../Greenhouse-164-References.pdf',0,164,'56–57',56),
 ('../Greenhouse-164-References.pdf',0,164,'60–61',60),
 ('../Oriental-Leaves-Rotation-Note.pdf',0,60,'See Appendix.',166)]
rows=[];docs={};hashes={}
for filename,pi,folio,phrase,target in contracts:
 p=(O/'explanation'/filename).resolve()
 if p not in docs:docs[p]=pdfplumber.open(p);hashes[str(p.relative_to(R))]=hashlib.sha256(p.read_bytes()).hexdigest()
 page=docs[p].pages[pi];cs=page.chars;string='';positions=[]
 for c in cs:
  for letter in unicodedata.normalize('NFKC',c['text']):
   if not letter.isspace():string+=letter;positions.append(c)
 key=re.sub(r'\s+','',phrase);assert string.count(key)==1,(folio,phrase,string.count(key));start=string.index(key);chars=positions[start:start+len(key)]
 x0=min(c['x0']for c in chars);x1=max(c['x1']for c in chars);t=min(c['top']for c in chars);b=max(c['bottom']for c in chars)
 assert b-t<15,(folio,phrase,'multiline link requires splitting')
 rows.append(dict(source_folio=folio,destination_folio=target,rect=[x0-1,page.height-b-1,x1+1,page.height-t+1],label=phrase))
(D/'EXPLANATION-LINKS.json').write_text(json.dumps(dict(links=rows,sourceHashes=hashes,verifiedAgainstNativeGlyphs=True),indent=2)+'\n')
print('Created',len(rows),'verified explanatory cross-reference links.')
