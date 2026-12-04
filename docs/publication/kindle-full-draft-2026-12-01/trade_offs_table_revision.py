"""Restore the source trade-offs table while carrying forward the rotation heading."""
import json
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from apply_guide_design import check_print_files
from guide_edition import KINDLE, file_digest, verify_package, write_epub
from guide_presentation import DC, EPUB_NS, OPF, content_text, find, serialize
from trade_offs_revision import (
    BASE as ORIGINAL, CULTIVATION, CSS, EPUB as TRIAL, ROTATION, ROTATION_TITLE, TOPICS,
)

OUT = KINDLE / "full-draft-2026-12-03-trade-offs-table"
EPUB = OUT / "The-Vegetable-Guru-Kindle-Draft-Original-Trade-Offs-Table.epub"


def main():
    original = json.loads((ORIGINAL.parent / "BUILD-CHECKS.json").read_text())
    trial = json.loads((TRIAL.parent / "BUILD-CHECKS.json").read_text())
    assert file_digest(ORIGINAL) == original["epub"]["sha256"]
    assert file_digest(TRIAL) == trial["epub"]["sha256"]
    print_hashes = trial["printFilesVerified"]
    assert print_hashes == original["printFilesVerified"]
    check_print_files(print_hashes)

    with ZipFile(TRIAL) as source:
        payload = {name: source.read(name) for name in source.namelist()}
    with ZipFile(ORIGINAL) as source:
        original_css = source.read("OEBPS/book.css")
        assert payload["OEBPS/book.css"] == original_css + CSS.encode()
        payload["OEBPS/book.css"] = original_css
        payload[f"OEBPS/{CULTIVATION}"] = source.read(f"OEBPS/{CULTIVATION}")
    docs = {name.removeprefix("OEBPS/"): ET.fromstring(data)
            for name, data in payload.items() if name.endswith(".xhtml")}
    table = find(docs[CULTIVATION], ".//x:table[@class='book-table trade-offs']")
    assert [content_text(cell) for cell in find(table, "x:thead/x:tr")] == ["Topic", "Digging", "No-dig"]
    assert tuple(content_text(find(row, "x:th")) for row in find(table, "x:tbody")) == TOPICS
    assert content_text(find(docs[ROTATION], ".//x:div[@id='f142']/x:h1")) == ROTATION_TITLE

    ET.register_namespace("epub", EPUB_NS)
    ET.register_namespace("dc", DC)
    package = ET.fromstring(payload["OEBPS/package.opf"])
    find(package, "o:metadata/dc:identifier").text = "urn:uuid:6714e901-803c-49f0-ae68-22ffbb762e8a"
    payload["OEBPS/package.opf"] = serialize(package, OPF)
    spine, links, images = verify_package(payload, docs, package)
    assert len(spine) == 89 and links == trial["internalLinksVerified"] and images == trial["imageAssetsVerified"]
    write_epub(EPUB, payload)
    check_print_files(print_hashes)
    report = {
        "sourceEpub": trial["epub"],
        "originalTableEpub": original["epub"],
        "epub": {"bytes": EPUB.stat().st_size, "sha256": file_digest(EPUB)},
        "restoredTableTopics": TOPICS,
        "rotationTitle": ROTATION_TITLE,
        "internalLinksVerified": links,
        "imageAssetsVerified": images,
        "printFilesVerified": print_hashes,
    }
    (OUT / "BUILD-CHECKS.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(EPUB)


if __name__ == "__main__":
    main()
