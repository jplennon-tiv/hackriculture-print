"""Text title and blank reverse for print, modelled on the approved Kindle opening."""
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import hashlib
import json
import subprocess
import xml.etree.ElementTree as ET

import numpy as np
import pypdfium2 as pdfium
from pypdf import PdfReader, PdfWriter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'output/pdf/plain-title-leaf-2026-12-04'
EPUB = ROOT / 'output/kindle/full-draft-2026-12-03-compact-layout-v6/The-Vegetable-Guru-Traditional-Kindle-Compact-Layout.epub'
PHOTO = ROOT / 'output/pdf/print-metadata-corrections-2026-12-04/Vegetable-Guru-Title-Copyright-2026-No-ISBN.pdf'
FONTS = ROOT / 'docs/publication/artwork-proposals/2026-11-25-interior-title-actor-redraw-08/Layered-Title-Page/Fonts-Source'
NODE = '/Users/johnlennon/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node'
NS = {'x': 'http://www.w3.org/1999/xhtml'}
W, H = 185 * mm, 240 * mm
EXPECTED = {
    EPUB: '3269c003d490b2b15363702a1b37238b13ac1e0d2607e18e7c15412a930dace5',
    PHOTO: '9755e96c1687ca50ab6257e56316a61003c4521e93e6622a914d7cedc23715f4',
}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def text(node):
    return ' '.join(''.join(node.itertext()).split())

def wrap(value, font, size, width):
    rows, row = [], ''
    for word in value.split():
        candidate = (row + ' ' + word).strip()
        if row and pdfmetrics.stringWidth(candidate, font, size) > width:
            rows.append(row)
            row = word
        else:
            row = candidate
    return rows + [row]

def render(path, index=0, scale=1.7):
    doc = pdfium.PdfDocument(path)
    return doc[index].render(scale=scale).to_pil().convert('RGB')

