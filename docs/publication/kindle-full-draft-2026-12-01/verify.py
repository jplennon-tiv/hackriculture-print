"""Check the packaged ebook, sources and navigable destinations."""
from collections import Counter
from hashlib import file_digest
from pathlib import Path, PurePosixPath
import json
from urllib.parse import urlsplit
from zipfile import ZIP_STORED, ZipFile

from lxml import etree
from PIL import Image
from io import BytesIO

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'output/kindle/full-draft-2026-12-02-compost-caption'
EPUB=OUT/'The-Vegetable-Guru-Kindle-Draft-Compost-Caption-Revision.epub'
NS={'html':'http://www.w3.org/1999/xhtml','opf':'http://www.idpf.org/2007/opf',
    'epub':'http://www.idpf.org/2007/ops'}
source=json.loads((OUT/'BUILD-CHECKS.json').read_text())


def elements(node, expression, **values):
    return node.xpath(expression,namespaces=NS,**values)


def cells(row):
    return [' '.join(''.join(cell.itertext()).split()) for cell in row]


with ZipFile(EPUB) as ebook:
    assert ebook.testzip() is None
    assert ebook.infolist()[0].filename=='mimetype' and ebook.infolist()[0].compress_type==ZIP_STORED
    assert ebook.read('mimetype')==b'application/epub+zip'
    files=set(ebook.namelist())
    assert len(files)==len(ebook.infolist())
    editable=OUT/'epub-source'
    assert files=={path.relative_to(editable).as_posix() for path in editable.rglob('*') if path.is_file()}
    assert all(ebook.read(name)==(editable/name).read_bytes() for name in files)
    opf=etree.fromstring(ebook.read('OEBPS/package.opf'))
    manifest={item.get('id'):item.get('href') for item in opf.xpath('//opf:manifest/opf:item',namespaces=NS)}
    assert {'OEBPS/'+href for href in manifest.values()}|{'mimetype','META-INF/container.xml','OEBPS/package.opf'}==files
    itemrefs=elements(opf,'//opf:spine/opf:itemref')
    spine=[manifest[i.get('idref')] for i in itemrefs]
    section_starts={manifest[i.get('idref')]:set(i.get('properties').split()) for i in itemrefs if i.get('properties')}
    assert section_starts=={name:{'page-spread-left','rendition:page-spread-left'}
                            for name in ('guides.xhtml','troubles.xhtml','techniques.xhtml')}
    assert len(spine)==len(set(spine))
    doc={f:etree.fromstring(ebook.read('OEBPS/'+f)) for f in spine}
    tables={}
    for filename,tree in doc.items():
        current=[]
        for block in elements(tree,'//html:table'):
            headings=elements(block,'./html:thead/html:tr/html:th[@scope="col"]')
            rows=elements(block,'./html:tbody/html:tr')
            assert headings and rows,filename
            for row in rows:
                assert len(row)==len(headings) and row[0].get('scope')=='row',filename
                assert all(cells(row)),filename
            current.append({'headers':[''.join(x.itertext()) for x in headings],
                            'rows':len(rows),'columns':len(headings)})
        if current:
            tables[filename]=current
    used_images=set()
    counters=Counter()
    bad=[]
    for filename,tree in doc.items():
        ids=tree.xpath('//@id')
        assert len(ids)==len(set(ids)),filename
        assert tree.get('{http://www.w3.org/XML/1998/namespace}lang')=='en-GB',filename
        for anchor in tree.xpath('//html:a',namespaces=NS):
            uri=urlsplit(anchor.get('href'))
            assert not uri.scheme and not uri.netloc,(filename,anchor.attrib)
            dest=uri.path or filename
            if dest not in doc or uri.fragment and len(doc[dest].xpath('//*[@id=$i]',i=uri.fragment))!=1:
                bad.append((filename,anchor.get('href'),''.join(anchor.itertext())))
            counters['links']+=1
        for im in tree.xpath('//html:img',namespaces=NS):
            ref=im.get('src')
            assert 'alt' in im.attrib and 'OEBPS/'+ref in files,(filename,im.attrib)
            if ref not in used_images:
                with Image.open(BytesIO(ebook.read('OEBPS/'+ref))) as image:
                    receipt=source['imageSources'][PurePosixPath(ref).name]
                    assert list(image.size)==receipt['outputPixels'],ref
                    assert image.width<=receipt['inputPixels'][0] and image.height<=receipt['inputPixels'][1],ref
                    if receipt['transparent']:
                        assert ref.endswith('.png') and image.convert('RGBA').getchannel('A').getextrema()[0]<255,ref
                        # verify() needs a freshly opened decoder after loading alpha.
                    else:
                        image.verify()
                used_images.add(ref)
    assert not bad,bad
    assert len(used_images)==source['assets']
    assert {PurePosixPath(ref).name for ref in used_images}==source['imageSources'].keys()
    proof=doc['technique-141.xhtml']
    expected_headings={
        140:('Look after the ground','Work with the place you have'),
        145:('Look below the surface','Put it within easy reach'),
        149:('Judge the compost, not the calendar',),
        160:('Check before you pour','Water thoroughly when needed','Give surplus water an exit'),
        162:('Choose useful growing room','Find the sunny position','Look at glazing and ventilation',
             'Check the footprint before you build'),
        164:('Make room for summer','Keep autumn growing'),
    }
    for folio,headings in expected_headings.items():
        tree=doc[f'technique-{folio}.xhtml']
        for heading in headings:
            assert elements(tree,'count(//html:h3[normalize-space(.)=$heading])',heading=heading)==1,(folio,heading)
    captioned=0
    for filename,tree in doc.items():
        for figure in elements(tree,'//html:figure[@class="captioned-photo"]'):
            assert [etree.QName(child).localname for child in figure]==['img','figcaption'],filename
            assert figure[1].text.strip() and figure[0].get('alt').strip(),filename
            captioned+=1
    assert captioned==25,captioned
    compost=doc['technique-148.xhtml']
    (bins,)=elements(compost,'//html:figure[@class="compost-bin-stages"]')
    assert [etree.QName(child).localname for child in bins]==['img','figcaption']
    assert bins[0].get('src')=='images/folio-148-three-bins-numbered.jpg'
    assert bins[0].get('alt')=='Three compost bins labelled from left to right: 1 Filling, 2 Rotting, 3 Ready.'
    stages=elements(bins,'./html:figcaption/html:ol/html:li')
    assert cells(stages)==['Filling — Add new material here as it arrives.',
                           'Rotting — Leave the full bin to break down.',
                           'Ready — Keep finished compost until needed.']
    assert all(item[0].tag==f'{{{NS["html"]}}}strong' for item in stages)
    paths=doc['technique-147.xhtml']
    borrowing=elements(paths,'//html:h3[.="Borrowing from nature"]')[0]
    pairs=[
        ('finger-paths','Finger paths enter from one side.','Finger paths are short paths'),
        ('leaf-pattern','A leaf pattern branches from a central path.','A plant leaf maximises photosynthesis area'),
    ]
    opening=borrowing.getparent()
    assert opening.get('class')=='heading-and-figure'
    leaf=opening.getparent().getnext()
    for (photo,caption,explanation),(figure,body) in zip(
        pairs,[(borrowing.getnext(),opening.getnext()),(leaf[0],leaf[1])],strict=True
    ):
        assert etree.QName(figure).localname=='figure' and etree.QName(body).localname=='p'
        assert figure[0].get('src')==f'images/folio-147-{photo}.jpg'
        assert figure[1].text==caption and body.text.startswith(explanation)
    assert leaf.getnext().text.startswith('Give the paths a shape')
    for folio,photo,caption in [
        (148,'folio-148-brick-and-wood.jpg','Brick sides and a wooden lid'),
        (148,'folio-148-all-timber.jpg','Timber sides and a wooden lid'),
        (149,'compost-ready.png','A mixture going in; dark, crumbly compost coming out. Return coarse pieces to the active bin.'),
        (158,'folio-158-broad-bean-support.jpg','Strings steady both rows.'),
        (158,'folio-159-bracing.jpg','Diagonals brace the long side and the end.'),
        (163,'folio-163-brick-beds.jpg','Raised beds open to the soil below.'),
    ]:
        found=elements(doc[f'technique-{folio}.xhtml'],
                       '//html:figure[html:img/@src=$src]/html:figcaption/text()',
                       src=f'images/{photo}')
        assert found==[caption],(folio,photo)
    nutrients=elements(proof,'//html:table[contains(@class,"nutrient-grid")]')[0]
    assert cells(elements(nutrients,'./html:thead/html:tr')[0])==[
        'Nutrient','What it does','Capture, store and use it']
    assert [cells(row)[0] for row in elements(nutrients,'./html:tbody/html:tr')]==[
        'NNitrogen','PPhosphorus','KPotassium','Micronutrients']
    assert 'municipal gardens.' in cells(elements(nutrients,'./html:tbody/html:tr')[1])[2]
    assert 'see pages' not in ' '.join(proof.xpath('//text()'))
    assert proof.xpath('count(//html:a[@href="technique-142.xhtml#f142"])',namespaces=NS)==1
    intro=doc['introduction.xhtml'].xpath('//html:body/html:p[not(@class)]/text()',namespaces=NS)
    approved=ROOT/'docs/publication/artwork-proposals/2026-11-25-introduction-oval-layout-01/Introduction-Text.txt'
    assert intro==approved.read_text().strip().split('\n\n')
    comparison=doc['technique-150.xhtml']
    comparisons=elements(comparison,'//html:table/html:tbody/html:tr')
    assert [cells(row)[0] for row in comparisons]==['Overview','Weeds','Compost','Tools','Soil','Later years']
    assert all(len(elements(row,'./html:td/html:p'))==4 for row in comparisons)
    for name in ('beans','plant-waste','seaweed'):
        photo=source['imageSources'][f'folio-141-{name}.jpg']
        assert photo['outputPixels'][0] == photo['outputPixels'][1] >= 1000 and photo['sources'][0].get('approvedColourRanges')
    assert len([f for f in spine if f.startswith('guide-')])==44
    assert len([f for f in spine if f.startswith('troubles-')])==14
    assert len([f for f in spine if f.startswith('technique-')])==source['techniqueChapters']
    nav=doc['nav.xhtml'].xpath('//html:nav[@epub:type="toc"]//html:a',namespaces=NS)
    assert len(nav)==6+44+14+source['techniqueChapters']
    t=' '.join(doc['guide-92.xhtml'].xpath('//text()'))
    assert 'Tumbling Tom Red' in t and 'hanging baskets and patio pots' in t
    for n in [8,10,12,64,78]:
        assert 'PERENNIAL CROPS' in ' '.join(doc[f'guide-{n}.xhtml'].xpath('//text()'))
    rot=' '.join(doc['technique-142.xhtml'].xpath('//text()'))
    assert 'Main vegetable families' in rot
    assert 'the four traditional blocks' in rot and 'Perennial Crops' in rot
    assert 'Perennial Crops' in ' '.join(doc['appendix.xhtml'].xpath('//text()'))
    assert 'Perennial crops' in ' '.join(doc['index.xhtml'].xpath('//text()'))
    assert len(tables['technique-142.xhtml'])==3
    assert len(doc['technique-142.xhtml'].xpath('//*[starts-with(@id,"year-")]',namespaces=NS))==4
    matrix=[cells(row) for row in elements(doc['technique-142.xhtml'],'//html:tr[starts-with(@id,"year-")]')]
    groups=['Peas & beans','Brassicas','Potatoes','Onions & roots']
    assert matrix==[[str(i+1),*(groups[i:]+groups[:i])] for i in range(4)]
    assert [t['rows'] for t in tables['appendix.xhtml']]==[4,4,7]
    for filename,tree in doc.items():
        if filename.startswith('guide-'):
            assert len(tables[filename])==5,filename
            grids=elements(tree,'//html:table[contains(@class,"months")]')
            assert len(grids)==2,filename
            assert [[cells(row)[0] for row in elements(grid,'./html:tbody/html:tr')]
                    for grid in grids[:1]]==[[cells(row)[0] for row in elements(grids[1],'./html:tbody/html:tr')]]
            markers=[cell for grid in grids for cell in elements(grid,'./html:tbody/html:tr/html:td')]
            assert all({'●':'Usual','○':'Less usual','–':'Outside the indicated months'}
                       [cell.text]==cell.get('aria-label') for cell in markers),filename

    flow=json.loads((OUT/'FLOW-INVENTORY.json').read_text())
    assert set(flow)==set(doc)
    layout_groups=Counter()
    for filename,tree in doc.items():
        expected=flow[filename]
        for kind in ('heading-and-figure','illustration-with-label','trouble-heading',
                     'heading-stack','compost-bin-stages'):
            groups=elements(tree,'//*[contains(concat(" ",normalize-space(@class)," "),$kind)]',
                            kind=f' {kind} ')
            assert len(groups)==expected.get(kind,0),(filename,kind)
            layout_groups[kind]+=len(groups)
    for filename,title,art in (
        ('technique-158.xhtml','A wigwam for a small space','folio-158-wigwam.jpg'),
        ('technique-158.xhtml','Give peas plenty to catch','folio-158-pea-support.jpg'),
        ('technique-146.xhtml','Keyhole beds','folio-146-keyhole-beds.jpg'),
        ('technique-142.xhtml','One bed, two complementary crops in the same year','broad-beans-to-kale.png'),
        ('guide-8.xhtml','Sowing & planting','folio-9-planting.png'),
    ):
        heading=elements(doc[filename],'//*[@class="heading-and-figure"]/*[text()=$title]',title=title)
        assert len(heading)==1,(filename,title)
        assert elements(heading[0].getparent(),'.//html:img/@src')==[f'images/{art}'],title
    assert layout_groups['trouble-heading']==218
    diagnostic_sources={p['file'] for p in source['placement']
                        if p['purpose'].startswith('Diagnostic illustration for ')}
    diagnostic_openings={}
    trouble_folio_links=set()
    for filename,tree in doc.items():
        if not filename.startswith('troubles-'):
            continue
        openings=elements(tree,'//html:div[@class="trouble-heading"]')
        assert elements(tree,'//html:h2')==[opening[0] for opening in openings],filename
        for opening in openings:
            heading,picture=opening
            assert etree.QName(heading).localname=='h2' and heading.get('id'),filename
            assert picture.get('class')=='image diagnostic',heading.text
            (img,)=elements(picture,'./html:img')
            reference=PurePosixPath(img.get('src')).name
            assert reference.startswith(heading.get('id').replace('f','folio-',1)+'.'),heading.text
            assert reference not in diagnostic_openings,reference
            assert opening.getnext().get('class')=='label',heading.text
            diagnostic_openings[reference]=heading.text
            if folio:=opening.get('id'):
                assert heading.get('id').startswith(folio+'-'),heading.text
                trouble_folio_links.add(folio)
    assert set(diagnostic_openings)==diagnostic_sources and len(diagnostic_openings)==218
    chapter_folios={file.removeprefix('troubles-').removesuffix('.xhtml')
                    for file in doc if file.startswith('troubles-')}
    assert trouble_folio_links=={f'f{folio}' for folio in range(98,139)
                                 if str(folio) not in chapter_folios}
    forced_break=b'.trouble-heading { page-break-before: always; break-before: page; }'
    assert ebook.read('OEBPS/book.css').count(forced_break)==1
    assert all(not elements(tree,'//html:div[@class="trouble-heading"]')
               for filename,tree in doc.items() if not filename.startswith('troubles-'))

