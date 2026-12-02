"""Separate colour-comparison proof. Never writes live palette or book PDFs."""
from pathlib import Path
import hashlib, json
from copy import deepcopy
from xml.sax.saxutils import escape
from PIL import Image
import pypdfium2 as pdfium
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from pypdf import PdfReader

D = Path(__file__).resolve().parent
R = D.parents[3]
O = R / 'output/pdf/colour-review-2026-11-30'
O.mkdir(parents=True, exist_ok=True)
OLD = R / 'docs/publication/group-rotation-revision-2026-11-29'
old_file = OLD / 'palette/PRIOR-PALETTES.json'
new_file = R / 'src/print/familyThemes.json'
before_pdf = R / 'output/pdf/interior-refresh-2026-11-29/Vegetable-Guru-Interior-Refresh-2026-11-29.pdf'
after_pdf = R / 'output/pdf/group-rotation-revision-2026-11-29/Vegetable-Guru-Interior-Seven-Groups-2026-11-29.pdf'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
protected = {str(p): sha(p) for p in [old_file, new_file, before_pdf, after_pdf]}
old = json.loads(old_file.read_text())
new = json.loads(new_file.read_text())
fonts = R / 'docs/publication/artwork-proposals/2026-11-24-section-opener-layered-masters-01/Fonts-Source'
for name, filename in [('Body','Nunito.ttf'),('Bold','Nunito-Bold.ttf'),('Display','Lilita.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(fonts/filename)))

W, H = 1190.551, 841.89  # A3 landscape: actual-page comparisons almost at book size.
INK = '#173e2c'
PDF = O / 'Vegetable-Guru-Category-Colour-Review.pdf'
c = Canvas(str(PDF), pagesize=(W,H), invariant=1, pageCompression=1)
c.setTitle('The Vegetable Guru — old and new category colours')
c.setAuthor('John Lennon')
c.setSubject('Separate review only: historic colours, current candidate, and unapplied colour options. No book refresh.')

def rect(x,y,w,h,colour,stroke=None,r=0):
    c.setFillColor(HexColor(colour))
    c.setStrokeColor(HexColor(stroke or colour))
    if r: c.roundRect(x,H-y-h,w,h,r,fill=1,stroke=bool(stroke))
    else: c.rect(x,H-y-h,w,h,fill=1,stroke=bool(stroke))

def text(s,x,y,size=12,font='Body',colour=INK):
    c.setFont(font,size);c.setFillColor(HexColor(colour));c.drawString(x,H-y-size,s)

def para(s,x,y,w,size=12,font='Body',colour=INK,leading=None,max_h=None):
    p=Paragraph(s,ParagraphStyle('p',fontName=font,fontSize=size,leading=leading or size*1.2,textColor=HexColor(colour)))
    _,h=p.wrap(w,800)
    if max_h is not None: assert h<=max_h,(s,h,max_h)
    p.drawOn(c,x,H-y-h)
    return h

def header(title,sub):
    rect(0,0,W,H,'#ffffff')
    text(title,36,25,28,'Display')
    para(sub,36,63,W-72,12,max_h=30)

def footer(n,extra='Review only • no palette or book files changed'):
    text(extra,36,H-29,10,colour='#59675f')
    text(str(n),W-45,H-29,10,'Bold')

def strip(t,x,y,w=543,h=75,paper_label=''):
    rect(x,y,w,h,t['paper'],'#d8dcd6',7)
    text(t['group'],x+14,y+8,14,'Bold',t['deep'])
    text(t['name'],x+14,y+30,11,colour=t['ink'])
    text(paper_label,x+14,y+48,10,colour=t['ink'])
    rect(x+w-164,y+13,150,h-26,t['soft'],r=5)
    text('Panel colour',x+w-152,y+20,10,'Bold',t['deep'])
    text('Heading and body',x+w-152,y+37,9,colour=t['ink'])
    rect(x+w-23,y+7,9,9,t['accent'],r=1)

header('Old categories and colours / the current revision',
       'Saved design palettes, shown with their page paper, panels and lettering. Category names have changed, so the two columns are not a one-to-one map.')
text('BEFORE • EIGHT CATEGORIES',36,104,13,'Bold')
text('29 NOVEMBER • SEVEN CATEGORIES',611,104,13,'Bold')
old_paper = {'salads':'Pale sage paper','onions':'Pale rose-white paper','stalks':'Pale green-grey paper'}
for i,t in enumerate(old): strip(t,36,132+i*81,paper_label=old_paper.get(t['id'],'Warm cream paper'))
for i,t in enumerate(new): strip(t,611,132+i*81,paper_label='Warm cream paper')
rect(611,132+7*81,543,75,'#f7f8f6','#d8dcd6',7)
para('<b>What was lost</b><br/>The three pale coloured papers became cream. Body ink was also standardised. Some original calendar colours remain.',625,712,510,11,max_h=61)
footer(1,'Design swatches above; unchanged PDF page views follow. Screen comparison, not a print colour measurement.')
c.showPage()

before=pdfium.PdfDocument(str(before_pdf));after=pdfium.PdfDocument(str(after_pdf))
pairs=[
    dict(crop='Garlic',old_folio=54,new_folio=48,old='Onion Family • plum with rose-white paper',new='Roots & Onions • orange with cream paper',note='The orange headings now sit beside the retained plum calendar.'),
    dict(crop='Lettuce',old_folio=62,new_folio=56,old='Salads & Leaves • jade with pale sage paper',new='Salads & Leafy Crops • teal with cream paper',note='The earlier green-tinted page has become cream.'),
    dict(crop='Asparagus',old_folio=12,new_folio=90,old='Stalks & Shoots • teal with green-grey paper',new='Perennials & Mushrooms • slate with cream paper',note='The category and paper changed; the original teal calendar remains.')
]
renders=[]
for number,p in enumerate(pairs,2):
    header(p['crop']+' — the actual pages, side by side',p['note'])
    text('BEFORE  /  '+p['old']+'  /  page '+str(p['old_folio']),42,95,11,'Bold')
    text('29 NOVEMBER  /  '+p['new']+'  /  page '+str(p['new_folio']),639,95,11,'Bold')
    paths=[]
    for label,doc,folio in [('old',before,p['old_folio']),('new',after,p['new_folio'])]:
        output=O/f'{p["crop"].lower()}-{label}.png'
        im=doc[folio-1].render(scale=1.7).to_pil();im.save(output)
        paths.append(output)
        pixel=im.getpixel((int(4*72/25.4*1.7),int(130*72/25.4*1.7)))[:3]
        p[label+'_paper_rgb']='#'+''.join(f'{v:02x}'for v in pixel)
    for x,path in zip([42,639],paths):
        c.drawImage(str(path),x,H-120-660,width=660*185/240,height=660,mask='auto')
    footer(number,'Unaltered page renders. Folios are those in the two existing PDFs; the staged A–Z rollback is not rendered here.')
    c.showPage();renders.append(paths)

papers=['#f2f5e3','#edf3e8','#fbefe8','#fcf4df','#fff2e3','#f1f6f2','#f0f3f7']
names=['Pale olive','Pale leaf green','Soft peach','Pale straw','Pale apricot','Cool green-grey','Blue-grey']
options=[]
for i,(t,p,n) in enumerate(zip(new,papers,names),1):
    options.append(dict(number=i,theme={**deepcopy(t),'paper':p},label=n,scope='Existing new accent/panel colours; only the page paper changes.'))
plum=next(t for t in old if t['id']=='onions');earth=next(t for t in old if t['id']=='other')
options.append(dict(number=8,theme={**plum,'group':'Roots & Onions','paper':'#faf3f6','ink':INK},label='Onion plum with forest text',scope='Alternative to 5: old onion heading/panel palette and rose-white paper, with forest body text.'))
options.append(dict(number=9,theme={**earth,'group':'Perennials & Mushrooms','paper':'#f6f0e7','ink':INK},label='Alternative to 7: warm earth',scope='Alternative heading/panel palette and oatmeal paper.'))
header('Possible next palettes — options only',
       '1–7 keep the current new accents and introduce coordinated pale papers. Compare 5 with 8, and 7 with 9. These are colour mock-ups, not revised book pages.')
for i,opt in enumerate(options):
    col,row=i%3,i//3;x=36+col*379;y=119+row*222;w,h=361,205;t=opt['theme']
    rect(x,y,w,h,t['paper'],'#d0d8d0',8)
    rect(x+13,y+12,29,29,t['deep'],r=14)
    text(str(opt['number']),x+22,y+15,16,'Bold','#ffffff')
    para(escape(t['group']),x+52,y+12,w-65,13,'Bold',t['deep'],max_h=34)
    text(opt['label'],x+15,y+53,11,'Bold',t['deep'])
    text('Growing guide',x+15,y+79,23,'Display',t['deep'])
    text('Readable text on lightly tinted paper.',x+15,y+112,12,colour=t['ink'])
    rect(x+13,y+141,w-26,50,t['soft'],r=5)
    text('Supporting panel',x+25,y+150,12,'Bold',t['ink'])
    text('The page and panel should feel related.',x+25,y+168,11,colour=t['ink'])
    rect(x+w-30,y+88,10,10,t['accent'],r=2)
footer(5,'Choose the overall combination first. Calendar panels and small rules can then be coordinated without changing timing signals.')
c.save()

def luminance(h):
    rgb=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    rgb=[v/12.92 if v<=.04045 else((v+.055)/1.055)**2.4 for v in rgb]
    return sum(a*b for a,b in zip(rgb,[.2126,.7152,.0722]))
def contrast(a,b):
    a,b=sorted([luminance(a),luminance(b)])
    return (b+.05)/(a+.05)
checks=[]
for opt in options:
    t=opt['theme'];row=dict(option=opt['number'],body_on_paper=contrast(t['ink'],t['paper']),heading_on_paper=contrast(t['deep'],t['paper']),body_on_panel=contrast(t['ink'],t['soft']),heading_on_panel=contrast(t['ink'],t['soft']))
    assert min(v for k,v in row.items()if k!='option')>=4.5,row
    checks.append(row)
assert len(PdfReader(PDF).pages)==5
doc=pdfium.PdfDocument(str(PDF))
previews=[]
for idx,name in [(0,'01-old-and-new-palettes.png'),(4,'02-tinted-paper-options.png')]:
    path=O/name;doc[idx].render(scale=1.5).to_pil().save(path);previews.append(path)
# A compact visual overview; the PDF retains near-full-size before/after pairs.
overview=Image.new('RGB',(1800,1300),'white')
from PIL import ImageDraw,ImageFont
draw=ImageDraw.Draw(overview)
bf=ImageFont.truetype(str(fonts/'Nunito-Bold.ttf'),30)
sf=ImageFont.truetype(str(fonts/'Nunito.ttf'),22)
draw.text((32,20),'Actual page colours: before and 29 November',font=bf,fill=INK)
for i,(p,paths) in enumerate(zip(pairs,renders)):
    x=30+i*594;draw.text((x,78),p['crop'],font=bf,fill=INK)
    draw.text((x,124),'Before',font=sf,fill=INK);draw.text((x+282,124),'29 November',font=sf,fill=INK)
    for j,path in enumerate(paths):
        im=Image.open(path).convert('RGB');im.thumbnail((270,1000),Image.Resampling.LANCZOS)
        overview.paste(im,(x+j*282,166))
    words=p['note'].split();lines=[];line=''
    for word in words:
        if draw.textlength(line+' '+word,font=sf)>540:lines.append(line);line=word
        else:line=(line+' '+word).strip()
    lines.append(line)
    for k,line in enumerate(lines):draw.text((x,550+k*29),line,font=sf,fill=INK)
overview=overview.crop((0,0,1800,690));overview.save(O/'03-actual-page-comparison.png')
previews.append(O/'03-actual-page-comparison.png')
assert all(sha(Path(p))==s for p,s in protected.items())
data=dict(date='2026-11-30',status='REVIEW_ONLY_NO_SELECTION_APPLIED',old_palettes=old,current_palettes=new,options=options,actual_page_pairs=pairs,protected_inputs=protected,checks=dict(pages=5,source_files_unchanged=True,book_rebuilt=False,live_palette_modified=False,option_contrast=checks,panel_caption_ink='Common forest ink used in option panels. The unchanged ochre deep colour has 4.14:1 contrast on its soft panel; review smaller text when implementing a selected palette.',visual_review='pending'),pdf=dict(path=str(PDF),sha256=sha(PDF),bytes=PDF.stat().st_size),preview_paths=[str(p)for p in previews])
(D/'REVIEW.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(dict(pdf=data['pdf'],pages=5,previews=data['preview_paths'],minimum_option_text_contrast=min(v for x in checks for k,v in x.items()if k!='option')),indent=2))
