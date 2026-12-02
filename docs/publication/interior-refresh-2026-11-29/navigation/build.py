"""Refresh only native navigation layers, preserving adopted artwork and OCGs."""
from pathlib import Path
import copy, io, json, hashlib, re, subprocess, unicodedata
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, DictionaryObject, DecodedStreamObject, ContentStream
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

ROOT=Path(__file__).resolve().parents[4]
HERE=Path(__file__).resolve().parent
OUT=ROOT/'output/pdf/interior-refresh-2026-11-29/navigation'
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
    reader=PdfReader(path);writer=PdfWriter(clone_from=reader);page=writer.pages[1]
    tag='/VGO_contents';group=page['/Resources']['/Properties'].raw_get(tag)
    clear_layer(page,tag,writer)
    native=PdfReader(OUT/'Native-Contents.pdf')
    append_layer(page,native.pages[1],group,'/NAVCONTENTS',writer)
    output=OUT/'Contents-Pages-2-3.pdf'
    writer.write(output)
    check=PdfReader(output)
    assert check.pages[0].get_contents().get_data()==reader.pages[0].get_contents().get_data()
    assert ocgs(check)==ocgs(reader)
    assert image_signatures(check.pages[1])==image_signatures(reader.pages[1])
    data=json.loads((HERE/'CONTENTS.json').read_text())
    for i,p in enumerate(data['pages']):
        text=' '.join(unicodedata.normalize('NFKC',check.pages[i].extract_text()).split())
        for e in p['entries']:assert re.search(re.escape(e['label'])+r'\s+'+str(e['folio'])+r'(?=\s|$)',text),e
    for r in json.loads((HERE/'CHECKS.json').read_text())['entries']:
        rows.append(dict(r,component=output.name,component_page=r['page']-1,rect_pdf_points=[r['xMM']*MM,(240-r['yMM']-r['heightMM'])*MM,(r['xMM']+r['widthMM'])*MM,(240-r['yMM'])*MM]))
    return dict(source=str(path.relative_to(ROOT)),source_sha256=sha(path),output=str(output.relative_to(ROOT)),sha256=sha(output),layers=ocgs(check),page2_stream_identical=True,photos_identical=True,body_font_pt=10.5)

def layer_pdf(draw):
    buf=io.BytesIO();c=canvas.Canvas(buf,pagesize=(191*MM,246*MM),initialFontName='Nunito',pageCompression=1,invariant=1)
    draw(c);c.showPage();c.save();return PdfReader(buf)

