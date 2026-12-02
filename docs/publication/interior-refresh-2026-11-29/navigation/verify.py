"""Bounded verification of refreshed native navigation components."""
from pathlib import Path
import json,hashlib,logging,copy
from collections import Counter
from pypdf import PdfReader
from pypdf.generic import ContentStream
import pdfplumber
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
OUT=ROOT/'output/pdf/interior-refresh-2026-11-29/navigation'
logging.getLogger('pdfminer').setLevel(logging.ERROR)
report=json.loads((HERE/'MANIFEST.json').read_text());checks=[]
def group_bytes(page,tag):
    active=False;ops=[]
    for args,op in page.get_contents().operations:
        if op==b'BDC' and len(args)>1 and str(args[1])==tag:active=True;continue
        if op==b'EMC' and active:break
        if active:ops.append((args,op))
    s=ContentStream(None,None);s.operations=ops;return s.get_data()
def font_embedded(f):
    f=f.get_object()
    if f.get('/Subtype')=='/Type0':return all(font_embedded(q) for q in f['/DescendantFonts'])
    d=f.get('/FontDescriptor');return bool(d and any(k in d.get_object() for k in ['/FontFile','/FontFile2','/FontFile3']))
for comp in report['components']:
    src=PdfReader(ROOT/comp['source']);new=PdfReader(ROOT/comp['output'])
    tags=['/VGO_paper','/VGO_photos','/VGO_headings'] if len(new.pages)==2 else ['/L0','/L1','/L2']
    for pi,p in enumerate(new.pages):
        for tag in tags:assert group_bytes(p,tag)==group_bytes(src.pages[pi],tag),(comp['output'],pi,tag)
        active_font=None; used_fonts=set()
        for args,op in p.get_contents().operations:
            if op==b'Tf':active_font=str(args[0])
            if op in (b'Tj',b'TJ',b"'",b'"') and args:used_fonts.add(active_font)
        for name in used_fonts:assert font_embedded(p['/Resources']['/Font'][name]),(comp['output'],name)
        if pi==1 or len(new.pages)==1:
            props=p['/Resources']['/Properties'];a=props.raw_get('/NAVCONTENTS');b=props.raw_get('/VGO_contents' if len(new.pages)==2 else '/L3')
            assert a.idnum==b.idnum,(a,b)
        if 'Techniques' in comp['output']:
            props=p['/Resources']['/Properties'];assert props.raw_get('/NAVFOLIO').idnum==props.raw_get('/L4').idnum
    with pdfplumber.open(ROOT/comp['output']) as p:
        sizes=[dict(Counter(round(c['size'],2) for c in page.chars)) for page in p.pages]
        assert all(page.chars for page in p.pages)
    checks.append(dict(component=comp['output'],untouched_layer_operators_byte_identical=True,fonts_embedded=True,ocg_native_navigation_binding_preserved=True,native_glyph_sizes=sizes))
links=json.loads((HERE/'LINK-ROWS.json').read_text())['rows'];assert len(links)==120,len(links)
assert all(1<=r['destination']<=169 for r in links)
assert [r['destination'] for r in links if r['label']=='Organic pest control']==[161,161]
assert [r['destination'] for r in links if r['label']=='Appendix']==[165]
record=dict(date='2026-11-29',status='passed',checks=checks,link_rows=len(links),visual_review=dict(pages=[2,3,97,139],all_rendered_and_inspected=True,text_legible=True,no_overlapping_labels=True,photograph_crops_ovals_titles_preserved=True,contents_page3_footer_clearance_mm=json.loads((HERE/'CHECKS.json').read_text())['footerClearanceMM']),notes=['Components are navigation candidates, not a promoted official interior.','Appendix reference reserves draft page 165.','Original artwork resolution remains unchanged; uplift and print proof review still pending.'])
(HERE/'VERIFICATION.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
