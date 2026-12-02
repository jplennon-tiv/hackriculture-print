"""Roll the approved guide pilot out to the full reflowable Kindle manuscript."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from PIL import Image, ImageChops
from pypdf import PdfWriter
import pymupdf

from build import Book, Folio
from guide_edition import CROP_KEYS, KINDLE, ROOT, asset_record, file_digest, verify_package, write_epub
from guide_presentation import DC, EPUB_NS, OPF, XHTML, content_text, find, serialize, tag
from navigation_revision import SECTIONS, navigation_line

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kindle-guide-icons-pilot-2026-12-02"))
from quick_facts_panel import (
    FINAL_TIP_ICONS, PANEL_CSS, SOURCE, enlarge_calendar_dots, group_section_openings,
    panel_common_problems, panel_final_tips, replace_table_with_panel, update_guide_opening,
)

OUT = KINDLE / "full-draft-2026-12-02-approved-design"
EPUB = OUT / "The-Vegetable-Guru-Kindle-Draft-Approved-Design.epub"
BASE = SOURCE / "The-Vegetable-Guru-Kindle-Draft-Troubles-Group-Navigation.epub"
TITLE = (
    ROOT / "docs/publication/artwork-proposals/2026-11-25-interior-title-actor-redraw-08"
    / "Layered-Title-Page/Layered-Master.pdf"
)
TITLE_SHA = "e0d74f508b640870c339425f315bfe785675c8b4de2d967e83de65459483a630"
TITLE_IMAGE = "images/photographic-title-page.jpg"
TITLE_CSS = """
.photographic-title { margin: 0 auto .65em; max-width: 25em; text-align: center; }
.photographic-title img { width: 100%; height: auto; }
.title-copyright { font-size: .85em; }
"""


def check_print_files(hashes):
    with ThreadPoolExecutor(max_workers=4) as workers:
        checked = list(workers.map(file_digest, (ROOT / name for name in hashes)))
    assert checked == list(hashes.values()), "An approved print file differs from its recorded checksum"


def install_title(documents):
    assert file_digest(TITLE) == TITLE_SHA
    writer = PdfWriter(clone_from=TITLE)
    page = writer.pages[0]
    stream = page.get_contents()
    ops = stream.operations
    start = next(i for i, (args, op) in enumerate(ops) if op == b"BDC" and args[1] == "/COPYRIGHT")
    first, *legal = [i for i, (_, op) in enumerate(ops) if op == b"BT" and i > start]
    assert len(legal) == 4
    edition, = [args[0] for args, op in ops[first:legal[0]] if op == b"Tj"]
    assert edition == "Traditional measurements edition"
    stop = next(i for i, (_, op) in enumerate(ops) if op == b"EMC" and i > start)
    assert ops[stop - 1][1] == b"Q"
    # Retain the photograph, type and green sweep, including the edition line.
    # The current ebook copyright remains live XHTML below the artwork.
    stream.operations = ops[:legal[0]] + ops[stop - 1:]
    page.replace_contents(stream)
    layered = BytesIO()
    writer.write(layered)
    jpeg = BytesIO()
    with pymupdf.open(stream=layered.getvalue(), filetype="pdf") as pdf:
        title = pdf[0]
        assert "Traditional measurements edition" in title.get_text() and "ISBN" not in title.get_text()
        image = title.get_pixmap(matrix=pymupdf.Matrix(2.5, 2.5), alpha=False)
        image.pil_save(jpeg, format="JPEG", quality=92, optimize=True)

    body = find(documents["title.xhtml"], "x:body")
    stored_title = list(body)[:4]
    assert len(body) == 6 and stored_title[0].tag == tag(XHTML, "h1")
    alternative = ". ".join(map(content_text, stored_title)) + ". John pushing a wheelbarrow at his allotment."
    for item in stored_title:
        body.remove(item)
    heading = ET.Element(tag(XHTML, "h1"), {"class": "photographic-title"})
    ET.SubElement(heading, tag(XHTML, "img"), {"src": TITLE_IMAGE, "alt": alternative})
    for legal_p in body:
        legal_p.set("class", "title-copyright")
    body.insert(0, heading)
    body.set(tag(EPUB_NS, "type"), "frontmatter titlepage")
    return jpeg.getvalue(), [image.width, image.height]


def tip_groups(folio, heading, frame):
    groups = defaultdict(list)
    for line in folio.select(frame.y0, frame.y1 - 1, left=heading.box[2], condition=lambda line: not line.display):
        if pymupdf.Rect(line.box) in frame:
            groups[(line.block, round(line.x / 16))].append(line)
    tips = []
    for lines in groups.values():
        x = min(line.x for line in lines)
        centre = (min(line.y for line in lines) + max(line.box[3] for line in lines)) / 2
        tips.append((x, centre, folio.plain(sorted(lines, key=lambda line: line.y))))
    return sorted(tips, key=lambda tip: (round(tip[1] / 3), tip[0]))


def isolate_tip_art(page, frame, tips, selected):
    x, centre, _ = selected
    adjacent = sorted(other[1] for other in tips if abs(x - other[0]) < 1)
    i = adjacent.index(centre)
    top = (adjacent[i - 1] + centre) / 2 if i else frame.y0 + .6
    bottom = (adjacent[i + 1] + centre) / 2 if i + 1 < len(adjacent) else frame.y1 - .6
    clip = pymupdf.Rect(x - 27, max(top, centre - 17), x - 3, min(bottom, centre + 17))
    assert clip in frame
    source = page.get_pixmap(matrix=pymupdf.Matrix(11, 11), clip=clip, alpha=False).pil_image()
    paper = source.getpixel((0, 0))
    assert all(channel > 160 for channel in paper)
    delta = ImageChops.difference(source, Image.new("RGB", source.size, paper))
    red, green, blue = delta.split()
    mask = ImageChops.lighter(ImageChops.lighter(red, green), blue).point(lambda value: 255 if value > 7 else 0)
    bounds = mask.getbbox()
    assert bounds and 0 < bounds[0] < bounds[2] < source.width and 0 < bounds[1] < bounds[3] < source.height, (page.number + 1, selected, bounds, source.size)
    source.putalpha(mask)
    icon = source.crop(bounds)
    icon.thumbnail((192, 192), Image.Resampling.LANCZOS)
    result = BytesIO()
    icon.save(result, format="PNG", optimize=True)
    return result.getvalue(), list(clip), list(icon.size)


def restore_print_panels(body, page, name, art):
    folio = Folio(page)
    tips_heading = folio.head("Final tips")
    heading_box = pymupdf.Rect(tips_heading.box)
    frame = min(
        (drawing["rect"] for drawing in page.get_drawings()
         if drawing["fill"] and drawing["rect"].width > 300 and heading_box in drawing["rect"]),
        key=lambda rect: rect.get_area(),
    )
    heading = find(body, "x:h2[.='Final tips']")
    tip_list = list(body)[list(body).index(heading) + 1]
    previous_tips = list(map(content_text, tip_list))
    recovered = tip_groups(folio, tips_heading, frame)
    tips = [text for _, _, text in recovered]
    assert tips and all(text.endswith(".") for text in tips), (name, tips)
    tip_list.clear()
    icon_paths = []
    for i, tip in enumerate(recovered, 1):
        ET.SubElement(tip_list, tag(XHTML, "li")).text = tip[2]
        if name in FINAL_TIP_ICONS:
            assert tips == previous_tips
            icon_paths.append(f"images/pilot-icon-{FINAL_TIP_ICONS[name][i - 1]}.png")
        else:
            icon_path = f"images/print-tip-{page.number + 1}-{i}.png"
            data, crop, size = isolate_tip_art(page, frame, recovered, tip)
            art[icon_path] = (data, {
                "printFolio": page.number + 1, "clipPt": crop, "pixels": size,
            })
            icon_paths.append(icon_path)

    original = find(body, "x:table[@class='book-table pest-grid']")
    # Stop at the top of the Final tips panel, before any tip text can enter a table cell.
    table = ET.fromstring(
        f'<div xmlns="{XHTML}">{Book.pest_table(folio, folio.head("Pests & diseases"), tips_heading, bottom=frame.y0)}</div>'
    )[0]
    before_rows = [tuple(map(content_text, row)) for row in find(original, "x:tbody")]
    after_rows = [tuple(map(content_text, row)) for row in find(table, "x:tbody")]
    assert len(before_rows) == len(after_rows), (name, before_rows, after_rows)
    body.insert(list(body).index(original), table)
    body.remove(original)
    return icon_paths, {
        "tipsRestored": tips if tips != previous_tips else [],
        "correctedTableRows": [row for old, row in zip(before_rows, after_rows, strict=True) if old != row],
    }


def install_guide(body, crop, icon_paths, risk_assets):
    update_guide_opening(body)
    quick = find(body, "x:h2[@id='quick-facts']")
    needs = find(body, "x:h2[.='Core needs']")
    neutral_icons = []
    result = {
        "quickFacts": replace_table_with_panel(body, quick, "Growing fact", "quick-facts-panel"),
        "coreNeeds": replace_table_with_panel(body, needs, "Need", "core-needs-panel", key="1 = low · 5 = high"),
        "commonProblems": panel_common_problems(body, crop, risk_assets, neutral_icons=neutral_icons),
        "finalTips": panel_final_tips(body, icon_paths),
        "sectionOpenings": group_section_openings(body),
        "calendarDots": enlarge_calendar_dots(body),
        "neutralProblemIcons": neutral_icons,
    }
    return result


def add_assets(payload, package, art, risk_assets):
    images = find(package, "o:manifest")
    with TemporaryDirectory() as scratch:
        thumbnail = Path(scratch) / "icon.png"
        for path, master in risk_assets.items():
            if f"OEBPS/{path}" in payload:
                continue
            subprocess.run(["sips", "-Z", "192", str(master), "--out", str(thumbnail)],
                           check=True, stdout=subprocess.DEVNULL)
            data = thumbnail.read_bytes()
            record = asset_record(data, master, "PNG thumbnail", 192)
            assert record["transparent"] and max(record["outputPixels"]) <= 192
            art[path] = (data, record)
    for i, (path, (data, _)) in enumerate(sorted(art.items()), 1):
        assert f"OEBPS/{path}" not in payload
        payload[f"OEBPS/{path}"] = data
        ET.SubElement(images, tag(OPF, "item"), {
            "id": f"approved-design-art-{i}", "href": path,
            "media-type": "image/jpeg" if path.endswith(".jpg") else "image/png",
        })


def main():
    ET.register_namespace("epub", EPUB_NS)
    ET.register_namespace("dc", DC)
    source = json.loads((SOURCE / "BUILD-CHECKS.json").read_text())
    assert file_digest(BASE) == source["epub"]["sha256"]
    checksums = source["printFilesVerified"]
    check_print_files(checksums)
    print_source = next(name for name in checksums if "/approved/" in name and "Corrected" in name and "Browsing" not in name)
    with ZipFile(BASE) as original:
        payload = {path: original.read(path) for path in original.namelist()}
    docs = {path.removeprefix("OEBPS/"): ET.fromstring(data)
            for path, data in payload.items() if path.endswith(".xhtml")}
    package = ET.fromstring(payload["OEBPS/package.opf"])
    find(package, "o:metadata/dc:identifier").text = "urn:uuid:3477765b-3f08-470c-9d57-b9618d3f452a"
    art = {}
    data, dimensions = install_title(docs)
    art[TITLE_IMAGE] = (data, {"source": str(TITLE.relative_to(ROOT)), "sha256": TITLE_SHA, "pixels": dimensions})
    landmarks = next(nav for nav in docs["nav.xhtml"].iter(tag(XHTML, "nav"))
                     if nav.get(tag(EPUB_NS, "type")) == "landmarks")
    entry = ET.Element(tag(XHTML, "li"))
    ET.SubElement(entry, tag(XHTML, "a"), {"href": "title.xhtml", tag(EPUB_NS, "type"): "titlepage"}).text = "Title page"
    find(landmarks, "x:ol").insert(1, entry)
    changed = {"title.xhtml", "nav.xhtml"}
    for _, name, _ in SECTIONS.values():
        opening = find(docs[name], "x:body/x:div[@class='heading-and-figure']")
        assert opening.find(f"{tag(XHTML, 'p')}[@class='section-nav']") is None
        opening.insert(0, navigation_line())
        changed.add(name)

    guide_report = {}
    risk_assets = {}
    with pymupdf.open(ROOT / print_source) as print_book:
        guides = sorted((name for name in docs if name.startswith("guide-")), key=lambda name: int(name[6:-6]))
        for name in guides:
            body = find(docs[name], "x:body")
            hero = find(body, "x:p[@class='image hero']/x:img")
            master = source["imageSources"][PurePosixPath(hero.attrib["src"]).name]["sources"][0]["path"]
            crop = PurePosixPath(master).stem
            folio = int(name[6:-6])
            icon_paths, restored = restore_print_panels(body, print_book[folio], name, art)
            guide_report[name] = {
                "crop": CROP_KEYS.get(crop, crop), **restored,
                **install_guide(body, CROP_KEYS.get(crop, crop), icon_paths, risk_assets),
            }
            changed.add(name)

    add_assets(payload, package, art, risk_assets)
    live_assets = {image.attrib["src"] for doc in docs.values() for image in doc.iter(tag(XHTML, "img"))}
    manifest = find(package, "o:manifest")
    retired_art = []
    for item in list(manifest):
        path = item.attrib["href"]
        if path.startswith("images/") and path not in live_assets:
            assert path.startswith("images/pilot-risk-"), path
            retired_art.append(path)
            manifest.remove(item)
            payload.pop(f"OEBPS/{path}")
    payload["OEBPS/book.css"] += (PANEL_CSS + TITLE_CSS).encode()
    payload.update({f"OEBPS/{name}": serialize(docs[name], XHTML) for name in sorted(changed)})
    payload["OEBPS/package.opf"] = serialize(package, OPF)
    spine, links, images = verify_package(payload, docs, package)
    assert spine[:3] == ["cover.xhtml", "title.xhtml", "nav.xhtml"] and len(spine) == 88
    assert len(guide_report) == 44 and "appendix.xhtml" not in spine
    totals = Counter()
    for guide in guide_report.values():
        totals.update({key: value for key, value in guide.items() if isinstance(value, int)})
    assert totals["finalTips"] == 106
    assert links == source["navigation"]["internalLinksVerified"] - 4 * len(guides) + 4
    write_epub(EPUB, payload)
    check_print_files(checksums)
    summary = {
        "sourceEpub": source["epub"], "productionPdf": print_source, "printFilesVerified": checksums,
        "guides": guide_report, "totals": totals, "mainSectionContentsLinks": list(SECTIONS),
        "internalLinksVerified": links, "imageAssetsVerified": images, "artSources": {key: record for key, (_, record) in art.items()},
        "unusedProblemArtworkRemoved": retired_art,
        "epub": {"bytes": EPUB.stat().st_size, "sha256": file_digest(EPUB)},
    }
    (OUT / "BUILD-CHECKS.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    print(EPUB)
    print(json.dumps({"links": links, "images": images, "totals": totals, **summary["epub"]}, indent=2))


if __name__ == "__main__":
    main()
