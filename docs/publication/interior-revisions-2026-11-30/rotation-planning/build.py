"""Two-page restoration proof only. No book assembly or promotion.

Uses the frozen 29-Nov artwork bindings and native-font layout helpers; all prose
and page-specific layout below belong to this dated restoration. The historical
builder and its outputs are not changed or run.
"""
from pathlib import Path
import importlib.util, json, hashlib, re, unicodedata
from pypdf import PdfReader, PdfWriter
import pypdfium2 as pdfium

D = Path(__file__).resolve().parent
R = D.parents[3]
O = R / 'output/pdf/rotation-planning-restoration-2026-11-30'
O.mkdir(parents=True, exist_ok=True)
helper = R / 'docs/publication/group-rotation-revision-2026-11-29/explanation/build.py'
spec = importlib.util.spec_from_file_location('rotation_layout', helper)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
m.O = O
m.copy = json.loads((D / 'copy.json').read_text())
copy = m.copy
themes = {p['id']: p for p in json.loads((D.parent / 'colour-review/STAGED-PALETTES.json').read_text())}
scheme = json.loads((R.parent / 'hackriculture-data/growing_rotation.json').read_text())
groups = {g['id']: g for g in scheme['groups']}
stages = {s['number']: s for s in scheme['stages']}
assert len(groups) == 7
assert sum(g['rotation_stage'] is not None for g in groups.values()) == 6
assert [row[0] for row in copy['pages'][0]['families']] == [g['label'] for g in groups.values()]
assert [row['group_ids'] for row in copy['pages'][1]['extension']['mapping']] == [s['group_ids'] for s in stages.values()]
assert 'perennials-mushrooms' not in [k for row in copy['pages'][1]['extension']['mapping'] for k in row['group_ids']]

