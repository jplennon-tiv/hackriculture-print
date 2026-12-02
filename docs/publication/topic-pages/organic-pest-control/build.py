"""Build only the organic-pest-control trial. Native fonts and vector diagram."""
from pathlib import Path
from xml.sax.saxutils import escape
import json, hashlib, shutil, re
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.utils import ImageReader
import pypdfium2 as pdfium
import pdfplumber
from pypdf import PdfReader

D = Path(__file__).resolve().parent
R = D.parents[3]
COPY = R.parent / 'hackriculture-resources/summaries/organic-pest-control/copy.json'
OUT = R / 'output/pdf/topic-pages/organic-pest-control'
FONTS = R / 'docs/publication/artwork-proposals/2026-11-24-section-opener-layered-masters-01/Fonts-Source'
MM = 72 / 25.4
W, H = 185 * MM, 240 * MM
INK, GREEN, ORANGE = '#173e2c', '#064d32', '#a44007'
PAPER, LEAF, RULE = '#fff8e9', '#e6edcc', '#d4d6bf'
SHA = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
for name, file in [('Body', 'Nunito.ttf'), ('Bold', 'Nunito-Bold.ttf'), ('Display', 'Lilita.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(FONTS / file)))
pdfmetrics.registerFontFamily('Body', normal='Body', bold='Bold', italic='Body', boldItalic='Bold')

copy = json.loads(COPY.read_text())
OUT.mkdir(parents=True, exist_ok=True)
(D / 'source').mkdir(exist_ok=True)
shutil.copyfile(COPY, D / 'source/copy.json')

def draw(units, side='recto'):
    name = 'Vegetable-Guru-Organic-Pest-Control-Trial' + ('-Metric' if units == 'metric' else '')
    if side == 'verso': name += '-Verso'
    output = OUT / (name + '.pdf')
    c = Canvas(str(output), pagesize=(W, H), pageCompression=1)
    c.setTitle('The Vegetable Guru — Organic pest control — one-page trial')
    c.setAuthor('John Lennon')
    c.setSubject('Unapproved topic-page proof; final folio not assigned')
    c.setFillColor(HexColor(PAPER)); c.rect(0, 0, W, H, fill=1, stroke=0)
    left = 17 * MM if side == 'recto' else 8 * MM
    width = 160 * MM
    blocks = []
    body_size, body_leading = 9.45, 12.85
    def para(text, x, y, w, size=body_size, leading=body_leading, color=INK, bold=False, align=0):
        text = re.sub(r'(\d) (?=(?:mm|cm|m|ft|in\.)(?:\W|$))', r'\1&nbsp;', text)
        style = ParagraphStyle('p', fontName='Bold' if bold else 'Body', fontSize=size,
                               leading=leading, textColor=HexColor(color), alignment=align)
        p = Paragraph(text, style)
        _, h = p.wrap(w, H)
        p.drawOn(c, x, H-y-h)
        blocks.append({'text':text,'x':x/MM,'y':y/MM,'right':(x+w)/MM,'bottom':(y+h)/MM,'font_pt':size})
        return y+h
    def paragraphs(items, x, y, w, **kw):
        for i, text in enumerate(items):
            if i: y += 1.7 * MM
            y = para(escape(text), x, y, w, **kw)
        return y
    def heading(text, x, y, size=16.5):
        c.setFont('Display',size);c.setFillColor(HexColor(GREEN))
        c.drawString(x,H-y-size*.82,text)
        blocks.append({'text':text,'x':x/MM,'y':y/MM,'right':(x+pdfmetrics.stringWidth(text,'Display',size))/MM,'bottom':(y+size)/MM,'font_pt':size})
        return y+size+1.2*MM
    def rule(y):
        c.setStrokeColor(HexColor(RULE));c.setLineWidth(.7);c.line(left,H-y,left+width,H-y)

    para(copy['running_title'],left,12*MM,width,size=7.5,leading=9.4,bold=True)
    c.setFont('Display',31.5);c.setFillColor(HexColor(GREEN));c.drawString(left,H-27*MM,copy['title'][0])
    tx=left+pdfmetrics.stringWidth(copy['title'][0],'Display',31.5)+2*MM
    c.setFont('Display',22.5);c.setFillColor(HexColor(ORANGE));c.drawString(tx,H-27*MM,copy['title'][1])
    y=paragraphs(copy['intro'],left,32*MM,width,size=10.125,leading=13.6)

    # Revision 3: compact author copy restores the original full-frame photograph.
    y+=4*MM
    picw=56*MM; textx=left+61*MM; textw=99*MM
    pic=D/'assets/short-grass-230s.jpg'; pich=picw*1080/1920
    c.drawImage(ImageReader(str(pic)),left,H-y-pich,width=picw,height=pich)
    photo_bottom=para(escape(copy['slugs']['caption']),left,y+pich+1.5*MM,picw,size=7.875,leading=10.0,align=1)
    texty=heading(copy['slugs']['heading'],textx,y)
    texty=paragraphs(copy['slugs']['paragraphs'],textx,texty,textw)
    y=max(photo_bottom,texty)+2.5*MM
    rule(y);y+=2.5*MM
    y=heading(copy['aphids']['heading'],left,y)
    y=paragraphs(copy['aphids']['paragraphs'],left,y,width)
    y+=2.5*MM;rule(y);y+=2.5*MM
    y=heading(copy['fences']['heading'],left,y)
    y=para(escape(copy['fences']['intro']),left,y,width)
    y+=3*MM
    textx=left+61*MM; textw=99*MM
    diagram_top=y
    # Measured side section: exterior left, crop right; mesh folds outwards.
    dx=left;dw=56*MM
    para(copy['fences']['diagram']['title'],dx,y,dw,size=8.25,leading=10.5,bold=True)
    cy=y+24*MM;fx=dx+35*MM;fh=15*MM;apron=10*MM
    c.setFillColor(HexColor('#e4cfaa'));c.rect(dx,H-cy-6*MM,dw,6*MM,fill=1,stroke=0)
    c.setStrokeColor(HexColor('#829657'));c.setLineWidth(.8);c.line(dx,H-cy,dx+dw,H-cy)
    # Timber post is on crop side; mesh shown as an orange L in section.
    c.setFillColor(HexColor('#ac865c'));c.rect(fx+1.1*MM,H-cy-5*MM,1.7*MM,fh+5*MM,fill=1,stroke=0)
    c.setStrokeColor(HexColor('#5d6670'));c.setLineWidth(1.45)
    c.line(fx,H-cy,fx,H-cy+fh);c.line(fx,H-cy,fx-apron,H-cy)
    c.setStrokeColor(HexColor(INK));c.setLineWidth(.65)
    c.line(fx-apron+.8*MM,H-cy+.5*MM,fx-apron+.8*MM,H-cy-2.2*MM)
    # Turf replaces over the outward apron.
    c.setFillColor(HexColor('#7f9350'));c.rect(fx-apron-.3*MM,H-cy+.2*MM,apron+.5*MM,.9*MM,fill=1,stroke=0)
    para(copy['fences']['diagram']['outside'],dx,cy-fh-4.5*MM,30*MM,size=7,leading=8.5,bold=True)
    para(copy['fences']['diagram']['inside'],fx+5*MM,cy-fh-4.5*MM,16*MM,size=7,leading=8.5,bold=True)
    para('Wire mesh',dx+2*MM,y+10*MM,25*MM,size=7.875,leading=10)
    c.line(dx+22*MM,H-y-12*MM,fx,H-y-13.5*MM)
    para('Post',fx+5*MM,y+15*MM,14*MM,size=7.875,leading=10)
    # Base detail only; the above-ground height is specified in the prose.
    para(copy['fences']['diagram']['apron'][units],dx,cy-fh/2,dw/2,size=7.875,leading=10)
    c.line(dx+20*MM,H-cy+3*MM,fx-apron/2,H-cy+.4*MM)
    diagram_bottom=para(copy['fences']['diagram']['caption'],dx,cy+7*MM,dw,size=7.875,leading=10,align=1)
    fy=para('<b>Rabbits:</b>'+escape(copy['fences']['rabbit'][units].split(':',1)[1]),textx,y,textw)
    fy+=2*MM
    s=copy['fences']['deer'][units].split(':',1)
    fy=para('<b>'+escape(s[0])+':</b>'+escape(s[1]),textx,fy,textw)
    bottom=max(fy,diagram_bottom)
    source_top=222*MM
    para(escape(copy['source_note']),left,source_top,width,size=6.8,leading=8.5,color='#53613d')
    para('GROWING TECHNIQUES',left,228.5*MM,width/2,size=7.35,leading=9,bold=True)
    para('TRIAL',left+width/2,228.5*MM,width/2,size=7.35,leading=9,bold=True,align=2)
    c.showPage();c.save()
    pdf=PdfReader(output)
    d=pdfium.PdfDocument(str(output));render=OUT/(name+'.png')
    d[0].render(scale=2).to_pil().save(render)
    with pdfplumber.open(output) as doc:
        chars=doc.pages[0].chars
        bounds={'left':min(z['x0']for z in chars)/MM,'right':max(z['x1']for z in chars)/MM,
                'top':min(z['top']for z in chars)/MM,'bottom':max(z['bottom']for z in chars)/MM}
        text=doc.pages[0].extract_text(layout=False)
        sizes=sorted(set(round(z['size'],3)for z in chars))
        source_chars=[z for z in chars if 221<z['top']/MM<228]
        footer_chars=[z for z in chars if z['top']/MM>228]
        footer_gap=(min(z['top']for z in footer_chars)-max(z['bottom']for z in source_chars))/MM
    fonts=[f.get_object()for f in pdf.pages[0]['/Resources']['/Font'].values()]
    embedded=[str(f['/BaseFont'])for f in fonts if '/FontDescriptor'in f and '/FontFile2'in f['/FontDescriptor']]
    normal=lambda s:re.sub(r'\s+','',s)
    full_text=normal(pdf.pages[0].extract_text())
    expected=copy['intro']+copy['slugs']['paragraphs']+[copy['slugs']['caption']]+copy['aphids']['paragraphs']+[copy['fences']['intro'],copy['fences']['rabbit'][units],copy['fences']['deer'][units]]
    missing=[t for t in expected if normal(t)not in full_text]
    violations=[]
    if missing:violations.append('Source paragraphs not found in extracted PDF text')
    if len(embedded)!=3:violations.append('Expected three embedded native font faces')
    if bounds['bottom']>232.02:violations.append('Footer passes the 8 mm bottom margin')
    if footer_gap<3:violations.append('Source-to-footer clearance below 3 mm')
    if source_top-bottom<3*MM:violations.append('Content is too close to the source line')
    for b in blocks:
        if b['x']<left/MM-.01 or b['right']>(left+width)/MM+.1:violations.append('Horizontal block overflow: '+b['text'][:40])
    if len(pdf.pages)!=1:violations.append('Not one page')
    return {'units':units,'side':side,'output':str(output),'sha256':SHA(output),'render':str(render),'pages':len(pdf.pages),
            'trim_mm':[185,240],'body_pt':body_size,'body_leading_pt':body_leading,'intro_pt':10.125,
            'content_bottom_mm':bottom/MM,'source_gap_mm':(source_top-bottom)/MM,
            'actual_text_bounds_mm':bounds,'actual_font_sizes_pt':sizes,'violations':violations,'blocks':blocks,'text':text}

checks=[draw('imperial'),draw('metric')]
result={'date':'2026-11-29','status':'Draft; awaiting visual and author review','copy_sha256':SHA(COPY),
        'fonts':{p.name:SHA(p)for p in FONTS.glob('*.ttf')},'editions':checks}
(D/'CHECKS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
for c in checks:print(json.dumps({k:c[k]for k in ['units','output','pages','content_bottom_mm','source_gap_mm','violations']}))
if any(c['violations']for c in checks):raise SystemExit(1)
