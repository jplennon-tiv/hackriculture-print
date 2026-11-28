"""Bounded native-text proof for the seven aphid FIX paragraphs.
Uses the existing FIX-aligned section. No official-book installation.
"""
from pathlib import Path
from collections import Counter
import json, importlib.util, math, re, hashlib, logging
import pdfplumber
import numpy as np
from PIL import Image,ImageDraw
from pypdf import PdfReader,PdfWriter,PageObject
from pypdf.generic import FloatObject,ArrayObject
import pypdfium2 as pdfium
logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent;R=D.parents[2];MM=72/25.4;H=240*MM
spec=importlib.util.spec_from_file_location('native',R/'scripts/interior-six-fixes.py')
n=importlib.util.module_from_spec(spec);spec.loader.exec_module(n)
old=R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22'
records=json.loads((old/'TEXT-MAP.json').read_text())
plan=json.loads((old/'TROUBLES-REFLOW.json').read_text())
copy=json.loads((D/'COPY.json').read_text())['entries']
masks=json.loads((R/'src/print/book/troubleMasks.json').read_text())['groups']
source=R/'output/pdf/troubles-fix-audit-2026-11-27/Vegetable-Guru-Troubles-FIX-Alignment.pdf'
tomatoSource=R/'docs/publication/tomato-troubles-grouping-2026-11-27/approved/Vegetable-Guru-Tomato-Troubles-Grouped.pdf'
tomatoReader=PdfReader(tomatoSource)
src=PdfReader(source);fonts=PdfReader(old/'before-reading.pdf');writer=PdfWriter()
paint=n.Painter(fonts,writer,records)
changes={};checks=[]
def measure(text,ref):
    sig=n.u.font_signature(n.font_at(fonts,records[ref]))
    return sum(paint.choose(ref,c)[2].get(c,500)*9/1000 for c in text)+sum(paint.kerns.get((sig,a+b),0)*9/1000 for a,b in zip(text,text[1:]))
def edge_fn(group,e):
    im=e['image'];cx=im['x0']-(101.25-im['width'])/2;cy=im['top']-(118.125-im['height'])/2
    mask=next(m for m in masks[group] if m['key']==e['key'])
    svg=(R/mask['url'].lstrip('/')).read_text()
    points=[tuple(float(v)*.9375 for v in pair.split(',')) for pair in re.search(r'points="([^"]+)"',svg)[1].split()]
    bm=Image.new('1',(406,474));ImageDraw.Draw(bm).polygon([(round(x*4),round(y*4)) for x,y in points],fill=1)
    ar=np.asarray(bm);left=[float(np.flatnonzero(row)[0])/4 if row.any() else math.inf for row in ar]
    right=e['bbox'][2]-(8.25 if e['featured'] else 0)
    def edge(y):
        top=y-9;bottom=y+2.25;radius=4*MM;bound=right
        for iy in range(max(0,int((top-cy-radius)*4)),min(len(left),int((bottom-cy+radius)*4)+1)):
            yy=cy+iy/4;dy=max(top-yy,yy-bottom,0)
            if dy<=radius:bound=min(bound,cx+left[iy]-math.sqrt(radius*radius-dy*dy))
        return bound
    return edge
def wrap(text,q,e,edge,start=None):
    words=text.split();lines=[];y=q['baseline'] if start is None else start
    while words:
        x=q['x']+(q['labelWidth']+(6 if q['label']=='FIX' else 3) if not lines else 0)
        right=edge(y)
        for l in q['lines']:
            if abs(l['baseline']-y)<.02:right=max(right,l['right'])
        take=[]
        while words and measure(' '.join(take+[words[0]]),q['bodyRef'])<=right-x+.03:take.append(words.pop(0))
        if not take:raise RuntimeError(('word does not fit',q['label'],words[0],right-x))
        lines.append({'text':' '.join(take),'x':x,'baseline':y,'right':right})
        y+=11.25
    return lines
