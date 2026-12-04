"""Match the remaining guide lead-ins to the approved print master."""
import json
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import pymupdf

from apply_guide_design import check_print_files
from build import Folio, clean, joined
from front_matter_revision import element, read_document
from guide_edition import KINDLE, ROOT, file_digest, verify_package, write_epub
from guide_presentation import DC, EPUB_NS, OPF, XHTML, content_text, find, serialize, tag
from planting_lead_ins_revision import EPUB as BASE, PRINT_MASTER, kindle_planting_paragraphs

OUT = KINDLE / "full-draft-2026-12-03-guide-lead-ins"
EPUB = OUT / "The-Vegetable-Guru-Kindle-Draft-Guide-Lead-Ins.epub"
NUMBERED_START = re.compile(r"^(\d+\.) ")
MUSHROOM = "Button and chestnut mushrooms."
MUSHROOM_LABELS = ("Prepare the straw", "Add the oyster spawn")
CHICORY = "Forcing winter chicons"


def bold_lead_in(paragraph, lead_in):
    text = paragraph.text
    assert len(paragraph) == 0 and (text == lead_in or text.startswith(lead_in + " ")), lead_in
    paragraph.text = None
    strong = element("strong", text=lead_in)
    strong.tail = text[len(lead_in):] or None
    paragraph.append(strong)
    assert "".join(paragraph.itertext()) == text


def restore_step_numbers(body, folio):
    paragraphs = [p for p in body.iter(tag(XHTML, "p")) if NUMBERED_START.match(content_text(p))]
    restored = []
    plain = []
    for line in folio.lines:
        match = NUMBERED_START.match(line.text)
        if not match:
            continue
        label = match[1]
        matches = [p for p in paragraphs if content_text(p).startswith(line.text)]
        assert len(matches) == 1, (folio.page.number + 1, line.text)
        paragraph = matches[0]
        paragraphs.remove(paragraph)
        first, *remainder = line.spans
        if clean(first["text"]) == label:
            assert remainder and first["font"] != remainder[0]["font"], line.text
            assert first["color"] != remainder[0]["color"], line.text
            bold_lead_in(paragraph, label)
            restored.append(line.text)
        else:
            # The two Aubergine steps set their number and prose in one regular run.
            assert not remainder and clean(first["text"]) == line.text, line.text
            plain.append(line.text)
    assert not paragraphs, (folio.page.number + 1, [content_text(p) for p in paragraphs])
    return restored, plain


def restore_mushroom(body, folio):
    first = next(line for line in folio.lines if line.text.startswith(MUSHROOM + " "))
    lead_in, prose = first.spans
    assert clean(lead_in["text"]) == MUSHROOM and lead_in["font"] != prose["font"]
    copy = joined(line.text for line in folio.lines if line.block == first.block)
    paragraph, = [p for p in body.iter(tag(XHTML, "p")) if content_text(p) == copy]
    bold_lead_in(paragraph, MUSHROOM)
    for label in MUSHROOM_LABELS:
        restore_label(body, folio, label)


def restore_label(body, folio, label):
    assert any(line.text == label for line in folio.lines), (folio.page.number + 1, label)
    paragraph = find(body, f".//x:p[.='{label}']")
    bold_lead_in(paragraph, label)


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
    find(package, "o:metadata/dc:identifier").text = "urn:uuid:eda03cc4-c02a-4ccc-969c-afc39f48c87b"
    payload["OEBPS/package.opf"] = serialize(package, OPF)

    audit = {}
    with pymupdf.open(ROOT / PRINT_MASTER) as master:
        for front in range(8, 95, 2):
            name = f"guide-{front}.xhtml"
            body = read_document(docs, name)
            original_text = "".join(body.itertext())
            folio = Folio(master[front])
            restored, plain = restore_step_numbers(body, folio)
            heading = find(body, ".//x:h2[@id='planting']")
            planted = [content_text(find(p, "x:strong")) for p in kindle_planting_paragraphs(body, heading)]
            assert planted == prior["plantingAuditByGuide"][name]["leadIns"], name
            extra = []
            if front == 64:
                restore_mushroom(body, Folio(master[front - 1]))
                extra.extend((*MUSHROOM_LABELS, MUSHROOM))
            if front == 42:
                restore_label(body, folio, CHICORY)
                extra.append(CHICORY)
            audit[name] = {
                "guide": prior["plantingAuditByGuide"][name]["guide"],
                "printFolios": [front, front + 1],
                "boldNumberedSteps": restored,
                "regularNumberedSteps": plain,
                "otherRestoredLeadIns": extra,
                "plantingLeadInsVerified": planted,
            }
            assert "".join(body.itertext()) == original_text, name
            if restored or extra:
                payload[f"OEBPS/{name}"] = serialize(docs[name], XHTML)

    numbers = sum(len(entry["boldNumberedSteps"]) for entry in audit.values())
    plain = sum(len(entry["regularNumberedSteps"]) for entry in audit.values())
    extra = sum(len(entry["otherRestoredLeadIns"]) for entry in audit.values())
    assert len(audit) == 44 and (numbers, plain, extra) == (227, 2, 4)
    spine, links, images = verify_package(payload, docs, package)
    assert len(spine) == 89 and links == prior["internalLinksVerified"] and images == prior["imageAssetsVerified"]
    write_epub(EPUB, payload)
    check_print_files(print_hashes)
    report = {
        "sourceEpub": prior["epub"],
        "epub": {"bytes": EPUB.stat().st_size, "sha256": file_digest(EPUB)},
        "printMaster": PRINT_MASTER,
        "guideCount": len(audit),
        "plantingLeadInsVerified": prior["boldLeadIns"],
        "boldStepNumbersRestored": numbers,
        "otherLeadInsRestored": extra,
        "auditByGuide": audit,
        "internalLinksVerified": links,
        "imageAssetsVerified": images,
        "printFilesVerified": print_hashes,
    }
    (OUT / "BUILD-CHECKS.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(EPUB)


if __name__ == "__main__":
    main()
