"""Audit published FIX wording and remove label-only indentation in a bounded proof.

Read-only canonical data and official/approved PDFs. No advice rewrites or installs.
"""
from pathlib import Path
from collections import Counter
import hashlib, io, json, logging, re, subprocess
import pdfplumber
import pypdfium2 as pdfium
import numpy as np
from pypdf import PdfReader, PdfWriter
from pypdf.generic import FloatObject
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from xml.sax.saxutils import escape

logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent; R=D.parents[2]
O=R/'output/pdf/troubles-fix-audit-2026-11-27'; O.mkdir(parents=True,exist_ok=True)
(D/'renders').mkdir(exist_ok=True)
SRC=R/'output/pdf/current/Vegetable-Guru-Interior.pdf'
EXPECTED='99f0f0e9e2416d24fc1208089f6f044314e7929e0fadf640be0a248e9bc1f7d8'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(SRC)==EXPECTED,'Source changed: inspect before rebuilding.'
H=240*72/25.4
plan=json.loads((R/'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22/TROUBLES-REFLOW.json').read_text())
# This projection is made with the canonical readCollection API, never a mirror.
source_rows=json.loads(subprocess.check_output(['node','--input-type=module','-e',
    "import {readCollection} from '../hackriculture-data/lib/records.mjs'; const gs=readCollection('troubles','../hackriculture-data'); console.log(JSON.stringify(Object.entries(gs).flatMap(([group,g])=>Object.entries(g.conditions).map(([key,c])=>({group,key,name:c.name})))));"],cwd=R,text=True))
names={(r['group'],r['key']):r['name'] for r in source_rows}
core={('beetroot_troubles','heart_rot'),('beetroot_troubles','speckled_yellows'),
      ('brassica_troubles','whiptail'),('brassica_troubles','boron_deficiency'),
      ('brassica_troubles','magnesium_deficiency'),('brassica_troubles','manganese_deficiency'),
      ('spinach_troubles','manganese_deficiency'),('tomato_troubles','magnesium_deficiency')}
related={('brassica_troubles','black_rot'):'Source-facing editorial residue: “There is no useful cure in the source.”',
         ('potato_troubles','magnesium_deficiency'):'Checks are given, but no correction follows. The full source record still refers the reader to organic-compatible advice.'}
diagnostic={('brassica_troubles','swede_midge'),('carrot_and_parsnip_troubles','clayburn'),
            ('lettuce_troubles','eelworm'),('lettuce_troubles','lettuce_root_maggot'),
            ('onion_and_leek_troubles','stem_bulb_eelworm'),('onion_and_leek_troubles','smut'),
            ('potato_troubles','potato_cyst_eelworm'),('tomato_troubles','foot_rot')}
suppliers={('cucurbit_troubles','red_spider_mite'),('tomato_troubles','greenhouse_whitefly')}
authorities={('potato_troubles','wart_disease'),('potato_troubles','colorado_beetle')}
norm=lambda s:re.sub(r'\s+','',s)
rows=[]; targets={}; oldchars={}; allchecks=[]
with pdfplumber.open(SRC) as doc:
    for p in plan:
        n=p['folio']; page=doc.pages[n-1]; cs=page.chars; oldchars[n]=cs
        targets[n]=[]
        for e in p['entries']:
            q=next((q for q in e['paragraphs'] if q['label']=='FIX'),None)
            ident=(p['group'],e['key'])
            rec={'group':p['group'],'key':e['key'],'name':names[ident],'folio':n,
                 'fix':q['oldText'] if q else None,'classification':'not_flagged'}
            if q:
                # Verify every printed word against native glyphs at its recorded line.
                for line in q['lines']:
                    y=H-line['baseline']-e['shiftY']; x=line['x']; text=line['text']
                    found=sorted((c for c in cs if abs(c['matrix'][5]-y)<.03 and abs(c['size']-9)<.005
                                  and x-.03<=c['x0']<e['bbox'][2]-.01),key=lambda c:c['x0'])
                    assert norm(''.join(c['text'] for c in found))==norm(text),(n,rec['name'],text,''.join(c['text'] for c in found))
                x=q['x']+3; y=H-q['baseline']-e['shiftY']
                label=[c for c in cs if abs(c['matrix'][5]-y)<.03 and abs(c['size']-q['labelSize'])<.005
                       and x-.03<=c['x0']<x+q['labelWidth']+.03]
                label.sort(key=lambda c:c['x0'])
                assert ''.join(c['text'] for c in label)=='FIX',(n,rec['name'],label)
                assert abs(label[0]['x0']-q['x']-3)<.03
                targets[n].append({'x':label[0]['matrix'][4],'y':label[0]['matrix'][5],
                                   'glyphs':label,'name':rec['name'],'seen':0})
                rec['printed_text_verified']=True
            if ident in core:rec['classification']='organic_treatment_deferral'
            elif ident in related:rec.update(classification='related_weakness',note=related[ident])
            elif ident in diagnostic:rec['classification']='diagnostic_referral_separate'
            elif ident in suppliers:rec['classification']='supplier_instructions_excluded'
            elif ident in authorities:rec['classification']='plant_health_reporting_excluded'
            rows.append(rec)
        page.close()
