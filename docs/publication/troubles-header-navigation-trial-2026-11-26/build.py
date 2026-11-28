"""Bounded header-only trial using the accepted native interior; never installs."""
from pathlib import Path
from collections import Counter
import copy, hashlib, io, json, logging, math
import pdfplumber
import pypdfium2 as pdfium
import numpy as np
from pypdf import PdfReader, PdfWriter, PageObject, Transformation
from pypdf.generic import ContentStream, NameObject, FloatObject, DictionaryObject, DecodedStreamObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent; R=D.parents[2]
if (D/'APPROVAL.json').exists():
    raise SystemExit('Approved reference is frozen. Prepare subsequent work in a separate revision folder.')
O=R/'output/pdf/troubles-header-navigation-trial-2026-11-26'; O.mkdir(parents=True,exist_ok=True)
(D/'renders').mkdir(exist_ok=True)
SRC=R/'output/pdf/current/Vegetable-Guru-Interior.pdf'
OUT=O/'Vegetable-Guru-Troubles-Header-Trial.pdf'
EXPECTED='99f0f0e9e2416d24fc1208089f6f044314e7929e0fadf640be0a248e9bc1f7d8'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(SRC)==EXPECTED, 'Current source changed; inspect before running.'
MM=72/25.4; W=185*MM; H=240*MM
SPEC=[{'folio':n,'start':s,'end':e,'category':c,'donor':d} for s,e,c,d,ns in [
    (102,103,'ROOT CROPS',24,[102,103]),
    (104,109,'BRASSICAS',30,[104,105]),
    (142,144,'ROOT CROPS',24,[142,143])] for n in ns]
