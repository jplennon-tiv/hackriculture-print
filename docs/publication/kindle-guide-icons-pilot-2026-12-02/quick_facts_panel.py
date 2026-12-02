"""Build the two-guide Kindle presentation preview."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
from zipfile import ZipFile

sys.path.append(str(Path(__file__).resolve().parent.parent / "kindle-full-draft-2026-12-01"))
from guide_edition import KINDLE, RISK_ICON_LABELS, add_key_risk_icons, asset_record, file_digest, key_risk_sources, write_epub
from guide_presentation import DC, EPUB_NS, OPENER, OPF, RETURN, XHTML, content_text, find, serialize, tag

SOURCE = KINDLE / "full-draft-2026-12-02-navigation-groups"
OUT = KINDLE / "horizontal-final-tips-pilot-2026-12-02"
EPUB = OUT / "The-Vegetable-Guru-Horizontal-Final-Tips-Pilot.epub"
CROP_KEYS = {"guide-16.xhtml": "bean_broad", "guide-56.xhtml": "kale"}
# Approved Final Tips icon order from the Broad Bean and Kale print extracts.
FINAL_TIP_ICONS = {
    "guide-16.xhtml": ("sow", "planting"),
    "guide-56.xhtml": ("plant_spacing", "harvest"),
}
GUIDES = tuple(FINAL_TIP_ICONS)
CHECKED_GROWTH = {
    "radish": "Woody or hollow roots",
    "swede": "Quality problems",
    "turnip": "Woody roots",
}
NEUTRAL_RISK_ICON = "/images/coloured-icons/style-a-v1/inspection.png"
PANEL_CSS = """
.guide-panel {
  margin: 0 0 1.1em;
  padding: .8em .85em;
  color: #152e22;
  background-color: #f1f1f1;
  border: 1px solid #d6d6d6;
  border-radius: .65em;
  text-align: left;
}
.guide-panel-row {
  margin: 0;
  break-inside: avoid;
  page-break-inside: avoid;
}
.quick-facts-panel .guide-panel-row { margin-bottom: .6em; }
.quick-facts-panel .guide-panel-row:last-child { margin-bottom: 0; }
.core-needs-panel { padding-bottom: .35em; text-align: center; }
.core-needs-panel .guide-panel-row {
  display: inline-block;
  vertical-align: top;
  margin: 0 .35em .45em;
  text-align: left;
  white-space: nowrap;
}
@supports (display: grid) {
  .core-needs-panel .guide-panel-row { min-width: 6.4em; }
}
.guide-panel-label { font-family: sans-serif; font-size: 1.08em; }
.guide-start .guide-details { margin: .25em 0 .75em; }
.heading-stack.section-start { break-after: auto; page-break-after: auto; }
.common-problems-panel, .final-tips-panel { color: #262626; list-style-type: none; }
.common-problems-panel .guide-panel-row { margin-bottom: .85em; }
.common-problems-panel .guide-panel-row:last-child { margin-bottom: 0; }
.common-problems-panel h3 { margin: 0 0 .15em; }
.common-problems-panel p { margin: 0; }
.common-problems-panel p + p { margin-top: .3em; }
.panel-start { display: grid; grid-template-columns: minmax(0, 1fr); }
.panel-start > .guide-panel {
  break-inside: avoid;
  page-break-inside: avoid;
  margin-bottom: 0;
  border-bottom: 0;
  border-bottom-left-radius: 0;
  border-bottom-right-radius: 0;
}
.panel-start > .quick-facts-panel { padding-bottom: .6em; }
.panel-start > .common-problems-panel { padding-bottom: .85em; }
.guide-panel.panel-continuation {
  border-top: 0;
  border-top-left-radius: 0;
  border-top-right-radius: 0;
  padding-top: 0;
}
.final-tips-panel .guide-panel-row {
  display: inline-block;
  vertical-align: top;
  box-sizing: border-box;
  list-style-type: none;
  width: 12em;
  max-width: 100%;
  margin: 0 .65em .45em 0;
  padding-left: 1.85em;
  text-indent: -1.85em;
}
@supports (grid-template-columns: repeat(auto-fit, minmax(min(100%, 12em), 1fr))) {
  .final-tips-panel {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 12em), 1fr));
    gap: .6em 1.15em;
  }
  .final-tips-panel .guide-panel-row { width: auto; margin: 0; }
}
.final-tip-icon { width: 1.45em; height: 1.45em; margin-right: .4em; vertical-align: middle; }
.months thead th { background-color: #333333; }
.months tbody th, .months .mark-1, .months .mark-2 { background-color: #f1f1f1; }
.months .mark-1.harvest, .months .mark-2.harvest { background-color: #eef2e7; color: #153f30; }
.months { border-collapse: separate; border-spacing: 0; break-inside: avoid; page-break-inside: avoid; }
.calendar-start .months { break-inside: auto; page-break-inside: auto; }
.months th, .months td { border-width: 0 1px 1px 0; }
.months .month { vertical-align: middle; }
.calendar-dot { font-size: 1.35em; line-height: 1; }
.months tr > :first-child { border-left-width: 1px; }
.months thead tr:first-child th { border-top-width: 1px; }
.months thead tr:first-child th:first-child { border-top-left-radius: .55em; }
.months thead tr:first-child th:last-child { border-top-right-radius: .55em; }
.months tbody tr:last-child > :first-child { border-bottom-left-radius: .55em; }
.months tbody tr:last-child > :last-child { border-bottom-right-radius: .55em; }
"""


def update_guide_opening(body):
    start = find(body, "x:div[@class='heading-stack guide-start']")
    category = body[list(body).index(start) + 1]
    if category.tag != tag(XHTML, "p") or category.get("class") != "label":
        raise ValueError("Expected the crop category immediately after the guide title")
    shortcuts = find(body, "x:p[@class='related']")
    if [link.get("href") for link in shortcuts] != ["#quick-facts", "#calendar", "#planting", "#pests"]:
        raise ValueError("Unexpected guide shortcuts")
    details = find(body, "x:div[@class='guide-details']")
    body.remove(category)
    body.remove(shortcuts)
    body.remove(details)
    start.append(details)


def prefix_paragraph(paragraph, label):
    prefix = ET.Element(tag(XHTML, "strong"))
    prefix.text = label
    prefix.tail = " " + paragraph.text
    paragraph.text = None
    paragraph.insert(0, prefix)


def panel_common_problems(body, crop, risk_assets, *, neutral_icons=None):
    opening = find(body, "x:div[x:h2='Key risks']")
    position = list(body).index(opening)
    entries = [find(opening, "x:h3")]
    for node in list(body)[position + 1:]:
        if node.tag not in {tag(XHTML, "p"), tag(XHTML, "h3")} or node.get("id"):
            break
        entries.append(node)
    risks = {}
    for label, description in zip(entries[::2], entries[1::2], strict=True):
        if label.tag != tag(XHTML, "h3") or description.tag != tag(XHTML, "p"):
            raise ValueError("Expected each Key Risks heading to be followed by its description")
        risks[content_text(label)] = (label, description)

    title = find(body, "x:h2[@id='pests']")
    table = list(body)[list(body).index(title) + 1]
    columns = find(table, "x:thead/x:tr")
    labels = tuple(map(content_text, columns))
    if labels not in (("Problem", "What to look for", "What to do"), ("Problem · what to look for", "What to do")):
        raise ValueError(f"Unrecognised Pests & Diseases columns for {crop}: {labels}")
    title.text = "Common problems"
    panel = ET.Element(tag(XHTML, "ul"), {"class": "guide-panel common-problems-panel", "role": "list"})
    new_headings = []
    for cells in find(table, "x:tbody"):
        if len(cells) == 2:
            label, advice = map(content_text, cells)
            name, symptom = label.split(" — ", 1)
        else:
            name, symptom, advice = map(content_text, cells)
        row = ET.SubElement(panel, tag(XHTML, "li"), {"class": "guide-panel-row"})
        if name in risks:
            heading, description = risks.pop(name)
            if name == "Mealy aphid":
                # The table also identifies leaf curling, absent from Key Risks.
                description.text += " Affected leaves may curl."
        else:
            heading = ET.Element(tag(XHTML, "h3"))
            heading.text = name
            description = ET.Element(tag(XHTML, "p"))
            description.text = symptom.rstrip(".") + "."
        if CHECKED_GROWTH.get(crop) == name:
            _, general_advice = risks.pop("Checked growth / poor root quality")
            description.text += " " + general_advice.text
        if heading.find(tag(XHTML, "img")) is None:
            new_headings.append(heading)
        row.extend((heading, description))
        prefix_paragraph(description, "Symptom:")
        action = ET.SubElement(row, tag(XHTML, "p"))
        action.text = advice
        prefix_paragraph(action, "Cure:")

    if risks:
        raise ValueError(f"Unmerged Key Risks for {crop}: {', '.join(risks)}")
    labels = [content_text(heading) for heading in new_headings]
    lookups = [RISK_ICON_LABELS.get((crop, label), "Botrytis" if label == "Grey mould" else label) for label in labels]
    sources, = key_risk_sources([(crop, lookups)])
    if neutral_icons is not None:
        neutral_icons.extend(label for label, source in zip(labels, sources, strict=True) if not source)
        sources = [source or NEUTRAL_RISK_ICON for source in sources]
    if missing := add_key_risk_icons(new_headings, sources, risk_assets):
        raise ValueError(f"Missing problem artwork for {crop}: {', '.join(missing)}")

    body.remove(opening)
    for node in entries[1:]:
        body.remove(node)
    position = list(body).index(table)
    body.remove(table)
    body.insert(position, panel)
    return len(panel)


def panel_final_tips(body, icon_paths):
    title = find(body, "x:h2[.='Final tips']")
    panel = body[list(body).index(title) + 1]
    if panel.tag != tag(XHTML, "ul"):
        raise ValueError("Expected the Final Tips list")
    panel.set("class", "guide-panel final-tips-panel")
    panel.set("role", "list")
    for item, icon_path in zip(panel, icon_paths, strict=True):
        item.set("class", "guide-panel-row")
        item.tail = "\n"
        artwork = ET.Element(tag(XHTML, "img"), {
            "class": "final-tip-icon", "alt": "", "src": icon_path,
        })
        artwork.tail = item.text
        item.text = None
        item.insert(0, artwork)
    return len(panel)


def replace_table_with_panel(body, heading, column, panel_class, *, key=None):
    position = list(body).index(heading)
    table = body[position + 1]
    if key is not None:
        if table.tag != tag(XHTML, "p") or table.text != key:
            raise ValueError(f"Unexpected key below {heading.text}")
        body.remove(table)
        table = body[position + 1]
    if find(table, "x:thead/x:tr/x:th").text != column:
        raise ValueError(f"Unexpected table below {heading.text}")

    panel = ET.Element(tag(XHTML, "div"), {"class": f"guide-panel {panel_class}"})
    rows = find(table, "x:tbody")
    for row in rows:
        label, value = row
        fact = ET.SubElement(panel, tag(XHTML, "p"), {"class": "guide-panel-row"})
        name = ET.SubElement(fact, tag(XHTML, "strong"), {"class": "guide-panel-label"})
        name.text = label.text
        name.extend(deepcopy(list(label)))
        separator = ET.SubElement(fact, tag(XHTML, "br"))
        separator.tail = value.text
        fact.extend(deepcopy(list(value)))
        fact.tail = "\n"
        assert "".join(name.itertext()) == "".join(label.itertext())
        assert "".join(fact.itertext()) == "".join(row.itertext())
        assert all(ET.tostring(old) == ET.tostring(new) for old, new in zip(label, name, strict=True))

    body.remove(table)
    body.insert(position + 1, panel)
    return len(rows)


def group_section_openings(body):
    def wrap(nodes, classes="heading-stack section-start"):
        position = list(body).index(nodes[0])
        group = ET.Element(tag(XHTML, "div"), {"class": classes})
        for node in nodes:
            body.remove(node)
        group.extend(nodes)
        body.insert(position, group)
        return group

    blocks = list(body)
    groups = 0
    for index, (heading, first) in enumerate(zip(blocks, blocks[1:])):
        if heading.tag == tag(XHTML, "div") and heading.find(tag(XHTML, "h2")) is not None:
            if heading.get("class") == "heading-stack" and first.get("class") == "label":
                description = blocks[index + 2]
                heading.set("class", "heading-stack section-start")
                for node in (first, description):
                    body.remove(node)
                    heading.append(node)
                groups += 1
            continue
        if heading.tag not in {tag(XHTML, "h2"), tag(XHTML, "h3")}:
            continue

        if first.get("class") in {"guide-panel quick-facts-panel", "guide-panel common-problems-panel"}:
            # Keep only the first entry with the heading. The rest of the panel reflows.
            leading = ET.Element(first.tag, dict(first.attrib))
            row = first[0]
            first.remove(row)
            leading.append(row)
            first.set("class", first.get("class") + " panel-continuation")
            wrap([heading], "heading-stack section-start panel-start").append(leading)
        elif first.get("class") == "calendar-key":
            wrap([heading, first, blocks[index + 2]], "heading-stack section-start calendar-start")
        elif first.get("class") == "label":
            wrap([heading, first, blocks[index + 2]])
        else:
            wrap([heading, first])
        groups += 1
    return groups


def enlarge_calendar_dots(body):
    markers = 0
    for table in body.findall(f".//{tag(XHTML, 'table')}[@class='book-table months']"):
        for cell in table.iter(tag(XHTML, "td")):
            if cell.text in {"●", "○"}:
                dot = ET.SubElement(cell, tag(XHTML, "span"), {"class": "calendar-dot"})
                dot.text = cell.text
                cell.text = None
                markers += 1
    return markers


def restrict_guide_links(body, reading_files):
    for related in body.findall(f"{tag(XHTML, 'p')}[@class='related']"):
        if not (related.text or "").startswith("See also"):
            continue
        links = [link for link in related if urlsplit(link.attrib["href"]).path in reading_files]
        if not links:
            body.remove(related)
            continue
        related[:] = links
        for link in links:
            link.tail = " · "
        links[-1].tail = None

    for link in body.iter(tag(XHTML, "a")):
        if urlsplit(link.attrib["href"]).path not in reading_files:
            link.tag = tag(XHTML, "span")
            del link.attrib["href"]


def main():
    from build import check_links

    ET.register_namespace("epub", EPUB_NS)
    ET.register_namespace("dc", DC)
    original_epub = SOURCE / "The-Vegetable-Guru-Kindle-Draft-Troubles-Group-Navigation.epub"
    source_checks = json.loads((SOURCE / "BUILD-CHECKS.json").read_text())
    source_hash = file_digest(original_epub)
    assert source_hash == source_checks["epub"]["sha256"]
    reading_files = ("cover.xhtml", "nav.xhtml", OPENER, *GUIDES)

    with ZipFile(original_epub) as source:
        def original(name):
            return source.read(f"OEBPS/{name}")

        documents = {name: ET.fromstring(original(name)) for name in reading_files}
        listing = find(documents[OPENER], "x:body/x:ul")
        for entry in list(listing):
            if urlsplit(find(entry, "x:a").attrib["href"]).path not in GUIDES:
                listing.remove(entry)

        toc = find(documents["nav.xhtml"], "x:body/x:nav")
        toc_list = find(toc, "x:ol")
        toc_list.clear()
        guides_item = ET.SubElement(toc_list, tag(XHTML, "li"))
        ET.SubElement(guides_item, tag(XHTML, "a"), {"href": RETURN}).text = "Vegetable Guides"
        guide_links = ET.SubElement(guides_item, tag(XHTML, "ol"))
        for entry in listing:
            guide_links.append(deepcopy(entry))
        start = find(documents["nav.xhtml"], ".//x:a[@href='introduction.xhtml']")
        start.set("href", RETURN)
        start.text = "Vegetable Guides"

        panels_by_guide = {}
        risk_assets = {}
        for name in GUIDES:
            body = find(documents[name], "x:body")
            update_guide_opening(body)
            facts = find(body, "x:h2[@id='quick-facts']")
            needs = find(body, "x:h2[.='Core needs']")
            panels_by_guide[find(body, ".//x:h1").text] = {
                "quickFacts": replace_table_with_panel(body, facts, "Growing fact", "quick-facts-panel"),
                "coreNeeds": replace_table_with_panel(
                    body, needs, "Need", "core-needs-panel", key="1 = low · 5 = high",
                ),
                "commonProblems": panel_common_problems(body, CROP_KEYS[name], risk_assets),
                "finalTips": panel_final_tips(body, [f"images/pilot-icon-{icon}.png" for icon in FINAL_TIP_ICONS[name]]),
                "sectionOpenings": group_section_openings(body),
                "calendarDots": enlarge_calendar_dots(body),
            }
            restrict_guide_links(body, {"", *reading_files})

        package = ET.fromstring(original("package.opf"))
        find(package, "o:metadata/dc:title").text = "The Vegetable Guru · Horizontal Final Tips Pilot"
        find(package, "o:metadata/dc:identifier").text = "urn:uuid:fb9165da-73f6-4e82-8158-b223bb6ee4ce"
        files = {"book.css": original("book.css") + PANEL_CSS.encode()}
        manifest = find(package, "o:manifest")
        source_paths = {item.attrib["href"] for item in manifest}
        image_paths = {image.attrib["src"] for doc in documents.values() for image in doc.iter(tag(XHTML, "img"))}
        for path in sorted(image_paths & source_paths):
            files[path] = original(path)
        image_sources = {}
        with TemporaryDirectory() as scratch:
            thumbnail = Path(scratch) / "risk.png"
            for index, path in enumerate(sorted(image_paths - source_paths), 1):
                master = risk_assets[path]
                subprocess.run(["sips", "-Z", "192", str(master), "--out", str(thumbnail)],
                               check=True, stdout=subprocess.DEVNULL)
                files[path] = thumbnail.read_bytes()
                image_sources[path] = asset_record(files[path], master, "PNG thumbnail", 192)
                assert image_sources[path]["transparent"] and max(image_sources[path]["outputPixels"]) <= 192
                ET.SubElement(manifest, tag(OPF, "item"), {
                    "id": f"common-problem-icon-{index}", "href": path, "media-type": "image/png",
                })
        for item in list(manifest):
            if item.attrib["href"] not in documents and item.attrib["href"] not in files:
                manifest.remove(item)
        kept_ids = {item.attrib["id"] for item in manifest if item.attrib["href"] in documents}
        spine = find(package, "o:spine")
        for item in list(spine):
            if item.attrib["idref"] not in kept_ids:
                spine.remove(item)

        link_count = check_links(documents, files)
        payload = {name: source.read(name) for name in ("mimetype", "META-INF/container.xml")}
        files.update({name: serialize(doc, XHTML) for name, doc in documents.items()})
        files["package.opf"] = serialize(package, OPF)
        payload.update({f"OEBPS/{name}": data for name, data in files.items()})

    write_epub(EPUB, payload)
    checks = {"panelsByGuide": panels_by_guide, "linksVerified": link_count, "newIconSources": image_sources,
              "sourceEpubSha256": source_hash, "epubBytes": EPUB.stat().st_size}
    (OUT / "PILOT-CHECKS.json").write_text(json.dumps(checks, indent=2) + "\n")
    print(EPUB)


if __name__ == "__main__":
    main()
