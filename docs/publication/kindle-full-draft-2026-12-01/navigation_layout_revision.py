"""Apply the requested typography, navigation and guide layout changes to the full EPUB."""
from copy import deepcopy
import json
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from apply_guide_design import TITLE, check_print_files
from front_matter_revision import EPUB as BASE, element, read_document
from guide_edition import KINDLE, ROOT, file_digest, verify_package, write_epub
from guide_presentation import DC, EPUB_NS, OPF, XHTML, content_text, find, serialize, tag

OUT = KINDLE / "full-draft-2026-12-02-contents-and-troubles"
EPUB = OUT / "The-Vegetable-Guru-Kindle-Draft-Contents-and-Troubles.epub"
TROUBLES_CROPS = {
    98: 16, 102: 24, 104: 30, 109: 34, 112: 40, 113: 44, 118: 52,
    119: 62, 121: 66, 124: 68, 126: 74, 131: 82, 132: 92, 137: 94,
}
SECTIONS = ("guides.xhtml", "troubles.xhtml", "techniques.xhtml")
FONT_PATH = "fonts/Lilita.ttf"
FONT_LICENSE = "fonts/lilitaone-OFL.txt"
CSS = """
@font-face {
  font-family: Lilita;
  src: url("fonts/Lilita.ttf") format("truetype");
  font-weight: normal;
  font-style: normal;
}
.copyright-page { margin: 0 auto; padding-top: .75em; max-width: 29em; }
.text-title-brand { break-inside: avoid; page-break-inside: avoid; }
.text-title-heading {
  color: #153f30;
  font-family: Lilita, sans-serif;
  font-weight: normal;
  font-size: 2.2em;
  font-size: clamp(2.05rem, 10.5vw, 4.65rem);
  line-height: .97;
  margin: 0 0 .28em;
}
.text-title-heading span { display: block; }
.text-title-heading .title-article { font-size: .48em; line-height: 1.08; margin-bottom: .18em; }
.text-title-brand p { margin: 0 0 .42em; }
.text-title-brand .title-subtitle { font-size: 1.12em; line-height: 1.2; margin-bottom: .72em; }
.text-title-brand .title-author { font-size: 1.14em; font-weight: bold; }
.text-title-brand .title-edition { font-size: .96em; }
.title-publication {
  margin: 1em 0 1em;
  padding-top: .65em;
  border-top: 1px solid #a3ada3;
  font-size: .88em;
  break-inside: avoid;
  page-break-inside: avoid;
}
.title-publication p, .title-publication .edition-legal { margin: 0 0 .48em; font-size: 1em; }
.title-publication p:last-child { margin-bottom: 0; }
@media (max-height: 620px) {
  .copyright-page { padding-top: .45em; }
  .text-title-heading { font-size: clamp(1.8rem, 9vw, 3.4rem); }
  .text-title-brand p { margin-bottom: .28em; }
  .text-title-brand .title-subtitle { font-size: 1em; margin-bottom: .45em; }
  .title-publication { margin: .6em 0 .35em; padding-top: .5em; font-size: .82em; }
  .title-publication p, .title-publication .edition-legal { margin-bottom: .31em; }
  .title-publication p:last-child { margin-bottom: 0; }
}
.troubles-group-opening .section-nav { margin-bottom: .45em; }
.troubles-group-opening h1 { line-height: 1.08; }
.troubles-group-opening p:last-child { margin-bottom: 0; }
.image.trouble-group-hero { width: 78%; max-width: 23em; margin: .8em auto 1em; }
.trouble-group-hero img {
  display: block; width: auto; height: auto; max-width: 100%;
  max-height: 23em; max-height: 53vh;
  max-height: min(53vh, max(5em, calc(100vh - 13.5em))); margin: 0 auto;
}
@media (max-width: 350px) {
  .trouble-group-hero img {
    max-height: 42vh;
    max-height: min(42vh, max(5em, calc(100vh - 13.5em)));
  }
}
.planting-panel { color: #262626; }
.planting-panel .image { margin: 0 auto .5em; }
.planting-panel > :last-child { margin-bottom: 0; }
.planting-start > .planting-panel { padding-bottom: .6em; }
.final-tips-panel { margin: .15em 0 1.1em; padding: 0; }
.book-contents h1 {
  color: #153f30; font-family: Lilita, sans-serif; font-weight: normal;
  font-size: 1.85em; margin-bottom: .6em;
}
.book-contents > ol, .contents-link-grid { list-style-type: none; margin: 0; padding: 0; }
.book-contents > ol > li { list-style-type: none; }
.book-contents .contents-extra { margin: .6em 0; padding: 0 .2em; }
.book-contents .contents-section { color: #262626; }
.book-contents .contents-section-title {
  display: block; font-family: sans-serif; font-weight: bold; font-size: 1.12em;
  color: #153f30; margin-bottom: .32em;
  break-after: avoid; page-break-after: avoid;
}
.contents-link-grid li {
  list-style-type: none; display: inline-block; vertical-align: top;
  box-sizing: border-box; width: 12.25em; max-width: 100%; padding: .23em .65em .23em 0;
  break-inside: avoid; page-break-inside: avoid;
}
.contents-link-grid a { color: #153f30; }
@supports (grid-template-columns: repeat(2, minmax(0, 1fr))) {
  .contents-link-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    column-gap: 1em;
  }
  .contents-link-grid li { width: auto; padding-right: 0; }
  @media (max-width: 32em) {
    .contents-link-grid { grid-template-columns: minmax(0, 1fr); }
  }
}
"""


