"""Bounded native-text proof for the ten rewritten FIX paragraphs.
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
    print('FIT',item['folio'],item['key'],len(lines),round(limit-end,2),flush=True)
    changes.setdefault(item['folio'],[]).append({'item':item,'entry':e,'fix':q,'lines':lines,'prev':prev,'prevLines':pp,'movePrev':bool(delta)})
    checks.append({'folio':item['folio'],'key':item['key'],'oldFixLines':len(q['lines']),'newFixLines':len(lines),'preventionMovedPt':delta,'remainingClearancePt':limit-end})
(D/'FIT.json').write_text(json.dumps(checks,indent=2)+'\n')
print(json.dumps(checks,indent=2),flush=True)
