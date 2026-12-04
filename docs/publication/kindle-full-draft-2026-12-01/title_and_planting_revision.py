"""Follow the approved title order and repair planting figures for the Kindle draft."""
from io import BytesIO
import json
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from PIL import Image

from apply_guide_design import check_print_files
from front_matter_revision import element, read_document
from guide_edition import KINDLE, file_digest, verify_package, write_epub
from guide_presentation import DC, EPUB_NS, OPF, XHTML, content_text, find, serialize
from techniques_audit_revision import EPUB as BASE

OUT = KINDLE / "full-draft-2026-12-03-title-and-planting"
EPUB = OUT / "The-Vegetable-Guru-Kindle-Draft-Title-and-Planting.epub"
SIGNOFF = "John Lennon — Cornwall, England, November 2026."
RUNNER_CAPTIONS = ("Set sturdy supports", "Sow beside the poles", "Establish the double row")
CSS = """
.planting-captioned-start { display: inline-block; width: 100%; vertical-align: top; }
.planting-sequence { margin: 0 auto; max-width: 36em; break-inside: avoid; page-break-inside: avoid; }
.planting-sequence img { display: block; width: 100%; height: auto; }
.planting-caption-key { text-align: center; margin-top: .5em; }
.planting-caption-key p {
  display: inline-block; width: 33%; vertical-align: top; box-sizing: border-box;
  margin: 0; padding: 0 .15em; font: bold .84em/1.25 sans-serif;
  hyphens: none; overflow-wrap: break-word;
}
"""


def reorder_title_pages(package):
    hrefs = {item.get("id"): item.get("href") for item in find(package, "o:manifest")}
    spine = find(package, "o:spine")
    assert [hrefs[item.get("idref")] for item in spine[:4]] == [
        "cover.xhtml", "title.xhtml", "copyright.xhtml", "nav.xhtml",
    ]
    text_title = spine[2]
    spine.remove(text_title)
    spine.insert(1, text_title)


def crop_rows(payload, filename, size, rows, clear_rows):
    path = f"OEBPS/images/{filename}"
    with Image.open(BytesIO(payload[path])) as artwork:
        assert artwork.size == size, filename
        start, end = clear_rows
        clear_band = artwork.crop((0, start, artwork.width, end)).convert("RGBA").getchannel("A")
        assert clear_band.getbbox() is None, filename
        top, bottom = rows
        revised = artwork.crop((0, top, artwork.width, bottom))
        png = BytesIO()
        revised.save(png, format="PNG", optimize=True)
    payload[path] = png.getvalue()


def restore_runner_captions(body, payload):
    image = find(body, ".//x:img[@src='images/folio-21-planting.png']")
    old = next(node for node in body.iter() if image in list(node))
    panel = next(node for node in body.iter() if old in list(node))
    opening = next(node for node in body if panel in list(node))
    assert opening.get("class") == "heading-and-figure panel-start planting-start"
    opening.set("class", opening.get("class") + " planting-captioned-start")
    instructions = list(body)[list(body).index(opening) + 1]
    assert instructions.get("class") == "guide-panel planting-panel panel-continuation"
    assert [content_text(node) for node in instructions[:3]] == ["supports", "poles", "double row"]
    for fragment in instructions[:3]:
        instructions.remove(fragment)

    image.set("alt", "Three drawings show bare crossed poles, a hand sowing beside a pole, and seedlings at the feet of the poles.")
    # A fully transparent band separates the complete drawings from the partial
    # lettering. Retain the row of three drawings from the approved master.
    crop_rows(payload, "folio-21-planting.png", (1267, 345), (0, 218), (218, 296))
    figure = element("figure", {"class": "planting-sequence"})
    figure.append(image)
    caption = element("figcaption", {"class": "planting-caption-key"})
    for text in RUNNER_CAPTIONS:
        caption.append(element("p", text=text))
    figure.append(caption)
    panel.remove(old)
    panel.append(figure)


def repair_alternative_text(docs, folio, expected, replacement):
    image = find(docs[f"guide-{folio - 1}.xhtml"], f".//x:img[@src='images/folio-{folio}-planting.png']")
    assert image.get("alt") == expected
    image.set("alt", replacement)


def main():
    ET.register_namespace("epub", EPUB_NS)
    ET.register_namespace("dc", DC)
    prior = json.loads((BASE.parent / "BUILD-CHECKS.json").read_text())
    assert file_digest(BASE) == prior["epub"]["sha256"]
    check_print_files(prior["printFilesVerified"])
    with ZipFile(BASE) as source:
        payload = {name: source.read(name) for name in source.namelist()}
    docs = {name.removeprefix("OEBPS/"): ET.fromstring(data)
            for name, data in payload.items() if name.endswith(".xhtml")}
    package = ET.fromstring(payload["OEBPS/package.opf"])
    find(package, "o:metadata/dc:identifier").text = "urn:uuid:d1b50082-6730-4f05-bc4f-af3a81baa752"
    reorder_title_pages(package)
    signoff = find(read_document(docs, "introduction.xhtml"), f"x:p[.='{SIGNOFF}']")
    assert signoff.text == SIGNOFF and len(signoff) == 0
    signoff.text = None
    signoff.append(element("em", text=SIGNOFF))

    restore_runner_captions(read_document(docs, "guide-20.xhtml"), payload)
    # The first three pixel rows contain stray heading fragments. The drawings
    # start at row 41 and both existing captions are farther down the strip.
    crop_rows(payload, "folio-89-planting.png", (1231, 426), (41, 426), (3, 41))
    repair_alternative_text(docs, 39, "Keep the Surface sow Grow on crown clear",
                            "Surface sow; grow on; keep the crown clear.")
    repair_alternative_text(docs, 67, "Sow Space young Plant tip Allow room shallowly plants showing to grow",
                            "Sow shallowly; space young plants; plant tip showing; allow room to grow.")

    changed = ("introduction.xhtml", "guide-20.xhtml", "guide-38.xhtml", "guide-66.xhtml")
    payload.update({f"OEBPS/{name}": serialize(docs[name], XHTML) for name in changed})
    payload["OEBPS/package.opf"] = serialize(package, OPF)
    payload["OEBPS/book.css"] += CSS.encode()
    spine, links, images = verify_package(payload, docs, package)
    assert spine[:4] == ["cover.xhtml", "copyright.xhtml", "title.xhtml", "nav.xhtml"]
    assert len(spine) == 89 and links == prior["internalLinksVerified"] and images == prior["imageAssetsVerified"]
    guides = [name for name in spine if name.startswith("guide-")]
    for name in guides:
        find(docs[name], ".//x:h2[@id='planting']")
    assert len(guides) == 44
    write_epub(EPUB, payload)
    check_print_files(prior["printFilesVerified"])
    report = {
        "sourceEpub": prior["epub"],
        "epub": {"bytes": EPUB.stat().st_size, "sha256": file_digest(EPUB)},
        "readingOrder": spine[:4],
        "italicsInIntroduction": SIGNOFF,
        "guidePlantingSections": len(guides),
        "runnerBeanCaptions": RUNNER_CAPTIONS,
        "plantingArtworkChanged": ["folio-21-planting.png", "folio-89-planting.png"],
        "documentsChanged": changed,
        "internalLinksVerified": links,
        "imageAssetsVerified": images,
        "printFilesVerified": prior["printFilesVerified"],
    }
    (OUT / "BUILD-CHECKS.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(EPUB)


if __name__ == "__main__":
    main()
