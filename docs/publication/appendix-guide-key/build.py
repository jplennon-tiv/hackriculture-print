"""Build the unit-neutral appendix proposal from retained calendar data and live palette."""
from pathlib import Path
import json, hashlib, shutil, re
from xml.sax.saxutils import escape
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.colors import HexColor, Color
from pypdf import PdfReader
import pypdfium2 as pdfium
import pdfplumber

D=Path(__file__).resolve().parent
R=D.parents[2]
O=R/'output/pdf/appendix-guide-key'
S=R.parent/'hackriculture-resources/summaries/appendix-guide-key'
P=R/'docs/publication/overnight-2026-11-19/openings/page-9-index-review/selected-thumbnails/PANEL-COPY.json'
F=R/'docs/publication/artwork-proposals/2026-11-24-section-opener-layered-masters-01/Fonts-Source'
MM=72/25.4;W,H=185*MM,240*MM
INK='#173e2c';GREEN='#064d32';ORANGE='#a44007';PAPER='#fff8e9'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for name,file in [('Body','Nunito.ttf'),('Bold','Nunito-Bold.ttf'),('Display','Lilita.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(F/file)))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold',italic='Body',boldItalic='Bold')
copy=json.loads((S/'copy.json').read_text());panel=json.loads(P.read_text())
themes=json.loads((R/'src/print/familyThemes.json').read_text())
assert list(copy['examples'])==[t['group']for t in themes]
O.mkdir(parents=True,exist_ok=True);(D/'source').mkdir(exist_ok=True)
shutil.copyfile(S/'copy.json',D/'source/copy.json')
shutil.copyfile(P,D/'source/CALENDAR.json')

def build(side='recto',folio=None):
    suffix='-Verso' if side=='verso' else ''
    out=O/f'Vegetable-Guru-Appendix-Calendar-and-Colours{suffix}.pdf'
    c=Canvas(str(out),pagesize=(W,H),pageCompression=1,invariant=1)
    c.setTitle('The Vegetable Guru — Appendix — calendar and colour key')
    c.setAuthor('John Lennon');c.setSubject('Draft appendix before the index; final folio not assigned')
    c.setFillColor(HexColor(PAPER));c.rect(0,0,W,H,fill=1,stroke=0)
    left=17 if side=='recto' else 8;blocks=[];calendar_cells=[];swatches=[]
    def box(x,y,w,h,colour,r=0):
        c.setFillColor(HexColor(colour)if isinstance(colour,str)else colour)
        if r:c.roundRect(x*MM,H-(y+h)*MM,w*MM,h*MM,r*MM,fill=1,stroke=0)
        else:c.rect(x*MM,H-(y+h)*MM,w*MM,h*MM,fill=1,stroke=0)
    def text(value,x,y,size=9.45,font='Body',colour=INK,align='left'):
        c.setFont(font,size);c.setFillColor(HexColor(colour));tw=pdfmetrics.stringWidth(value,font,size)
        if align=='right':x-=tw/MM
        elif align=='centre':x-=tw/MM/2
        c.drawString(x*MM,H-y*MM-size*.82,value)
        blocks.append({'text':value,'x':x,'y':y,'right':x+tw/MM,'bottom':y+size/MM,'font_pt':size})
        return y+size/MM
    def para(value,x,y,w,size=9.45,leading=12.85,colour=INK):
        style=ParagraphStyle('p',fontName='Body',fontSize=size,leading=leading,textColor=HexColor(colour))
        p=Paragraph(value,style);_,h=p.wrap(w*MM,H);p.drawOn(c,x*MM,H-y*MM-h)
        blocks.append({'text':value,'x':x,'y':y,'right':x+w,'bottom':y+h/MM,'font_pt':size})
        return y+h/MM
    text(copy['running_title'],left,12,7.5,'Bold')
    text(copy['title'][0],left,18,31.5,'Display',GREEN)
    tx=left+pdfmetrics.stringWidth(copy['title'][0],'Display',31.5)/MM+2
    text(copy['title'][1],tx,20.6,22.5,'Display',ORANGE)

    # Exact retained calendar states, wording, palette and 160 x 66 mm geometry.
    py=33;px=left
    box(px,py,160,66,'#ffe1b7',4)
    text('1. '+panel['heading'],px+3,py+3,17.25,'Display')
    cx,cy=px+3,py+13
    box(cx,cy,92,35,panel['palette']['background'],3)
    text(panel['exampleTitle'],cx+3,cy+2,12.5,'Display',PAPER)
    gx=cx+29;step=60/12
    for i,m in enumerate('JFMAMJJASOND'):text(m,gx+(i+.5)*step,cy+9,8.5,'Bold',PAPER,'centre')
    for j,row in enumerate(panel['rows']):
        y=cy+14+j*4.5;text(row['label'],cx+3,y,8.5,'Bold',PAPER)
        harvest=row['label']=='HARVEST'
        for i,state in enumerate(row['months']):
            colour=(panel['palette']['usualHarvest' if harvest else 'usualStart'] if state=='usual' else panel['palette']['lessUsualHarvest' if harvest else 'lessUsualStart'] if state=='extra' else Color(1,1,1,alpha=21/255))
            box(gx+i*step,y+1.5/MM,step-1.3/MM,2.7,colour,1.35)
            calendar_cells.append({'row':row['label'],'month':i+1,'state':state})
    lx=px+100
    text('Usual',px+127,py+14,9,'Bold');text('Less usual',px+142,py+14,9,'Bold')
    for j,label in enumerate(panel['legendRows']):
        y=py+20+j*6;text(label,lx,y,10.5)
        box(px+128,y+2/MM,10,3,panel['palette']['usualStart' if j==0 else 'usualHarvest'],1.5)
        box(px+145,y+2/MM,10,3,panel['palette']['lessUsualStart' if j==0 else 'lessUsualHarvest'],1.5)
    para(escape(panel['qualification']),lx,py+33,57,10.5,13.65)
    panel_bottom=para(escape(panel['otherRows']),px+3,py+50,154,10.5,13.65)
    assert panel_bottom<=py+66

    y=105
    text(copy['colour_heading'],left,y,16.5,'Display',GREEN);y+=7.1
    y=para(escape(copy['colour_intro']),left,y,160)+2
    key_top=y
    for i,t in enumerate(themes):
        x=left+(i%2)*82;y=key_top+(i//2)*12
        # Page-paper field, pale-panel inset and heading colour are sourced live.
        box(x,y,78,10.5,t['paper'],1.4)
        c.setLineWidth(.45);c.setStrokeColor(HexColor('#c8cbb7'));c.roundRect(x*MM,H-(y+10.5)*MM,78*MM,10.5*MM,1.4*MM,fill=0,stroke=1)
        box(x+1.2,y+1.2,4.3,8.1,t['soft'],.8)
        box(x+1.2,y+1.2,1.3,8.1,t['accent'],.5)
        text(t['group'],x+7.2,y+.5,11,'Bold',t['deep'])
        text(copy['examples'][t['group']],x+7.2,y+5.1,8.8,'Body',t['ink'])
        swatches.append({'group':t['group'],'colours':{k:t[k]for k in ['deep','accent','soft','paper']}})
    y=key_top+48+4
    text(copy['rotation_heading'],left,y,13.5,'Display',GREEN);y+=6
    y=para(escape(copy['rotation_intro']),left,y,160)
    for p in copy['rotation_examples']:
        y+=1.5;y=para(escape(p),left,y,160)
    content_bottom=y
    para(escape(copy['source_note']),left,222,160,6.8,8.5,'#53613d')
    text('APPENDIX',left,229,7.35,'Bold')
    text(str(folio)if folio else 'TRIAL',left+160,229,7.35,'Bold',align='right')
    c.showPage();c.save()
    doc=pdfium.PdfDocument(str(out));doc[0].render(scale=2).to_pil().save(out.with_suffix('.png'))
    pdf=PdfReader(out);norm=lambda s:re.sub(r'\s+','',s);actual=norm(pdf.pages[0].extract_text())
    expected=[panel['otherRows'],panel['qualification'],copy['colour_intro'],copy['rotation_intro'],*copy['rotation_examples'],*copy['examples'].keys(),*copy['examples'].values()]
    missing=[v for v in expected if norm(v)not in actual]
    fonts=[v.get_object()for v in pdf.pages[0]['/Resources']['/Font'].values()]
    embedded=[str(f['/BaseFont'])for f in fonts if '/FontDescriptor'in f and '/FontFile2'in f['/FontDescriptor']]
    with pdfplumber.open(out)as p:
        chars=p.pages[0].chars
        bounds={k:fn(v)/MM for k,v,fn in [('left',[c['x0']for c in chars],min),('right',[c['x1']for c in chars],max),('bottom',[c['bottom']for c in chars],max)]}
    violations=[]
    if len(pdf.pages)!=1:violations.append('Not one page')
    if missing:violations.append('Missing source text')
    if len(embedded)!=3:violations.append('Missing embedded font')
    if content_bottom>219:violations.append('Less than 3 mm content/source clearance')
    if any(b['x']<left-.02 or b['right']>left+160+.02 for b in blocks):violations.append('Horizontal overflow')
    return {'side':side,'pdf':str(out),'sha256':sha(out),'pages':len(pdf.pages),'trim_mm':[185,240],'unit_neutral':True,'content_bottom_mm':content_bottom,'source_gap_mm':222-content_bottom,'bounds_mm':bounds,'embedded_fonts':embedded,'violations':violations,'calendar_cells':calendar_cells,'swatches':swatches,'blocks':blocks}

if __name__=='__main__':
    checks=[build('recto'),build('verso')]
    report={'date':'2026-11-29','status':'Draft; awaiting author review (see VISUAL-REVIEW.json)','source_hashes':{str(p):sha(p)for p in [S/'copy.json',P,R/'src/print/familyThemes.json']},'pages':checks}
    (D/'CHECKS.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    for c in checks:print(json.dumps({k:c[k]for k in ['side','pages','content_bottom_mm','source_gap_mm','violations']}))
    if any(c['violations']for c in checks):raise SystemExit(1)
