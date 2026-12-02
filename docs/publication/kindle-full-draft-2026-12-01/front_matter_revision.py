"""Revise the full Kindle draft for the second December reading review."""
from copy import deepcopy
from io import BytesIO
import json
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import pymupdf
from pypdf import PdfWriter
from pypdf.generic import FloatObject, TextStringObject

from apply_guide_design import EPUB as BASE, TITLE, TITLE_IMAGE, TITLE_SHA, check_print_files
from guide_edition import KINDLE, ROOT, file_digest, verify_package, write_epub
from guide_presentation import DC, EPUB_NS, OPF, XHTML, content_text, find, serialize, tag

OUT = KINDLE / "full-draft-2026-12-02-front-matter"
EPUB = OUT / "The-Vegetable-Guru-Kindle-Draft-Front-Matter-Revision.epub"
ARTWORK = ROOT / "docs/publication/artwork-proposals"
SECTION_MASTERS = {
    "guides.xhtml": ("2026-11-24-section-opener-layered-masters-01/guides-007/Layered-Master.pdf",
                     "9ecd2cda5544cfd6040df27e5d850aa1c4e6f5a3667604cf8d9a2df5cd0de7c6", 425,
                     (("A–B", 11), ("C–F", 12), ("G–P", 11), ("R–T", 10))),
    "troubles.xhtml": ("2026-11-24-section-opener-layered-masters-01/troubles-097/Layered-Master.pdf",
                       "fd1ca48733e6c74b86f1563da4878ec219b22f9b47ae72023315bb8acd4ecfe5", 492,
                       (("B–F", 7), ("L–P", 4), ("S–T", 3))),
    "techniques.xhtml": ("2026-11-24-growing-techniques-jeans-12/Vegetable-Guru-Growing-Techniques-Jeans-Page-145.pdf",
                         "0b64bc4d6f89450e0ec29b1f551af18bab974db6e37fae9e0d9738892c25eec1", 394,
                         (("Organic growing", 4), ("Planning a new plot", 3), ("Compost", 2),
                          ("Cultivation", 5), ("Plant care", 5), ("Greenhouses", 3))),
}
CSS = """
.copyright-page { margin: 2em auto 1em; max-width: 34em; }
.copyright-page p { margin-bottom: .75em; }
.copyright-page .edition-legal { margin-top: 1.35em; }
.intro-photo { max-width: 24em; }
.section-hero { margin: .3em auto .85em; max-width: 27em; }
.section-hero img { width: 100%; height: auto; border-radius: .45em; }
.section-index-title { font-size: 1.12em; margin: .25em 0 .5em; color: #153f30; }
.section-index-panel {
  background-color: #eef2e7; border-color: #c7d3c0; padding: .65em .85em;
}
.section-index-list { list-style-type: none; padding: 0; margin: 0; }
.section-index-list li {
  list-style-type: none;
  display: inline-block;
  vertical-align: top;
  box-sizing: border-box;
  width: 12em;
  max-width: 100%;
  padding: .3em .35em .3em 0;
  break-inside: avoid;
  page-break-inside: avoid;
}
.section-index-list a { color: #153f30; }
@supports (grid-template-columns: repeat(auto-fit, minmax(min(100%, 12em), 1fr))) {
  .section-index-list {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 12em), 1fr));
    column-gap: 1em;
  }
  .section-index-list li { width: auto; }
}
.technique-reference-panel .guide-panel-row { list-style-type: none; }
.technique-reference-panel .guide-panel-row p { margin-bottom: .3em; }
.technique-reference-panel .guide-panel-row > :last-child { margin-bottom: 0; }
.installation-steps li::marker { font-weight: bold; }
.quick-facts-start { page-break-before: always; break-before: page; }
"""


def element(name, attributes=None, text=None):
    node = ET.Element(tag(XHTML, name), attributes or {})
    node.text = text
    return node


def read_document(docs, name):
    return find(docs[name], "x:body")


def layered_page(writer, stream, ops, *, crop_height=None, expected_text=None):
    stream.operations = ops
    writer.pages[0].replace_contents(stream)
    buffer = BytesIO()
    writer.write(buffer)
    output = BytesIO()
    with pymupdf.open(stream=buffer.getvalue(), filetype="pdf") as document:
        page = document[0]
        text = " ".join(page.get_text().split())
        assert text == expected_text, text
        part = page.rect
        if crop_height is not None:
            part.y1 = crop_height
        image = page.get_pixmap(matrix=pymupdf.Matrix(2.5, 2.5), clip=part)
        image.pil_save(output, format="JPEG", quality=92, optimize=True)
        return output.getvalue(), [image.width, image.height]