def install_text_title(body, manifest, payload):
    heading, subtitle, author, edition, *legal = list(body)
    assert content_text(heading) == "The Vegetable Guru" and len(legal) == 2
    heading.text = None
    heading.set("class", "text-title-heading")
    for word in ("The", "Vegetable", "Guru"):
        span = element("span", {"class": "title-article"} if word == "The" else {}, word)
        span.tail = " "
        heading.append(span)
    brand = element("div", {"class": "text-title-brand"})
    brand.append(heading)
    for paragraph, role in zip((subtitle, author, edition), ("subtitle", "author", "edition"), strict=True):
        paragraph.set("class", f"title-{role}")
        brand.append(paragraph)

    publication = element("div", {"class": "title-publication"})
    publication.append(element("p", text="Published in 2026"))
    publication.extend(legal)
    publication.append(element("p", text="ISBN [to be supplied]"))
    body[:] = [brand, publication]

    fonts = TITLE.parent / "Fonts-Source"
    for i, (path, media_type) in enumerate(((FONT_PATH, "font/ttf"), (FONT_LICENSE, "text/plain")), 1):
        asset = fonts / path.rsplit("/", 1)[-1]
        payload[f"OEBPS/{path}"] = asset.read_bytes()
        ET.SubElement(manifest, tag(OPF, "item"), {
            "id": f"title-font-{i}", "href": path, "media-type": media_type,
        })
    font = fonts / "Lilita.ttf"
    return {"font": str(font.relative_to(ROOT)), "sha256": file_digest(font), "publicationYear": 2026}


def style_native_contents(body):
    toc = next(node for node in body if node.get(tag(EPUB_NS, "type")) == "toc")
    toc.set("class", "book-contents")
    section_sizes = {}
    for item in find(toc, "x:ol"):
        anchor = find(item, "x:a")
        path = anchor.get("href")
        if path in SECTIONS:
            item.set("class", "guide-panel contents-section")
            anchor.set("class", "contents-section-title")
            children = find(item, "x:ol")
            children.set("class", "contents-link-grid")
            for entry in children:
                entry.tail = "\n"
            section_sizes[content_text(anchor)] = len(children)
        else:
            item.set("class", "contents-extra")
    assert list(section_sizes.values()) == [44, 14, 22]
    return section_sizes


def divide_troubles_index(body):
    panels = [n for n in body if n.get("class") == "guide-panel section-index-panel"]
    assert len(panels) == 3
    entries = [li for panel in panels for li in find(panel, "x:ul")]
    assert len(entries) == 14
    position = list(body).index(panels[0])
    for panel in panels:
        body.remove(panel)
    counts = {}
    for order, (label, rows) in enumerate((
        ("A–M", [item for item in entries if content_text(item)[0] < "N"]),
        ("N–Z", [item for item in entries if content_text(item)[0] >= "N"]),
    )):
        panel = element("div", {"class": "guide-panel section-index-panel"})
        panel.append(element("h2", {"class": "section-index-title"}, label))
        listing = element("ul", {"class": "section-index-list", "role": "list"})
        listing.extend(rows)
        panel.append(listing)
        body.insert(position + order, panel)
        counts[label] = len(rows)
    assert list(counts.values()) == [8, 6]
    return counts


