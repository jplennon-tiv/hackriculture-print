"""Confirm the rendered native dot's colour, font, size and position."""
from pathlib import Path
import hashlib,json
from pypdf import PdfReader
from pypdf._text_extraction import mult

D=Path(__file__).resolve().parent;R=D.parents[3]
delivery=json.loads((D/'DELIVERY.json').read_text());path=R/delivery['pdf'];reader=PdfReader(path)
changes=json.loads((D/'TITLE-DOT-CHECKS.json').read_text())['changes'];results=[]
for row in changes:
 state={'fill':None};stack=[];hits=[]
 def before(op,args,cm,tm):
  if op==b'q':stack.append(state['fill'])
  elif op==b'Q':state['fill']=stack.pop()if stack else None
  elif op in [b'rg',b'k',b'g']:state['fill']=(op.decode(),list(map(float,args)))
 def text(t,cm,tm,font,size):
  x,y=mult(tm,cm)[4:]
  if t.strip()=='.'and size>20 and y>580:
   hits.append(dict(x=x,y=y,font=str(font.get('/BaseFont')),size=size,colour=state['fill']))
 reader.pages[row['componentIndex']].extract_text(visitor_operand_before=before,visitor_text=text)
 assert len(hits)==1,(row['key'],hits)
 hit=hits[0];target=row['target'];want=[int(row['newAccent'][i:i+2],16)/255 for i in (1,3,5)]
 passed=all(abs(hit[k]-target[k])<.001 for k in ['x','y','size'])and hit['font']==target['font']and hit['colour'][0]=='rg'and max(abs(a-b)for a,b in zip(hit['colour'][1],want))<.000001
 results.append(dict(baselineFolio=row['baselineFolio'],key=row['key'],passed=passed,newAccent=row['newAccent'],actual=hit))
report=dict(passed=all(x['passed']for x in results),componentSHA256=hashlib.sha256(path.read_bytes()).hexdigest(),dots=len(results),results=results)
(D/'TITLE-DOT-POSTCHECK.json').write_text(json.dumps(report,indent=2)+'\n')
assert report['passed']
print(json.dumps({'passed':report['passed'],'dots':len(results),'componentSHA256':report['componentSHA256']}))