def title_with_footer(docs, package, payload):
    assert file_digest(TITLE) == TITLE_SHA
    writer = PdfWriter(clone_from=TITLE)
    page = writer.pages[0]
    stream = page.get_contents()
    ops = stream.operations
    start = next(i for i, (args, op) in enumerate(ops) if op == b"BDC" and args[1] == "/COPYRIGHT")
    edition, credit, _, _, isbn = [i for i, (_, op) in enumerate(ops) if op == b"BT" and i > start]
    credit_tj = next(i for i in range(credit, isbn) if ops[i][1] == b"Tj")
    credit_tm = next(i for i in range(credit, credit_tj) if ops[i][1] == b"Tm")
    assert ops[credit_tj][0] == ["Text \x01 John Lennon [year]."]
    edition_text, = [args[0] for args, op in ops[edition:credit] if op == b"Tj"]
    assert edition_text == "Traditional measurements edition"
    # Preserve the original encoded copyright glyph and re-centre the approved wording.
    font = page["/Resources"]["/Font"]["/F3+0"]
    widths = font["/Widths"]
    removed = " [year]"
    space = sum(widths[ord(char) - font["/FirstChar"]] for char in removed) * 8.25 / 1000
    ops[credit_tm][0][4] = FloatObject(float(ops[credit_tm][0][4]) + space / 2)
    ops[credit_tj] = ([TextStringObject("Text \x01 John Lennon.")], b"Tj")
    end = next(i for i in range(isbn, len(ops)) if ops[i][1] == b"EMC")
    assert ops[end - 1][1] == b"Q"

    graphic = docs["title.xhtml"]
    body = find(graphic, "x:body")
    _, *legal = list(body)
    rights = list(map(content_text, legal))
    words = ("The Vegetable Guru", "Your at-a-glance growing companion", "John Lennon",
             "Traditional measurements edition")
    expected = " ".join((*words, *rights))
    data, pixels = layered_page(writer, stream, ops[:isbn] + ops[end - 1:], expected_text=expected)
    payload[f"OEBPS/{TITLE_IMAGE}"] = data
    assert len(legal) == 2
    text_title = deepcopy(graphic)
    find(text_title, "x:head/x:title").text = "Title and copyright"
    text_body = find(text_title, "x:body")
    text_body.clear()
    text_body.set(tag(EPUB_NS, "type"), "frontmatter copyright-page")
    text_body.set("class", "copyright-page")
    text_body.append(element("h1", text=words[0]))
    text_body.extend(element("p", text=value) for value in words[1:])
    text_body.extend(legal)
    legal[0].set("class", "title-copyright edition-legal")
    for paragraph in legal:
        body.remove(paragraph)
    find(graphic, "x:head/x:title").text = "Photographic title page"
    docs["copyright.xhtml"] = text_title
    manifest = find(package, "o:manifest")
    ET.SubElement(manifest, tag(OPF, "item"), {
        "id": "kindle-plain-copyright", "href": "copyright.xhtml", "media-type": "application/xhtml+xml",
    })
    title_id = next(n.attrib["id"] for n in manifest if n.get("href") == "title.xhtml")
    spine = find(package, "o:spine")
    position = next(i for i, n in enumerate(spine) if n.get("idref") == title_id)
    spine.insert(position + 1, ET.Element(tag(OPF, "itemref"), {"idref": "kindle-plain-copyright"}))
    return {"sha256": TITLE_SHA, "pixels": pixels, "source": str(TITLE.relative_to(ROOT))}


def place_introduction_photos(body):
    paragraphs = [n for n in body if n.tag == tag(XHTML, "p") and n.get("class") is None]
    assert len(paragraphs) == 6
    placements = (("first-food-garden", paragraphs[0]), ("from-the-author", paragraphs[2]))
    for asset, paragraph in placements:
        path = f"images/{asset}.jpg"
        pic = next(n for n in body if n.find(f"{tag(XHTML, 'img')}[@src='{path}']") is not None)
        caption = list(body)[list(body).index(pic) + 1]
        assert caption.get("class") == "caption"
        figure = element("figure", {"class": "captioned-photo intro-photo"})
        figure.append(find(pic, "x:img"))
        figure.append(element("figcaption", text=content_text(caption)))
        body.remove(pic)
        body.remove(caption)
        body.insert(list(body).index(paragraph) + 1, figure)