def add_trouble_hero(body, guide):
    opening, intro = list(body)[:2]
    assert opening.get("class") == "heading-stack section-opening" and intro.tag == tag(XHTML, "p")
    opening.set("class", "heading-stack section-opening troubles-group-opening")
    body.remove(intro)
    opening.append(intro)
    image = deepcopy(find(guide, "x:p[@class='image hero']/x:img"))
    block = element("p", {"class": "image trouble-group-hero"})
    block.append(image)
    body.insert(1, block)
    assert "trouble-heading" in body[2].get("class", "")
    return image.get("src")


def style_guide(body):
    opening = next(node for node in body if node.find(f"{tag(XHTML, 'h2')}[@id='planting']") is not None)
    start = list(body).index(opening)
    boundary = next(i for i, node in enumerate(body) if i > start and
                    node.find(f"{tag(XHTML, 'h2')}[.='Looking after the crop']") is not None)
    heading, *figures = list(opening)
    assert heading.text in ("Sowing & planting", "Starting a mushroom kit") and figures
    content = list(body)[start + 1:boundary]
    assert content
    opening.set("class", "heading-and-figure panel-start planting-start")
    image_panel = element("div", {"class": "guide-panel planting-panel"})
    image_panel.extend(figures)
    opening[:] = [heading, image_panel]

    continuation = element("div", {"class": "guide-panel planting-panel panel-continuation"})
    continuation.extend(content)
    for node in content:
        body.remove(node)
    body.insert(start + 1, continuation)

    tips = next(node for node in body if node.find(f"{tag(XHTML, 'h2')}[.='Final tips']") is not None)
    tips_list = find(tips, "x:ul[@class='guide-panel final-tips-panel']")
    tips_list.set("class", "final-tips-panel")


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
    find(package, "o:metadata/dc:identifier").text = "urn:uuid:f193c4b1-a4c5-4e7c-9ab0-ebbcfdf9b6e2"
    manifest = find(package, "o:manifest")
    title = install_text_title(read_document(docs, "copyright.xhtml"), manifest, payload)
    toc = style_native_contents(read_document(docs, "nav.xhtml"))
    groups = divide_troubles_index(read_document(docs, "troubles.xhtml"))
    changed = {"copyright.xhtml", "nav.xhtml", "troubles.xhtml"}
    reused = {}
    for group, guide in TROUBLES_CROPS.items():
        filename = f"troubles-{group}.xhtml"
        reused[filename] = {
            "guide": f"guide-{guide}.xhtml",
            "image": add_trouble_hero(read_document(docs, filename), read_document(docs, f"guide-{guide}.xhtml")),
        }
        changed.add(filename)
    guides = sorted(name for name in docs if name.startswith("guide-"))
    for name in guides:
        style_guide(read_document(docs, name))
        changed.add(name)

    payload.update({f"OEBPS/{name}": serialize(docs[name], XHTML) for name in sorted(changed)})
    payload["OEBPS/package.opf"] = serialize(package, OPF)
    payload["OEBPS/book.css"] += CSS.encode()
    spine, verified_links, verified_images = verify_package(payload, docs, package)
    assert len(spine) == 89 and len(guides) == 44 and len(reused) == 14
    assert verified_links == prior["internalLinksVerified"] and verified_images == prior["imageAssetsVerified"]
    write_epub(EPUB, payload)
    check_print_files(prior["printFilesVerified"])
    checks = {
        "sourceEpub": prior["epub"], "epub": {"bytes": EPUB.stat().st_size, "sha256": file_digest(EPUB)},
        "textTitle": title, "nativeContents": toc, "troublesIndex": groups, "reusedGroupArtwork": reused,
        "guidesStyled": len(guides), "documentsChanged": sorted(changed),
        "printFilesVerified": prior["printFilesVerified"], "internalLinksVerified": verified_links,
        "imageAssetsVerified": verified_images,
    }
    (OUT / "BUILD-CHECKS.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2) + "\n")
    print(EPUB)


if __name__ == "__main__":
    main()
