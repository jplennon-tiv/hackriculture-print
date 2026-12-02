"""Source-bound index derivative for the 29 November interior refresh.

No canonical input, adopted edition or frozen donor is changed. Numeric link
rectangles are exported for the complete-book assembler; the component itself
contains working internal 'see' links. All type is native donor vector glyphs.
"""
from pathlib import Path
from collections import defaultdict, Counter
import copy, hashlib, importlib.util, json, math, re
import pdfplumber
import pypdfium2 as pdfium
from pypdf import PdfReader, PdfWriter
from pypdf.annotations import Link
from pypdf.generic import NameObject, ArrayObject, FloatObject
from PIL import Image, ImageDraw

R=Path(__file__).resolve().parents[4]
D=Path(__file__).resolve().parent
O=R/'output/pdf/interior-refresh-2026-11-29/index'
O.mkdir(parents=True,exist_ok=True)
MM=72/25.4; W=185*MM; H=240*MM
BODY=9.45; LEADING=12.096; COLUMN=76.5*MM; HANG=3*MM
INK=(23/255,62/255,44/255); ORANGE=(164/255,64/255,7/255)
PAPER=(1,248/255,233/255); QUIET=(212/255,214/255,191/255)
CROSS=(83/255,97/255,61/255)

def load(p):return json.loads((R/p).read_text())
def save(name,value):(D/name).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def normal(s):return re.sub(r'[^a-z0-9]','',s.lower())

canonical=load('../hackriculture-data/book-layout/index.json')
old=load('docs/publication/whole-book-order-preview/index/RESOLVED.json')['editions']['imperial']
assert len(old)==307 and len(canonical['entries'])==307
assert {e['id']:e.get('refs',[])for e in old}=={e['id']:e.get('refs',[])for e in canonical['entries']}
primary=load('src/print/book/index-primary-references.json')
emap=load('docs/publication/troubles-combined-review-2026-11-28/approved/ENTRY-MAP.json')
condition={(e['group'],e['key']):e['folio']for e in emap}
groups=defaultdict(set)
for e in emap:groups[e['group']].add(e['folio'])
assert len(emap)==218

def compact(refs):
    # Duplicated destinations collapse, but never swallow a bold guide range
    # into incidental references on adjacent pages.
    by={}
    for ref in refs:
        if ref['folio'] not in by or ref.get('primary'):by[ref['folio']]=ref
    rows=[by[k]for k in sorted(by)];out=[];i=0
    while i<len(rows):
        first=rows[i];last=first;i+=1
        while i<len(rows) and rows[i]['folio']==last['folio']+1 and bool(rows[i].get('primary'))==bool(first.get('primary')):
            last=rows[i];i+=1
        out.append({'label':str(first['folio'])+('–'+str(last['folio'])if last!=first else ''),'destination_folio':first['folio'],'end_folio':last['folio'],'primary':bool(first.get('primary'))})
    return out

# Validate the historical structured index against the actual adopted PDF,
# not an assumption about which of the many dated outputs is current.
baseline=R/'output/pdf/current/Vegetable-Guru-Interior.pdf'
assert sha(baseline)=='99f0f0e9e2416d24fc1208089f6f044314e7929e0fadf640be0a248e9bc1f7d8'
oldby={e['id']:e for e in old};baseline_columns=[]
with pdfplumber.open(baseline) as p:
    assert len(p.pages)==174
    for page in p.pages[169:173]:
        for a,b in [(0,W/2),(W/2,W)]:
            baseline_columns.append(normal(page.crop((a,70,b,640)).extract_text()or''))
baseline_misses=[]
for e in old:
    refs=[{**r,'folio':r['folio']-2,'primary':primary.get(e['id'])==r['source']}for r in e['references']]
    if e.get('see'):expect=e['term']+'see'+oldby[e['see']]['term']
    else:expect=e['term']+' '.join(r['label']for r in compact(refs))
    if not any(normal(expect) in s for s in baseline_columns):baseline_misses.append({'id':e['id'],'expected':expect})
assert not baseline_misses,baseline_misses