def section_title_and_index(body, source, sha, crop_height, groups, payload):
    assert file_digest(source) == sha
    opening = find(body, "x:div[@class='heading-and-figure']")
    heading = find(opening, "x:h1")
    label = content_text(heading)
    picture = find(opening, "x:p[@class='image opener']")
    image = find(picture, "x:img")
    writer = PdfWriter(clone_from=source)
    stream = writer.pages[0].get_contents()
    operations = []
    omit = False
    for args, op in stream.operations:
        if op == b"BDC":
            omit = args[1] in {"/L1", "/L3", "/L4"}
        if not omit:
            operations.append((args, op))
        if op == b"EMC":
            omit = False
    data, pixels = layered_page(writer, stream, operations, crop_height=crop_height, expected_text=label)
    payload[f"OEBPS/{image.attrib['src']}"] = data
    opening.remove(picture)
    heading.text = None
    heading.set("class", "section-hero")
    image.set("alt", label)
    heading.append(image)

    old_index = find(body, "x:ul")
    old_links = list(old_index)
    assert len(old_links) == sum(size for _, size in groups)
    position = list(body).index(old_index)
    body.remove(old_index)
    start = 0
    for category, count in groups:
        panel = element("div", {"class": "guide-panel section-index-panel"})
        panel.append(element("h2", {"class": "section-index-title"}, category))
        rows = element("ul", {"class": "section-index-list", "role": "list"})
        for item in old_links[start:start + count]:
            item.tail = "\n"
            rows.append(item)
        panel.append(rows)
        body.insert(position, panel)
        start += count
        position += 1
    return {"source": str(source.relative_to(ROOT)), "sha256": sha, "pixels": pixels, "links": len(old_links)}


def labelled_paragraph(label, cell):
    paragraph = element("p")
    strong = element("strong", text=label)
    strong.tail = " " + (cell.text or "")
    paragraph.append(strong)
    paragraph.extend(deepcopy(list(cell)))
    return paragraph


def replace_reference_table(body, table, *, nutrient):
    panel = element("ul", {"class": "guide-panel common-problems-panel technique-reference-panel", "role": "list"})
    for cells in find(table, "x:tbody"):
        title, *details = cells
        item = element("li", {"class": "guide-panel-row"})
        if cells.get("id"):
            item.set("id", cells.get("id"))
        heading = element("h3")
        if nutrient and len(title):
            symbol, linebreak = title
            assert symbol.get("class") == "nutrient-code" and linebreak.tag == tag(XHTML, "br")
            heading.text = linebreak.tail + " ("
            retained_symbol = deepcopy(symbol)
            retained_symbol.tail = ")"
            heading.append(retained_symbol)
        else:
            heading.text = content_text(title)
        item.append(heading)
        if nutrient:
            for label, detail in zip(("What it does:", "Capture, store and use it:"), details, strict=True):
                item.append(labelled_paragraph(label, detail))
        else:
            detail, = details
            paragraph = element("p", text=detail.text)
            paragraph.extend(deepcopy(list(detail)))
            item.append(paragraph)
        panel.append(item)
    position = list(body).index(table)
    body.remove(table)
    body.insert(position, panel)
    return len(panel)


def remove_repeated_labels(body, figure, labels):
    following = list(body)[list(body).index(figure) + 1:]
    assert [content_text(n) for n in following[:len(labels)]] == labels
    for node in following[:len(labels)]:
        body.remove(node)


def fence_cleanup(body):
    figure = find(body, "x:div[@class='illustration-with-label']")
    labels = ["OUTSIDE", "CROP SIDE", "Wire mesh", "Post", "6 in. outwards",
              "Outward mesh under turf; secure with pegs.", "Not to scale."]
    remove_repeated_labels(body, figure, labels)
    caption = next(n for n in figure if content_text(n) == "Rabbit fence: base detail")
    figure.remove(caption)
    img = find(figure, ".//x:img")
    img.set("alt", "Rabbit fence base detail. Mesh fixed to a post turns 6 in. outwards on the outside, away from the crop, and is secured under turf with pegs. Not to scale.")
    for label in ("Rabbits:", "Deer need height:"):
        paragraph = next(n for n in body if n.tag == tag(XHTML, "p") and (n.text or "").startswith(label))
        strong = element("strong", text=label)
        strong.tail = paragraph.text[len(label):]
        paragraph.text = None
        paragraph.insert(0, strong)


