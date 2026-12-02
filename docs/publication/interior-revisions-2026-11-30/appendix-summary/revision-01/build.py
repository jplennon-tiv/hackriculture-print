"""One-page Appendix review; retain the approved calendar and native type.

Run only this focused proof. Page removal, navigation and index updates belong
to the next explicitly requested complete-book refresh.
"""
from pathlib import Path
import hashlib, importlib.util, json, shutil
from xml.sax.saxutils import escape
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from pypdf import PdfReader

D = Path(__file__).resolve().parent
R = D.parents[3]
O = R / 'output/pdf/appendix-summary-2026-11-30'
HELPER = R / 'docs/publication/group-rotation-revision-2026-11-29/explanation/build.py'
PALETTE = D.parent / 'colour-review/STAGED-PALETTES.json'
COPY = D / 'copy.json'
spec = importlib.util.spec_from_file_location('retained_calendar_and_native_page', HELPER)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
m.O = O
O.mkdir(parents=True, exist_ok=True)
copy = json.loads(COPY.read_text())
themes = {t['id']: t for t in json.loads(PALETTE.read_text())}
assert [g['id'] for g in copy['groups']] == list(m.groups)
assert all(g['label'] == m.groups[g['id']]['label'] == themes[g['id']]['group'] for g in copy['groups'])

def height(text, width, font='Body', size=9.45, leading=12.1):
    p = Paragraph(escape(text), ParagraphStyle('measure', fontName=font, fontSize=size, leading=leading))
    return p.wrap(width * m.MM, m.H)[1] / m.MM

p = m.Page(copy['parameters']['appendix_folio'], 'Appendix', 'Reading the guides', copy['parameters'])
p.c.setSubject('Review draft: calendar key and seven growing-group summaries')
x = p.left
y = p.header(copy['running_title'], *copy['title'])
y = p.para(copy['lead'], x, y, 160, 10.12, 13.45) + 3
calendar_y = y
y = m.draw_calendar(p, y) + 4
y = p.heading(copy['group_heading'], y) + 1.3
y = p.para(copy['group_intro'], x, y, 160, 9.45, 12.1) + 2.2

LABEL_W = 44
BODY_X = x + 50
BODY_W = 107
for row in copy['groups']:
    theme = themes[row['id']]
    lh = height(row['label'], LABEL_W, 'Bold')
    bh = height(row['text'], BODY_W)
    h = max(lh, bh) + 2.6
    p.box(x, y, 160, h, theme['paper'], 1.5)
    p.box(x, y, 1.35, h, theme['accent'], .65)
    p.para(row['label'], x + 3.2, y + (h-lh)/2, LABEL_W, 9.45, 12.1, theme['deep'], 'Bold', 'group-label')
    p.para(row['text'], BODY_X, y + (h-bh)/2, BODY_W, 9.45, 12.1)
    p.group_rows.append({'id': row['id'], 'label': row['label'], 'y': y, 'height': h, 'summary': row['text'], 'palette': {k:theme[k] for k in ['accent','deep','paper']}})
    y += h + .9
y += 1.5
y = p.para(copy['rotation_reference'], x, y, 160, 9.45, 12.1, font='Bold')
record = p.finish(copy['source_note'], y)
assert len(record['calendar_cells']) == 48
assert not record['rotation_map'] and record['matrix'] is None
for i, c in enumerate(record['calendar_cells']):
    assert c['state'] == m.calendar['rows'][i//12]['months'][i%12]
assert not record['violations'], record['violations']
dest = O / 'Vegetable-Guru-Appendix-Review.pdf'
shutil.copyfile(p.out, dest)
assert len(PdfReader(dest).pages) == 1
checks = {
    'date': '2026-11-30', 'status': 'focused proof generated; awaiting visual review',
    'pdf': str(dest), 'sha256': m.sha(dest), 'size_bytes': dest.stat().st_size,
    'page_count': 1, 'page_mm': [185,240], 'full_book_rebuilt': False,
    'source_hashes': {str(f):m.sha(f) for f in [COPY, Path(__file__), HELPER, PALETTE, m.CALENDAR]},
    'calendar': {'source': str(m.CALENDAR), 'y_mm': calendar_y, 'unchanged_states': True, 'cell_count':48},
    'groups': {'count':len(copy['groups']), 'canonical_labels_match':True, 'accepted_palette_tokens_used':True},
    'units': 'No measurement-dependent prose in this page; same native layout for both editions.',
    'page': record
}
(D/'CHECKS.json').write_text(json.dumps(checks, ensure_ascii=False, indent=2)+'\n')
print(json.dumps({k:checks[k] for k in ['pdf','sha256','size_bytes','page_count']} | {'content_bottom_mm':record['content_bottom_mm'], 'violations':record['violations']}))
