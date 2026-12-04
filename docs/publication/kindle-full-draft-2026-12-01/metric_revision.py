"""Metric Kindle edition: bounded adaptation of John's approved Traditional v6.

Requires Pillow, pypdf, PyMuPDF, NumPy, rsvg-convert and the native cover font helper.
Uses a frozen, source-linked measurement manifest; never rewrites canonical records.
Choose a fresh OUT before rebuilding. Retains all approved CSS and calendar markup.
"""
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import importlib.util,json,re,subprocess,xml.etree.ElementTree as ET
import pymupdf
from pypdf import PdfWriter
from pypdf.generic import FloatObject,TextStringObject
from PIL import Image
from guide_edition import ROOT,KINDLE,file_digest,verify_package,write_epub
from guide_presentation import XHTML,OPF,DC,EPUB_NS,find,serialize

HERE=Path(__file__).resolve().parent
BASE=KINDLE/'full-draft-2026-12-03-compact-layout-v6/The-Vegetable-Guru-Traditional-Kindle-Compact-Layout.epub'
OUT=KINDLE/'full-draft-2026-12-03-metric-v2'
EPUB=OUT/'The-Vegetable-Guru-Metric-Kindle.epub'
SOURCES={
 'cover':ROOT/'docs/publication/cover-versions/version-1-1/print-resolution-review/Vegetable-Guru-Front-Print-Resolution-Proposal.svg',
 'title':ROOT/'docs/publication/artwork-proposals/2026-11-25-interior-title-actor-redraw-08/Layered-Title-Page/Layered-Master.pdf',
 'fence':ROOT/'output/pdf/topic-pages/organic-pest-control/revisions/02-full-author-copy/Vegetable-Guru-Organic-Pest-Control-Trial-Metric.pdf',
}

def cover():
 helper=SOURCES['cover'].parent/'clean_type.py'
 spec=importlib.util.spec_from_file_location('native_cover_type',helper);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 m.TMP=OUT/'native-font-build';fonts,_=m.fonts()
 tree=ET.parse(SOURCES['cover']);g=tree.getroot().find(".//*[@data-source-layer='32']")
 for n in list(g):
  if n.get('aria-label') in ('lb','oz','ft','in','TRADITIONAL'):g.remove(n)
 for text,box in [('kg',(57,78,25,21)),('g',(102,81,21,20)),('m',(55,105,27,17)),('cm',(100,105,30,17))]:m.fit(g,text,fonts['arial'],box,'#f5d13c')
 m.arc(g,'METRIC',fonts['arial'],22,67,91,92)
 dest=OUT/'Metric-Cover.svg';tree.write(dest,encoding='utf-8',xml_declaration=True)
 png=OUT/'Metric-Cover.png';subprocess.run(['/opt/homebrew/bin/rsvg-convert','--unlimited','-w','1974','-h','2560','-o',str(png),str(dest)],check=True)
 # Encode the native vector render for KDP; no raster artwork retouching.
 jpg=OUT/'The-Vegetable-Guru-Metric-Kindle-Cover.jpg';Image.open(png).convert('RGB').save(jpg,quality=95,optimize=True)
 return jpg.read_bytes()

def title():
 writer=PdfWriter(clone_from=SOURCES['title']);page=writer.pages[0];stream=page.get_contents();ops=stream.operations
 start=next(i for i,(a,o) in enumerate(ops) if o==b'BDC' and a[1]=='/COPYRIGHT')
 edition,credit,_,_,isbn=[i for i,(_,o) in enumerate(ops) if o==b'BT' and i>start]
 font=page['/Resources']['/Font']['/F3+0'];widths=font['/Widths'];first=font['/FirstChar']
 def change(lo,hi,old,new,size):
  tj=next(i for i in range(lo,hi) if ops[i][1]==b'Tj');tm=next(i for i in range(lo,tj) if ops[i][1]==b'Tm')
  assert ops[tj][0]==[old]
  width=lambda s:sum(widths[ord(c)-first] for c in s)*size/1000
  ops[tm][0][4]=FloatObject(float(ops[tm][0][4])+(width(old)-width(new))/2)
  ops[tj]=([TextStringObject(new)],b'Tj')
 change(edition,credit,'Traditional measurements edition','Metric measurements edition',9)
 change(credit,isbn,'Text \x01 John Lennon [year].','Text \x01 John Lennon.',8.25)
 end=next(i for i in range(isbn,len(ops)) if ops[i][1]==b'EMC');assert ops[end-1][1]==b'Q'
 stream.operations=ops[:isbn]+ops[end-1:];page.replace_contents(stream)
 path=OUT/'Metric-Photographic-Title-Page.pdf';writer.write(path)
 with pymupdf.open(path) as doc:
  text=doc[0].get_text();assert 'Metric measurements edition' in text and 'Traditional' not in text and '[year]' not in text and 'ISBN' not in text
  out=BytesIO();doc[0].get_pixmap(matrix=pymupdf.Matrix(2.5,2.5)).pil_save(out,format='JPEG',quality=92,optimize=True)
 data=out.getvalue();(OUT/'Metric-Photographic-Title-Page.jpg').write_bytes(data);return data

