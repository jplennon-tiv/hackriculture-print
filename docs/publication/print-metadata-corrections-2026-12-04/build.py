"""Bounded native-PDF revision; never overwrite the approved print masters."""
from pathlib import Path
from io import BytesIO
import hashlib
import json

import numpy as np
import pypdfium2 as pdfium
from pypdf import PdfReader, PdfWriter
from pypdf.generic import FloatObject, NameObject, RectangleObject, TextStringObject
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = ROOT / 'output/pdf/print-metadata-corrections-2026-12-04'
TITLE_DIR = ROOT / 'docs/publication/artwork-proposals/2026-11-25-interior-title-actor-redraw-08/Layered-Title-Page'
TITLE = TITLE_DIR / 'Layered-Master.pdf'
REAR = ROOT / 'output/pdf/cover-print-resolution-review/Vegetable-Guru-Rear-Print-Resolution-Proposal.pdf'
WRAP = ROOT / 'output/pdf/cover-print-resolution-review/Vegetable-Guru-Corrected-Cover-Wrap-Proof.pdf'
BASE = ROOT / 'output/pdf/interior-corrected-refresh-2026-11-30/Vegetable-Guru-Interior-Corrected-2026-11-30.pdf'
EXPECTED = {
    TITLE: 'e0d74f508b640870c339425f315bfe785675c8b4de2d967e83de65459483a630',
    REAR: '8ca5faa9c2a359a11f31b31949bb55d7e9ae2ff9d7facc18a6c8c77adb2db077',
    WRAP: '5b1f446d33b80c5e4f4f7f340f6b772aa6c016f74ca6d41f4587391eeecdbf2b',
    BASE: '6ce7fb8dc59e91136e27c67d45698c4cbe1f04c062793b1f58dc2a86ef97979b',
}

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def render(path, scale=2):
    doc = pdfium.PdfDocument(path)
    return doc[0].render(scale=scale).to_pil().convert('RGB')

def changed_bounds(before, after, allowed):
    a, b = np.asarray(render(before)), np.asarray(render(after))
    assert a.shape == b.shape
    changed = np.any(a != b, axis=2)
    permitted = np.zeros(changed.shape, dtype=bool)
    for x0, y0, x1, y1 in allowed:
        permitted[y0:y1, x0:x1] = True
    assert not np.any(changed & ~permitted), 'Unexpected artwork/layout change'
    yy, xx = np.where(changed)
    return [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())]

