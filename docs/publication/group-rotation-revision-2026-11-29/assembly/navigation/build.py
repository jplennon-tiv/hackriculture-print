"""Refresh only native navigation layers, preserving adopted artwork and OCGs."""
from pathlib import Path
import copy, io, json, hashlib, re, subprocess, unicodedata
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, DictionaryObject, DecodedStreamObject, ContentStream
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

ROOT=Path(__file__).resolve().parents[5]
HERE=Path(__file__).resolve().parent
OUT=ROOT/'output/pdf/group-rotation-revision-2026-11-29/navigation'
ART=ROOT/'docs/publication/artwork-proposals'
MASTER=ART/'2026-11-24-section-opener-layered-masters-01'
MM=72/25.4
PAINT={b'Do',b'Tj',b'TJ',b"'",b'"',b'f',b'F',b'f*',b'S',b's',b'B',b'B*',b'b',b'b*',b'sh'}
PATH={b'f',b'F',b'f*',b'S',b's',b'B',b'B*',b'b',b'b*'}
for name in ['Lilita','Nunito','Nunito-Bold','Folio']:
    pdfmetrics.registerFont(TTFont(name,str(MASTER/'Fonts-Source'/f'{name}.ttf')))
rows=[]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def set_stream(page,ops,writer):
    s=ContentStream(None,writer);s.operations=ops
    q=DecodedStreamObject();q.set_data(s.get_data());page[NameObject('/Contents')]=writer._add_object(q.flate_encode())
def clear_layer(page,tag,writer):
    """Keep state/geometry and remove only paint in the selected OCG."""
    stack=[];ops=[]
    for a,op in page.get_contents().operations:
        if op==b'BDC':stack.append(str(a[1]) if len(a)>1 else '')
        active=tag in stack
        if active and op in PAINT:
            if op in PATH:ops.append(([],b'n'))
        else:ops.append((a,op))
        if op==b'EMC':stack.pop()
    assert not stack
    set_stream(page,ops,writer)
def append_layer(target,newpage,ocg,tag,writer):
    newpage['/Resources'][NameObject('/Properties')]=DictionaryObject({NameObject(tag):ocg})
    s=DecodedStreamObject();s.set_data(b'q\n/OC '+tag.encode()+b' BDC\n'+newpage.get_contents().get_data()+b'\nEMC\nQ\n')
    newpage[NameObject('/Contents')]=s
    target.merge_page(newpage)
def image_signatures(page):
    return sorted((str(o.get_object().get('/Subtype')),sha_data(o.get_object().get_data())) for o in page['/Resources'].get('/XObject',{}).values() if o.get_object().get('/Subtype')=='/Image')
def sha_data(s):return hashlib.sha256(s).hexdigest()
def ocgs(reader):return [str(g.get_object()['/Name']) for g in reader.trailer['/Root']['/OCProperties']['/OCGs']]

def native_contents():
    path=ART/'2026-11-25-contents-balanced-corners-06/Layered-Pages-2-3.pdf'
    reader=PdfReader(path);writer=PdfWriter(clone_from=reader);native=PdfReader(OUT/'Native-Contents.pdf')
    for i,page in enumerate(writer.pages):
        group=page['/Resources']['/Properties'].raw_get('/VGO_contents')
        clear_layer(page,'/VGO_contents',writer)
        append_layer(page,native.pages[i],group,'/NAVCONTENTS',writer)
    output=OUT/'Contents-Pages-2-3.pdf';writer.write(output);check=PdfReader(output)
    assert ocgs(check)==ocgs(reader)
    data=json.loads((HERE/'CONTENTS.json').read_text())
    for i,p in enumerate(data['pages']):
        assert image_signatures(check.pages[i])==image_signatures(reader.pages[i])
        text=' '.join(unicodedata.normalize('NFKC',check.pages[i].extract_text()).split())
        for e in p['entries']:assert re.search(re.escape(e['label'])+r'\s+'+str(e['folio'])+r'(?=\s|$)',text),e
    for r in json.loads((HERE/'CHECKS.json').read_text())['entries']:
        rows.append(dict(r,component=output.name,component_page=r['page']-1,rect_pdf_points=[r['xMM']*MM,(240-r['yMM']-r['heightMM'])*MM,(r['xMM']+r['widthMM'])*MM,(240-r['yMM'])*MM]))
    return dict(source=str(path.relative_to(ROOT)),source_sha256=sha(path),output=str(output.relative_to(ROOT)),sha256=sha(output),layers=ocgs(check),photos_identical=True,body_font_pt=10.5,subsection_labels=['Annual crops','Perennials & mushrooms'])