assert len(rows)==220 and sum(r['fix'] is not None for r in rows)==217
counts=Counter(r['classification'] for r in rows)
assert counts['organic_treatment_deferral']==8 and counts['related_weakness']==2
assert counts['diagnostic_referral_separate']==8,counts
assert counts['supplier_instructions_excluded']==2 and counts['plant_health_reporting_excluded']==2,counts

def mult(a,b):
    return [a[0]*b[0]+a[1]*b[2],a[0]*b[1]+a[1]*b[3],a[2]*b[0]+a[3]*b[2],a[2]*b[1]+a[3]*b[3],a[4]*b[0]+a[5]*b[2]+b[4],a[4]*b[1]+a[5]*b[3]+b[5]]

def edit(page,ts):
    stream=page.get_contents(); cm=[1,0,0,1,0,0]; stack=[]; tm=cm[:]; fontsize=0; leading=0; out=[]
    for i,(args,op) in enumerate(stream.operations):
        point=mult(tm,cm)
        hit=next((t for t in ts if any(abs(point[4]-g['matrix'][4])<.03 and abs(point[5]-g['matrix'][5])<.03 for g in t['glyphs'])),None)
        if hit and op in [b'Tj',b'TJ'] and abs(fontsize-7.0425)<.005:
            a,b,c,d,_,_=point; det=a*d-b*c; dx=-3
            tx=d*dx/det; ty=-b*dx/det
            out.extend([([FloatObject(tx),FloatObject(ty)],b'Td'),(args,op),([FloatObject(-tx),FloatObject(-ty)],b'Td')])
            # The subsequent text has its own explicit line position.
            following=[o for _,o in stream.operations[i+1:] if o in [b'Tj',b'TJ',b'Td',b'TD',b'Tm',b'T*',b"'",b'"',b'ET']][0]
            assert following in [b'Td',b'TD',b'Tm',b'T*',b'ET'],following
            hit['seen']+=1
        else:out.append((args,op))
        if op==b'BT':tm=[1,0,0,1,0,0]
        elif op==b'q':stack.append(cm[:])
        elif op==b'Q':cm=stack.pop()
        elif op==b'cm':cm=mult(list(map(float,args)),cm)
        elif op==b'Tm':tm=list(map(float,args))
        elif op==b'Tf':fontsize=float(args[1])
        elif op==b'TL':leading=float(args[0])
        elif op in [b'Td',b'TD']:
            tm=mult([1,0,0,1,float(args[0]),float(args[1])],tm)
            if op==b'TD':leading=-float(args[1])
        elif op in [b'T*',b"'",b'"']:tm=mult([1,0,0,1,0,-leading],tm)
    assert not stack and all(1<=t['seen']<=3 for t in ts),[(t['name'],t['seen'])for t in ts]
    stream.operations=out;page.replace_contents(stream)

source=PdfReader(SRC); w=PdfWriter()
for n in range(98,145):
    p=w.add_page(source.pages[n-1]);p.pop('/Annots',None)
    edit(p,targets[n]);w.set_page_label(n-98,n-98,style='/D',start=n)
    w.add_outline_item(f'Troubles · folio {n}',n-98)
w.add_metadata({'/Title':'The Vegetable Guru – Troubles FIX alignment correction','/Author':'John Lennon',
                '/Subject':'Bounded correction: all 217 FIX labels flush left. Advice unchanged; full interior not rebuilt.'})
w.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True)
corrected=O/'Vegetable-Guru-Troubles-FIX-Alignment.pdf';w.write(corrected)
print('Built 47-page correction; verifying native glyphs and page pixels.',flush=True)

def sig(c,dx=0):
    return (c['text'],round(c['x0']+dx,3),round(c['top'],3),round(c['size'],3),c['fontname'],str(c['non_stroking_color']))
def render(doc,i):
    p=doc[i];b=p.render(scale=2);im=b.to_pil().convert('RGB');b.close();p.close();return im
