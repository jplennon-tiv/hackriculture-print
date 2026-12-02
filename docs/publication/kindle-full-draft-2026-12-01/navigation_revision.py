"""Add navigation links to the verified full Kindle Guide Edition."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from guide_edition import EPUB as SOURCE_EPUB, KINDLE, ROOT, file_digest, verify_package, write_epub
from guide_presentation import DC, EPUB_NS, OPF, XHTML, find, serialize, tag

OUT = KINDLE / "full-draft-2026-12-02-section-contents"
EPUB = OUT / "The-Vegetable-Guru-Kindle-Draft-Section-Contents.epub"
CONTENTS = "nav.xhtml#contents"
SECTIONS = {
    "guide": ("Vegetable Guides", "guides.xhtml", "vegetable-guides"),
    "troubles": ("Vegetable Troubles", "troubles.xhtml", "vegetable-troubles"),
    "technique": ("Growing Techniques", "techniques.xhtml", "growing-techniques"),
}
SECTION_CSS = """
.section-nav {
  margin: .35em 0 .45em;
  font-family: sans-serif;
  font-size: .9em;
  break-after: avoid;
  page-break-after: avoid;
}
.section-nav a { white-space: nowrap; }
.section-nav + h1, .section-nav + h2 { margin-top: .25em; }
.section-nav .troubles-group-link { white-space: normal; }
"""


def navigation_line(kind=None, group=None):
    line = ET.Element(tag(XHTML, "p"), {"class": "section-nav"})
    contents = ET.SubElement(line, tag(XHTML, "a"), {"href": CONTENTS})
    contents.text = "Contents"
    if kind is None:
        return line
    label, file, fragment = SECTIONS[kind]
    contents.tail = "\u00a0| "
    section = ET.SubElement(line, tag(XHTML, "a"), {"href": f"{file}#{fragment}"})
    section.text = label
    if group is not None:
        group_label, group_href = group
        section.tail = "\u00a0| "
        ET.SubElement(line, tag(XHTML, "a"), {
            "class": "troubles-group-link", "href": group_href,
        }).text = group_label
    return line


def wrap_title(body, heading, kind):
    position = list(body).index(heading)
    opening = ET.Element(tag(XHTML, "div"), {
        "class": "heading-stack section-opening", "id": heading.attrib.pop("id"),
    })
    opening.append(navigation_line(kind))
    body.remove(heading)
    opening.append(heading)
    body.insert(position, opening)


def apply_navigation(documents):
    changed = set()
    counts = Counter()
    for _, file, fragment in SECTIONS.values():
        opening = find(documents[file], "x:body/x:div[@class='heading-and-figure']")
        heading = find(opening, "x:h1")
        heading.attrib.pop("id", None)
        opening.set("id", fragment)
        opening.insert(0, navigation_line())
        changed.add(file)
        counts["mainSectionOpeners"] += 1
    for name, doc in documents.items():
        kind = name.partition("-")[0]
        if kind not in SECTIONS:
            continue
        body = find(doc, "x:body")
        changed.add(name)
        if kind == "guide":
            opening = find(body, "x:div[@class='heading-stack guide-start']")
            previous = find(opening, "x:p[@class='guide-return']")
            opening.remove(previous)
            opening.insert(0, navigation_line(kind))
            counts["vegetableGuides"] += 1
            continue
        parents = {child: parent for parent in body.iter() for child in parent}
        headings = list(body.iter(tag(XHTML, "h1")))
        if kind == "troubles":
            group_heading, = headings
            group_name = "".join(group_heading.itertext()).strip().removesuffix(" troubles")
            group = (f"{group_name} Troubles", f"#{group_heading.attrib['id']}")
        for position, heading in enumerate(headings):
            parent = parents[heading]
            if parent is body:
                wrap_title(body, heading, kind)
            else:
                # Retain the existing keep-together group around this title.
                line = navigation_line(kind)
                line.set("id", heading.attrib.pop("id"))
                parent.insert(list(parent).index(heading), line)
            if kind == "troubles":
                counts["troublesGroupIntroductions"] += 1
            else:
                key = "techniqueContinuations" if position else "techniqueChapterStarts"
                counts[key] += 1
        if kind == "troubles":
            for opening in body.findall(f"{tag(XHTML, 'div')}[@class='trouble-heading']"):
                heading = find(opening, "x:h2")
                line = navigation_line(kind, group)
                # Exact-entry links land at the navigation. Existing folio anchors
                # stay on the wrapper that has the page-break rule.
                line.set("id", heading.attrib.pop("id"))
                opening.insert(0, line)
                counts["troublesEntries"] += 1
    expected = {
        "mainSectionOpeners": 3,
        "vegetableGuides": 44,
        "troublesGroupIntroductions": 14,
        "troublesEntries": 218,
        "techniqueChapterStarts": 22,
        "techniqueContinuations": 2,
    }
    assert counts == expected, counts
    return changed, dict(counts)


def main():
    ET.register_namespace("epub", EPUB_NS)
    ET.register_namespace("dc", DC)
    source = json.loads((SOURCE_EPUB.parent / "BUILD-CHECKS.json").read_text())
    assert file_digest(SOURCE_EPUB) == source["epub"]["sha256"], SOURCE_EPUB
    print_hashes = source["printFilesVerified"]
    with ThreadPoolExecutor(max_workers=4) as pool:
        assert list(pool.map(file_digest, (ROOT / path for path in print_hashes))) == list(print_hashes.values())
    with ZipFile(SOURCE_EPUB) as previous:
        payload = {path: previous.read(path) for path in previous.namelist()}
    documents = {path.removeprefix("OEBPS/"): ET.fromstring(data)
                 for path, data in payload.items() if path.endswith(".xhtml")}
    package = ET.fromstring(payload["OEBPS/package.opf"])
    changed, counts = apply_navigation(documents)
    find(package, "o:metadata/dc:identifier").text = "urn:uuid:27d9febe-facc-4b18-8739-34f8a2c0615a"
    payload["OEBPS/package.opf"] = serialize(package, OPF)
    payload["OEBPS/book.css"] += SECTION_CSS.encode()
    payload.update({f"OEBPS/{name}": serialize(documents[name], XHTML) for name in sorted(changed)})
    spine, links, images = verify_package(payload, documents, package)
    assert len(spine) == 88 and "appendix.xhtml" not in spine
    navigation_links = 2 * sum(counts.values()) - counts["mainSectionOpeners"] + counts["troublesEntries"]
    assert links == source["guideEdition"]["internalLinksVerified"] + navigation_links - counts["vegetableGuides"]
    assert payload["OEBPS/book.css"].count(b".trouble-heading { page-break-before: always; break-before: page; }") == 1
    assert b"break-before" not in SECTION_CSS.encode()
    write_epub(EPUB, payload)

    checks = {
        "navigationBySection": counts,
        "navigationLineCount": sum(counts.values()),
        "troublesGroupLinks": counts["troublesEntries"],
        "internalLinksVerified": links,
        "imageAssetsVerified": images,
        "printFilesVerified": len(print_hashes),
        "epubBytes": EPUB.stat().st_size,
    }
    source["navigationSource"] = {"path": SOURCE_EPUB.relative_to(ROOT).as_posix(), **source["epub"]}
    source["epub"] = {"bytes": EPUB.stat().st_size, "sha256": file_digest(EPUB)}
    source["navigation"] = checks
    (OUT / "BUILD-CHECKS.json").write_text(json.dumps(source, ensure_ascii=False, indent=2) + "\n")
    (OUT / "NAVIGATION-CHECKS.json").write_text(json.dumps(checks, indent=2) + "\n")
    print(EPUB)
    print(json.dumps(checks, indent=2))


if __name__ == "__main__":
    main()