for path,checksum in source['printFilesVerified'].items():
    with (ROOT/path).open('rb') as f:
        assert file_digest(f,'sha256').hexdigest()==checksum,path
asset_sources={origin['path']:origin.get('sha256') for image in source['imageSources'].values()
              for origin in image['sources']}
for path,checksum in asset_sources.items():
    original=ROOT/path
    if checksum:
        with original.open('rb') as f:
            assert file_digest(f,'sha256').hexdigest()==checksum,path
    else:
        assert path==source['productionSource'],path
with EPUB.open('rb') as f:
    assert file_digest(f,'sha256').hexdigest()==source['epub']['sha256']
report={'EPUB':EPUB.name,'XHTML documents':len(spine),'linked contents destinations':len(nav),
        'internal link instances verified':counters['links'],'image assets verified':len(used_images),
        'table elements verified':sum(map(len,tables.values())),
        'rejoined heading elements verified':sum(map(len,expected_headings.values())),
        'captioned figures verified':captioned,
        'numbered compost caption steps verified':len(stages),
        'page flow groups verified':dict(layout_groups),
        'Troubles titles followed immediately by their illustration':len(diagnostic_openings),
        'Troubles titles marked to start a new page':len(diagnostic_openings),
        'Troubles print-folio links attached to entry openings':len(trouble_folio_links),
        'main section spread starts verified':len(section_starts),
        'distinct original source files verified':len(asset_sources),
        'print checksums verified':len(source['printFilesVerified']),
        'December wording verified':True}
(OUT/'EPUB-CHECKS.json').write_text(json.dumps(report,indent=2)+'\n')
(OUT/'TABLE-INVENTORY.json').write_text(json.dumps(tables,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,indent=2))
