"""Repackage existing comparison images without rerendering book pages."""
from pathlib import Path
import json,collections,html
from PIL import Image,ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3,landscape
from reportlab.lib.utils import ImageReader
D=Path(__file__).resolve().parent;R=D.parents[2];O=R/'output/pdf/interior-rendering-sweep-2026-11-30';C=O/'comparison-packs'
pages=json.loads((D/'COMPARISONS.json').read_text())['pages'];groups=collections.OrderedDict()
for p in pages:groups.setdefault(p['category'],[]).append(p)
# Share the maintained packaging implementation, skipping source extraction.
code=(D/'compare.py').read_text().split('PW,PH=landscape(A3)',1)[1]
exec(compile('PW,PH=landscape(A3)'+code,str(D/'compare.py'),'exec'))
