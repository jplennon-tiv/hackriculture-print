"""Restore guide categories and correct two specific Techniques openings."""
from collections import Counter
from io import BytesIO
import json
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from apply_guide_design import BASE as CATEGORY_SOURCE, check_print_files
from artwork import Master, number_photo
from front_matter_revision import element, read_document
from guide_edition import KINDLE, ROOT, file_digest, verify_package, write_epub
from guide_presentation import DC, EPUB_NS, OPF, XHTML, content_text, find, serialize, tag
from navigation_layout_revision import EPUB as BASE

OUT = KINDLE / "full-draft-2026-12-02-family-turf-netting"
EPUB = OUT / "The-Vegetable-Guru-Kindle-Draft-Families-Turf-and-Netting.epub"
TURF_PATH = ROOT / "docs/publication/lifting-and-using-turf-photo-trial/revision-01/03-buried-turf-trench-face.png"
TURF_SHA = "dfe8a55cae58f76b87baaa769d34ca71f1003e58ccc9bdceaee97c64de758573"
TURF_NUMBERED = "images/folio-154-bury-turf-numbered.jpg"
TURF_LAYERS = ("Topsoil", "Turf, grass-side down", "Loosened subsoil")
TURF_MARKERS = ((.80, .25), (.80, .542), (.80, .77))
CSS = """
.guide-opening-meta { break-inside: avoid; page-break-inside: avoid; }
.guide-opening-meta .section-nav, .guide-family { margin: .35em 0 .45em; }
.guide-family {
  font-family: sans-serif; font-size: .88em; color: #153f30;
  text-align: right; break-after: avoid; page-break-after: avoid;
}
.guide-opening-meta + h1 { margin-top: .25em; }
@supports (display: flex) {
  .guide-opening-meta {
    display: flex; flex-wrap: wrap; align-items: baseline;
    justify-content: space-between; column-gap: .75em;
  }
  .guide-family { margin-left: auto; }
}
.turf-layer-opening { display: grid; grid-template-columns: minmax(0, 1fr); }
.turf-layers img {
  width: auto; height: auto; max-width: 100%; max-height: 19em;
  max-height: min(19em, 49vh); margin: 0 auto;
}
.turf-layers figcaption { break-inside: avoid; page-break-inside: avoid; }
.turf-layers figcaption p { margin: 0 0 .25em; }
.turf-layers ol {
  max-width: 15em; margin: 0 auto; padding: 0 0 0 1.55em;
  text-align: left; font-style: normal;
}
.netting-page-start { page-break-before: always; break-before: page; }
"""


def restore_families(docs):
    source_hash = file_digest(CATEGORY_SOURCE)
    report = json.loads((CATEGORY_SOURCE.parent / "BUILD-CHECKS.json").read_text())
    assert source_hash == report["epub"]["sha256"]
    rotation = find(docs["technique-142.xhtml"], ".//x:ul[@class='guide-panel common-problems-panel technique-reference-panel']")
    labels = [content_text(find(entry, "x:h3")) for entry in rotation]
    display = {label.upper(): label for label in labels}
    families = {}
    with ZipFile(CATEGORY_SOURCE) as old:
        for name in sorted(docs):
            if not name.startswith("guide-"):
                continue
            older = ET.fromstring(old.read(f"OEBPS/{name}"))
            saved = find(older, "x:body/x:p[@class='label']")
            family = display[content_text(saved)]
            opening = find(read_document(docs, name), "x:div[@class='heading-stack guide-start']")
            navigation = find(opening, "x:p[@class='section-nav']")
            heading = find(opening, "x:h1")
            assert list(opening)[:2] == [navigation, heading]
            bar = element("div", {"class": "guide-opening-meta"})
            paragraph = element("p", {"class": "guide-family"})
            prefix = element("strong", text="Family:")
            prefix.tail = " " + family
            paragraph.append(prefix)
            opening.remove(navigation)
            bar.extend((navigation, paragraph))
            opening.insert(0, bar)
            families[name] = family
    assert len(families) == 44 and set(families.values()) == set(labels)
    return families, source_hash


