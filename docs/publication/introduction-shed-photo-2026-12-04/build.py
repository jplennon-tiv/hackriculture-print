"""Replace only the Introduction's upper portrait and its caption in native PDF."""
from pathlib import Path
from io import BytesIO
import hashlib
import json

import numpy as np
import pypdfium2 as pdfium
from pypdf import PdfReader, PdfWriter, Transformation
from pypdf.generic import FloatObject, NameObject, RectangleObject, TextStringObject
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'output/pdf/introduction-shed-photo-2026-12-04'
BASE = ROOT / 'output/pdf/interior-corrected-refresh-2026-11-30/Vegetable-Guru-Interior-Corrected-2026-11-30.pdf'
MASTER = ROOT / 'docs/publication/artwork-proposals/2026-11-25-introduction-oval-layout-01/Vegetable-Guru-Introduction-Oval-Trial.pdf'
IMAGE = ROOT / 'docs/publication/overnight-2026-11-19/openings/page-7-thumbnail-review/thumbnails/16-a-pause-on-the-plot.png'
EXPECTED = {
    BASE: '6ce7fb8dc59e91136e27c67d45698c4cbe1f04c062793b1f58dc2a86ef97979b',
    MASTER: '9a3d6eabfdff06d0b546b9b18a67fce4815e9dec097ec5e52445a159019326a5',
    IMAGE: '06c91e0c4e76a39d48e3b45e8a96b2c83e163c4187f6d6f7f646f0a30f50eaf0',
}
PORTRAIT = '/FormXob.cea31e2c832eee320cb7a5b5285e5b88'
CAPTION = 'A pause on the plot'

def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def render(source, page=0, scale=2):
    doc = pdfium.PdfDocument(source)
    return doc[page].render(scale=scale).to_pil().convert('RGB')

