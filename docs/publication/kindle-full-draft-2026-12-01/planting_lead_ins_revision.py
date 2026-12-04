"""Restore the print master's planting lead-ins in the reflowable Kindle draft."""
import json
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import pymupdf

from apply_guide_design import check_print_files
from build import Folio, clean, joined
from front_matter_revision import element, read_document
from guide_edition import KINDLE, ROOT, file_digest, verify_package, write_epub
from guide_presentation import DC, EPUB_NS, OPF, XHTML, content_text, find, serialize, tag
from title_and_planting_revision import EPUB as BASE

OUT = KINDLE / "full-draft-2026-12-03-planting-lead-ins"
EPUB = OUT / "The-Vegetable-Guru-Kindle-Draft-Planting-Lead-Ins.epub"
PRINT_MASTER = (
    "output/pdf/interior-corrected-refresh-2026-11-30/approved/"
    "Vegetable-Guru-Interior-Corrected-2026-11-30.pdf"
)
GUIDE_BACK_HEADINGS = (
    "Soil & preparation", "Looking after the crop", "Harvesting & storage",
    "Pests & diseases", "Final tips",
)


def print_planting_steps(page, heading):
    folio = Folio(page)
    start = folio.head(heading)
    assert start is not None, (page.number + 1, heading)
    end = min(line.y for title in GUIDE_BACK_HEADINGS if (line := folio.head(title))
              and line.y > start.y + 2 and abs(line.x - start.x) < 27)
    blocks = {}
    for line in folio.select(start.y + 2, end - .6, start.x - 5, start.x + 10):
        # Instruction paragraphs use 9 pt on this master. Figure captions and
        # the standalone Chicory subheading use different type sizes.
        if abs(line.size - 9) < .2:
            blocks.setdefault(line.block, []).append(line)
    steps = []
    for lines in blocks.values():
        lead_in, body, *_ = lines[0].spans
        # The approved Type3 fonts have no bold flag in the text extraction.
        # Each lead-in has its own accented font run before the body font.
        assert lead_in["font"] != body["font"] and lead_in["color"] != body["color"], lines[0].text
        steps.append((clean(lead_in["text"]), joined(line.text for line in lines)))
    return steps


def kindle_planting_paragraphs(body, heading):
    opening_index = next(i for i, node in enumerate(body) if heading in list(node))
    opening = find(body[opening_index], "x:div[@class='guide-panel planting-panel']")
    continuation = body[opening_index + 1]
    assert continuation.get("class") == "guide-panel planting-panel panel-continuation"
    return [p for panel in (opening, continuation)
            for p in panel.findall(tag(XHTML, "p")) if content_text(p)]


def restore_lead_ins(body, page):
    heading = find(body, ".//x:h2[@id='planting']")
    steps = print_planting_steps(page, content_text(heading))
    paragraphs = kindle_planting_paragraphs(body, heading)
    assert len(steps) == len(paragraphs) > 0, (page.number + 1, len(steps), len(paragraphs))
    for (lead_in, original), paragraph in zip(steps, paragraphs, strict=True):
        assert len(paragraph) == 0 and content_text(paragraph) == original, (page.number + 1, original)
        text = paragraph.text
        assert text.startswith(lead_in + " "), (page.number + 1, text, lead_in)
        paragraph.text = None
        strong = element("strong", text=lead_in)
        strong.tail = text[len(lead_in):]
        paragraph.append(strong)
        assert "".join(paragraph.itertext()) == text
    return [lead_in for lead_in, _ in steps]


def main():
    ET.register_namespace("epub", EPUB_NS)
    ET.register_namespace("dc", DC)
    prior = json.loads((BASE.parent / "BUILD-CHECKS.json").read_text())
    assert file_digest(BASE) == prior["epub"]["sha256"]
    print_hashes = prior["printFilesVerified"]
    assert PRINT_MASTER in print_hashes
    check_print_files(print_hashes)

    with ZipFile(BASE) as source:
        payload = {name: source.read(name) for name in source.namelist()}
    docs = {name.removeprefix("OEBPS/"): ET.fromstring(data)
            for name, data in payload.items() if name.endswith(".xhtml")}
    package = ET.fromstring(payload["OEBPS/package.opf"])
    find(package, "o:metadata/dc:identifier").text = "urn:uuid:6eb7f0bb-b12a-4d45-8b7a-34a4432d0175"
    payload["OEBPS/package.opf"] = serialize(package, OPF)

    audit = {}
    with pymupdf.open(ROOT / PRINT_MASTER) as master:
        for folio in range(9, 96, 2):
            name = f"guide-{folio - 1}.xhtml"
            body = read_document(docs, name)
            audit[name] = {
                "guide": content_text(find(body, ".//x:h1")),
                "printFolio": folio,
                "leadIns": restore_lead_ins(body, master[folio - 1]),
            }
            payload[f"OEBPS/{name}"] = serialize(docs[name], XHTML)
    count = sum(len(entry["leadIns"]) for entry in audit.values())
    assert len(audit) == 44 and count == 97

    spine, links, images = verify_package(payload, docs, package)
    assert len(spine) == 89 and spine[:4] == prior["readingOrder"]
    assert links == prior["internalLinksVerified"] and images == prior["imageAssetsVerified"]
    write_epub(EPUB, payload)
    check_print_files(print_hashes)
    report = {
        "sourceEpub": prior["epub"],
        "epub": {"bytes": EPUB.stat().st_size, "sha256": file_digest(EPUB)},
        "printMaster": PRINT_MASTER,
        "guidePlantingSections": len(audit),
        "boldLeadIns": count,
        "plantingAuditByGuide": audit,
        "internalLinksVerified": links,
        "imageAssetsVerified": images,
        "printFilesVerified": print_hashes,
    }
    (OUT / "BUILD-CHECKS.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(EPUB)


if __name__ == "__main__":
    main()