def revise_turf(body, manifest, payload):
    opening = find(body, "x:div[@class='heading-and-figure tall-diagram']")
    assert find(opening, "x:h3").text == "Or bury it as you dig"
    opening.set("class", "heading-and-figure tall-diagram turf-layer-opening")
    figure = find(opening, "x:figure[@class='captioned-photo']")
    image = find(figure, "x:img")
    previous = image.get("src")
    assert previous == "images/folio-154-bury-turf.jpg"
    picture = Master(TURF_PATH, expected_sha=TURF_SHA).load()
    numbered = number_photo(picture, TURF_MARKERS)
    output = BytesIO()
    numbered.save(output, format="JPEG", quality=92, optimize=True)
    payload[f"OEBPS/{TURF_NUMBERED}"] = output.getvalue()
    payload.pop(f"OEBPS/{previous}")
    item = next(n for n in manifest if n.get("href") == previous)
    item.set("href", TURF_NUMBERED)
    image.set("src", TURF_NUMBERED)
    image.set("alt", "Side view of a trench showing three numbered layers, from top to bottom.")
    figure.set("class", "captioned-photo turf-layers")
    caption = find(figure, "x:figcaption")
    summary = content_text(caption)
    assert summary == "Turf goes above the loosened subsoil."
    caption.text = None
    caption.append(element("p", text=summary))
    order = element("ol")
    following = list(body)[list(body).index(opening) + 1:]
    labels = following[2:5]
    assert len(labels) == 3 and tuple(map(content_text, labels)) == TURF_LAYERS
    for label in labels:
        order.append(element("li", text=content_text(label)))
        body.remove(label)
    caption.append(order)
    return {"source": str(TURF_PATH.relative_to(ROOT)), "sha256": TURF_SHA, "output": TURF_NUMBERED,
            "pixels": list(numbered.size), "markers": dict(zip(TURF_LAYERS, TURF_MARKERS, strict=True))}


def start_technique_page(body, anchor, title, lead, page_class):
    opening = find(body, f"x:div[@id='{anchor}']")
    heading = find(opening, "x:h1")
    assert heading.text == title
    navigation = find(opening, "x:p[@class='section-nav']")
    assert list(opening) == [navigation, heading]
    opening.set("class", opening.get("class") + " " + page_class)
    introduction = list(body)[list(body).index(opening) + 1]
    assert introduction.tag == tag(XHTML, "p") and content_text(introduction).startswith(lead)
    body.remove(introduction)
    opening.append(introduction)


def main():
    ET.register_namespace("epub", EPUB_NS)
    ET.register_namespace("dc", DC)
    prior = json.loads((BASE.parent / "BUILD-CHECKS.json").read_text())
    assert file_digest(BASE) == prior["epub"]["sha256"]
    check_print_files(prior["printFilesVerified"])
    with ZipFile(BASE) as original:
        payload = {path: original.read(path) for path in original.namelist()}
    docs = {path.removeprefix("OEBPS/"): ET.fromstring(data)
            for path, data in payload.items() if path.endswith(".xhtml")}
    package = ET.fromstring(payload["OEBPS/package.opf"])
    find(package, "o:metadata/dc:identifier").text = "urn:uuid:f51909f3-6ae7-44fb-bbde-0b1f1a7a922c"
    families, family_source_hash = restore_families(docs)
    turf = revise_turf(read_document(docs, "technique-154.xhtml"), find(package, "o:manifest"), payload)
    start_technique_page(read_document(docs, "technique-156.xhtml"), "f157",
                         "Netting · Temporary netting frames", "The frame's job", "netting-page-start")
    changed = {*families, "technique-154.xhtml", "technique-156.xhtml"}
    payload.update({f"OEBPS/{name}": serialize(docs[name], XHTML) for name in sorted(changed)})
    payload["OEBPS/package.opf"] = serialize(package, OPF)
    payload["OEBPS/book.css"] += CSS.encode()
    spine, links, images = verify_package(payload, docs, package)
    assert len(spine) == 89 and links == prior["internalLinksVerified"] and images == prior["imageAssetsVerified"]
    write_epub(EPUB, payload)
    check_print_files(prior["printFilesVerified"])
    assert file_digest(TURF_PATH) == TURF_SHA
    report = {
        "sourceEpub": prior["epub"], "epub": {"bytes": EPUB.stat().st_size, "sha256": file_digest(EPUB)},
        "familySource": {"path": str(CATEGORY_SOURCE.relative_to(ROOT)), "sha256": family_source_hash},
        "families": families, "familyCounts": Counter(families.values()), "turf": turf,
        "nettingPageStart": "technique-156.xhtml#f157", "documentsChanged": sorted(changed),
        "internalLinksVerified": links, "imageAssetsVerified": images, "printFilesVerified": prior["printFilesVerified"],
    }
    (OUT / "BUILD-CHECKS.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(EPUB)


if __name__ == "__main__":
    main()
