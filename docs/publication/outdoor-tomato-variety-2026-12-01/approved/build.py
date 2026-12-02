"""Single-page Outdoor Tomato proof, derived from the accepted native page."""
from pathlib import Path
from collections import Counter
import ast, copy, hashlib, importlib.util, json, logging, re
import numpy as np
import pdfplumber
import pypdfium2 as pdfium
from PIL import Image
from pypdf import PdfReader, PdfWriter, PageObject, Transformation
from pypdf.generic import NameObject, DecodedStreamObject

logging.getLogger('pdfminer').setLevel(logging.ERROR)
D = Path(__file__).resolve().parent
R = D.parents[2]
W, H = 185 * 72 / 25.4, 240 * 72 / 25.4
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
recipe = json.loads((D / 'COPY.json').read_text())
source = R / recipe['source']
assert sha(source) == recipe['sourceSha256']
assert not (D / 'APPROVAL.json').exists(), 'Preserve an approved proof; use a new revision.'
record_source = R.parent / 'hackriculture-data/vegetables/tomato_outdoor/tomato_outdoor.json'
record_sha = sha(record_source)
facing = R / 'output/pdf/interior-rendering-sweep-2026-11-30/pages/folio-093.pdf'
facing_sha = sha(facing)

spec = importlib.util.spec_from_file_location('native', R / 'scripts/interior-six-fixes.py')
n = importlib.util.module_from_spec(spec)
spec.loader.exec_module(n)
donor_dir = R / 'docs/publication/whole-book-order-preview/interior-six-fixes-2026-11-22'
records = json.loads((donor_dir / 'TEXT-MAP.json').read_text())
fonts = PdfReader(donor_dir / 'before-reading.pdf')
writer = PdfWriter()
paint = n.Painter(fonts, writer, records)
clones = []
for helper, names in [
    ('docs/publication/aphid-advice-2026-11-27/build-troubles.py', ['mult']),
    ('docs/publication/brassica-five-page-layout-2026-11-28/build.py', ['region']),
]:
    path = R / helper
    tree = ast.parse(path.read_text())
    exec(compile(ast.Module(body=[f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name in names], type_ignores=[]), str(path), 'exec'))

refs = {
    'title': next(i for i, r in enumerate(records) if r['folio'] == 92 and r['text'] == 'Sungold F1'),
    'body': next(i for i, r in enumerate(records) if r['folio'] == 92 and r['text'].startswith('A sweet orange')),
    'type': next(i for i, r in enumerate(records) if r['folio'] == 92 and r['text'] == 'CORDON'),
}
sizes = {'title': 12.75, 'body': 8.625, 'type': 7.0425}
colour = (23 / 255, 62 / 255, 44 / 255)
paper = (1, 242 / 255, 227 / 255)
panel = (1, 240 / 255, 220 / 255)
xs = [31.6761, 180.8561, 330.0361]
column_width = 137.0
second_row_shift = -4.5
baselines = {'type': H - 213.4201 + second_row_shift,
             'title': H - 198.4201 + second_row_shift,
             'body': H - 184.9197 + second_row_shift}
leading = 10.5

def width(text, role):
    return sum(paint.choose(refs[role], ch)[2].get(ch, 500) * sizes[role] / 1000 for ch in text)

def wrap(text):
    words, lines = text.split(), []
    while words:
        line = []
        while words and width(' '.join(line + [words[0]]), 'body') <= column_width + .02:
            line.append(words.pop(0))
        assert line, 'Unbreakable word exceeds the column.'
        lines.append(' '.join(line))
    return lines

entries = recipe['existingBottomRow'] + [recipe['addition']]
wrapped = [wrap(v['text']) for v in entries]
assert max(map(len, wrapped)) == 4, wrapped
assert all(width(v['name'], 'title') <= column_width for v in entries)
assert all(width(v['type'].upper(), 'type') <= column_width for v in entries)

reader = PdfReader(source)
src = reader.pages[0]
page = PageObject.create_blank_page(width=W, height=H)
# Preserve the original upper page and first variety row, including all artwork.
# Extend only the lower panel, then retain all four risk entries with tighter gaps.
paint.rect(0, 0, W, H, paper)
paint.rounded(22.500018, 355.144879, 453.749717, 174.000032, panel, r=12)
background = PageObject.create_blank_page(width=W, height=H)
paint.finish(background)
page.merge_page(background)
page.merge_page(region(src, (0, 0, W, 455)))
page.merge_transformed_page(region(src, (0, 525, W, 548)), Transformation().translate(0, -6))
page.merge_transformed_page(region(src, (0, 548, W, 574)), Transformation().translate(0, -3))
page.merge_transformed_page(region(src, (0, 574, W, 641)), Transformation().translate(0, -1.5))
page.merge_page(region(src, (0, 645, W, H)))
for x, v, lines in zip(xs, entries, wrapped):
    paint.text(v['type'].upper(), refs['type'], sizes['type'], x, baselines['type'], colour=colour)
    paint.text(v['name'], refs['title'], sizes['title'], x, baselines['title'], colour=colour)
    for i, line in enumerate(lines):
        paint.text(line, refs['body'], sizes['body'], x, baselines['body'] + leading * i, colour=colour)