for item in copy:
    p=next(p for p in plan if p['folio']==item['folio']);e=next(e for e in p['entries'] if e['key']==item['key'])
    q=next(q for q in e['paragraphs'] if q['label']=='FIX')
    prev=next(q for q in e['paragraphs'] if q['label']=='PREVENTION')
    edge=edge_fn(item['group'],e);lines=wrap(item['print'],q,e,edge)
    delta=lines[-1]['baseline']-q['lines'][-1]['baseline']
    pp=wrap(prev['oldText'],prev,e,edge,prev['baseline']+delta) if delta else prev['lines']
    end=pp[-1]['baseline']+e['shiftY']+2.25
    nexts=[z for z in p['entries'] if abs(z['bbox'][0]-e['bbox'][0])<1 and z['bbox'][1]>e['bbox'][1]]
    limit=min(z['bbox'][1]+z['shiftY'] for z in nexts)-5 if nexts else p['footerTopPt']-3.5*MM
    assert end<=limit,(item['folio'],item['key'],'entry collision',end,limit)
    changes.setdefault(item['folio'],[]).append({'item':item,'entry':e,'fix':q,'lines':lines,'prev':prev,'prevLines':pp,'movePrev':bool(delta)})
    checks.append({'folio':item['folio'],'key':item['key'],'oldFixLines':len(q['lines']),'newFixLines':len(lines),'preventionMovedPt':delta,'remainingClearancePt':limit-end})
(D/'FIT.json').write_text(json.dumps(checks,indent=2)+'\n')
print(json.dumps(checks,indent=2),flush=True)

def mult(a,b):
    return [a[0]*b[0]+a[1]*b[2],a[0]*b[1]+a[1]*b[3],a[2]*b[0]+a[3]*b[2],a[2]*b[1]+a[3]*b[3],a[4]*b[0]+a[5]*b[2]+b[4],a[4]*b[1]+a[5]*b[3]+b[5]]
def delete_glyphs(page,targets):
    coords=[(c['matrix'][4],c['matrix'][5],c['size']) for c in targets]
    expected=Counter(c['text'] for c in targets)
    s=page.get_contents();cm=[1,0,0,1,0,0];tm=cm[:];tlm=tm[:];stack=[];fs=0;out=[];removed=Counter()
    font=None;leading=0;tc=0;tw=0;hscale=1
    fonts=page['/Resources']['/Font']
    for args,op in s.operations:
        if op==b"'":
            tlm=mult([1,0,0,1,0,-leading],tlm);tm=tlm[:]
        if op in [b'Tj',b'TJ',b"'"]:
            point=mult(tm,cm)
            hit=any(abs(point[4]-x)<.04 and abs(point[5]-y)<.04 and abs(fs-size)<.01 for x,y,size in coords)
            vals=args[0] if op==b'TJ' else [args[0]]
            width=n.u.font_codec(font)[1];advance=0;decoded=''
            for v in vals:
                if isinstance(v,(str,bytes)):
                    text=n.u.decode(v,font);decoded+=text
                    advance+=sum(width[c]*fs/1000+tc+(tw if c==' ' else 0) for c in text)*hscale
                else:advance-=float(v)*fs/1000*hscale
            if hit:
                removed.update(decoded)
                if op==b"'":out.append(([],b'T*'))
                # Preserve the exact advance of removed text, so following text stays put.
                out.append(([ArrayObject([FloatObject(-advance*1000/(fs*hscale))])],b'TJ'))
            else:out.append((args,op))
            tm=mult([1,0,0,1,advance,0],tm)
            continue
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
    s.operations=out;page.replace_contents(s)
def body_glyphs(cs,q,e):
    out=[]
    for line in q['lines']:
        y=H-line['baseline']-e['shiftY'];x=line['x']
        row=sorted((c for c in cs if abs(c['matrix'][5]-y)<.03 and abs(c['size']-9)<.005 and x-.03<=c['x0']<e['bbox'][2]-.01),key=lambda c:c['x0'])
        assert ''.join(c['text'] for c in row).replace(' ','')==line['text'].replace(' ',''),(e['key'],line,row)
        out.extend(row)
    return out