entries=[];omitted=[];changed=[]
for original in old:
    e={k:copy.deepcopy(v)for k,v in original.items()if k not in ['references','displayReferences']}
    refs=[]
    for ref in e.get('refs',[]):
        src=ref['source']
        if src.startswith('trouble:'):
            group=src.split(':')[1]
            if ref.get('condition'):
                key=(group,ref['condition'])
                if key not in condition:
                    assert key in [('celery_troubles','celery_heart_rot'),('lettuce_troubles','lettuce_root_maggot')],key
                    omitted.append({'entry_id':e['id'],'term':e['term'],'source':src,'condition':key[1],'reason':'Author-approved print omission; canonical condition retained.'});continue
                folios=[condition[key]]
            else:folios=sorted(groups[group])
            refs.extend({**ref,'folio':f,'primary':False}for f in folios)
        else:
            for r in original['references']:
                if r['source']!=src:continue
                # The frozen resolved record predates the two-page opening
                # reduction. The baseline verification above binds this step.
                f=r['folio']-2
                if f>=167:f-=5
                elif f>=145:f-=6
                refs.append({**ref,'folio':f,'primary':primary.get(e['id'])==src})
    if not refs and not e.get('see'):continue
    e['references']=refs;e['displayReferences']=compact(refs);entries.append(e)
    oldlabels=[r['label']for r in compact([{**r,'folio':r['folio']-2,'primary':primary.get(e['id'])==r['source']}for r in original['references']])]
    newlabels=[r['label']for r in e['displayReferences']]
    if oldlabels!=newlabels:changed.append({'id':e['id'],'term':e['term'],'old_labels':oldlabels,'new_labels':newlabels})
assert len(entries)==305 and len(omitted)==2

new_entries=[
    ('appendix','Appendix',165,'appendix:guide-key'),
    ('calendar-reading-the','Calendar, reading the',165,'appendix:guide-key'),
    ('colour-groups','Colour groups',165,'appendix:guide-key'),
    ('deer','Deer',161,'technique:organic-pest-control'),
    ('fences-against-pests','Fences, against pests',161,'technique:organic-pest-control'),
    ('natural-predators','Natural predators',161,'technique:organic-pest-control'),
    ('organic-pest-control','Organic pest control',161,'technique:organic-pest-control'),
    ('rabbits','Rabbits',161,'technique:organic-pest-control'),
]
for ident,term,folio,src in new_entries:
    refs=[{'source':src,'folio':folio,'primary':False}]
    entries.append({'id':ident,'term':term,'refs':[{'source':src}],'references':refs,'displayReferences':compact(refs),'new':True})
for e in entries:
    if e['id']in ['aphids','slugs-and-snails']:
        e['references'].append({'source':'technique:organic-pest-control','folio':161,'primary':False})
        e['displayReferences']=compact(e['references']);e['addedPestControlLocator']=161
entries.sort(key=lambda e:re.sub(r'[^a-z0-9]','',(e.get('sortAs')or e['term']).lower()))
assert [e['id']for e in entries if not e.get('new')]==[e['id']for e in old if e['id']not in {r['entry_id']for r in omitted}]
byid={e['id']:e for e in entries}
assert len(entries)==313
assert sum(bool(e.get('see'))for e in entries)==36
assert sum(bool(r.get('primary'))for e in entries for r in e['displayReferences'])==44
assert all(e['see']in byid for e in entries if e.get('see'))

# The existing native PDF painter preserves original Nunito instances including
# the 780 term weight, 800 guide ranges, 400 other refs and Lilita headings.
spec=importlib.util.spec_from_file_location('native_index_painter',R/'scripts/interior-six-fixes.py')
u=importlib.util.module_from_spec(spec);spec.loader.exec_module(u)
donor=R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22/before-reading.pdf'
records=load('docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22/TEXT-MAP.json')
pdf=PdfReader(donor);writer=PdfWriter();painter=u.Painter(pdf,writer,records)
indexrows=[(i,r)for i,r in enumerate(records)if r.get('chars')and 170<=r['folio']<=173]
def pick(test,rows=indexrows):return next(i for i,r in rows if test(r))
styles={
 'term':pick(lambda r:'wght30C0000'in r['chars'][0]['fontname']),
 'primary':pick(lambda r:'ExtraBold'in r['chars'][0]['fontname']),
 'regular':pick(lambda r:'Regular_Regular'in r['chars'][0]['fontname'],[(i,r)for i,r in enumerate(records)if r.get('chars')]),
 'cross':pick(lambda r:'wght1C20000'in r['chars'][0]['fontname'] and r['text']!='see'),
 'see':pick(lambda r:r['text']=='see'),
 'display':pick(lambda r:r['text']=='Index'),
 'continued':pick(lambda r:r['text']=='continued'),
 'footer':pick(lambda r:r['text']=='INDEX'),
}
metrics={}
for key,ref in styles.items():
    sig=u.u.font_signature(u.font_at(pdf,records[ref]));width={}
    for f in painter.pool[sig]:width.update(u.u.font_codec(f)[1])
    metrics[key]=width
