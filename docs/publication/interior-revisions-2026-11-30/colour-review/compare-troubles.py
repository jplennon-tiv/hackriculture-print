"""Compact preview of existing candidate versus the focused Troubles colour proof."""
from pathlib import Path
import hashlib, json
import pypdfium2 as pdfium
from PIL import Image, ImageDraw, ImageFont

R=Path(__file__).resolve().parents[4]
O=R/'output/pdf/troubles-colour-proof-2026-11-30'
BEFORE=R/'output/pdf/group-rotation-revision-2026-11-29/Vegetable-Guru-Interior-Seven-Groups-2026-11-29.pdf'
PROOF=O/'Vegetable-Guru-Troubles-Colour-Proof.pdf'
FONTS=R/'docs/publication/artwork-proposals/2026-11-24-section-opener-layered-masters-01/Fonts-Source'
expected='ff4d90cf9b883231a8e49a84f2207a630cb130628a0a0bb7e8d4ebdf9d109a5b'
assert hashlib.sha256(BEFORE.read_bytes()).hexdigest()==expected
before=pdfium.PdfDocument(str(BEFORE))
sheet=Image.new('RGB',(2100,850),'white');draw=ImageDraw.Draw(sheet)
title=ImageFont.truetype(str(FONTS/'Nunito-Bold.ttf'),36)
heading=ImageFont.truetype(str(FONTS/'Nunito-Bold.ttf'),30)
small=ImageFont.truetype(str(FONTS/'Nunito.ttf'),25)
ink='#173e2c'
draw.text((35,20),'Troubles pages — selected colours in context',font=title,fill=ink)
rows=[(102,'Beetroot','Roots & Onions: plum / rose-white'),(121,'Onion & Leek','Roots & Onions: plum / rose-white'),(132,'Tomato','Potato & Tomato: orange / apricot')]
for i,(folio,label,note) in enumerate(rows):
    x=35+i*690
    draw.text((x,90),label,font=heading,fill=ink)
    draw.text((x,134),'Previous candidate',font=small,fill=ink)
    draw.text((x+336,134),'Selected colours',font=small,fill=ink)
    images=[before[folio-1].render(scale=1.6).to_pil(),Image.open(O/f'folio-{folio:03d}.png')]
    for j,im in enumerate(images):
        im=im.convert('RGB');im.thumbnail((320,500),Image.Resampling.LANCZOS)
        sheet.paste(im,(x+j*336,181))
    draw.text((x,625),note,font=small,fill=ink)
draw.text((35,702),'Same advice, illustrations, spacing and page-count stickers.',font=small,fill=ink)
draw.text((35,743),'Focused proof only. The complete book has not been rebuilt.',font=small,fill=ink)
target=O/'comparison-selected-palettes.png';sheet.save(target)
print(target)
