"""Remove only the native printed source-note lines from selected book pages.

The exact text and its source remain in the removal ledger. No covering boxes,
image changes, caption changes or footer changes are used.
"""
from pathlib import Path
from collections import Counter
import json, hashlib, logging, re
import pdfplumber
from pypdf import PdfReader, PdfWriter
from pypdf._text_extraction import mult
logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent; R=D.parents[3]
O=R/'output/pdf/interior-refresh-2026-11-30/source-notes'; O.mkdir(parents=True,exist_ok=True)
BASE=R/'output/pdf/interior-refresh-2026-11-29/Vegetable-Guru-Interior-Refresh-2026-11-29.pdf'
ROT=R/'output/pdf/rotation-planning-restoration-2026-11-30/Vegetable-Guru-Rotation-Planning-Review.pdf'
APP=R/'output/pdf/appendix-summary-2026-11-30/Vegetable-Guru-Appendix-Review.pdf'
MM=72/25.4; H=240*MM
FOLIOS=[140,142,143,144,145,146,147,148,149,153,154,155,156,157,158,159,160,161,162,163,164,165]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
normal=lambda s:re.sub(r'\s+','',s)
paths={f:(BASE,f-1) for f in FOLIOS}
paths.update({142:(ROT,0),143:(ROT,1),165:(APP,0)})
readers={p:PdfReader(p)for p in set(p for p,i in paths.values())}; docs={p:pdfplumber.open(p)for p in readers}
hashes={str(p):sha(p)for p in readers}

def remove_note_blocks(page):
    stream=page.get_contents(); out=[]; cm=[1,0,0,1,0,0]; tm=cm[:]; tlm=tm[:]
    stack=[]; block=None; points=[]; leading=0; removed=0
    for args,op in stream.operations:
        if op==b'BT': block=[]; points=[]; tm=[1,0,0,1,0,0]; tlm=tm[:]
        if block is not None: block.append((args,op))
        else: out.append((args,op))
        if op==b'q':stack.append((cm[:],leading))
        elif op==b'Q':cm,leading=stack.pop()
        elif op==b'cm':cm=mult(list(map(float,args)),cm)
        elif op==b'Tm':tm=list(map(float,args));tlm=tm[:]
        elif op==b'TL':leading=float(args[0])
        elif op in [b'Td',b'TD']:
            tlm=mult([1,0,0,1,float(args[0]),float(args[1])],tlm);tm=tlm[:]
            if op==b'TD':leading=-float(args[1])
        elif op==b'T*':tlm=mult([1,0,0,1,0,-leading],tlm);tm=tlm[:]
        elif op in [b'Tj',b'TJ']:
            points.append(mult(tm,cm)[4:])
        elif op==b'ET':
            is_note=points and all(20<x<510 and 632<H-y<641 for x,y in points)
            if is_note:
                # Retain all state operators; suppress only the text paint in
                # this complete, separately positioned source-note block.
                out.extend((a,o)for a,o in block if o not in [b'Tj',b'TJ'])
                removed+=1
            else:out.extend(block)
            block=None
    assert block is None
    stream.operations=out;page.replace_contents(stream)
    return removed

def sig(c):
    return(c['text'],round(c['x0'],3),round(c['top'],3),round(c['size'],3),c['fontname'],str(c['non_stroking_color']))

writer=PdfWriter();rows=[];expected=[];expected_text=[]
for f in FOLIOS:
    path,i=paths[f];source=readers[path].pages[i];cs=docs[path].pages[i].chars
    targets=[c for c in cs if 628<c['top']<640 and c['size']<7.2]
    note=''.join(c['text']for c in targets)
    assert targets and re.match(r'(John|Sources:|Growing needs:)',note),(f,note)
    target_ids={id(c)for c in targets};expected.append(Counter(sig(c)for c in cs if id(c)not in target_ids))
    before=normal(source.extract_text());assert before.count(normal(note))==1,(f,note)
    page=writer.add_page(source);page.pop('/Annots',None)
    removed=remove_note_blocks(page);assert removed,(f,'No source-note block removed')
    expected_text.append(before.replace(normal(note),''))
    rows.append({'folio':f,'componentIndex':len(rows),'source':str(path),'source_page':i+1,'source_sha256':hashes[str(path)],'removed_note':note,'removed_blocks':removed,'removed_glyphs':len(targets),'bounds_pt':[min(c['x0']for c in targets),min(c['top']for c in targets),max(c['x1']for c in targets),max(c['bottom']for c in targets)]})
    print('Removed source note:',f,flush=True)
out=O/'Vegetable-Guru-Pages-Without-Source-Notes.pdf';writer.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);writer.write(out)
serialized=PdfReader(out)
for i,page in enumerate(serialized.pages):
    assert normal(page.extract_text())==expected_text[i],(rows[i]['folio'],'Text outside source note changed')
with pdfplumber.open(out)as doc:
    for i,p in enumerate(doc.pages):
        actual=Counter(sig(c)for c in p.chars)
        assert expected[i]==actual,(rows[i]['folio'],'Other native glyph changed',list((expected[i]-actual).items())[:3])
        rows[i]['all_other_glyphs_unchanged']=True
for p,h in hashes.items():assert sha(p)==h
report={'date':'2026-11-30','status':'passed','pdf':str(out),'sha256':sha(out),'pages':len(rows),'scope':'Printed source notes removed; exact provenance retained here; all other native glyphs unchanged.','rows':rows,'full_book_rebuilt':False}
(D/'REMOVAL.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'pages':len(rows),'pdf':str(out),'sha256':sha(out)}))