for i,r in indexrows:
    sig=u.u.font_signature(u.font_at(pdf,r))
    for a,b in zip(r['chars'],r['chars'][1:]):
        if len(a['text'])==len(b['text'])==1 and abs(a['matrix'][5]-b['matrix'][5])<.1:
            gap=(b['x0']-a['x1'])/a['size']*1000
            if abs(gap)<250:painter.kerns[(sig,a['text']+b['text'])]=gap

def measure(text,style,size=BODY):
    sig=u.u.font_signature(u.font_at(pdf,records[styles[style]]))
    for c in text:
        if c not in metrics[style]:
            _,_,w=painter.choose(styles[style],c);metrics[style].update(w)
    return sum(metrics[style][c]*size/1000 for c in text)+sum(painter.kerns.get((sig,a+b),0)*size/1000 for a,b in zip(text,text[1:]))

def runs(e):
    out=[{'text':e['term'],'style':'term'}]
    if e.get('see'):
        out.extend([{'text':' see ','style':'see'},{'text':byid[e['see']]['term'],'style':'cross','entry_link':e['see']}])
    else:
        out.append({'text':' ','style':'regular','gap':1.2*MM})
        for i,ref in enumerate(e['displayReferences']):
            if i:out.append({'text':', ','style':'regular'})
            out.append({'text':ref['label'],'style':'primary'if ref['primary']else'regular','destination':ref['destination_folio'],'end':ref['end_folio']})
    return out

def wrap(e):
    lines=[[]];at=0
    for run in runs(e):
        tokens=[run['text']]if run.get('destination')else re.findall(r'\S+|\s+',run['text'])
        for token in tokens:
            width=run.get('gap',measure(token,run['style']))
            if token.isspace() and at==0:continue
            if at+width>COLUMN-(HANG if len(lines)>1 else 0)+.01 and not token.isspace():
                while lines[-1]and lines[-1][-1]['text'].isspace():lines[-1].pop()
                lines.append([]);at=0
            if at==0 and token.isspace():continue
            lines[-1].append({**run,'text':token,'width':width,'x':at});at+=width
    for line in lines:
        while line and line[-1]['text'].isspace():line.pop()
    return lines

for e in entries:e['lines']=wrap(e);e['height']=len(e['lines'])*LEADING;e['letter']=(e.get('sortAs')or e['term'])[0].upper()
groupcount=Counter(e['letter']for e in entries)

def pack(maxheight):
    cols=[];current=[];used=0;letter=None
    for e in entries:
        newletter=e['letter']!=letter
        head=(20.2+(2.0 if current else 0))if newletter else 0
        # Short alphabet groups are kept together where they comfortably fit.
        extra=sum(x['height']for x in entries if x['letter']==e['letter'])if newletter and groupcount[e['letter']]<=2 else e['height']
        if current and used+head+extra>maxheight:
            cols.append(current);current=[];used=0;head=20.2;newletter=True
        current.append({'entry_id':e['id'],'y':used,'heading':e['letter']if newletter else None,'continued':newletter and letter==e['letter'],'heading_height':head})
        used+=head+e['height'];letter=e['letter']
    if current:cols.append(current)
    return cols

# Find a stable balanced eight-column layout without reducing type or leading.
low=440;high=564
assert len(pack(high))<=8,{'columns':len(pack(high)),'total_lines':sum(len(e['lines'])for e in entries),'column_last_ids':[c[-1]['entry_id']for c in pack(high)]}
for _ in range(30):
    mid=(low+high)/2
    if len(pack(mid))<=8:high=mid
    else:low=mid