def main():
    assert not OUT.exists(), 'Use a new revision folder; do not overwrite review files.'
    for path, expected in EXPECTED.items():
        assert digest(path) == expected, str(path)
    approved = PdfReader(BASE).pages[0]
    title_source = PdfReader(TITLE).pages[0]
    assert approved.get_contents().operations == title_source.get_contents().operations
    reference_writer = PdfWriter()
    reference_writer.add_page(approved)
    reference_buf = BytesIO()
    reference_writer.write(reference_buf)
    before_title = reference_buf.getvalue()
    OUT.mkdir(parents=True)

    writer = PdfWriter(clone_from=TITLE)
    page = writer.pages[0]
    page.mediabox = RectangleObject(approved.mediabox)
    page.cropbox = RectangleObject(approved.cropbox)
    page.trimbox = RectangleObject(approved.trimbox)
    page.bleedbox = RectangleObject(approved.bleedbox)
    # The approved assembly uses a JPEG of the same photograph. Preserve its
    # exact image stream, while retaining the editable seven-layer title master.
    for name, ref in approved['/Resources']['/XObject'].items():
        page['/Resources']['/XObject'][name] = ref.clone(writer)
    stream = page.get_contents()
    ops = stream.operations
    credit = next(i for i, (a, o) in enumerate(ops) if o == b'Tj' and a == ['Text \x01 John Lennon [year].'])
    tm = next(i for i in range(credit - 1, -1, -1) if ops[i][1] == b'Tm')
    font = page['/Resources']['/Font']['/F3+0']
    width = lambda s: sum(font['/Widths'][ord(c) - font['/FirstChar']] for c in s) * 8.25 / 1000
    old, new = ops[credit][0][0], 'Text \x01 John Lennon 2026.'
    ops[tm][0][4] = FloatObject(float(ops[tm][0][4]) + (width(old) - width(new)) / 2)
    ops[credit] = ([TextStringObject(new)], b'Tj')
    isbn = next(i for i, (a, o) in enumerate(ops) if o == b'Tj' and a == ['ISBN [To be supplied]'])
    lo = next(i for i in range(isbn, -1, -1) if ops[i][1] == b'BT')
    hi = next(i for i in range(isbn, len(ops)) if ops[i][1] == b'ET')
    stream.operations = ops[:lo] + ops[hi + 1:]
    page.replace_contents(stream)
    title_out = OUT / 'Vegetable-Guru-Title-Copyright-2026-No-ISBN.pdf'
    writer.write(title_out)
    title_text = PdfReader(title_out).pages[0].extract_text()
    assert title_text == title_source.extract_text().replace('[year]', '2026').replace('ISBN [To be supplied]\n', '')

    writer = PdfWriter(clone_from=REAR)
    page = writer.pages[0]
    stream = page.get_contents()
    ops = stream.operations
    assert ops[132] == ([TextStringObject('£17.50')], b'Tj')
    assert ops[136][1] == b're' and ops[137][1] == b'f'
    assert ops[147][1] == b'Q'
    # Omit the old price and the complete native white panel/placeholder block.
    stream.operations = ops[:129] + ops[147:]
    page.replace_contents(stream)
    pdfmetrics.registerFont(TTFont('GuruPriceLilita', str(TITLE_DIR / 'Fonts-Source/Lilita.ttf')))
    price_buf = BytesIO()
    c = canvas.Canvas(price_buf, pagesize=(float(page.mediabox.width), float(page.mediabox.height)))
    c.setFillColorRGB(0.02745098, 0.2431373, 0.1568627)
    c.setFont('GuruPriceLilita', 16)
    # Same right edge, font face, size and colour; raised 10.90 mm to title baseline.
    c.drawRightString(497.4803, 154.2047, '£15.99')
    c.save()
    page.merge_page(PdfReader(BytesIO(price_buf.getvalue())).pages[0])
    rear_out = OUT / 'Vegetable-Guru-Rear-1599-No-Barcode.pdf'
    writer.write(rear_out)
    rear_page = PdfReader(rear_out).pages[0]
    assert '£15.99' in rear_page.extract_text()
    assert '£17.50' not in rear_page.extract_text() and 'ISBN' not in rear_page.extract_text()
    old_rear = PdfReader(REAR).pages[0]
    photo_hashes = {}
    for name, ref in old_rear['/Resources']['/XObject'].items():
        obj = ref.get_object()
        assert obj._data == rear_page['/Resources']['/XObject'][name].get_object()._data
        photo_hashes[name] = hashlib.sha256(obj._data).hexdigest()

    writer = PdfWriter(clone_from=WRAP)
    resources = writer.pages[0]['/Resources']['/XObject']
    rear_form = resources['/Rear'].get_object()
    rear_form.set_data(rear_page.get_contents().get_data())
    rear_form[NameObject('/Resources')] = rear_page['/Resources'].clone(writer)
    wrap_out = OUT / 'Vegetable-Guru-Cover-Wrap-1599-No-Barcode-Review.pdf'
    writer.add_metadata({'/Title': 'The Vegetable Guru — £15.99, no barcode placeholder', '/Subject': 'Trim-only review; provisional 12.5 mm spine. Not a supplier-ready cover.'})
    writer.write(wrap_out)
    old_wrap = PdfReader(WRAP).pages[0]['/Resources']['/XObject']
    new_wrap = PdfReader(wrap_out).pages[0]['/Resources']['/XObject']
    for key in ('/Front', '/Spine'):
        assert old_wrap[key].get_data() == new_wrap[key].get_data()

    proof = PdfWriter()
    proof.add_page(PdfReader(title_out).pages[0])
    proof.add_page(rear_page)
    proof.add_metadata({'/Title': 'The Vegetable Guru — title and back-cover corrections, 4 December 2026', '/Subject': 'Focused review only; final assembly and production preflight pending.'})
    proof_out = OUT / 'Vegetable-Guru-Title-and-Rear-Corrections-Review.pdf'
    proof.write(proof_out)
    bounds = {
        'title': changed_bounds(before_title, title_out, [(200, 1190, 850, 1225), (400, 1260, 750, 1325)]),
        'rear': changed_bounds(REAR, rear_out, [(690, 1010, 1010, 1320)]),
        'wrap': changed_bounds(WRAP, wrap_out, [(690, 1010, 1010, 1320)]),
    }
    for name, path in [('title', title_out), ('rear', rear_out), ('wrap', wrap_out)]:
        render(path, 1.7).save(OUT / f'{name}-preview.png')
    for path, expected in EXPECTED.items():
        assert digest(path) == expected, 'Protected original changed'
    report = {
        'date': '2026-12-04', 'status': 'Review candidate; user approval pending; not assembled or uploaded',
        'changes': ['Title ISBN placeholder removed', 'Copyright year set to 2026', 'Rear white ISBN/BARCODE panel removed', 'Paperback price changed to £15.99 and raised 10.90 mm, aligned to title baseline'],
        'protectedSources': {str(p.relative_to(ROOT)): h for p, h in EXPECTED.items()},
        'checks': ['Current approved folio 1 native operations match the layered source; its exact approved JPEG stream is retained', 'Title text differs only by requested edits', 'All 16 rear photograph streams and wood form preserved exactly', 'Front/spine native drawing streams unchanged', 'Rendered pixel differences confined to requested text/panel regions', 'Protected original hashes rechecked'],
        'rearXObjectHashes': photo_hashes, 'changedPixelBoundsAt144dpi': bounds,
        'outputs': {p.name: {'sha256': digest(p), 'bytes': p.stat().st_size} for p in [title_out, rear_out, wrap_out, proof_out]},
        'limits': ['Traditional measurements title; carry the same correction into the future Metric print title', 'Existing section page-count copy retained; reconcile against final book assembly', 'No image brightness edits', 'Trim-only cover review with provisional 12.5 mm spine; final supplier geometry/bleed/preflight pending'],
    }
    (OUT / 'CHECKS.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'outputs': report['outputs'], 'changedPixelBoundsAt144dpi': bounds}, indent=2))

if __name__ == '__main__':
    main()
