"""Set the cultivation comparison as a panel and align the rotation heading."""
import json
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from apply_guide_design import check_print_files
from front_matter_revision import element, read_document
from guide_edition import KINDLE, file_digest, verify_package, write_epub
from guide_presentation import DC, EPUB_NS, OPF, XHTML, content_text, find, serialize
from nutrients_and_rotation_revision import EPUB as BASE, ROTATION

OUT = KINDLE / "full-draft-2026-12-03-trade-offs"
EPUB = OUT / "The-Vegetable-Guru-Kindle-Draft-Trade-Offs.epub"
CULTIVATION = "technique-150.xhtml"
TOPICS = ("Overview", "Weeds", "Compost", "Tools", "Soil", "Later years")
METHODS = ("Digging", "No-dig")
ROTATION_TITLE = "Organic growing · Rotation & planning"
CSS = """
.trade-offs-start { display: inline-block; width: 100%; vertical-align: top; }
.trade-offs-start > h2 { margin-top: .8em; }
"""


def method_paragraph(method, cell):
    result = element("p")
    result.append(element("strong", text=method))
    advice = cell.findall(f"{{{XHTML}}}p")
    assert len(advice) == 2
    for label, paragraph in zip(("Pro", "Con"), advice, strict=True):
        old = find(paragraph, "x:strong")
        assert old.text == label + "." and old.tail and old.tail.startswith(" ")
        assert len(paragraph) == 1 and not paragraph.text and len(old) == 0
        line = element("br")
        line.tail = "\n"
        result.append(line)
        strong = element("strong", text=label + ":")
        strong.tail = old.tail
        result.append(strong)
    return result


def replace_trade_offs_table(body):
    heading = find(body, "x:h2[.='What are the trade-offs?']")
    index = list(body).index(heading)
    table = body[index + 1]
    assert table.tag == f"{{{XHTML}}}table" and table.attrib == {"class": "book-table trade-offs"}
    headers = find(table, "x:thead/x:tr")
    assert [content_text(header) for header in headers] == ["Topic", *METHODS]
    panel = element("ul", {"class": "guide-panel common-problems-panel", "role": "list"})
    continuation = element("ul", {
        "class": "guide-panel common-problems-panel panel-continuation", "role": "list",
    })
    topics = []
    for index_in_panel, row in enumerate(find(table, "x:tbody")):
        topic, *methods = row
        name = content_text(topic)
        topics.append(name)
        item = element("li", {"class": "guide-panel-row"})
        item.append(element("h3", text=name))
        for method, cell in zip(METHODS, methods, strict=True):
            item.append(method_paragraph(method, cell))
        (panel if index_in_panel == 0 else continuation).append(item)
    assert tuple(topics) == TOPICS
    opening = element("div", {"class": "heading-stack panel-start trade-offs-start"})
    body.remove(heading)
    body.remove(table)
    opening.extend((heading, panel))
    body.insert(index, opening)
    body.insert(index + 1, continuation)
    return topics


def align_rotation_title(docs):
    body = read_document(docs, ROTATION)
    heading = find(body, "x:div[@id='f142']/x:h1")
    assert heading.text == "Rotation & planning"
    for name in ("technique-140.xhtml", "technique-141.xhtml", "technique-144.xhtml"):
        assert content_text(find(docs[name], ".//x:h1")).startswith("Organic growing · ")
    heading.text = ROTATION_TITLE
    repeated_section = find(body, "x:p[@class='label'][.='Growing techniques · Organic growing']")
    body.remove(repeated_section)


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

    topics = replace_trade_offs_table(read_document(docs, CULTIVATION))
    align_rotation_title(docs)
    for name in (CULTIVATION, ROTATION):
        payload[f"OEBPS/{name}"] = serialize(docs[name], XHTML)
    payload["OEBPS/book.css"] += CSS.encode()

    package = ET.fromstring(payload["OEBPS/package.opf"])
    find(package, "o:metadata/dc:identifier").text = "urn:uuid:340b6f93-cc0b-4016-a232-6dcc82706724"
    payload["OEBPS/package.opf"] = serialize(package, OPF)
    spine, links, images = verify_package(payload, docs, package)
    assert len(spine) == 89 and links == prior["internalLinksVerified"] and images == prior["imageAssetsVerified"]
    write_epub(EPUB, payload)
    check_print_files(prior["printFilesVerified"])
    report = {
        "sourceEpub": prior["epub"],
        "epub": {"bytes": EPUB.stat().st_size, "sha256": file_digest(EPUB)},
        "tradeOffTopics": topics,
        "tradeOffMethods": METHODS,
        "rotationTitle": ROTATION_TITLE,
        "internalLinksVerified": links,
        "imageAssetsVerified": images,
        "printFilesVerified": prior["printFilesVerified"],
    }
    (OUT / "BUILD-CHECKS.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(EPUB)


if __name__ == "__main__":
    main()