columns=pack(high+.05)
assert len(columns)==8
positions={};links=[];pagechecks=[];top=75.5
for pi in range(4):
    folio=166+pi;page=writer.add_blank_page(W,H);left=(8 if folio%2==0 else 17)*MM;right=(17 if folio%2==0 else 8)*MM
    painter.rect(0,0,W,H,PAPER)
    first=byid[columns[pi*2][0]['entry_id']]['letter'];last=byid[columns[pi*2+1][-1]['entry_id']]['letter'];ran=first+'–'+last if first!=last else first
    painter.text('Index',styles['display'],30,left,58.0,INK)
    painter.text(ran,styles['display'],30,left+measure('Index','display',30)+3*MM,58.0,ORANGE)
    rows=[]
    for ci in range(2):
        x=left+ci*(COLUMN+7*MM)
        for item in columns[pi*2+ci]:
            e=byid[item['entry_id']];y=top+item['y'];hy=item['heading_height']
            if item['heading']:
                headingtop=y+(2.0 if item['y'] else 0)
                painter.text(item['heading'],styles['display'],15,x,headingtop+12.0,ORANGE)
                if item['continued']:painter.text('continued',styles['continued'],7.5,x+measure(item['heading'],'display',15)+2*MM,headingtop+10.5,CROSS)
                painter.rect(x,headingtop+16.7,COLUMN,.75,QUIET)
            y+=hy
            positions[e['id']]={'folio':folio,'pdf_page':pi+1,'x':x,'top':y,'bottom':y+e['height'],'column':ci}
            for li,line in enumerate(e['lines']):
                xx=x+(HANG if li else 0);baseline_y=y+li*LEADING+9.45
                for run in line:
                    color=ORANGE if run['style']in ['regular','primary']else CROSS if run['style']=='see'else INK
                    painter.text(run['text'],styles[run['style']],BODY,xx+run['x'],baseline_y,color)
                    if run.get('destination')or run.get('entry_link'):
                        x0=xx+run['x'];x1=x0+run['width'];yt=baseline_y-BODY;yb=baseline_y+2
                        links.append({'entry_id':e['id'],'text':run['text'],'source_folio':folio,'source_pdf_page':pi+1,'destination_folio':run.get('destination'),'destination_entry_id':run.get('entry_link'),'rect':[x0,H-yb,x1,H-yt],'bbox_top':[x0,yt,x1,yb],'primary':run['style']=='primary'})
            rows.append({'entry_id':e['id'],**positions[e['id']],'line_count':len(e['lines']),'displayReferences':e['displayReferences']})
    painter.text('INDEX',styles['footer'],7.04,left,H-8*MM,INK,tracking=.6)
    painter.text(str(folio),styles['footer'],7.04,W-right-measure(str(folio),'footer',7.04),H-8*MM,INK)
    painter.finish(page)
    page[NameObject('/TrimBox')]=ArrayObject([FloatObject(v)for v in [0,0,W,H]])
    pagechecks.append({'folio':folio,'range':ran,'entries':rows,'bottom':max(x['bottom']for x in rows),'left_mm':left/MM,'right_mm':right/MM})
# A cross-reference target can contain several words. Join neighbouring word
# rectangles on each line into one click area, retaining a separate area only
# where the target wraps to the hanging line.
merged=[]
for link in links:
    if (merged and link['destination_entry_id'] and
        merged[-1]['entry_id']==link['entry_id'] and
        merged[-1]['destination_entry_id']==link['destination_entry_id'] and
        abs(merged[-1]['rect'][1]-link['rect'][1])<.01):
        merged[-1]['text']+=link['text']
        merged[-1]['rect'][2]=link['rect'][2]
        merged[-1]['bbox_top'][2]=link['bbox_top'][2]
    else:merged.append(link)
links=merged
for link in links:
    if link['destination_entry_id']:
        target=positions[link['destination_entry_id']];link['destination_folio']=target['folio'];link['destination_entry_top']=target['top']
        writer.add_annotation(link['source_pdf_page']-1,Link(rect=link['rect'],target_page_index=target['pdf_page']-1))
writer.add_metadata({'/Title':'The Vegetable Guru — refreshed index, folios 166–169','/Author':'John Lennon','/Subject':'Candidate component; includes draft Appendix locator at 165; native type retained.'})
out=O/'Vegetable-Guru-Index-166-169.pdf';writer.write(out)