F=R/'docs/publication/artwork-proposals/2026-11-25-interior-title-actor-redraw-08/Layered-Title-Page/Fonts-Source'
for n,f in [('Lilita','Lilita.ttf'),('Nunito','Nunito.ttf'),('NunitoBold','Nunito-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(n,str(F/f)))

def mult(a,b):
    return [a[0]*b[0]+a[1]*b[2],a[0]*b[1]+a[1]*b[3],a[2]*b[0]+a[3]*b[2],a[2]*b[1]+a[3]*b[3],a[4]*b[0]+a[5]*b[2]+b[4],a[4]*b[1]+a[5]*b[3]+b[5]]

def edit_text(page,mode):
    """Change native BT/ET blocks only, retaining exact text/fonts elsewhere."""
    stream=page.get_contents(); cm=[1,0,0,1,0,0]; stack=[]; tm=cm[:]
    output=[]; block=None; pts=[]; moved=removed=kept=0; fontsize=0; leading=0
    allowed={b'q',b'Q',b'cm',b'gs',b'g',b'G',b'rg',b'RG',b'k',b'K',b'cs',b'CS',b'sc',b'SC',b'scn',b'SCN'}
    for args,op in stream.operations:
        if op==b'BT': block=[];pts=[];tm=[1,0,0,1,0,0]
        point=mult(tm,cm)
        move=(mode=='trial' and op in [b'Tj',b'TJ'] and fontsize>20 and point[4]<390 and 32<H-point[5]<47)
        if move:
            # Move this individual text run, not its whole BT block: some
            # source blocks contain both a title and unchanged body text.
            a,b,c,d,_,_=point;det=a*d-b*c;dy=-6.5
            tx=-c*dy/det;ty=a*dy/det
            block.append(([FloatObject(tx),FloatObject(ty)],b'Td'))
            block.append((args,op))
            block.append(([FloatObject(-tx),FloatObject(-ty)],b'Td'))
            moved+=1
        elif block is not None: block.append((args,op))
        elif mode!='category' or op in allowed: output.append((args,op))
        if op==b'q':stack.append(cm[:])
        elif op==b'Q':cm=stack.pop()
        elif op==b'cm':cm=mult(list(map(float,args)),cm)
        elif op==b'Tm':tm=list(map(float,args))
        elif op==b'Tf':fontsize=float(args[1])
        elif op==b'TL':leading=float(args[0])
        elif op in [b'Td',b'TD']:tm=mult([1,0,0,1,float(args[0]),float(args[1])],tm)
        elif op in [b'T*',b"'",b'"']:tm=mult([1,0,0,1,0,-leading],tm)
        elif op in [b'Tj',b'TJ']:pts.append(mult(tm,cm)[4:])
        elif op==b'ET':
            if mode=='category':
                if pts and all(20<x<115 and 22<H-y<27 for x,y in pts):output.extend(block);kept+=1
            elif pts and all(x>390 and H-y<52 for x,y in pts):removed+=1
            else:output.extend(block)
            block=None
    assert block is None and not stack
    stream.operations=output;page.replace_contents(stream)
    if mode=='category':
        assert kept==1,kept
        page['/Resources'][NameObject('/XObject')]=DictionaryObject()
    else:assert moved==2 and 1<=removed<=2,(moved,removed)
    return {'title_runs_moved':moved,'sticker_text_blocks_removed':removed,'category_blocks_retained':kept}

def clip(page,height):
    p=copy.copy(page);s=DecodedStreamObject()
    s.set_data(f'q 0 {H-height:.8f} {W:.8f} {height:.8f} re W n\n'.encode()+p.get_contents().get_data()+b'\nQ\n')
    p[NameObject('/Contents')]=s;p.pop('/Annots',None)
    return p

source=PdfReader(SRC);trials=PdfWriter();clones=[];checks=[]
with pdfplumber.open(SRC) as pdf:
    for rec in SPEC:
        n=rec['folio']; clone=PdfWriter();clones.append(clone)
        page=clone.add_page(source.pages[n-1]);page.pop('/Annots',None)
        edit=edit_text(page,'trial')
        # Reuse the exact native 10 pt/900 guide category lettering and colour.
        donor_writer=PdfWriter();clones.append(donor_writer)
        donor=donor_writer.add_page(source.pages[rec['donor']-1]);donor.pop('/Annots',None)
        edit_text(donor,'category')
        dx=25.5117 if n%2 else 0
        page.merge_transformed_page(donor,Transformation().translate(dx,0))
        old=pdf.pages[n-1]
        white=[c for c in old.chars if c['x0']>390 and c['top']<49]
        cx=(min(c['x0'] for c in white)+max(c['x1'] for c in white))/2
        colour=white[0]['non_stroking_color']
        buf=io.BytesIO();cv=canvas.Canvas(buf,pagesize=(W,H),initialFontName='Nunito')
        cv.translate(cx,H-34);cv.rotate(-4);cv.setFillColorCMYK(*colour)
        label=f"Page {n-rec['start']+1} of {rec['end']-rec['start']+1}"
        cv.setFont('Lilita',12);cv.drawCentredString(0,-3.0,label)
        cv.save();buf.seek(0);page.merge_page(PdfReader(buf).pages[0])
        trials.add_page(page)
        checks.append({**rec,**edit,'sticker':label,'single_line_sticker':True,'title_shift_down_pt':6.5})
trials.compress_identical_objects(remove_identicals=True,remove_orphans=True)
trialpath=D/'six-trial-pages.pdf';trials.write(trialpath)

# First page compares three current/proposed headers at their physical width.
buf=io.BytesIO();cv=canvas.Canvas(buf,pagesize=(420*MM,297*MM),initialFontName='Nunito')
cv.setFillColorRGB(.985,.98,.955);cv.rect(0,0,420*MM,297*MM,fill=1,stroke=0)
cv.setFillColorRGB(.09,.24,.17);cv.setFont('Lilita',24)
cv.drawString(15*MM,279*MM,'Troubles headers · shorter labels')
cv.setFont('Nunito',10);cv.drawString(15*MM,270*MM,'Category labels match the vegetable guides. Stickers show progress within each Troubles group.')
for x,label in [(15,'CURRENT'),(220,'PROPOSED')]:
    cv.setFont('NunitoBold',10);cv.drawString(x*MM,255*MM,label)
for j,title in enumerate(['Beetroot · page 102','Brassicas · page 104','Turnip, Swede & Radish · page 142']):
    top=54+j*70
    cv.setFont('NunitoBold',10);cv.drawString(15*MM,(297-top+4)*MM,title)
cv.setFont('Nunito',9);cv.drawString(15*MM,15*MM,'Design trial only. Six full-size pages follow, including continuation pages. The official interior is unchanged.')
cv.save();buf.seek(0)
out=PdfWriter();front=out.add_page(PdfReader(buf).pages[0]);new=PdfReader(trialpath)
for j,i in enumerate([0,2,4]):
    top=54+j*70;bottom=(297-top)*MM-H
    front.merge_transformed_page(clip(source.pages[SPEC[i]['folio']-1],46*MM),Transformation().translate(15*MM,bottom))
    front.merge_transformed_page(clip(new.pages[i],46*MM),Transformation().translate(220*MM,bottom))
out.add_outline_item('Current and proposed headers',0)
for i,rec in enumerate(SPEC):
    out.add_page(new.pages[i]);out.add_outline_item(f"Page {rec['folio']} · {rec['sticker'] if 'sticker' in rec else 'header trial'}",i+1)
    out.set_page_label(i+1,i+1,style='/D',start=rec['folio'])
out.add_metadata({'/Title':'The Vegetable Guru – Troubles Header Trial','/Author':'John Lennon','/Subject':'Revised trial: category labels and single-line Page x of y stickers. Not installed.'})
out.compress_identical_objects(remove_identicals=True,remove_orphans=True)
out.write(OUT)

def render(doc,i,scale=2):
    p=doc[i];b=p.render(scale=scale);im=b.to_pil().convert('RGB');b.close();p.close();return im
original=pdfium.PdfDocument(SRC);final=pdfium.PdfDocument(OUT)
render(final,0,1.5).save(D/'renders/header-comparison.png')
with pdfplumber.open(SRC) as old,pdfplumber.open(OUT) as new:
    assert len(new.pages)==7
    sig=lambda c:(c['text'],round(c['x0'],3),round(c['top'],3),round(c['size'],3),str(c.get('non_stroking_color')))
    for i,rec in enumerate(checks):
        n=rec['folio'];a=old.pages[n-1];b=new.pages[i+1]
        # All advice and labels below the header retain exact native glyphs.
        assert Counter(sig(c) for c in a.chars if c['top']>50)==Counter(sig(c) for c in b.chars if c['top']>50),(n,'body glyphs')
        text=''.join(c['text'] for c in b.chars).replace(' ','')
        for expected in [rec['category'],rec['sticker']]:assert expected.replace(' ','') in text,(n,expected)
        assert f"pp{rec['start']}–{rec['end']}" not in text,(n,'page range retained')
        assert not any(c['text']=='V' and c['x0']>390 and c['top']<50 for c in b.chars),(n,'old sticker retained')
        aimg=render(original,n-1);bimg=render(final,i+1)
        # Header changes end at y=54 pt; all pixels from 55 pt down match.
        changed=int(np.count_nonzero(np.asarray(aimg)[110:]!=np.asarray(bimg)[110:]))
        assert changed==0,(n,'body pixels',changed)
        bimg.save(D/f'renders/page-{n}.png')
        rec.update(body_glyphs_preserved=True,body_pixel_channels_changed=changed)
        print(n,'native advice and all body pixels unchanged',flush=True)
assert sha(SRC)==EXPECTED
(D/'CHECKS.json').write_text(json.dumps({'date':'2026-11-26','status':'Trial awaiting John’s review; not installed','source':str(SRC.relative_to(R)),'source_sha256':EXPECTED,'output':str(OUT.relative_to(R)),'output_sha256':sha(OUT),'bytes':OUT.stat().st_size,'pdf_pages':7,'physical_folios':[r['folio']for r in SPEC],'native_category_donors':[24,30],'title_shift_down_pt':6.5,'checks':checks,'official_interior_unchanged':True},indent=2)+'\n')
print(OUT,OUT.stat().st_size,flush=True)
