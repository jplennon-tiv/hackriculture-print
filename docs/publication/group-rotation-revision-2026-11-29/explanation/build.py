"""Native-font Rotation & planning and Appendix working pages.

All seven groups, rotation assignments and colour tokens are read from their
shared owners. The existing calendar and the five selected photographs are
retained. New words/layouts remain review material; this does not promote them.
"""
from pathlib import Path
from collections import Counter
from xml.sax.saxutils import escape
import argparse, hashlib, json, math, re
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor, Color
from pypdf import PdfReader, PdfWriter
import pypdfium2 as pdfium

D=Path(__file__).resolve().parent
R=D.parents[3]
DATA=R.parent/'hackriculture-data'
O=R/'output/pdf/group-rotation-revision-2026-11-29/explanation'
F=R/'docs/publication/artwork-proposals/2026-11-24-section-opener-layered-masters-01/Fonts-Source'
CALENDAR=R/'docs/publication/overnight-2026-11-19/openings/page-9-index-review/selected-thumbnails/PANEL-COPY.json'
MM=72/25.4; W=185*MM; H=240*MM
PAPER='#fff8e9'; INK='#173e2c'; GREEN='#064d32'; ORANGE='#a44007'; RULE='#d4d6bf'
for name,fn in [('Body','Nunito.ttf'),('Bold','Nunito-Bold.ttf'),('Display','Lilita.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(F/fn)))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold',italic='Body',boldItalic='Bold')

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

copy=json.loads((D/'copy.json').read_text())
scheme=json.loads((DATA/'growing_rotation.json').read_text())
membership=json.loads((DATA/'vegetable_groups.json').read_text())
themes={t['id']:t for t in json.loads((R/'src/print/familyThemes.json').read_text())}
groups={g['id']:g for g in scheme['groups']}
stages={s['number']:s for s in scheme['stages']}
calendar=json.loads(CALENDAR.read_text())
assert set(groups)==set(themes)
assert [g['label'] for g in groups.values()]==list(membership)
assert sum(len(v) for v in membership.values())==44
assert len(set(n for v in membership.values() for n in v))==44
assert all(groups[k]['rotation_stage']==n for n,s in stages.items() for k in s['group_ids'])

PHOTO_BASE=R/'docs/publication/overnight-2026-11-19/techniques'
photos={
 'peas':{'file':R/'generated_images/exec-f9517289-97e8-4382-9874-4c9fd7adef00.png','crop':[0,385,1024],'sha256':'b01ac3a176b942611bf9dbfe00df9f7981b53c596c385d0e593c39245fd385a8'},
 'cabbage':{'file':R/'generated_images/exec-0a84ba14-c49c-4943-80b4-766ca8dc1abc.png','crop':[0,245,1024],'sha256':'85951c84f77483cdccf6f0d4538fe9049a9e45c7169a0a30b2b4d3403606202f'},
 'carrots':{'file':PHOTO_BASE/'page-150-crop-review/Carrots-Square.png','crop':[0,0,1254],'sha256':'79fcfc2743dbd43bade81031694bc5499cc676dc42e320610c66606852d13e4e'},
 'beans':{'file':PHOTO_BASE/'page-151-same-bed-review/supplied-photo-revision/Broad-Beans-Supplied.png','crop':[245,0,1672],'sha256':'c06344c711a75ce97b5f582a0c94b8c2038d868ab92ec82018926287292714d5'},
 'kale':{'file':PHOTO_BASE/'page-151-same-bed-review/camera-grounded-winter-review/Cavolo-Nero-Early-December.png','crop':[0,0,1254],'sha256':'0f35d7cc13c77859d90c5fa40199cc89c9df839b6b19429d847938aee6c54252'}
}
for p in photos.values(): assert sha(p['file'])==p['sha256'],p['file']
# Bind artwork to the final approval chain, not earlier experimental seed files.
PHOTO_APPROVALS=[PHOTO_BASE/'page-150-crop-review/SQUARE-ARTWORK.json',PHOTO_BASE/'page-151-same-bed-review/camera-grounded-winter-review/APPROVAL.json']
for key,approved in zip(['peas','cabbage','carrots'],json.loads(PHOTO_APPROVALS[0].read_text())['artwork']):
    assert photos[key]['file']==R/approved['master']
    assert photos[key]['sha256']==approved['master_sha256']
    assert photos[key]['crop']==approved['square_crop_xy_side_px']
for key,approved in zip(['beans','kale'],json.loads(PHOTO_APPROVALS[1].read_text())['photos']):
    assert photos[key]['file']==R/approved['master']
    assert photos[key]['sha256']==approved['sha256']
    assert photos[key]['crop']==approved.get('square_crop_xy_side_px',[0,0,min(Image.open(photos[key]['file']).size)])

FRIENDLY={
 'Bean, Broad':'Broad beans','Bean, French':'French beans','Bean, Runner':'runner beans','Pea':'peas',
 'Broccoli':'Broccoli','Brussels Sprouts':'Brussels sprouts','Cabbage':'cabbage','Cauliflower':'cauliflower','Kale':'kale','Kohl Rabi':'kohlrabi','Radish':'radish','Swede':'swede','Turnip':'turnip','Oriental Leaves':'Oriental Leaves',
 'Aubergine':'Aubergines','Capsicum':'capsicums','Potato':'potatoes','Tomato, Greenhouse':'greenhouse tomatoes','Tomato, Outdoor':'outdoor tomatoes',
 'Courgettes and Marrows':'Courgettes and marrows','Cucumber, Greenhouse':'greenhouse cucumbers','Cucumber, Outdoor':'outdoor cucumbers','Squashes and Pumpkins':'squashes and pumpkins','Sweet Corn':'sweetcorn',
 'Beetroot':'Beetroot','Carrot':'carrots','Celeriac':'celeriac','Garlic':'garlic','Leek':'leeks','Onions and Shallots':'onions and shallots','Parsnip':'parsnips','Salsify & Scorzonera':'salsify and scorzonera',
 'Beet, Leaf':'Leaf beet (chard)','Celery':'celery','Chicory':'chicory','Endive':'endive','Florence Fennel':'Florence fennel','Lettuce':'lettuce','Spinach':'spinach',
 'Artichoke, Globe':'Globe artichokes','Artichoke, Jerusalem':'Jerusalem artichokes','Asparagus':'asparagus','Rhubarb':'rhubarb','Mushroom':'mushrooms'
}
assert set(FRIENDLY)==set(n for v in membership.values() for n in v)

class Page:
 def __init__(self,folio,kind,title,params):
    self.folio=folio;self.kind=kind;self.params=params;self.left=17 if folio%2 else 8
    self.out=O/f'{kind}-{folio}.pdf';self.c=Canvas(str(self.out),pagesize=(W,H),pageCompression=1,invariant=1)
    self.c.setTitle(f'The Vegetable Guru — {title}');self.c.setAuthor('John Lennon')
    self.c.setSubject('Working review: seven growing groups and four rotation groups')
    self.blocks=[];self.images=[];self.map_rows=[];self.calendar_cells=[];self.group_rows=[]
    self.box(0,0,185,240,PAPER)
 def format(self,v):return v.format(**self.params)
 def box(self,x,y,w,h,col,r=0,stroke=None):
    self.c.setFillColor(HexColor(col) if isinstance(col,str)else col)
    if stroke:self.c.setStrokeColor(HexColor(stroke));self.c.setLineWidth(.5)
    if r:self.c.roundRect(x*MM,H-(y+h)*MM,w*MM,h*MM,r*MM,fill=1,stroke=bool(stroke))
    else:self.c.rect(x*MM,H-(y+h)*MM,w*MM,h*MM,fill=1,stroke=bool(stroke))
 def text(self,s,x,y,size=9.45,font='Body',col=INK,align='left',role='body'):
    s=self.format(s);tw=pdfmetrics.stringWidth(s,font,size)/MM
    if align=='right':x-=tw
    elif align=='centre':x-=tw/2
    self.c.setFont(font,size);self.c.setFillColor(HexColor(col));self.c.drawString(x*MM,H-y*MM-size*.82,s)
    self.blocks.append({'text':s,'x':x,'y':y,'right':x+tw,'bottom':y+size/MM,'font_pt':size,'font_name':font,'role':role})
    return y+size/MM
 def para(self,s,x,y,w,size=9.45,leading=12.85,col=INK,font='Body',role='body'):
    s=self.format(s);style=ParagraphStyle('p',fontName=font,fontSize=size,leading=leading,textColor=HexColor(col))
    p=Paragraph(escape(s),style);_,h=p.wrap(w*MM,H);p.drawOn(self.c,x*MM,H-y*MM-h)
    self.blocks.append({'text':s,'x':x,'y':y,'right':x+w,'bottom':y+h/MM,'font_pt':size,'font_name':font,'role':role})
    return y+h/MM
 def heading(self,s,y,x=None,w=160,size=15.75,col=GREEN):
    return self.para(s,self.left if x is None else x,y,w,size,size*1.08,col,'Display','heading')
 def rule(self,y):
    self.c.setStrokeColor(HexColor(RULE));self.c.setLineWidth(.45);self.c.line(self.left*MM,H-y*MM,(self.left+160)*MM,H-y*MM)
 def arrow(self,x,y,w=6):
    self.c.setStrokeColor(HexColor(ORANGE));self.c.setFillColor(HexColor(ORANGE));self.c.setLineWidth(1.3)
    self.c.line(x*MM,H-y*MM,(x+w-1.8)*MM,H-y*MM)
    q=self.c.beginPath();q.moveTo((x+w)*MM,H-y*MM);q.lineTo((x+w-2.1)*MM,H-(y-1.5)*MM);q.lineTo((x+w-2.1)*MM,H-(y+1.5)*MM);q.close();self.c.drawPath(q,fill=1,stroke=0)
 def header(self,running,main,sub):
    self.text(running,self.left,12,7.5,'Bold',role='running')
    self.text(main,self.left,19,31.5,'Display',GREEN,role='heading')
    x=self.left+pdfmetrics.stringWidth(main,'Display',31.5)/MM+2
    self.text(sub,x,21.6,22.5,'Display',ORANGE,role='heading')
    return 34
 def photo(self,key,x,y,side):
    p=photos[key];iw,ih=Image.open(p['file']).size;cx,cy,cs=p['crop'];scale=side*MM/cs
    self.c.saveState();clip=self.c.beginPath();clip.rect(x*MM,H-(y+side)*MM,side*MM,side*MM);self.c.clipPath(clip,stroke=0,fill=0)
    self.c.drawImage(str(p['file']),x*MM-cx*scale,H-(y+side)*MM-(ih-cy-cs)*scale,width=iw*scale,height=ih*scale,mask='auto')
    self.c.restoreState()
    self.images.append({'key':key,'file':str(p['file']),'sha256':p['sha256'],'crop':p['crop'],'x':x,'y':y,'side_mm':side})
 def number(self,n,x,y,diameter=7):
    self.c.setFillColor(HexColor(GREEN));self.c.circle((x+diameter/2)*MM,H-(y+diameter/2)*MM,diameter*MM/2,stroke=0,fill=1)
    self.text(str(n),x+diameter/2,y+(diameter-10.5/MM)/2-.2,10.5,'Bold',PAPER,'centre')
 def rotation_map(self,y,width=160,labelsize=10.5,compact=False):
    for n,stage in stages.items():
      ids=stage['group_ids'];h=(6.0 if len(ids)==1 else 10.7) if compact else (8 if len(ids)==1 else 13)
      self.number(n,self.left,y+(h-6)/2,6)
      for j,k in enumerate(ids):
        t=themes[k];ty=y+(.6 if compact else 1)+j*(4.8 if compact else 5.5)
        self.box(self.left+10,ty+.45,3,3.5,t['accent'],.7)
        self.text(groups[k]['label'],self.left+16,ty,labelsize,'Bold',t['deep'])
      self.map_rows.append({'rotation_group':n,'group_ids':ids,'y':y,'height':h})
      y+=h
    return y
 def matrix(self,y,rowh=7.7):
    x=self.left;w=160;cw=36;yearw=16
    self.box(x,y,w,rowh,'#e5e8d1')
    self.text('Year',x+yearw/2,y+2,9.45,'Bold',align='centre')
    for j,bed in enumerate('ABCD'):self.text('Bed '+bed,x+yearw+(j+.5)*cw,y+2,9.45,'Bold',align='centre')
    matrix=[];current=[1,2,3,4]
    for i in range(4):
      yy=y+(i+1)*rowh;self.box(x,yy,yearw,rowh,'#e5e8d1');self.text(str(i+1),x+yearw/2,yy+2.1,10.5,'Bold',align='centre')
      row=[]
      for j,n in enumerate(current):
        xx=x+yearw+j*cw;ids=stages[n]['group_ids']
        for k,g in enumerate(ids):self.box(xx+k*cw/len(ids),yy,cw/len(ids),rowh,themes[g]['soft'])
        self.text(str(n),xx+cw/2,yy+1.75,12,'Bold',align='centre');row.append(n)
      matrix.append(row);current=[stages[n]['next_stage']for n in current]
    self.matrix_rows=matrix
    return y+5*rowh
 def compact_key(self,y):
    # Repeat all four exact definitions in three lines, leaving room for instructions.
    for n in [1,2]:
      xx=self.left+(n-1)*80;k=stages[n]['group_ids'][0];t=themes[k]
      self.text(str(n),xx,y,9.45,'Bold');self.box(xx+5,y+.4,2.4,2.4,t['accent'],.5)
      self.text(groups[k]['label'],xx+9,y,9.45,'Bold',t['deep'])
    for row,n in enumerate([3,4],1):
      yy=y+row*4.8;self.text(str(n),self.left,yy,9.45,'Bold');xx=self.left+5
      for i,k in enumerate(stages[n]['group_ids']):
        t=themes[k]
        if i:self.text('+',xx,yy,9.45,'Bold');xx+=5
        self.box(xx,yy+.4,2.4,2.4,t['accent'],.5);xx+=4
        label=groups[k]['label'];self.text(label,xx,yy,9.45,'Bold',t['deep']);xx+=pdfmetrics.stringWidth(label,'Bold',9.45)/MM+3
    return y+14.4
 def finish(self,source,content_bottom):
    self.content_bottom=content_bottom
    self.para(source,self.left,222,160,7.04,8.9,'#53613d',role='source')
    self.text('GROWING TECHNIQUES'if self.kind.startswith('Rotation')else'APPENDIX',self.left,230,7.35,'Bold',role='footer')
    self.text(str(self.folio),self.left+160,230,7.35,'Bold',align='right',role='footer')
    self.c.showPage();self.c.save()
    reader=PdfReader(self.out);text=reader.pages[0].extract_text()
    norm=lambda s:re.sub(r'\s+','',s)
    missing=[b['text']for b in self.blocks if norm(b['text'])not in norm(text)]
    violations=[]
    if content_bottom>218.8:violations.append(f'Content ends at {content_bottom:.2f}mm; must not exceed218.8')
    for b in self.blocks:
      if b['x']<self.left-.1 or b['right']>self.left+160+.1:violations.append('Horizontal overflow: '+b['text'])
      if b['y']<8 or b['bottom']>234:violations.append('Vertical overflow: '+b['text'])
    if missing:violations.append('Missing expected text: '+repr(missing))
    for b in self.blocks:
      glyphs=pdfmetrics.getFont(b['font_name']).face.charWidths
      missing_glyphs=sorted({ch for ch in b['text'] if not ch.isspace() and ord(ch) not in glyphs})
      if missing_glyphs:violations.append('Missing glyphs in '+b['font_name']+': '+repr(missing_glyphs))
    if content_bottom>219:violations.append('Less than 3mm clear space before source note')
    used_fonts=[]
    def vf(t,cm,tm,font,size):
      if t.strip()and font is not None:
        descriptor=font.get('/FontDescriptor')
        embedded=bool(descriptor and any(k in descriptor.get_object()for k in ['/FontFile','/FontFile2','/FontFile3']))
        used_fonts.append((str(font.get('/BaseFont')),embedded))
    reader.pages[0].extract_text(visitor_text=vf)
    if any(not e for _,e in used_fonts):violations.append('Displayed font is not embedded')
    pdfium.PdfDocument(str(self.out))[0].render(scale=2).to_pil().save(self.out.with_suffix('.png'))
    return {'folio':self.folio,'kind':self.kind,'pdf':str(self.out),'sha256':sha(self.out),'content_bottom_mm':round(content_bottom,2),'font_pt_min_body':min(b['font_pt']for b in self.blocks if b['role']=='body'),'violations':violations,'displayed_fonts':sorted(set(used_fonts)),'images':self.images,'rotation_map':self.map_rows,'matrix':getattr(self,'matrix_rows',None),'calendar_cells':self.calendar_cells,'group_rows':self.group_rows,'blocks':self.blocks}

def rotation_first(params):
    t=copy['rotation'];p=Page(params['rotation_start'],'Rotation',t['title'][1],params);x=p.left
    y=p.header(t['running_title'],*t['title']);y=p.para(t['lead'],x,y,160,10.12,13.45)+3
    p.box(x,y,160,40,'#e8edcf',3)
    p.heading(t['photo_heading'],y+3,x+4,50,15.75)
    p.para(t['photo_text'],x+4,y+11,50,9.45,12.3)
    for i,(key,name,gid)in enumerate([('peas','Peas','peas-beans'),('cabbage','Cabbages','brassicas'),('carrots','Carrots','roots-onions')]):
      px=x+61+i*33
      p.text('GROUP '+str(groups[gid]['rotation_stage']),px+12,y+3,8.25,'Bold',themes[gid]['deep'],'centre')
      p.photo(key,px,y+8,24);p.text(name,px+12,y+33,12.75,'Display',GREEN,'centre')
    y+=44
    e=[]
    for i,(head,body)in enumerate([(t['record_heading'],t['record']),(t['cooperation_heading'],t['cooperation'])]):
      xx=x+i*84.5;yy=p.heading(head,y,xx,75.5);e.append(p.para(body,xx,yy+1.4,75.5))
    y=max(e)+3
    y=p.heading(t['mapping_heading'],y)+1.4;y=p.rotation_map(y,labelsize=10.0,compact=True)
    outside=themes['perennials-mushrooms']
    p.box(x+10,y+1.05,3,3.5,outside['accent'],.7)
    p.text(groups['perennials-mushrooms']['label']+' — '+t['outside_caption'],x+16,y+.6,10.0,'Bold',outside['deep'])
    y+=7.0
    y=p.para(t['mapping_caption'],x,y+1.2,160,9.45,12.3)+3
    p.box(x,y,0.85,23.5,ORANGE)
    yy=p.heading(t['disease_heading'],y,x+3.5,156.5)
    y=p.para(t['disease'],x+3.5,yy+1.4,156.5)
    return p.finish(t['source_note'],y)

def rotation_second(params):
    t=copy['rotation'];p=Page(params['rotation_end'],'Rotation',t['title'][1],params);x=p.left
    y=p.header(t['running_title'],*t['title'])
    p.box(x,y,160,42,'#e8edcf',3);p.heading(t['succession_heading'],y+3,x+4,152,15.75)
    for i,(key,name,gid)in enumerate([('beans','Broad beans','peas-beans'),('kale','Kale','brassicas')]):
      px=x+5+i*29
      p.photo(key,px,y+12,19.05);p.text(name,px+9.525,y+32,10.5,'Display',GREEN,'centre')
      p.text('Group '+str(groups[gid]['rotation_stage']),px+9.525,y+36.5,8.25,'Bold',themes[gid]['deep'],'centre')
    p.arrow(x+24.5,y+24,7)
    p.para(t['succession'],x+63,y+12,93,9.45,12.3)
    y+=46;y=p.heading(t['four_year_heading'],y)+1.7;y=p.para(t['four_year_intro'],x,y,160)+2
    y=p.matrix(y,7.5)+2;y=p.para(t['four_year_reading'],x,y,160,9.45,12.3)+3
    ends=[]
    for i,(head,body)in enumerate([(t['changeover_heading'],t['changeover']),(t['succession_record_heading'],t['succession_record'])]):
      xx=x+i*84.5;yy=p.heading(head,y,xx,75.5);ends.append(p.para(body,xx,yy+1.5,75.5,9.45,12.3))
    y=max(ends)+3
    p.box(x,y,160,24.5,'#ffe1b7',3);yy=p.heading(t['flexible_heading'],y+2.5,x+4,152)
    y=p.para(t['flexible'],x+4,yy+1,152,9.45,12.3)+4.0
    y=p.para(t['appendix_reference'],x,y,160,9.45,12.3)
    return p.finish(t['source_note'],y)

def draw_calendar(p,y):
    x=p.left;c=calendar;p.box(x,y,160,66,'#ffe1b7',4)
    p.heading(c['heading'],y+3,x+3,154,17.25)
    cx=x+3;cy=y+13;p.box(cx,cy,92,35,c['palette']['background'],3)
    p.text(c['exampleTitle'],cx+3,cy+2,12.5,'Display',PAPER)
    gx=cx+29;step=60/12
    for i,m in enumerate('JFMAMJJASOND'):p.text(m,gx+(i+.5)*step,cy+9,8.5,'Bold',PAPER,'centre')
    for j,row in enumerate(c['rows']):
      yy=cy+14+j*4.5;p.text(row['label'],cx+3,yy,8.5,'Bold',PAPER);harvest=row['label']=='HARVEST'
      for i,state in enumerate(row['months']):
        colour=(c['palette']['usualHarvest'if harvest else'usualStart']if state=='usual'else c['palette']['lessUsualHarvest'if harvest else'lessUsualStart']if state=='extra'else Color(1,1,1,alpha=21/255))
        p.box(gx+i*step,yy+1.5/MM,step-1.3/MM,2.7,colour,1.35)
        p.calendar_cells.append({'row':row['label'],'month':i+1,'state':state,'colour':str(colour)})
    p.text('Usual',x+127,y+14,9,'Bold');p.text('Less usual',x+142,y+14,9,'Bold')
    for j,label in enumerate(c['legendRows']):
      yy=y+20+j*6;p.text(label,x+100,yy,10.5)
      p.box(x+128,yy+2/MM,10,3,c['palette']['usualStart'if j==0 else'usualHarvest'],1.5)
      p.box(x+145,yy+2/MM,10,3,c['palette']['lessUsualStart'if j==0 else'lessUsualHarvest'],1.5)
    p.para(c['qualification'],x+100,y+33,57,10.5,13.65)
    p.para(c['otherRows'],x+3,y+50,154,10.5,13.65)
    return y+66

def appendix_first(params):
    t=copy['appendix'];p=Page(params['appendix_start'],'Appendix',t['titles'][0],params);x=p.left
    y=p.header(t['running_title'],'Appendix',t['titles'][0]);y=p.para(t['calendar_intro'],x,y,160,10.12,13.45)+3
    y=draw_calendar(p,y)+5;y=p.heading(t['colour_heading'],y)+1.5;y=p.para(t['colour_intro'],x,y,160)+3
    top=y;h=15.7
    for i,g in enumerate(groups.values()):
      xx=x+(i%2)*82;yy=top+(i//2)*h;tkn=themes[g['id']]
      p.box(xx,yy,78,h-1.8,tkn['wash'],1.7);p.box(xx,yy,2.2,h-1.8,tkn['accent'],.6)
      p.para(g['label'],xx+4,yy+1,60,10.5,11.6,tkn['deep'],'Bold')
      if g['rotation_stage'] is not None:
        p.number(g['rotation_stage'],xx+67,yy+3.2,7)
      else:
        p.text('Outside the annual cycle',xx+4,yy+7.5,8.5,'Body',tkn['deep'])
      p.group_rows.append({'id':g['id'],'label':g['label'],'rotation_group':g['rotation_stage'],'x':xx,'y':yy,'colours':tkn})
    y=top+4*h+1;y=p.para(t['colour_closing'],x,y,160,9.45,12.3)
    return p.finish(t['source_note'],y)

def appendix_second(params):
    t=copy['appendix'];p=Page(params['membership_page'],'Appendix',t['titles'][1],params);x=p.left
    y=p.header(t['running_title'],'Appendix',t['titles'][1]);y=p.para(t['membership_intro'],x,y,160,10.12,13.45)+4
    for g in groups.values():
      k=g['id'];tkn=themes[k];top=y
      label=g['label'];badge='Rotation group '+str(g['rotation_stage'])if g['rotation_stage'] is not None else'Outside the annual cycle'
      p.text(label,x+4,y,12,'Bold',tkn['deep']);p.text(badge,x+160,y+1,8.5,'Bold',tkn['deep'],'right')
      body='; '.join(FRIENDLY[n]for n in membership[label])+'.'
      y=p.para(body,x+4,y+5.3,156,9.45,12.3)
      note={'brassicas':'brassica_exception','cucurbits-sweetcorn':'sweetcorn_exception','salads-leaves':'spinach_exception','perennials-mushrooms':'perennial_note'}.get(k)
      if note:y=p.para(t[note],x+4,y+1.2,156,9.45,12.3)
      p.box(x,top,1.25,y-top,tkn['accent'],.3)
      p.group_rows.append({'id':k,'label':label,'rotation_group':g['rotation_stage'],'guides':membership[label],'x':x,'y':top,'bottom':y})
      y+=3.4
    y=p.heading(t['related_heading'],y,size=14.25)+1.2;y=p.para(t['related'],x,y,160,9.45,12.3)
    return p.finish(t['source_note'],y)

def appendix_third(params):
    t=copy['appendix'];p=Page(params['appendix_end'],'Appendix',t['titles'][2],params);x=p.left
    y=p.header(t['running_title'],'Appendix',t['titles'][2]);y=p.para(t['planning_intro'],x,y,160,10.12,13.45)+2
    y=p.matrix(y,7.5)+2;y=p.para(t['matrix_caption'],x,y,160,9.45,12.3)+2
    # A compact key repeats the exact mapping beside the worked example.
    y=p.compact_key(y)+2
    for head,body in t['steps']:
      y=p.heading(head,y,size=13.5)+.8;y=p.para(body,x,y,160,9.45,12.3)+1
    ends=[]
    for i,(head,body)in enumerate([(t['protected_heading'],t['protected']),(t['flexibility_heading'],t['flexibility'])]):
      xx=x+i*84.5;yy=p.heading(head,y,xx,75.5,13.5);ends.append(p.para(body,xx,yy+1,75.5,9.45,12.3))
    y=max(ends)+3;y=p.para(t['cross_reference'],x,y,160,9.45,12.3)
    return p.finish(t['source_note'],y)

def bundle(paths,out):
    w=PdfWriter()
    for path in paths:w.append(str(path))
    w.add_metadata({'/Title':'The Vegetable Guru — growing groups and rotation review','/Author':'John Lennon'})
    with open(out,'wb')as f:w.write(f)

def main():
    a=argparse.ArgumentParser();a.add_argument('--rotation-start',type=int,default=142);a.add_argument('--appendix-start',type=int,default=165);a.add_argument('--kale-pages',default='50–51');args=a.parse_args()
    O.mkdir(parents=True,exist_ok=True)
    params={'rotation_start':args.rotation_start,'rotation_end':args.rotation_start+1,'appendix_start':args.appendix_start,'membership_page':args.appendix_start+1,'appendix_end':args.appendix_start+2,'kale_pages':args.kale_pages.replace('-','–')}
    pages=[fn(params)for fn in [rotation_first,rotation_second,appendix_first,appendix_second,appendix_third]]
    rotation=O/'Vegetable-Guru-Rotation-and-Planning.pdf';appendix=O/'Vegetable-Guru-Appendix-Groups-and-Rotation.pdf';review=O/'Vegetable-Guru-Growing-Groups-Five-Page-Review.pdf'
    bundle([p['pdf']for p in pages[:2]],rotation);bundle([p['pdf']for p in pages[2:]],appendix);bundle([p['pdf']for p in pages],review)
    # Physical spreads:142–143 and166–167. Page165 faces preceding content.
    for a,b in [(0,1),(3,4)]:
      if pages[a]['folio']%2==0 and pages[b]['folio']==pages[a]['folio']+1:
        ia=Image.open(Path(pages[a]['pdf']).with_suffix('.png')).convert('RGB');ib=Image.open(Path(pages[b]['pdf']).with_suffix('.png')).convert('RGB')
        im=Image.new('RGB',(ia.width+ib.width,max(ia.height,ib.height)),PAPER);im.paste(ia,(0,0));im.paste(ib,(ia.width,0));im.save(O/f"Spread-{pages[a]['folio']}-{pages[b]['folio']}.png")
    report={'date':'2026-11-29','status':'Working review; no author approval implied','params':params,'source_hashes':{str(p):sha(p)for p in [D/'build.py',D/'copy.json',*PHOTO_APPROVALS,DATA/'growing_rotation.json',DATA/'vegetable_groups.json',R/'src/print/familyThemes.json',CALENDAR]},'pages':pages,'bundles':[{'path':str(p),'sha256':sha(p),'pages':len(PdfReader(p).pages)}for p in [rotation,appendix,review]],'calendar_cell_count':sum(len(p['calendar_cells'])for p in pages),'membership_count':sum(len(g['guides'])for p in pages for g in p['group_rows']if 'guides'in g)}
    (D/'CHECKS.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    for p in pages:print(json.dumps({k:p[k]for k in ['folio','kind','content_bottom_mm','violations']}))
    assert report['calendar_cell_count']==48
    assert report['membership_count']==44
    if any(p['violations']for p in pages):raise SystemExit(1)

if __name__=='__main__':main()
