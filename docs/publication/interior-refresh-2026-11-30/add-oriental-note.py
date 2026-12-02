"""Add the shared-map exception as native text without changing the guide body."""
from pathlib import Path
import argparse, hashlib, io, json, re
from pypdf import PdfReader, PdfWriter, overwrite_configuration
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
import pypdfium2 as pdfium

overwrite_configuration(zlib_maximum_output_length=160*1024*1024,
                        image_maximum_buffer_size=160*1024*1024)
D = Path(__file__).resolve().parent
R = D.parents[2]
NOTE = 'Rotation groups: brassica leaves 2; shungiku 4. See Appendix.'
FONT = R/'docs/publication/artwork-proposals/2026-11-24-section-opener-layered-masters-01/Fonts-Source/Nunito.ttf'
pdfmetrics.registerFont(TTFont('RotationNote', str(FONT)))

def build(source, page_index, output):
    source, output = Path(source), Path(output)
    reader = PdfReader(source)
    page = reader.pages[page_index]
    before_text = page.extract_text()
    assert 'Oriental' in before_text and 'Quick facts' in before_text
    assert NOTE not in before_text, 'Do not apply the note twice'
    width, height = float(page.mediabox.width), float(page.mediabox.height)
    x, baseline_from_top, size = 8*72/25.4, 91, 9
    note_width = pdfmetrics.stringWidth(NOTE, 'RotationNote', size)
    assert note_width < 270, 'Keep clear of the decorative hero'
    buffer = io.BytesIO()
    canvas = Canvas(buffer, pagesize=(width, height), invariant=1)
    canvas.setFillColor(HexColor('#173e2c'))
    canvas.setFont('RotationNote', size)
    canvas.drawString(x, height-baseline_from_top, NOTE)
    canvas.save()
    overlay = PdfReader(io.BytesIO(buffer.getvalue()))
    page.merge_page(overlay.pages[0])
    writer = PdfWriter()
    writer.add_page(page)
    writer.add_metadata({'/Title':'Oriental Leaves — rotation exception',
                         '/Author':'John Lennon',
                         '/Subject':'Review candidate: visible shungiku exception; native body retained'})
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('wb') as f:
        writer.write(f)
    after = PdfReader(output).pages[0].extract_text()
    norm = lambda s: re.sub(r'\s+', '', s)
    assert norm(before_text) in norm(after)
    assert norm(NOTE) in norm(after)
    doc = pdfium.PdfDocument(str(output))
    bitmap = doc[0].render(scale=1.7)
    bitmap.to_pil().save(output.with_suffix('.png'))
    receipt = {'source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
               'source_page_index':page_index,'output':str(output),
               'output_sha256':hashlib.sha256(output.read_bytes()).hexdigest(),
               'note':NOTE,'font_pt':size,'x_pt':x,'baseline_from_top_pt':baseline_from_top,
               'width_pt':note_width,'existing_text_retained':True,
               'source_images_modified':False,'review_status':'Awaiting visual and author review'}
    output.with_suffix('.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps(receipt, indent=2))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source')
    parser.add_argument('page_index', type=int)
    parser.add_argument('output')
    args = parser.parse_args()
    build(args.source, args.page_index, args.output)
