"""Verify retained native text geometry and original image streams on every page."""
from pathlib import Path
import argparse,hashlib,json,re
from collections import Counter
from pypdf import PdfReader
from pypdf.generic import ContentStream
from pypdf._text_extraction import mult

D=Path(__file__).resolve().parent;R=D.parents[3];O=R/'output/pdf/group-rotation-revision-2026-11-29/palette'
BASE=R/'output/pdf/interior-refresh-2026-11-29/Vegetable-Guru-Interior-Refresh-2026-11-29.pdf'
H=240*72/25.4
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def body_runs(page):
    runs=[];headers=[]
    def visit(text,cm,tm,font,size):
        text=re.sub(r'\s+',' ',text).strip()
        if not text:return
        x,y=mult(tm,cm)[4:];top=H-y
        row=(text,round(x,3),round(y,3),round(size,3),str((font or {}).get('/BaseFont','')))
        if 15<x<500 and 21<top<29 and 9.8<size<10.2:headers.append(row)
        else:runs.append(row)
    page.extract_text(visitor_text=visit)
    return runs,headers

def image_records(page):
    records=[];seen=set()
    def walk(obj,resources):
        key=(id(obj.indirect_reference.pdf),obj.indirect_reference.idnum)if obj.indirect_reference else id(obj)
        if key in seen:return
        seen.add(key)
        stream=obj.get_contents()if hasattr(obj,'get_contents')else ContentStream(obj,obj.indirect_reference.pdf)
        for args,op in stream.operations:
            if op!=b'Do':continue
            child=resources['/XObject'][args[0]].get_object()
            if child.get('/Subtype')=='/Form':walk(child,child.get('/Resources',resources))
            elif child.get('/Subtype')=='/Image':
                records.append(dict(name=str(args[0]),sha256=hashlib.sha256(child._data).hexdigest(),width=int(child['/Width']),height=int(child['/Height']),colourSpace=str(child.get('/ColorSpace')),decode=str(child.get('/Decode'))))
    walk(page,page['/Resources']);return records

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--pilot',action='store_true');args=ap.parse_args()
    prefix='PILOT-'if args.pilot else''
    rows=json.loads((D/(prefix+'PAGE-MAP.json')).read_text());output=R/rows[0]['componentFile']
    before=PdfReader(BASE);after=PdfReader(output);results=[]
    assert len(after.pages)==len(rows)
    for row in rows:
        source=before.pages[row['baselineFolio']-1];target=after.pages[row['componentIndex']]
        src_runs,src_headers=body_runs(source);dst_runs,dst_headers=body_runs(target)
        missing=list((Counter(src_runs)-Counter(dst_runs)).elements());extra=list((Counter(dst_runs)-Counter(src_runs)).elements())
        src_images=image_records(source);dst_images=image_records(target)
        src_sigs=Counter((x['sha256'],x['width'],x['height'],x['colourSpace'],x['decode'])for x in src_images)
        dst_sigs=Counter((x['sha256'],x['width'],x['height'],x['colourSpace'],x['decode'])for x in dst_images)
        lost_images=list((src_sigs-dst_sigs).elements())
        # All additions must be named stencil images, never rewritten source art.
        added_images=[x for x in dst_images if x['sha256']not in{x['sha256']for x in src_images}]
        unexpected_images=[x for x in added_images if not x['name'].startswith('/PalettePaint')]
        passed=not(missing or extra or lost_images or unexpected_images)
        results.append(dict(baselineFolio=row['baselineFolio'],componentIndex=row['componentIndex'],category=row['category'],passed=passed,nativeBodyRuns=len(src_runs),sourceHeaders=src_headers,outputHeaders=dst_headers,originalImageStreams=len(src_images),categoryStencils=len(added_images),missingBodyRuns=missing,extraBodyRuns=extra,changedOriginalImages=lost_images,unexpectedAddedImages=unexpected_images))
        print(f'Checked {len(results)}/{len(rows)} baseline{row["baselineFolio"]}: {"PASS"if passed else"FAIL"}',flush=True)
    report=dict(passed=all(x['passed']for x in results),pages=len(results),sourceSHA256=sha(BASE),componentSHA256=sha(output),criteria=['All non-header native text runs retain exact text, position, size and font.','All executed original image streams retain byte hashes, dimensions, colour space and Decode settings.','Only identified category paint stencils are added as images.'],pagesChecked=results)
    (D/(prefix+'PRESERVATION-CHECKS.json')).write_text(json.dumps(report,indent=2)+'\n')
    assert report['passed'],'Preservation check failed; inspect report'

if __name__=='__main__':main()