def main():
    assert not OUT.exists(), 'Use a separate output folder for a new design revision.'
    for p, h in EXPECTED.items():
        assert sha(p) == h, str(p)
    copy = json.loads(subprocess.check_output([NODE, '--input-type=module', '-e',
        "import {readBookLayout,bookLayoutRevision} from '../hackriculture-data/lib/book-layout.mjs';"
        "const revision=bookLayoutRevision();const d=readBookLayout();"
        "if(revision!==bookLayoutRevision())throw Error('Book copy changed');"
        "console.log(JSON.stringify({revision,title:d.book.title,subtitle:d.book.subtitle,author:d.book.authorName,copyright:d.publication.copyright.paragraphs}));"
    ], cwd=ROOT, text=True))
    with ZipFile(EPUB) as z:
        model = ET.fromstring(z.read('OEBPS/copyright.xhtml'))
    brand = model.find('.//x:div[@class="text-title-brand"]', NS)
    heading = brand.find('x:h1', NS)
    title_lines = [text(n) for n in heading.findall('x:span', NS)]
    assert ' '.join(title_lines) == copy['title'] == 'The Vegetable Guru'
    by_class = {n.get('class'): text(n) for n in brand.findall('x:p', NS)}
    assert by_class['title-subtitle'] == copy['subtitle']
    assert by_class['title-author'] == copy['author']
    edition = by_class['title-edition']
    assert edition == 'Traditional measurements edition'
    publication = model.find('.//x:div[@class="title-publication"]', NS)
    publisher = text(publication[0])
    assert publisher == 'Published by Hackriculture in 2026'
    assert text(publication[2]) == copy['copyright'][1]
    assert copy['copyright'][0] == 'Text © John Lennon 2026.'
    for name, filename in [('TitleLilita', 'Lilita.ttf'), ('TitleNunito', 'Nunito.ttf'), ('TitleNunitoBold', 'Nunito-Bold.ttf')]:
        pdfmetrics.registerFont(TTFont(name, str(FONTS / filename)))
    OUT.mkdir(parents=True)
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=(W, H), pageCompression=1, invariant=1)
    c.setTitle('The Vegetable Guru — plain text title leaf')
    c.setAuthor(copy['author'])
    c.setFillColorRGB(21 / 255, 63 / 255, 48 / 255)
    metrics = []
    def line(value, baseline_from_top_mm, font, size):
        x, y = 17 * mm, H - baseline_from_top_mm * mm
        width = pdfmetrics.stringWidth(value, font, size)
        ascent, descent = pdfmetrics.getAscentDescent(font, size)
        assert x >= 17 * mm and x + width <= W - 8 * mm
        assert y + descent >= 18 * mm and y + ascent <= H - 14 * mm
        c.setFont(font, size)
        c.drawString(x, y, value)
        metrics.append({'text': value, 'font': font, 'sizePt': size, 'baselineFromTopMm': baseline_from_top_mm, 'widthMm': width / mm})
    # Kindle's stacked title, left alignment and book fonts, spaced for print.
    for value, baseline, size in zip(title_lines, [40, 65, 89], [26, 64, 64]):
        line(value, baseline, 'TitleLilita', size)
    for value, baseline in zip(['Your at-a-glance', 'growing companion'], [105, 112]):
        line(value, baseline, 'TitleNunitoBold', 15.75)
    line(copy['author'], 132, 'TitleNunitoBold', 16)
    line(edition, 142, 'TitleNunito', 11)
    c.setStrokeColorRGB(163 / 255, 173 / 255, 163 / 255)
    c.setLineWidth(.5)
    c.line(17 * mm, H - 184 * mm, W - 8 * mm, H - 184 * mm)
    line(publisher, 193, 'TitleNunito', 10)
    line(copy['copyright'][0], 203, 'TitleNunito', 9)
    rights = wrap(copy['copyright'][1], 'TitleNunito', 8.25, 154 * mm)
    for i, value in enumerate(rights):
        line(value, 211 + i * 4.2, 'TitleNunito', 8.25)
    c.showPage()
    c.save()
    title = PdfReader(BytesIO(buf.getvalue())).pages[0]
    leaf = PdfWriter()
    leaf.add_page(title)
    leaf.add_blank_page(W, H)
    leaf.add_metadata({'/Title': 'The Vegetable Guru — plain title and blank reverse', '/Author': copy['author'], '/Subject': 'Two unnumbered preliminary pages; insert before the photographic title. Layout review, not supplier-ready.'})
    leaf_out = OUT / 'Vegetable-Guru-Plain-Title-and-Blank-Reverse.pdf'
    leaf.write(leaf_out)
    # Clone the photo master to retain its layer controls, then insert the leaf.
    proof = PdfWriter(clone_from=PHOTO)
    proof.insert_page(title, 0)
    proof.insert_blank_page(W, H, index=1)
    proof.add_metadata({'/Title': 'The Vegetable Guru — three-page opening review', '/Subject': 'Text title, blank reverse, approved photographic title. Body numbering remains unchanged; two preliminary pages add to physical print count.'})
    proof_out = OUT / 'Vegetable-Guru-New-Opening-Three-Page-Review.pdf'
    proof.write(proof_out)
    result = PdfReader(proof_out)
    assert len(result.pages) == 3
    assert result.pages[1].extract_text() == ''
    assert result.pages[1].get_contents() is None
    assert result.pages[2].get_contents().get_data() == PdfReader(PHOTO).pages[0].get_contents().get_data()
    first = result.pages[0].extract_text()
    for phrase in [*title_lines, copy['author'], edition, publisher, copy['copyright'][0]]:
        assert phrase in first
    assert 'ISBN' not in first and '[' not in first
    assert np.all(np.asarray(render(proof_out, 1)) == 255)
    assert np.array_equal(np.asarray(render(proof_out, 2)), np.asarray(render(PHOTO)))
    fonts = result.pages[0]['/Resources']['/Font']
    used = [f.get_object() for f in fonts.values() if f.get_object().get('/Subtype') == '/TrueType']
    assert len(used) == 3 and all('/FontFile2' in f['/FontDescriptor'] for f in used)
    for i in range(3):
        render(proof_out, i).save(OUT / f'opening-{i + 1:02d}.png')
    for p, h in EXPECTED.items():
        assert sha(p) == h, 'Protected input changed'
    report = {
        'date': '2026-12-04', 'status': 'Layout candidate for John; request to add the leaf is authorised, exact typography awaiting review',
        'sourceEpub': {'path': str(EPUB.relative_to(ROOT)), 'sha256': EXPECTED[EPUB], 'document': 'OEBPS/copyright.xhtml'},
        'approvedPhotoTitle': {'path': str(PHOTO.relative_to(ROOT)), 'sha256': EXPECTED[PHOTO]},
        'bookCopyRevision': copy['revision'], 'typeGeometry': metrics,
        'sequence': [{'physicalPage': 1, 'side': 'recto', 'content': 'plain text title', 'printedFolio': None}, {'physicalPage': 2, 'side': 'verso', 'content': 'blank reverse', 'printedFolio': None}, {'physicalPage': 3, 'side': 'recto', 'content': 'approved photographic title', 'existingLogicalPage': 1}],
        'assemblyPlan': {'existingPages': 170, 'addedPreliminaryPages': 2, 'newPhysicalPages': 172, 'existingLogicalFoliosUnchanged': True, 'physicalPageOffsetForExistingBook': 2, 'parityUnchanged': True, 'supplierSpineAndPageCountMustBeRefreshed': True},
        'intentionalDifferencesFromKindle': ['Print typography and vertical spacing at 185 × 240 mm', 'Copyright year 2026 follows approved print source', 'Ebook ISBN omitted', 'Genuinely blank reverse added'],
        'checks': ['Three embedded TrueType fonts', 'All text inside binding/trim safety margins', 'All requested title and publication text present', 'Blank reverse has no content stream and renders pure white', 'Photographic title native contents and rendered pixels unchanged', 'Protected EPUB and approved photographic PDF hashes unchanged'],
        'outputs': {p.name: {'sha256': sha(p), 'bytes': p.stat().st_size} for p in [leaf_out, proof_out]},
        'limits': ['Focused Traditional opening proof; full book not rebuilt', 'No supplier bleed/preflight, portal upload, activation or order', 'Carry equivalent edition label into the future Metric print leaf'],
    }
    (OUT / 'CHECKS.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({'outputs': report['outputs'], 'assemblyPlan': report['assemblyPlan']}, indent=2))

if __name__ == '__main__':
    main()