def guides_divider():
    source=MASTER/'guides-007/Layered-Master.pdf';reader=PdfReader(source);writer=PdfWriter(clone_from=reader);page=writer.pages[0]
    group=page['/Resources']['/Properties'].raw_get('/L3');clear_layer(page,'/L3',writer)
    entries=json.loads((HERE.parent/'GUIDE-ORDER.json').read_text());annual=entries[:39];special=entries[39:];entry_rows=[]
    buf=io.BytesIO();c=canvas.Canvas(buf,pagesize=(191*MM,246*MM),initialFontName='Nunito',pageCompression=1,invariant=1)
    c.setFillColor(HexColor('#FFFAF0'))
    def text(value,font,size,x,y,right=None):
        width=pdfmetrics.stringWidth(value,font,size)/MM
        if right is not None:x=right-width
        c.setFont(font,size);c.drawString(x*MM,(246-y)*MM,value);face=pdfmetrics.getFont(font).face
        return [x,y-face.ascent/1000*size/MM,x+width,y-face.descent/1000*size/MM]
    def row(label,folio,left,right,y,kind='entry'):
        font='Nunito-Bold'if kind=='subsection'else'Nunito';size=9.75
        a=text(label,font,size,left,y);b=text(str(folio),'Nunito-Bold',size,0,y,right)
        assert a[2]+1.2<b[0],(label,a,b)
        entry_rows.append(dict(page=7,label=label,destination=folio,xMM=left,yMM=min(a[1],b[1]),widthMM=right-left,heightMM=max(a[3],b[3])-min(a[1],b[1]),kind=kind))
    row('Annual crops',8,64,116,118,'subsection')
    text('Annual crops continued','Nunito-Bold',9.75,124,118)
    for i,e in enumerate(annual[:22]):row(e['name'],e['newFolios'][0],64,116,125+i*4.65)
    for i,e in enumerate(annual[22:]):row(e['name'],e['newFolios'][0],124,176,125+i*4.35)
    # A distinct subsection occupies the end of the right column without a new
    # divider leaf or a smaller font. The underlying oval/artwork is unchanged.
    row('Perennials & mushrooms',86,124,180,201.6,'subsection')
    for i,e in enumerate(special):row(e['name'],e['newFolios'][0],124,176,207.4+i*4.35)
    c.showPage();c.save();buf.seek(0);native=PdfReader(buf)
    append_layer(page,native.pages[0],group,'/NAVCONTENTS',writer)
    output=OUT/'Guides-Divider-7.pdf';writer.write(output);check=PdfReader(output)
    assert image_signatures(check.pages[0])==image_signatures(reader.pages[0]);assert ocgs(check)==ocgs(reader)
    actual=' '.join(check.pages[0].extract_text().split())
    for r in entry_rows:assert re.search(re.escape(r['label'])+r'\s+'+str(r['destination']),actual),r
    for r in entry_rows:
        rows.append(dict(r,component=output.name,component_page=1,rect_pdf_points=[r['xMM']*MM,(246-r['yMM']-r['heightMM'])*MM,(r['xMM']+r['widthMM'])*MM,(246-r['yMM'])*MM]))
    return dict(source=str(source.relative_to(ROOT)),source_sha256=sha(source),output=str(output.relative_to(ROOT)),sha256=sha(output),layers=ocgs(check),mediaMM=[191,246],trimbox_pdf_points=list(map(float,page.trimbox)),photos_identical=True,bodyFontPt=9.75,subsectionLabels=['Annual crops','Perennials & mushrooms'],layoutChanges=['Retained left-column4.65mm pitch; right-column4.35mm pitch accommodates subsection heading.','All original title/oval/background/folio layers retained.'])

reports=[native_contents(),guides_divider()]
(HERE/'LINK-ROWS.json').write_text(json.dumps(dict(coordinate_convention='Native component PDF points, bottom-left origin; guides divider retains3mm bleed. Transform rectangles with trimming.',rows=rows),indent=2)+'\n')
(HERE/'MANIFEST.json').write_text(json.dumps(dict(date='2026-11-29',status='candidate navigation for seven-group revision',components=reports,checks=dict(nativeText=True,sourcePhotosUnchanged=True,existingLayersPreserved=True),baselineChanged=False),indent=2)+'\n')
print(json.dumps(reports,indent=2))