class Page(m.Page):
    def __init__(self, folio):
        super().__init__(folio, 'Rotation', 'Rotation & planning — restoration review', {})
        self.c.setSubject('Restored earlier content with seven book groups and a simple four-block mapping')
        self.appendix_note_included = False

    def label(self, s, x, y, w, size=9.45, leading=12.1):
        return self.para(s, x, y, w, size, leading, font='Bold', role='table')

    def first(self):
        t = copy['pages'][0]; x = self.left
        self.header('GROWING TECHNIQUES - ORGANIC GROWING', **dict(main=copy['heading']['main'], sub=copy['heading']['accent']))
        y = self.para(t['lead'], x, 33, 160, 10.12, 13.45) + 3
        self.box(x, y, 160, 42, '#e8edcf', 3)
        self.heading(t['threeYear']['title'], y+4, x+4, 48, 15.75)
        self.para(t['threeYear']['caption'], x+4, y+18, 48, 8.65, 11.0)
        for i, (key, name) in enumerate([('peas','Peas'),('cabbage','Cabbages'),('carrots','Carrots')]):
            px=x+59+i*35
            self.text('YEAR '+str(i+1),px+12,y+3.6,8.25,'Bold',m.GREEN,'centre')
            self.photo(key,px,y+7.5,24)
            self.text(name,px+12,y+33.5,15,'Display',m.GREEN,'centre')
            if i<2:self.arrow(px+27.5,y+21,5)
        y+=46
        ends=[]
        for i, key in enumerate(['record','cooperation']):
            xx=x+i*83.5
            yy=self.heading(t[key]['title'],y,xx,76.5)
            ends.append(self.para(t[key]['text'],xx,yy+1.6,76.5))
        y=max(ends)+3.2
        y=self.heading(t['familiesTitle'],y)+1.5
        # Seven practical categories; fixed 51 mm label column keeps their full names.
        for row, g in zip(t['families'], groups.values()):
            label, examples=row; theme=themes[g['id']]
            from reportlab.platypus import Paragraph
            from reportlab.lib.styles import ParagraphStyle
            from xml.sax.saxutils import escape
            def ph(s,w,font):
                return Paragraph(escape(s),ParagraphStyle('measure',fontName=font,fontSize=9.45,leading=12.1)).wrap(w*m.MM,m.H)[1]/m.MM
            rh=max(ph(label,47,'Bold'),ph(examples,105,'Body'))+1.9
            self.box(x,y,51,rh,theme['soft'])
            self.label(label,x+2,y+.8,47)
            self.para(examples,x+53,y+.8,105,9.45,12.1,role='table')
            self.rule(y+rh)
            self.group_rows.append({'id':g['id'],'label':label,'examples':examples,'y':y,'height':rh})
            y+=rh
        y+=3
        yy=self.heading(t['closing']['title'],y,x+3.5,156.5)
        end=self.para(t['closing']['text'],x+3.5,yy+1.5,156.5)
        self.box(x,y,.8,end-y,m.ORANGE)
        return self.finish('',end)  # Source retained in copy.json, not printed.

    def second(self):
        t=copy['pages'][1];x=self.left
        self.header('GROWING TECHNIQUES - ORGANIC GROWING', **dict(main=copy['heading']['main'], sub=copy['heading']['accent']))
        y=32
        # Original approved photographs and exact caption; recover space from the panel padding.
        self.box(x,y,160,40,'#e8edcf',3)
        self.heading(t['successionTitle'],y+3,x+4,152,15.3)
        for i,(key, name, family) in enumerate([('beans','Broad beans','Legumes'),('kale','Kale','Brassicas')]):
            px=x+7+i*30
            self.photo(key,px,y+11,19.05)
            self.text(name,px+9.525,y+31,12.75,'Display',m.GREEN,'centre')
            self.text(family,px+9.525,y+35.9,8.25,'Bold',m.GREEN,'centre')
        self.arrow(x+29.8,y+24,6)
        self.para(t['succession']['text'],x+63,y+11,93,9.45,12.3)
        y+=43
        y=self.heading(t['fourBlock']['title'],y)+1.5
        y=self.para(t['fourBlock']['intro'],x,y,160,9.45,12.3)+2
        # Traditional named blocks are deliberately retained, not replaced with numbers.
        rowh=6.0; widths=[13]+[36.75]*4
        colours={'Peas & beans':'#e3ebc9','Brassicas':'#d9e8d6','Potatoes':'#f0dfb8','Onions & roots':'#ffe1b7'}
        for ri,row in enumerate([t['fourBlock']['headers']]+t['fourBlock']['rows']):
            xx=x
            for ci,s in enumerate(row):
                fill='#e5e8d1' if ri==0 or ci==0 else colours[s]
                self.box(xx,y,widths[ci],rowh,fill)
                self.text(s,xx+widths[ci]/2,y+1.35,9.45,'Bold' if ri==0 or ci==0 else 'Body',align='centre',role='table')
                xx+=widths[ci]
            y+=rowh
        self.matrix_rows=t['fourBlock']['rows']
        y=self.para(t['fourBlock']['reading'],x,y+1.5,160,9.45,12.3)+1.8
        self.rule(y);y+=1.8
        e=t['extension']
        y=self.heading(e['title'],y)+1.5
        y=self.para(e['text'],x,y,160,9.45,12.3)+1.5
        self.box(x,y,160,5.5,'#e5e8d1')
        self.text('Traditional block',x+2,y+1,9.0,'Bold',role='table')
        self.text('Book groups in this block',x+39,y+1,9.0,'Bold',role='table')
        y+=5.5
        for n,row in enumerate(e['mapping'],1):
            rh=5.5
            self.box(x,y,37,rh,colours[row['block']])
            self.text(row['block'],x+2,y+1.1,9.45,'Bold',role='table')
            xx=x+39
            for i,gid in enumerate(row['group_ids']):
                label=groups[gid]['label'];theme=themes[gid]
                if i:
                    self.text('+',xx,y+1.1,9.45,'Bold',role='table');xx+=4.2
                self.box(xx,y+1.4,2.1,2.7,theme['accent'],.3);xx+=3.5
                self.text(label,xx,y+1.1,9.45,'Body',role='table')
                xx+=m.pdfmetrics.stringWidth(label,'Body',9.45)/m.MM+2
            assert xx<=x+161, ('Mapping row too wide',n,xx)
            self.rule(y+rh)
            self.map_rows.append({'rotation_group':n,**row,'y':y,'height':rh})
            y+=rh
        y+=2.5
        alt=t['alternative']
        # Height derives from text, not a fixed box that could clip the last line.
        from reportlab.platypus import Paragraph
        from reportlab.lib.styles import ParagraphStyle
        from xml.sax.saxutils import escape
        h=Paragraph(escape(alt['text']),ParagraphStyle('measure',fontName='Body',fontSize=9.45,leading=12.3)).wrap(152*m.MM,m.H)[1]/m.MM
        panelh=2.5+15.75*1.08/m.MM+1.4+h+2
        self.box(x,y,160,panelh,'#ffe1b7',3)
        yy=self.heading(alt['title'],y+2.5,x+4,152)
        end=self.para(alt['text'],x+4,yy+1.4,152,9.45,12.3)+2
        if end+6<=219:
            end=self.para(e['appendix_note'],x,end+1.5,160,9.45,12.3)
            self.appendix_note_included=True
        result=self.finish('',end)  # Source retained in copy.json, not printed.
        result['appendix_note_included']=self.appendix_note_included
        return result