def fence():
 writer=PdfWriter(clone_from=SOURCES['fence']);page=writer.pages[0];stream=page.get_contents();ops=stream.operations
 # Omit only the full-page cream paper rectangle in this native PDF.
 assert ops[7][1]==b're' and ops[7][0][:2]==[0,0] and float(ops[7][0][2])>520 and ops[8][1]==b'f*'
 stream.operations=ops[:6]+ops[9:];page.replace_contents(stream);buf=BytesIO();writer.write(buf)
 with pymupdf.open(stream=buf.getvalue(),filetype='pdf') as doc:
  clip=pymupdf.Rect(45,510,209,623);assert '15 cm outwards' in doc[0].get_text(clip=clip)
  data=doc[0].get_pixmap(matrix=pymupdf.Matrix(1400/164,1400/164),clip=clip,alpha=True).tobytes('png')
 (OUT/'Metric-Rabbit-Fence.png').write_bytes(data);return data

def main():
 assert not OUT.exists(),'Use a new output folder.'
 manifest=json.loads((HERE/'metric-measurements-2026-12-03.json').read_text());assert file_digest(BASE)==manifest['sourceSHA256']
 with ZipFile(BASE) as z:original={n:z.read(n) for n in z.namelist()}
 payload=dict(original);docs={n:ET.fromstring(b) for n,b in payload.items() if n.endswith('.xhtml')}
 touched=set()
 for row in manifest['nodes']:
  node=list(docs[row['file']].iter())[row['idx']];slot=row['slot'];value=getattr(node,slot) if slot in ('text','tail') else node.get(slot)
  assert value==row['old'],row
  if slot in ('text','tail'):setattr(node,slot,row['new'])
  else:node.set(slot,row['new'])
  touched.add(row['file'])
 for name,root in docs.items():
  for node in root.iter():
   for slot,value in [('text',node.text),('tail',node.tail),('alt',node.get('alt'))]:
    if not value:continue
    new=value.replace('Traditional measurements edition','Metric measurements edition').replace('978-1-0656527-2-4','978-1-0656527-5-5')
    if new!=value:
     if slot=='alt':node.set(slot,new)
     else:setattr(node,slot,new)
     touched.add(name)
 ET.register_namespace('epub',EPUB_NS);ET.register_namespace('dc',DC)
 for name in touched:payload[name]=serialize(docs[name],XHTML)
 assert payload['OEBPS/book.css']==original['OEBPS/book.css']
 for name,root in docs.items():
  before=ET.fromstring(original[name]);a=list(before.iter());b=list(root.iter());assert len(a)==len(b)
  for x,y in zip(a,b):
   assert x.tag==y.tag and {k:v for k,v in x.attrib.items() if k!='alt'}=={k:v for k,v in y.attrib.items() if k!='alt'}
  for x,y in zip(before.iter(f'{{{XHTML}}}table'),root.iter(f'{{{XHTML}}}table')):
   if 'months' in x.get('class','').split():assert ET.tostring(x)==ET.tostring(y)
 package=ET.fromstring(payload['OEBPS/package.opf']);find(package,'o:metadata/dc:identifier').text='urn:uuid:5bb9dcb3-4111-40e8-9f8b-2f4630ba9ec6'
 find(package,'o:metadata/dc:identifier[@id="edition-isbn"]').text='urn:isbn:9781065652755'
 find(package,'o:metadata/o:meta[@property="dcterms:modified"]').text='2026-12-03T19:00:00Z'
 ET.SubElement(find(package,'o:metadata'),f'{{{DC}}}description').text='Metric measurements edition. Measurements in centimetres, metres, grams, kilograms and degrees Celsius.'
 payload['OEBPS/package.opf']=serialize(package,OPF)
 OUT.mkdir(parents=True)
 cover_name=next(n for n in payload if n.startswith('OEBPS/images/') and 'cover' in n.lower())
 payload[cover_name]=cover();payload['OEBPS/images/photographic-title-page.jpg']=title();payload['OEBPS/images/folio-161-rabbit-fence.png']=fence()
 changed_images=[n for n in payload if n.startswith('OEBPS/images/') and payload[n]!=original[n]];assert len(changed_images)==3
 spine,links,images=verify_package(payload,{n.removeprefix('OEBPS/'):r for n,r in docs.items()},package);assert (len(spine),links,images)==(89,1524,544)
 previous=json.loads((BASE.parent/'BUILD-CHECKS.json').read_text())
 for p,h in previous['printFilesVerified'].items():assert file_digest(ROOT/p)==h
 write_epub(EPUB,payload)
 report={'status':'Metric draft; not published; conversion and visual checks pending','sourceEpub':{'path':str(BASE.relative_to(ROOT)),'sha256':file_digest(BASE),'approval':'John approved the uploaded Traditional layout on 3 December 2026'},'epub':{'path':str(EPUB.relative_to(ROOT)),'sha256':file_digest(EPUB),'bytes':EPUB.stat().st_size},'isbn':'978-1-0656527-5-5','measurementNodesChanged':len(manifest['nodes']),'measurementManifest':'docs/publication/kindle-full-draft-2026-12-01/metric-measurements-2026-12-03.json','readingDocuments':len(spine),'internalLinksVerified':links,'imageAssetsVerified':images,'changedImages':changed_images,'artworkSources':{k:{'path':str(p.relative_to(ROOT)),'sha256':file_digest(p)} for k,p in SOURCES.items()},'checks':['Exact approved source hash','Frozen measurement manifest old-text checks','Identical XHTML structure, CSS and calendar markup','Only three edition-specific image assets replaced; 541 image bytes unchanged','All 1524 internal links resolve','ZIP integrity and complete manifest/spine','Six print master hashes and approved Traditional EPUB preserved'],'printFilesVerified':previous['printFilesVerified']}
 (OUT/'BUILD-CHECKS.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report['epub'],indent=2))

if __name__=='__main__':main()