def main():
    assert not OUT.exists(), 'Create a new revision; do not overwrite a review.'
    for p, expected in EXPECTED.items():
        assert sha(p) == expected, str(p)
    baseline = PdfReader(BASE)
    approved = baseline.pages[4]
    writer = PdfWriter(clone_from=MASTER)
    page = writer.pages[0]
    assert approved.get_contents().operations == page.get_contents().operations
    assert list(page.mediabox) == list(approved.mediabox)
    page.cropbox = RectangleObject(approved.cropbox)
    page.trimbox = RectangleObject(approved.trimbox)
    page.bleedbox = RectangleObject(approved.bleedbox)
    # Preserve the actual assembled image encodings, especially the lower photo.
    for name, ref in approved['/Resources']['/XObject'].items():
        page['/Resources']['/XObject'][name] = ref.clone(writer)
    image_buf = BytesIO()
    c = canvas.Canvas(image_buf, pagesize=(10, 10), invariant=1)
    c.drawImage(str(IMAGE), 0, 0, 1, 1)
    c.save()
    image_page = PdfReader(BytesIO(image_buf.getvalue())).pages[0]
    image_obj = next(iter(image_page['/Resources']['/XObject'].values())).get_object()
    assert (image_obj['/Width'], image_obj['/Height']) == (623, 623)
    page['/Resources']['/XObject'][NameObject(PORTRAIT)] = writer._add_object(image_obj.clone(writer))
    stream = page.get_contents()
    ops = stream.operations
    draw = next(i for i, (a, o) in enumerate(ops) if o == b'Do' and a == [PORTRAIT])
    assert ops[draw - 1][1] == b'cm'
    # Square source placed without distortion; retain the exact existing oval.
    x, top, size = 100, -4, 98
    matrix = [size * mm, 0, 0, size * mm, x * mm, float(page.mediabox.height) - (top + size) * mm]
    ops[draw - 1] = ([FloatObject(v) for v in matrix], b'cm')
    first = next(i for i, (a, o) in enumerate(ops) if o == b'Tj' and a == ['Still from the author\x01s'])
    second = next(i for i, (a, o) in enumerate(ops) if o == b'Tj' and a == ['YouTube channel 2026'])
    ops[first] = ([TextStringObject(CAPTION)], b'Tj')
    lo = next(i for i in range(second, -1, -1) if ops[i][1] == b'BT')
    hi = next(i for i in range(second, len(ops)) if ops[i][1] == b'ET')
    stream.operations = ops[:lo] + ops[hi + 1:]
    page.replace_contents(stream)
    page['/Resources']['/Properties']['/VGIntroLayer2'][NameObject('/Name')] = TextStringObject('02 Seated shed portrait')
    OUT.mkdir(parents=True)
    output = OUT / 'Vegetable-Guru-Introduction-Seated-Shed-Review.pdf'
    writer.add_metadata({'/Title': 'The Vegetable Guru — Introduction with seated shed portrait', '/Author': 'John Lennon', '/Subject': 'Folio 5 image-swap review; retained source image, native type and existing oval. No brightness correction or supplier preparation.'})
    # Copy the current page graph into a clean one-page document, keeping the
    # same layer controls but omitting obsolete, unreferenced source photographs.
    native_buf = BytesIO()
    writer.write(native_buf)
    native = PdfReader(BytesIO(native_buf.getvalue()))
    clean = PdfWriter()
    clean.add_page(native.pages[0])
    clean.root_object[NameObject('/OCProperties')] = native.trailer['/Root']['/OCProperties'].clone(clean)
    clean.add_metadata(dict(writer.metadata))
    clean.write(output)
    assert np.array_equal(np.asarray(render(native_buf.getvalue())), np.asarray(render(output)))
    result = PdfReader(output).pages[0]
    expected_text = approved.extract_text().replace('Still from the author’s\nYouTube channel 2026\n', CAPTION + '\n')
    assert result.extract_text() == expected_text
    for name, ref in approved['/Resources']['/XObject'].items():
        if name != PORTRAIT:
            assert ref.get_object()._data == result['/Resources']['/XObject'][name].get_object()._data
    before_writer = PdfWriter()
    before_writer.add_page(approved)
    before_buf = BytesIO()
    before_writer.write(before_buf)
    before, after = render(before_buf.getvalue()), render(output)
    a, b = np.asarray(before), np.asarray(after)
    changed = np.any(a != b, axis=2)
    outside = changed.copy()
    outside[:600, 560:] = False
    assert not np.any(outside), 'Unexpected page change outside upper portrait/caption'
    yy, xx = np.where(changed)
    after.save(OUT / 'introduction-preview.png')
    before.save(OUT / 'introduction-before.png')
    # Existing logical page 4 is still the facing verso after the +2-page insert.
    facing = PdfWriter()
    w, h = float(page.mediabox.width), float(page.mediabox.height)
    spread = facing.add_blank_page(w * 2, h)
    spread.merge_page(baseline.pages[3])
    spread.merge_transformed_page(result, Transformation().translate(w, 0))
    spread_path = OUT / 'Facing-Blank-and-Introduction-Review.pdf'
    facing.write(spread_path)
    render(spread_path, scale=1.25).save(OUT / 'facing-spread-preview.png')
    for p, expected in EXPECTED.items():
        assert sha(p) == expected, 'Protected input changed'
    report = {
        'date': '2026-12-04', 'status': 'Requested image swap prepared; exact oval crop awaiting John’s review',
        'sourceImage': {'path': str(IMAGE.relative_to(ROOT)), 'sha256': EXPECTED[IMAGE], 'pixels': [623, 623], 'originalSelection': 'Image 16, A pause on the plot, approved in the two-thumbnail Introduction on 22 November 2026', 'provenance': 'Retained generated photographic study; no new generation or retouching'},
        'protectedSources': {str(p.relative_to(ROOT)): h for p, h in EXPECTED.items()},
        'placementMm': {'x': x, 'top': top, 'width': size, 'height': size, 'effectivePpi': 623 / (size / 25.4), 'clip': 'Original top-right asymmetric vector oval, unchanged'},
        'caption': {'old': 'Still from the author’s / YouTube channel 2026', 'new': CAPTION},
        'logicalFolio': 5, 'physicalPageAfterApprovedNewTitleLeaf': 7,
        'changedPixelBoundsAt144dpi': [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())],
        'checks': ['Text identical except requested-image caption', 'Lower 1991 photograph bytes unchanged', 'Rendered differences confined to upper portrait and caption', 'Photograph placed without stretching; existing oval, typography and body layout retained', 'Source hashes verified before and after'],
        'outputs': {p.name: {'sha256': sha(p), 'bytes': p.stat().st_size} for p in [output, spread_path]},
        'limits': ['Original retained image is 623 px square, approximately 161 ppi at this larger placement; assess/prepare print resolution during the photograph session before supplier upload', 'No whole-book rebuild or change to approved masters', 'Introduction wording is measurement-neutral; component can serve both print editions', 'No brightness change, upload or order'],
    }
    (OUT / 'CHECKS.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({'output': report['outputs'], 'changedPixelBoundsAt144dpi': report['changedPixelBoundsAt144dpi'], 'ppi': report['placementMm']['effectivePpi']}, indent=2))

if __name__ == '__main__':
    main()
