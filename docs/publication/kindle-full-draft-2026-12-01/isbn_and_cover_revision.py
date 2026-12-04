"""Prepare a new Traditional Kindle review candidate; never overwrite a checkpoint."""
from pathlib import Path
from io import BytesIO
import json
import os
import subprocess
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from PIL import Image
from guide_edition import ROOT, KINDLE, file_digest, verify_package, write_epub
from guide_presentation import DC, EPUB_NS, OPF, find, serialize

BASE = KINDLE / 'full-draft-2026-12-03-trade-offs-table/The-Vegetable-Guru-Kindle-Draft-Original-Trade-Offs-Table.epub'
BASE_HASH = '96366ce706040fd4cc8e957e62a1f520335b426b2926eb1b40a7d1c1fd2149f8'
COVER = ROOT / 'output/pdf/cover-print-resolution-review/Vegetable-Guru-Front-Print-Resolution-Proposal.pdf'
COVER_HASH = '0e43eff8b027ddd78592f2026afb49d721fb1093672a2f503c73a6382e4c062b'
OUT = KINDLE / 'full-draft-2026-12-03-isbn-and-cover'
EPUB = OUT / 'The-Vegetable-Guru-Traditional-Kindle-Review.epub'
ISBNS = ROOT / 'docs/publication/isbn-registration-2026-12-01/ALLOCATION.json'


def replace_once(payload, path, old, new):
    before = payload[path].decode('utf-8')
    assert before.count(old) == 1, (path, old)
    payload[path] = before.replace(old, new).encode('utf-8')


def check_prints(hashes):
    for name, checksum in hashes.items():
        assert file_digest(ROOT / name) == checksum, name


def main():
    assert not OUT.exists(), 'Choose a fresh output folder; this revision is immutable.'
    assert file_digest(BASE) == BASE_HASH
    assert file_digest(COVER) == COVER_HASH
    allocation = json.loads(ISBNS.read_text())
    isbn_entry, = [e for e in allocation['entries'] if e['isbn13'] == '9781065652724']
    assert isbn_entry['reservation']['edition'] == 'Traditional measurements'
    assert isbn_entry['reservation']['format'] == 'Kindle eBook'
    previous = json.loads((BASE.parent / 'BUILD-CHECKS.json').read_text())
    check_prints(previous['printFilesVerified'])
    with ZipFile(BASE) as archive:
        assert archive.testzip() is None
        original = {name: archive.read(name) for name in archive.namelist()}
    payload = dict(original)
    replace_once(payload, 'OEBPS/copyright.xhtml', 'ISBN [to be supplied]', 'ISBN 978-1-0656527-2-4')
    replace_once(payload, 'OEBPS/copyright.xhtml', 'Published in 2026', 'Published by Hackriculture in 2026')
    replace_once(payload, 'OEBPS/introduction.xhtml', 'logically arranged on facing pages,', 'logically arranged,')
    replace_once(payload, 'OEBPS/technique-164.xhtml',
                 'Raise suitable autumn lettuces or Oriental leaves before the summer crops finish, within their sowing windows (pages 62–63, 68–69).',
                 'Raise suitable autumn <a href="guide-62.xhtml">lettuces</a> or <a href="guide-68.xhtml">Oriental leaves</a> before the summer crops finish, within their sowing windows.')
    ET.register_namespace('epub', EPUB_NS)
    ET.register_namespace('dc', DC)
    package = ET.fromstring(payload['OEBPS/package.opf'])
    metadata = find(package, 'o:metadata')
    find(package, 'o:metadata/dc:identifier').text = 'urn:uuid:b017a35b-c665-4abf-881f-818b4cc25224'
    ET.SubElement(metadata, f'{{{DC}}}identifier', {'id': 'edition-isbn'}).text = 'urn:isbn:9781065652724'
    ET.SubElement(metadata, f'{{{DC}}}publisher').text = 'Hackriculture'
    find(package, 'o:metadata/o:meta[@property="dcterms:modified"]').text = '2026-12-03T12:00:00Z'
    payload['OEBPS/package.opf'] = serialize(package, OPF)

    OUT.mkdir(parents=True)
    converter = Path(os.environ.get('PDFTOPPM', str(Path.home() / '.cache/codex-runtimes/codex-primary-runtime/dependencies/bin/override/pdftoppm')))
    listing = OUT / 'The-Vegetable-Guru-Traditional-Kindle-Cover.jpg'
    subprocess.run([str(converter), '-f', '1', '-singlefile', '-scale-to', '2560', '-jpeg', '-jpegopt', 'quality=95', str(COVER), str(listing.with_suffix(''))], check=True)
    with Image.open(listing) as image:
        assert image.mode == 'RGB' and image.height == 2560 and image.width >= 1600
        pixels = list(image.size)
    payload['OEBPS/images/cover.jpg'] = listing.read_bytes()
    docs = {name.removeprefix('OEBPS/'): ET.fromstring(data) for name, data in payload.items() if name.endswith('.xhtml')}
    spine, links, images = verify_package(payload, docs, package)
    assert (len(spine), links, images) == (89, 1524, 544)
    changed = sorted(name for name in payload if payload[name] != original[name])
    assert changed == ['OEBPS/copyright.xhtml', 'OEBPS/images/cover.jpg', 'OEBPS/introduction.xhtml', 'OEBPS/package.opf', 'OEBPS/technique-164.xhtml']
    assert set(payload) == set(original)
    assert all(b'[to be supplied]' not in data for name, data in payload.items() if name.endswith('.xhtml'))
    write_epub(EPUB, payload)
    check_prints(previous['printFilesVerified'])
    assert file_digest(BASE) == BASE_HASH and file_digest(COVER) == COVER_HASH
    report = {
        'status': 'Review candidate; not uploaded or published; full device review pending',
        'edition': 'Traditional measurements', 'isbn': isbn_entry['isbn'],
        'sourceEpub': {'path': str(BASE.relative_to(ROOT)), 'sha256': BASE_HASH, 'bytes': BASE.stat().st_size},
        'epub': {'path': str(EPUB.relative_to(ROOT)), 'sha256': file_digest(EPUB), 'bytes': EPUB.stat().st_size},
        'changedMembers': changed, 'unchangedMembers': len(payload) - len(changed),
        'readingDocuments': len(spine), 'internalLinksVerified': links, 'imageAssetsVerified': images,
        'cover': {'source': str(COVER.relative_to(ROOT)), 'sourceSHA256': COVER_HASH, 'listingFile': listing.name,
                  'sha256': file_digest(listing), 'pixels': pixels, 'colourMode': 'RGB', 'bytes': listing.stat().st_size,
                  'method': 'Poppler render of approved native front PDF, long edge 2560, JPEG quality 95; same bytes embedded in EPUB'},
        'proofreadingChanges': ['ISBN and publisher on text title page', 'Removed facing-pages phrase from Introduction',
                               'Replaced greenhouse print-page reference with live Lettuce and Oriental Leaves links'],
        'printFilesVerified': previous['printFilesVerified'],
        'notYetCompleted': ['Final proofreading and device checks', 'KDP upload, actual delivery size and price decision',
                            'Metric Kindle edition; John confirmed on 3 December that it remains to be prepared'],
    }
    (OUT / 'BUILD-CHECKS.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({'epub': report['epub'], 'cover': report['cover'], 'changedMembers': changed}, indent=2))


if __name__ == '__main__':
    main()