before=pdfium.PdfDocument(SRC);after=pdfium.PdfDocument(corrected)
with pdfplumber.open(corrected) as out:
    for n in range(98,145):
        cs=oldchars[n]; modified={id(c) for t in targets[n] for c in t['glyphs']}
        expected=Counter(sig(c,-3 if id(c) in modified else 0) for c in cs)
        assert expected==Counter(sig(c) for c in out.pages[n-98].chars),(n,'glyph difference')
        a=render(before,n-1);b=render(after,n-98);ar=np.asarray(a);br=np.asarray(b)
        mask=np.zeros(ar.shape[:2],dtype=bool)
        for t in targets[n]:
            gs=t['glyphs'];x0=min(c['x0']for c in gs)-4;x1=max(c['x1']for c in gs)+1
            y0=min(c['top']for c in gs)-1;y1=max(c['bottom']for c in gs)+1
            mask[max(0,int(y0*2)):int(y1*2)+2,max(0,int(x0*2)):int(x1*2)+2]=True
        outside=int(np.count_nonzero((ar!=br)[~mask])); assert outside==0,(n,'pixels outside labels',outside)
        allchecks.append({'folio':n,'labels_moved_left_3pt':len(targets[n]),'all_other_native_glyphs_unchanged':True,'pixel_channels_changed_outside_labels':outside})
        if n in [102,103]:
            a.save(D/f'renders/before-{n}.png');b.save(D/f'renders/after-{n}.png')
        out.pages[n-98].close()
print('All 217 labels aligned; all other native glyphs and rendered pixels unchanged.',flush=True)

