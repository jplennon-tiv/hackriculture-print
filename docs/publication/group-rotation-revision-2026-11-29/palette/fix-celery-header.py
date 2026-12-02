"""Apply the reviewed mixed-category header without rerunning raster painting."""
import json
from pypdf import PdfReader,PdfWriter
import build

rows=json.loads((build.D/'PAGE-MAP.json').read_text());path=build.R/rows[0]['componentFile']
reader=PdfReader(path);writer=PdfWriter();writer.append(reader)
row=next(x for x in rows if x['baselineFolio']==112)
row['header']=build.replace_header(writer.pages[row['componentIndex']],build.themes[row['category']],writer,False,['Salads & Leafy Crops','Roots & Onions'])
row['categories']=['Salads & Leafy Crops','Roots & Onions']
row['changes']['mixedCategoryHeader']=True
tmp=path.with_name(path.stem+'-mixed-header.pdf');writer.write(tmp);tmp.replace(path)
(build.D/'PAGE-MAP.json').write_text(json.dumps(rows,indent=2)+'\n')
delivery=json.loads((build.D/'DELIVERY.json').read_text());delivery.update(sha256=build.sha(path),bytes=path.stat().st_size,mixedCategoryHeaderFolio=112)
(build.D/'DELIVERY.json').write_text(json.dumps(delivery,indent=2)+'\n')
doc=build.pdfium.PdfDocument(path);page=doc[row['componentIndex']];bitmap=page.render(scale=1.5);bitmap.to_pil().save(build.O/'after-112.png');bitmap.close();page.close()
print(json.dumps(row['header']))