def divider(kind,source,folio):
    reader=PdfReader(source);writer=PdfWriter(clone_from=reader);page=writer.pages[0]
    props=page['/Resources']['/Properties'];contents_group=props.raw_get('/L3');clear_layer(page,'/L3',writer)
    entry_rows=[]
    def text(c,value,font,size,x,y,right=None):
        width=pdfmetrics.stringWidth(value,font,size)/MM
        if right is not None:x=right-width
        c.setFont(font,size);c.drawString(x*MM,(246-y)*MM,value)
        f=pdfmetrics.getFont(font).face
        return [x,y-f.ascent/1000*size/MM,x+width,y-f.descent/1000*size/MM]
    def row(c,label,pages,left,right,baseline,size):
        lb=text(c,label,'Nunito',size,left,baseline)
        rb=text(c,pages,'Nunito-Bold',size,0,baseline,right)
        assert lb[2]+3<rb[0],(label,lb,rb)
        entry_rows.append(dict(page=folio,label=label,destination=int(pages.split('–')[0]),display_pages=pages,xMM=left,yMM=min(lb[1],rb[1]),widthMM=right-left,heightMM=max(lb[3],rb[3])-min(lb[1],rb[1]),baselineMM=baseline))
    def draw(c):
        if kind=='troubles':
            c.setFillColor(HexColor('#FFFAF0'))
            groups=json.loads((ROOT/'docs/publication/troubles-combined-review-2026-11-28/approved/SOURCE-MAP.json').read_text())['groups']
            labels=[e['label'] for e in json.loads((HERE/'CONTENTS.json').read_text())['pages'][1]['entries'][1:15]]
            for i,(g,label) in enumerate(zip(groups,labels)):
                a,b=min(g['newFolios']),max(g['newFolios']);pages=str(a) if a==b else f'{a}–{b}'
                col,ri=divmod(i,7);left,right=[(31,101),(110,180)][col]
                row(c,label,pages,left,right,189+ri*5.8,12.5)
        else:
            c.setFillColor(HexColor('#173E2C'))
            groups=json.loads((ART/'2026-11-24-growing-techniques-planting-opener-08/CONTENTS.json').read_text())['groups']
            for gi,g in enumerate(groups):
                col,ri=divmod(gi,3);left,right=[(26,99),(108,180)][col]
                heading=[149,180.5,212][ri]
                if gi==5:heading=213
                text(c,g['title'],'Nunito-Bold',12.5,left,heading)
                for ei,e in enumerate(g['entries']):
                    a,b=e['start']-(5 if gi==5 else 6),e['end']-(5 if gi==5 else 6)
                    pages=str(a) if a==b else f'{a}–{b}'
                    row(c,e['title'],pages,left,right,heading+7+ei*(4.7 if gi==4 else 5.2),10.8)
                if gi==4:row(c,'Organic pest control','161',left,right,heading+7+4*4.7,10.8)
    layer=layer_pdf(draw)
    append_layer(page,layer.pages[0],contents_group,'/NAVCONTENTS',writer)
    if kind=='techniques':
        folio_group=props.raw_get('/L4');clear_layer(page,'/L4',writer)
        def drawfolio(c):
            c.setFillColor(HexColor('#173E2C'));text(c,str(folio),'Folio',7.35,0,235,180)
        f=layer_pdf(drawfolio);append_layer(page,f.pages[0],folio_group,'/NAVFOLIO',writer)
    output=OUT/(f'{kind.title()}-Divider-{folio}.pdf');writer.write(output)
    check=PdfReader(output)
    assert image_signatures(check.pages[0])==image_signatures(reader.pages[0])
    assert ocgs(check)==ocgs(reader)
    actual=' '.join(check.pages[0].extract_text().split())
    for r in entry_rows:assert re.search(re.escape(r['label'])+r'\s+'+r['display_pages'],actual),r
    assert actual.split().count(str(folio))>=1
    for r in entry_rows:
        rows.append(dict(r,component=output.name,component_page=1,rect_pdf_points=[r['xMM']*MM,(246-r['yMM']-r['heightMM'])*MM,(r['xMM']+r['widthMM'])*MM,(246-r['yMM'])*MM]))
    return dict(source=str(source.relative_to(ROOT)),source_sha256=sha(source),output=str(output.relative_to(ROOT)),sha256=sha(output),layers=ocgs(check),media_mm=[191,246],trimbox_pdf_points=[float(v) for v in page.trimbox],cropbox_pdf_points=[float(v) for v in page.cropbox],photos_identical=True,body_font_pt=12.5 if kind=='troubles' else 10.8,layout_changes=[] if kind=='troubles' else ['Plant care five-row pitch 4.7 mm instead of 5.2 mm; heading unchanged; extra Organic pest control row','Greenhouses group moves down 1 mm; all font sizes unchanged; other row pitches unchanged'])

reports=[native_contents(),divider('troubles',MASTER/'troubles-097/Layered-Master.pdf',97),divider('techniques',ART/'2026-11-24-growing-techniques-jeans-12/Vegetable-Guru-Growing-Techniques-Jeans-Page-145.pdf',139)]
(HERE/'LINK-ROWS.json').write_text(json.dumps(dict(coordinate_convention='Native component PDF points; bottom-left origin. Contents page1=folio2; page2=folio3. Divider components retain 3 mm bleed and native TrimBox. Transform rects with component placement when trimming.',rows=rows),indent=2)+'\n')
(HERE/'MANIFEST.json').write_text(json.dumps(dict(date='2026-11-29',status='candidate navigation; appendix remains draft',components=reports,checks=dict(native_text=True,source_photo_pixels_unchanged=True,existing_ocg_layer_groups_preserved=True,baseline_not_modified=True),remaining='Run verify.py after rendering and visual inspection; parent verifies complete-book destinations'),indent=2)+'\n')
print(json.dumps(reports,indent=2))