def norm(s):
    return re.sub(r'\s+','',unicodedata.normalize('NFKC',s))

def main():
    baseline=R/copy['restoration']['visual_source']
    assert m.sha(baseline)==copy['restoration']['visual_source_sha256']
    checks=[Page(142).first(),Page(143).second()]
    old=PdfReader(baseline)
    required=[]
    p1,p2=copy['pages']
    for s in [p1['lead'],p1['threeYear']['title'],p1['threeYear']['caption'],p1['record']['title'],p1['record']['text'],p1['cooperation']['title'],p1['cooperation']['text'],p1['closing']['title'],p1['closing']['text']]:required.append((0,s))
    for s in [p2['successionTitle'],p2['succession']['text'],p2['fourBlock']['title'],p2['fourBlock']['intro'],p2['fourBlock']['reading'],p2['alternative']['title'],p2['alternative']['text']]:required.append((1,s))
    for i,s in required:
        assert norm(s) in norm(old.pages[141+i].extract_text()),('Not from original page',s)
        assert norm(s) in norm(PdfReader(checks[i]['pdf']).pages[0].extract_text()),('Restored prose missing',s)
    writer=PdfWriter()
    for c in checks:writer.add_page(PdfReader(c['pdf']).pages[0])
    writer.add_metadata({'/Title':'The Vegetable Guru — Rotation & planning review','/Author':'John Lennon','/Subject':'30 November restoration; two-page proof, pending author review'})
    out=O/'Vegetable-Guru-Rotation-Planning-Review.pdf';writer.write(out)
    allchecks={'date':'2026-11-30','status':'FOCUSED_REVIEW_PROOF','pdf':str(out),'sha256':m.sha(out),'pages':checks,'unchanged_original_passages_verified':len(required),'full_book_rebuilt':False,'canonical_group_data_changed':False,'copy_sha256':m.sha(D/'copy.json'),'layout_helper':str(helper),'layout_helper_sha256':m.sha(helper),'staged_palettes_sha256':m.sha(D.parent/'colour-review/STAGED-PALETTES.json')}
    (D/'CHECKS.json').write_text(json.dumps(allchecks,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({'output':str(out),'checks':[{'folio':c['folio'],'bottom':c['content_bottom_mm'],'violations':c['violations'],'appendix_note':c.get('appendix_note_included')}for c in checks]},indent=2))
    assert not any(c['violations']for c in checks),'Fix layout violations before delivery'

if __name__=='__main__':main()