def greenhouse_cleanup(body):
    figure = find(body, "x:div[@class='heading-and-figure']")
    assert find(figure, "x:h3").text == "Check the footprint before you build"
    remove_repeated_labels(body, figure, ["Equal diagonals", "Bed", "Path", "Door and access", "Level base"])
    find(figure, ".//x:img").set("alt", "Greenhouse floor plan. Two beds flank a central path to the door. Level the base and measure equal diagonals to check that it is square.")
    heading = find(body, "x:h3[.='Install in this order']")
    steps = element("ol", {"class": "installation-steps"})
    position = list(body).index(heading) + 1
    pairs = list(body)[position:]
    assert len(pairs) == 6
    for number, (lead, prose) in enumerate(zip(pairs[::2], pairs[1::2], strict=True), 1):
        prefix = f"{number} "
        assert lead.text.startswith(prefix)
        item = element("li", {"class": "guide-panel-row"})
        item.append(element("strong", text=lead.text.removeprefix(prefix)))
        item.append(prose)
        steps.append(item)
        body.remove(lead)
        body.remove(prose)
    body.insert(position, steps)


def main():
    ET.register_namespace("epub", EPUB_NS)
    ET.register_namespace("dc", DC)
    prior = json.loads((BASE.parent / "BUILD-CHECKS.json").read_text())
    assert file_digest(BASE) == prior["epub"]["sha256"]
    check_print_files(prior["printFilesVerified"])
    with ZipFile(BASE) as original:
        payload = {name: original.read(name) for name in original.namelist()}
    docs = {name.removeprefix("OEBPS/"): ET.fromstring(data)
            for name, data in payload.items() if name.endswith(".xhtml")}
    package = ET.fromstring(payload["OEBPS/package.opf"])
    find(package, "o:metadata/dc:identifier").text = "urn:uuid:d150060f-c33f-4c97-adf8-f308ce3c67af"
    artwork = {"title": title_with_footer(docs, package, payload)}
    place_introduction_photos(read_document(docs, "introduction.xhtml"))
    changed = {"title.xhtml", "copyright.xhtml", "introduction.xhtml"}
    for name, (path, sha, crop, groups) in SECTION_MASTERS.items():
        artwork[name] = section_title_and_index(read_document(docs, name), ARTWORK / path,
                                                sha, crop, groups, payload)
        changed.add(name)
    for name in docs:
        if name.startswith("guide-"):
            body = read_document(docs, name)
            owner = next(n for n in body if n.find(f"{tag(XHTML, 'h2')}[@id='quick-facts']") is not None)
            owner.set("class", owner.get("class") + " quick-facts-start")
            changed.add(name)

    nutrient = read_document(docs, "technique-141.xhtml")
    nutrient_count = replace_reference_table(nutrient, find(nutrient, "x:table[@class='book-table nutrient-grid']"), nutrient=True)
    rotation = read_document(docs, "technique-142.xhtml")
    family_heading = find(rotation, "x:h2[@id='families']")
    only_this_table = list(rotation)[list(rotation).index(family_heading) + 1]
    assert only_this_table.get("class") == "book-table families"
    families_count = replace_reference_table(rotation, only_this_table, nutrient=False)
    fence_cleanup(read_document(docs, "technique-161.xhtml"))
    greenhouse_cleanup(read_document(docs, "technique-162.xhtml"))
    changed.update(("technique-141.xhtml", "technique-142.xhtml", "technique-161.xhtml", "technique-162.xhtml"))
    payload.update({f"OEBPS/{name}": serialize(docs[name], XHTML) for name in sorted(changed)})
    payload["OEBPS/package.opf"] = serialize(package, OPF)
    payload["OEBPS/book.css"] += CSS.encode()
    spine, links, images = verify_package(payload, docs, package)
    assert spine[:4] == ["cover.xhtml", "title.xhtml", "copyright.xhtml", "nav.xhtml"]
    assert len(spine) == 89 and links == prior["internalLinksVerified"]
    guide_breaks = sum(name.startswith("guide-") for name in changed)
    assert guide_breaks == 44 and nutrient_count == 4 and families_count == 7
    write_epub(EPUB, payload)
    check_print_files(prior["printFilesVerified"])
    report = {
        "sourceEpub": prior["epub"], "epub": {"bytes": EPUB.stat().st_size, "sha256": file_digest(EPUB)},
        "printFilesVerified": prior["printFilesVerified"], "artwork": artwork,
        "nutrientEntries": nutrient_count, "familyEntries": families_count, "quickFactsPageOpenings": guide_breaks,
        "internalLinksVerified": links, "imageAssetsVerified": images, "documentsChanged": sorted(changed),
    }
    (OUT / "BUILD-CHECKS.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(EPUB)


if __name__ == "__main__":
    main()