overlay = PageObject.create_blank_page(width=W, height=H)
paint.finish(overlay)
page.merge_page(overlay)
writer.add_page(page)
writer.set_page_label(0, 0, style='/D', start=92)
writer.add_metadata({'/Title': 'The Vegetable Guru – Outdoor Tomatoes – Tumbling Tom Red',
                     '/Author': 'John Lennon',
                     '/Subject': 'Working proof of page 92. Six varieties; Traditional measurements. For review.'})
O = R / 'output/pdf/outdoor-tomato-variety-2026-12-01'
O.mkdir(parents=True, exist_ok=True)
target = O / 'Vegetable-Guru-Outdoor-Tomatoes-Page-92.pdf'
writer.compress_identical_objects(remove_duplicates=True, remove_unreferenced=True)
writer.write(target)

normal = lambda text: re.sub(r'\s+', '', text)
def sig(c, dy=0):
    return (c['text'], round(c['x0'], 2), round(c['top'] + dy, 2),
            round(c['size'], 3), str(c['non_stroking_color']))

with pdfplumber.open(source) as before, pdfplumber.open(target) as after:
    original = before.pages[0]
    revised = after.pages[0]
    assert len(after.pages) == 1
    assert abs(revised.width - W) < .01 and abs(revised.height - H) < .01
    kept = Counter()
    for c in original.chars:
        if 455 <= c['top'] < 525:
            continue
        dy = 6 if 525 <= c['top'] < 548 else 3 if 548 <= c['top'] < 574 else 1.5 if 574 <= c['top'] < 641 else 0
        kept[sig(c, dy)] += 1
    actual = Counter(sig(c) for c in revised.chars)
    assert not (kept - actual), ('Retained glyph mismatch', list((kept - actual).items())[:8])
    # Column extraction avoids confusing adjacent lines in the three-column panel.
    for x, v in zip(xs, entries):
        cell = revised.crop((x - .1, 454, x + column_width + .5, 530))
        cell_text = normal(cell.extract_text())
        assert normal(v['name']) in cell_text and normal(v['text']) in cell_text, v['name']
    risk_bottom = max(c['bottom'] for c in revised.chars if 574 < c['top'] < 645)
    footer_top = min(c['top'] for c in revised.chars if c['top'] > 645)
    clearance = (footer_top - risk_bottom) * 25.4 / 72
    assert clearance >= 4.0, clearance

before_doc = pdfium.PdfDocument(str(source))
after_doc = pdfium.PdfDocument(str(target))
before_image = before_doc[0].render(scale=2.5).to_pil().convert('RGB')
after_image = after_doc[0].render(scale=2.5).to_pil().convert('RGB')
a, b = np.asarray(before_image), np.asarray(after_image)
mask = np.zeros(a.shape[:2], dtype=bool)
mask[int(454 * 2.5):int(645 * 2.5), :] = True
outside = int(np.count_nonzero(np.any(a != b, axis=2) & ~mask))
assert outside == 0, ('Unexpected changed pixels outside adjusted lower section', outside)
after_image.save(O / 'Outdoor-Tomatoes-Page-92.png')
pair = Image.new('RGB', (before_image.width * 2, before_image.height), 'white')
pair.paste(before_image, (0, 0)); pair.paste(after_image, (before_image.width, 0))
pair.save(D / 'before-after.jpg', quality=93)
facing_doc = pdfium.PdfDocument(str(facing))
right = facing_doc[0].render(scale=1.7).to_pil().convert('RGB')
left = after_doc[0].render(scale=1.7).to_pil().convert('RGB')
spread = Image.new('RGB', (left.width + right.width, max(left.height, right.height)), 'white')
spread.paste(left, (0, 0)); spread.paste(right, (left.width, 0)); spread.save(D / 'spread-check.jpg', quality=93)
assert sha(source) == recipe['sourceSha256'] and sha(record_source) == record_sha and sha(facing) == facing_sha
checks = {'date': '2026-12-01', 'status': 'Technical checks passed; visual review follows',
          'folio': 92, 'pages': 1, 'edition': recipe['edition'],
          'source': recipe['source'], 'sourceSha256': sha(source), 'copySha256': sha(D / 'COPY.json'),
          'pdf': str(target.relative_to(R)), 'sha256': sha(target),
          'originalFiveVarietiesPreserved': True, 'existingTextSizesPreserved': True,
          'sizesPt': sizes, 'lines': dict(zip([v['name'] for v in entries], wrapped)),
          'secondRowShiftPt': second_row_shift, 'riskHeadingShiftPt': 6, 'riskTitleShiftPt': 3,
          'riskBodyShiftPt': 1.5, 'footerClearanceMm': clearance,
          'changedPixelsOutsideAdjustedLowerSection': outside, 'nativeTextRetained': True,
          'canonicalRecordUnchanged': record_sha, 'facingPageUnchanged': facing_sha,
          'fullInteriorChanged': False, 'approval': 'Awaiting John’s review'}
(D / 'CHECKS.json').write_text(json.dumps(checks, indent=2) + '\n')
print(json.dumps(checks, indent=2))