with pdfplumber.open(out)as pl:
    extracted=' '.join(p.extract_text()or''for p in pl.pages)
    textnorm=normal(extracted)
    bounds=[]
    for p in pl.pages:
        bounds.append({'chars':len(p.chars),'minimum_font_pt':min(c['size']for c in p.chars),'native_images':len(p.images),'outside_trim':sum(c['x0']<-.1 or c['x1']>W+.1 or c['top']<-.1 or c['bottom']>H+.1 for c in p.chars),'body_font_sizes':sorted(set(round(c['size'],3)for c in p.chars if 95<c['top']<630))})
    # Two columns are extracted separately to avoid reading-order interleaving.
    textcols=[]
    for pi,p in enumerate(pl.pages):
        left=(8 if (166+pi)%2==0 else 17)*MM
        for ci in range(2):
            x=left+ci*(COLUMN+7*MM)
            textcols.append(normal(p.crop((x-.2,70,x+COLUMN+.2,640)).extract_text()or''))
    missing=[e['id']for e in entries if not any(normal(e['term'])in col for col in textcols)]
    assert not missing,missing
    assert all(not b['outside_trim']and b['native_images']==0 for b in bounds)
doc=pdfium.PdfDocument(out)
thumbs=[]
for i in range(4):
    im=doc[i].render(scale=1.4).to_pil().convert('RGB');im.save(O/f'index-{166+i}.png');thumb=im.copy();thumb.thumbnail((370,480));thumbs.append(thumb)
sheet=Image.new('RGB',(780,1020),'#d9dfcf');draw=ImageDraw.Draw(sheet)
for i,im in enumerate(thumbs):
    x=10+(i%2)*390;y=10+(i//2)*510;sheet.paste(im,(x,y));draw.text((x,y+485),f'Folio {166+i}',fill='#173e2c')
sheet.save(O/'index-contact-sheet.jpg',quality=90)
for e in entries:e.pop('lines');e.pop('height')
sources=[baseline,donor,R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22/TEXT-MAP.json',R/'docs/publication/whole-book-order-preview/index/RESOLVED.json',R/'../hackriculture-data/book-layout/index.json',R/'src/print/book/index-primary-references.json',R/'docs/publication/troubles-combined-review-2026-11-28/approved/ENTRY-MAP.json',R/'docs/publication/topic-pages/organic-pest-control/APPROVAL.json']
save('ENTRIES.json',entries);save('LINKS.json',links);save('LAYOUT.json',pagechecks)
save('CHANGES.json',{'retained_entries':305,'omitted_entries':omitted,'added_entries':[{'id':i,'term':t,'folio':f}for i,t,f,s in new_entries],'added_existing_locators':['Aphids → 161','Slugs and snails → 161; Snails retains its see-reference'],'updated_existing_references':changed,'draft_dependency':'Appendix references165 are candidate-only until appendix approval.'})
save('SOURCES.json',[{'path':str(p.relative_to(R))if p.is_relative_to(R)else str(p),'sha256':sha(p),'bytes':p.stat().st_size}for p in sources])
checks={'status':'built; visual inspection pending','pdf':str(out.relative_to(R)),'sha256':sha(out),'bytes':out.stat().st_size,'pages':4,'folios':[166,167,168,169],'entries':len(entries),'original_entries':307,'original_exact_pdf_reconciliation':307,'retained':305,'omitted':2,'added':8,'see_references':36,'primary_bold_ranges':44,'body_pt':BODY,'leading_pt':LEADING,'column_height_pt':high+.05,'max_bottom_pt':max(p['bottom']for p in pagechecks),'minimum_footer_clearance_pt':H-8*MM-max(p['bottom']for p in pagechecks),'numeric_links_for_assembly':sum(not x['destination_entry_id']for x in links),'internal_see_link_rectangles':sum(bool(x['destination_entry_id'])for x in links),'pdf_checks':bounds,'canonical_sources_changed':False,'sources':['SOURCES.json'],'visual_contact_sheet':str((O/'index-contact-sheet.jpg').relative_to(R))}
save('CHECKS.json',checks)
print(json.dumps(checks,indent=2))