removed_by_page={};before_chars={}
with pdfplumber.open(source) as doc:
    for folio,items in changes.items():
        cs=doc.pages[folio-98].chars
        if folio==137:
            with pdfplumber.open(tomatoSource)as td:cs=td.pages[0].chars
        before_chars[folio]=cs;targets=[]
        page=writer.add_page(tomatoReader.pages[0]if folio==137 else src.pages[folio-98]);page.pop('/Annots',None)
        for item in items:
            e=item['entry'];q=item['fix'];targets+=body_glyphs(cs,q,e)
            for line in item['lines']:paint.text(line['text'],q['bodyRef'],9,line['x'],line['baseline']+e['shiftY'])
            if item['movePrev']:
                q=item['prev'];targets+=body_glyphs(cs,q,e)
                y=H-q['baseline']-e['shiftY']
                label=[c for c in cs if abs(c['matrix'][5]-y)<.03 and abs(c['size']-q['labelSize'])<.005 and q['x']-.03<=c['x0']<q['x']+q['labelWidth']+.03]
                assert ''.join(c['text'] for c in sorted(label,key=lambda c:c['x0']))=='PREVENTION'
                targets+=label
                paint.text('PREVENTION',q['labelRef'],q['labelSize'],q['x'],item['prevLines'][0]['baseline']+e['shiftY'],tracking=.15)
                for line in item['prevLines']:paint.text(line['text'],q['bodyRef'],9,line['x'],line['baseline']+e['shiftY'])
        delete_glyphs(page,targets);removed_by_page[folio]=targets
        overlay=PageObject.create_blank_page(width=185*MM,height=H);paint.finish(overlay);page.merge_page(overlay)
        writer.set_page_label(len(writer.pages)-1,len(writer.pages)-1,style='/D',start=folio)
        writer.add_outline_item(f'Updated FIX advice · folio {folio}',len(writer.pages)-1)
writer.add_metadata({'/Title':'The Vegetable Guru – aphid advice','/Author':'John Lennon','/Subject':'Seven affected pages; rewritten FIX advice for review. Source typography and artwork preserved.'})
O=R/'output/pdf/aphid-advice-2026-11-27';O.mkdir(exist_ok=True)
target=D/'body-revision.pdf'
writer.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True);writer.write(target)
def sig(c):return (c['text'],round(c['x0'],3),round(c['top'],3),round(c['size'],3),c['fontname'],str(c['non_stroking_color']))
with pdfplumber.open(target) as doc:
    for idx,(folio,items) in enumerate(changes.items()):
        removed={id(c) for c in removed_by_page[folio]}
        keep=Counter(sig(c) for c in before_chars[folio] if id(c) not in removed)
        actual=Counter(sig(c) for c in doc.pages[idx].chars)
        assert not (keep-actual),(folio,'other glyphs changed',list((keep-actual).items())[:4])
        text=''.join(c['text'] for c in doc.pages[idx].chars)
        for item in items:
            assert re.sub(r'\s+','',item['item']['print']) in re.sub(r'\s+','',text),(folio,'new text missing')
    print('Verified all other glyphs unchanged and all seven replacements present.',flush=True)
rend=D/'renders';rend.mkdir(exist_ok=True)
pdf=pdfium.PdfDocument(target)
for idx,folio in enumerate(changes):
    p=pdf[idx];b=p.render(scale=1.6);b.to_pil().save(rend/f'folio-{folio}.png');b.close();p.close()
result={'pdf':str(target.relative_to(R)),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'copySha256':hashlib.sha256((D/'COPY.json').read_bytes()).hexdigest(),'pages':list(changes),'entries':checks,'otherNativeGlyphsUnchanged':True,'source':str(source.relative_to(R)),'status':'draft_for_user_review','units':'Both: replacement and retained page copy contain no unit variants.'}
(D/'CHECKS.json').write_text(json.dumps(result,indent=2)+'\n')
print(target,flush=True)