F=R/'docs/publication/artwork-proposals/2026-11-25-interior-title-actor-redraw-08/Layered-Title-Page/Fonts-Source'
for name,file in [('Nunito','Nunito.ttf'),('NunitoBold','Nunito-Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,str(F/file)))
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyVG',fontName='Nunito',fontSize=10,leading=14,spaceAfter=8,textColor=colors.HexColor('#173e2d')))
styles.add(ParagraphStyle(name='TitleVG',fontName='NunitoBold',fontSize=22,leading=27,spaceAfter=15,textColor=colors.HexColor('#173e2d')))
styles.add(ParagraphStyle(name='HeadVG',fontName='NunitoBold',fontSize=13,leading=17,spaceBefore=12,spaceAfter=7,textColor=colors.HexColor('#173e2d')))
styles.add(ParagraphStyle(name='SmallVG',fontName='Nunito',fontSize=9,leading=12,spaceAfter=4,textColor=colors.HexColor('#173e2d')))
P=lambda s,style='BodyVG':Paragraph(s,styles[style])
groups={'beetroot_troubles':'Beetroot','brassica_troubles':'Brassicas','spinach_troubles':'Spinach','tomato_troubles':'Tomato',
        'potato_troubles':'Potato','carrot_and_parsnip_troubles':'Carrot & Parsnip','lettuce_troubles':'Lettuce','onion_and_leek_troubles':'Onion & Leek','cucurbit_troubles':'Cucurbits'}
story=[P('Troubles advice · FIX audit','TitleVG'),P('27 November 2026 · The Vegetable Guru · current 174-page interior'),
 P('<b>Eight FIX entries defer to an unspecified organic-compatible correction.</b> All eight concern nutrient deficiencies. They account for 3.7% of the 217 printed FIX paragraphs, across 47 Troubles pages (220 entries in total).'),
 P('Two further entries deserve review: potato magnesium deficiency stops before giving a correction; brassica black rot refers to what is “in the source”. Together these make a focused ten-entry first pass. No advice has been rewritten.'),
 P('The eight direct matches','HeadVG')]
table=[[P('<b>Page</b>','SmallVG'),P('<b>Group</b>','SmallVG'),P('<b>Condition</b>','SmallVG')]]
for r in rows:
    if r['classification']=='organic_treatment_deferral':table.append([P(str(r['folio']),'SmallVG'),P(groups[r['group']],'SmallVG'),P(escape(r['name']),'SmallVG')])
t=Table(table,colWidths=[40,95,354],hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dce7ce')),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,0),(-1,0),.6,colors.HexColor('#173e2d'))]));story.extend([t,Spacer(1,10),
 P('FIX indentation corrected','HeadVG'),P('The label had 4 px / 3 pt (about 1.06 mm) of left padding left over from its former coloured background. It was not a leading space. The compact stylesheet now clears the padding, and all 217 labels have been moved flush left in the separate revised Troubles section. Existing paragraph text, line wrapping, illustrations and all other page pixels are unchanged.'),
 P('All 47 corrected Troubles pages follow this report, retaining their printed folios 98–144. They are ready for the next assembly. The official complete interior and the ordered Bookvault files are unchanged. The previously approved category headers and Page x of y stickers remain a separate pending rollout.'),
 PageBreak(),P('Exact printed wording','TitleVG')])
for r in rows:
    if r['classification']=='organic_treatment_deferral':
        story.extend([P(f"Page {r['folio']} · {groups[r['group']]} · {escape(r['name'])}",'HeadVG'),P(escape(r['fix']))])
story.extend([PageBreak(),P('Related wording and exclusions','TitleVG'),P('Two related weaknesses','HeadVG')])
for r in rows:
    if r['classification']=='related_weakness':story.extend([P(f"<b>Page {r['folio']} · {groups[r['group']]} · {escape(r['name'])}</b>"),P(escape(r['fix'])),P(escape(r['note']),'SmallVG')])
story.extend([P('Eight diagnostic referrals · counted separately','HeadVG'),P('These ask for identification or diagnosis, rather than replacing a treatment with “seek organic advice”. They may be justified where symptoms overlap; their usefulness can be reviewed separately.')])
for r in rows:
    if r['classification']=='diagnostic_referral_separate':story.append(P(f"<b>{r['folio']} · {groups[r['group']]} / {escape(r['name'])}:</b> {escape(r['fix'])}",'SmallVG'))
story.extend([P('Not counted as missing fixes','HeadVG'),P('Cucurbit red spider mite (115) and tomato greenhouse whitefly (138) already name biological controls and use supplier instructions for their application. Potato wart disease and Colorado beetle (134) give plant-health reporting directions. These four are excluded from the problem count.'),
 P('Method','HeadVG'),P('All 217 FIX paragraphs were read, not just keyword-matched. Their exact wording was checked against native text in the current PDF. The three entries without FIX paragraphs are Green Top (112), Set Division (126) and Spindly Sprouts (131). The full source data was consulted to distinguish printed wording from unused advice. Canonical records, approved proofs and artwork were not altered. This is an editorial wording audit, not a fresh horticultural evidence review.','SmallVG')])
buf=io.BytesIO();doc=SimpleDocTemplate(buf,pagesize=(595.2756,841.8898),rightMargin=53,leftMargin=53,topMargin=40,bottomMargin=40)
def footer(cv,doc):
    cv.setFont('Nunito',8);cv.setFillColor(colors.HexColor('#526552'));cv.drawString(53,22,'The Vegetable Guru · FIX audit · 27 November 2026');cv.drawRightString(542,22,str(doc.page))
doc.build(story,onFirstPage=footer,onLaterPages=footer);buf.seek(0)
report=PdfWriter();report.append(PdfReader(buf));reportpages=len(report.pages);assert reportpages==3,reportpages
proof=PdfReader(corrected)
for n in range(98,145):report.add_page(proof.pages[n-98]);report.add_outline_item(f'Corrected Troubles · folio {n}',len(report.pages)-1)
report.add_metadata({'/Title':'The Vegetable Guru – FIX Advice Audit','/Author':'John Lennon','/Subject':'Eight organic-treatment deferrals, two related weaknesses, and all 47 Troubles pages with FIX labels aligned.'})
report.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True)
reportpath=O/'Vegetable-Guru-FIX-Advice-Audit.pdf';report.write(reportpath)
rd=pdfium.PdfDocument(reportpath)
for i in range(reportpages):render(rd,i).save(D/f'renders/report-{i+1}.png')
audit={'date':'2026-11-27','source':str(SRC.relative_to(R)),'source_sha256':EXPECTED,'entries':220,'printed_fix_paragraphs':217,
       'organic_treatment_deferrals':8,'related_weaknesses':2,'diagnostic_referrals_separate':8,
       'supplier_guidance_excluded':2,'plant_health_reporting_excluded':2,'rows':rows}
(D/'AUDIT.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
(D/'CHECKS.json').write_text(json.dumps({'labels_corrected':217,'pages':47,'shift_left_pt':3,'checks':allchecks,
       'corrected_section':{'path':str(corrected.relative_to(R)),'sha256':sha(corrected),'bytes':corrected.stat().st_size},
       'report':{'path':str(reportpath.relative_to(R)),'sha256':sha(reportpath),'pages':len(report.pages),'bytes':reportpath.stat().st_size},
       'official_interior_unchanged':sha(SRC)==EXPECTED,'advice_unchanged':True,'canonical_data_unchanged':True},indent=2)+'\n')
assert sha(SRC)==EXPECTED
print(json.dumps({'report':str(reportpath),'report_bytes':reportpath.stat().st_size,'section':str(corrected),'section_bytes':corrected.stat().st_size,'counts':dict(counts)},indent=2),flush=True)
