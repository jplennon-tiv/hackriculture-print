"""Produce the revised full Kindle EPUB from the verified production draft."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path, PurePosixPath
import struct
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from guide_presentation import (
    CSS, DC, DIFFICULTY_CSS, EPUB_NS, FACT_ICONS, GUIDE_DETAILS_CSS, HEADER_FACTS,
    NEEDS_ICONS, OPENER, OPF, RATINGS_AND_RISKS_CSS, RETURN, RETURN_TEXT, XHTML,
    add_difficulty_scale, add_guide_details, add_icons, add_rating_bars,
    find, serialize, tag,
)

ROOT = Path(__file__).resolve().parents[3]
KINDLE = ROOT / "output/kindle"
SOURCE = KINDLE / "full-draft-2026-12-02-compost-caption"
BASE = SOURCE / "The-Vegetable-Guru-Kindle-Draft-Compost-Caption-Revision.epub"
OUT = KINDLE / "full-draft-2026-12-02-guide-edition"
EPUB = OUT / "The-Vegetable-Guru-Kindle-Draft-Guide-Edition.epub"
APPENDIX = "appendix.xhtml#f165"
CROP_KEYS = {"onion-shallot": "onion_shallot", "tomato-greenhouse": "tomato_greenhouse"}
RISK_ICON_LABELS = {("mushroom", "Mushroom flies"): "Pests"}
GUIDE_FACT_ICONS = FACT_ICONS | {
    "After thinning": "plant_spacing",
    "Bed spacing": "plant_spacing",
    "Chit": "germination",
    "Clove depth": "depth",
    "Containers": "planting",
    "Each way": "plant_spacing",
    "Early sowing": "sow",
    "Extended season": "protection",
    "From seed": "sow",
    "Later sowings": "sow",
    "New Zealand spinach": "sow",
    "Per station": "plant_spacing",
    "Plant cloves": "planting",
    "Plant crowns": "planting",
    "Plant offsets": "planting",
    "Plant sets": "planting",
    "Plant tubers": "planting",
    "Plant under glass": "planting",
    "Planting depth": "depth",
    "Seed depth": "depth",
    "Seed spacing": "plant_spacing",
    "Shoots appear": "germination",
    "Sow in nursery bed": "sow",
    "Transplant": "planting",
    "Trench depth": "depth",
    "Tuber depth": "depth",
    "Under cloches": "protection",
    "Under cover": "protection",
    "Yield (10 ft double row)": "yield",
    "Yield (10 ft single row)": "yield",
    "Yield per mature plant": "yield",
}
UNILLUSTRATED_FACTS = HEADER_FACTS | {"Start kit"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_digest(path):
    with path.open("rb") as file:
        checksum = hashlib.sha256()
        for block in iter(lambda: file.read(1024 * 1024), b""):
            checksum.update(block)
        return checksum.hexdigest()


def guide_panel(body, folio):
    children = list(body)
    anchor = find(body, f"x:div[@id='f{folio + 1}']")
    start = children.index(anchor) + 1
    soil = next(element for element in children[start:] if element.tag == tag(XHTML, "h2"))
    if soil.text != "Soil & preparation":
        raise ValueError(f"Unexpected start to growing instructions in guide {folio}")
    panel = children[start:children.index(soil)]
    headings_and_text = ("h3", "p") * (len(panel) // 2)
    if len(panel) not in (4, 6) or tuple(element.tag for element in panel) != tuple(
        tag(XHTML, name) for name in headings_and_text
    ):
        raise ValueError(f"Unexpected reminder panel structure in guide {folio}")
    return panel


def risk_headings(body, folio):
    children = list(body)
    end = children.index(find(body, f"x:div[@id='f{folio + 1}']"))
    start = next(i for i, element in enumerate(children[:end])
                 if element.find(f"{tag(XHTML, 'h2')}[.='Key risks']") is not None)
    first = find(children[start], "x:h3")
    return [first, *(element for element in children[start + 1:end] if element.tag == tag(XHTML, "h3"))]


def key_risk_sources(requests):
    lookup = """import { getRiskIcon } from './src/lib/keyRiskIcons.ts';
import { readFileSync } from 'node:fs';
const requests = JSON.parse(readFileSync(0,'utf8'));
console.log(JSON.stringify(requests.map(([crop, labels]) =>
    labels.map(label => getRiskIcon(label, crop) ?? null))));
"""
    return json.loads(subprocess.check_output(
        ["node", "--input-type=module", "-e", lookup], cwd=ROOT,
        input=json.dumps(requests), text=True,
    ))


def add_key_risk_icons(headings, sources, assets):
    unillustrated = []
    for heading, source in zip(headings, sources, strict=True):
        if source is None:
            unillustrated.append(heading.text)
            continue
        master = ROOT / "public" / source.lstrip("/")
        path = f"images/pilot-risk-{master.parent.name}-{master.name}"
        icon = ET.Element(tag(XHTML, "img"), {"class": "risk-icon", "src": path, "alt": ""})
        icon.tail = heading.text
        heading.text = None
        heading.insert(0, icon)
        assets[path] = master
    return unillustrated


def add_guide_return(body):
    title = find(body, "x:h1")
    opening = ET.Element(tag(XHTML, "div"), {
        "class": "heading-stack guide-start", "id": title.attrib.pop("id"),
    })
    line = ET.SubElement(opening, tag(XHTML, "p"), {"class": "guide-return"})
    ET.SubElement(line, tag(XHTML, "a"), {"href": RETURN}).text = RETURN_TEXT
    body.remove(title)
    opening.append(title)
    body.insert(0, opening)


def remove_appendix(documents, package):
    nav = find(documents["nav.xhtml"], "x:body/x:nav")
    listing = find(nav, "x:ol")
    item = find(listing, f"x:li/x:a[@href='{APPENDIX}']")
    listing.remove(next(parent for parent in listing if item in list(parent)))

    index = find(documents["index.xhtml"], "x:body")
    for name in ("appendix", "colour-groups"):
        index.remove(find(index, f"x:p[@id='entry-{name}']"))
    destinations = {
        "calendar-reading-the": ("guide-20.xhtml#calendar", "Runner beans growing calendar"),
        "perennials-and-mushrooms": ("technique-142.xhtml#perennial-crops", "Rotation & planning"),
    }
    for entry, (target, text) in destinations.items():
        anchor = find(index, f"x:p[@id='entry-{entry}']/x:a[@href='{APPENDIX}']")
        anchor.set("href", target)
        anchor.text = text
    rotation = documents["technique-142.xhtml"]
    group = find(rotation, ".//x:tr[x:th='Perennial Crops']")
    group.set("id", "perennial-crops")
    guide = documents["guide-68.xhtml"]
    reference = find(guide, f".//x:a[@href='{APPENDIX}']")
    reference.set("href", "technique-142.xhtml#f142")
    reference.text = "Rotation & planning"

    manifest = find(package, "o:manifest")
    item = find(manifest, "o:item[@href='appendix.xhtml']")
    spine = find(package, "o:spine")
    spine.remove(find(spine, f"o:itemref[@idref='{item.attrib['id']}']"))
    manifest.remove(item)
    documents.pop("appendix.xhtml")
    return destinations


def asset_record(payload, master, encoding, constraint):
    width, height = struct.unpack_from(">II", payload, 16)
    return {
        "sources": [{"path": master.relative_to(ROOT).as_posix(), "sha256": file_digest(master)}],
        "outputPixels": [width, height],
        "transparent": payload[25] in (4, 6) or b"tRNS" in payload,
        "encoding": encoding, "constraint": constraint,
    }


def verify_package(payload, documents, package):
    manifest = {el.get("id"): el.get("href") for el in find(package, "o:manifest")}
    spine = [manifest[el.get("idref")] for el in find(package, "o:spine")]
    sections = {manifest[el.get("idref")]: el.get("properties")
                for el in find(package, "o:spine") if el.get("properties")}
    assert set(sections) == {"guides.xhtml", "troubles.xhtml", "techniques.xhtml"}
    assert all("page-spread-left" in value for value in sections.values())
    assert len(spine) == len(set(spine)) and set(spine) == set(documents)
    assert {f"OEBPS/{item}" for item in manifest.values()} | {
        "mimetype", "META-INF/container.xml", "OEBPS/package.opf",
    } == set(payload)
    targets = {}
    for name, document in documents.items():
        IDs = [el.attrib["id"] for el in document.iter() if "id" in el.attrib]
        assert len(IDs) == len(set(IDs)), name
        targets[name] = set(IDs)
    links = 0
    used_images = set()
    for name, document in documents.items():
        for el in document.iter(tag(XHTML, "a")):
            url = urlsplit(el.attrib["href"])
            assert not url.scheme and not url.netloc, (name, url)
            destination = targets.get(url.path or name)
            assert destination is not None and (not url.fragment or url.fragment in destination), (name, url)
            links += 1
        for el in document.iter(tag(XHTML, "img")):
            path = f"OEBPS/{el.attrib['src']}"
            assert path in payload and "alt" in el.attrib, (name, path)
            used_images.add(path)
    assert used_images == {p for p in payload if p.startswith("OEBPS/images/")}
    return spine, links, len(used_images)


def write_epub(epub, payload):
    editable = epub.parent / "epub-source"
    editable.mkdir(parents=True, exist_ok=True)
    with ZipFile(epub.with_suffix(".partial"), "w") as archive:
        archive.writestr("mimetype", payload["mimetype"], compress_type=ZIP_STORED)
        for name, data in sorted(payload.items()):
            if name != "mimetype":
                archive.writestr(name, data, compress_type=ZIP_STORED if name.startswith("OEBPS/images/") else ZIP_DEFLATED)
            path = editable / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    epub.with_suffix(".partial").replace(epub)
    with ZipFile(epub) as readback:
        assert readback.testzip() is None


def main():
    ET.register_namespace("epub", EPUB_NS)
    ET.register_namespace("dc", DC)
    checks = json.loads((SOURCE / "BUILD-CHECKS.json").read_text())
    with ThreadPoolExecutor(max_workers=4) as workers:
        print_paths = checks["printFilesVerified"]
        assert list(workers.map(file_digest, [ROOT / path for path in print_paths])) == list(print_paths.values())
    assert file_digest(BASE) == checks["epub"]["sha256"], "Source draft differs from its verified build"
    with ZipFile(BASE) as book:
        payload = {name: book.read(name) for name in book.namelist()}
    package = ET.fromstring(payload["OEBPS/package.opf"])
    documents = {name.removeprefix("OEBPS/"): ET.fromstring(data) for name, data in payload.items()
                 if name.endswith(".xhtml")}
    find(documents[OPENER], ".//x:h1").set("id", "vegetable-guides")
    destinations = remove_appendix(documents, package)
    payload.pop("OEBPS/appendix.xhtml")
    find(package, "o:metadata/dc:identifier").text = "urn:uuid:0a9da52d-7abf-482b-950c-a67657a450c7"

    quick_assets, season_assets, risk_assets = {}, {}, {}
    guides = []
    for name, document in documents.items():
        if not name.startswith("guide-"):
            continue
        folio = int(PurePosixPath(name).stem.split("-")[1])
        body = find(document, "x:body")
        hero = next(p for p in body if p.get("class") == "image hero")
        reference = PurePosixPath(find(hero, "x:img").attrib["src"]).name
        source = checks["imageSources"][reference]["sources"][0]["path"]
        key = PurePosixPath(source).stem
        headings = risk_headings(body, folio)
        guides.append((name, document, folio, CROP_KEYS.get(key, key), headings))
    assert len(guides) == 44
    risk_sources = key_risk_sources([
        (key, [RISK_ICON_LABELS.get((key, head.text), head.text) for head in headings])
        for _, _, _, key, headings in guides
    ])
    report = {}
    for (name, document, folio, _, risks), sources in zip(guides, risk_sources, strict=True):
        body = find(document, "x:body")
        panel = guide_panel(body, folio)
        removed = ["".join(element.itertext()) for element in panel]
        for element in panel:
            body.remove(element)
        start = find(body, f"x:div[@id='f{folio + 1}']")
        assert body[list(body).index(start) + 1].text == "Soil & preparation"
        tips = find(body, "x:h2[.='Final tips']")
        tips_list = body[list(body).index(tips) + 1]
        assert tips_list.tag == tag(XHTML, "ul") and len(tips_list)
        quick_heading = find(body, "x:h2[@id='quick-facts']")
        quick = body[list(body).index(quick_heading) + 1]
        needs = next(t for t in body.findall(tag(XHTML, "table")) if find(t, "x:thead/x:tr/x:th").text == "Need")
        facts = add_icons(quick, GUIDE_FACT_ICONS, quick_assets, unillustrated=UNILLUSTRATED_FACTS)
        add_icons(needs, NEEDS_ICONS, quick_assets)
        difficulty = add_difficulty_scale(quick)
        seasons = add_guide_details(body, quick_heading, quick, season_assets)
        ratings = add_rating_bars(needs)
        unillustrated = add_key_risk_icons(risks, sources, risk_assets)
        add_guide_return(body)
        report[name] = {
            "title": find(document, "x:head/x:title").text,
            "removedReminderPanel": removed,
            "finalTipCount": len(tips_list),
            "riskIcons": len(risks) - len(unillustrated),
            "unillustratedRisks": unillustrated,
            "quickFactIcons": facts,
            "difficulty": difficulty,
            "harvestSeasons": seasons,
            "coreNeedsRatings": ratings,
        }

    manifest = find(package, "o:manifest")
    assets = {}
    approval = json.loads((ROOT / "docs/assets/COLOURED-SET-APPROVAL.json").read_text())
    approved_icons = {item["key"]: item["png_sha256"] for item in approval["icons"] if item["status"] == "approved"}
    for key, path in quick_assets.items():
        master = ROOT / "public/images/coloured-icons/style-a-v1" / f"{key}.png"
        encoded = master.read_bytes()
        assert digest(encoded) == approved_icons[key], key
        assets[path] = (encoded, asset_record(encoded, master, "approved PNG", 384))
    for path, master in season_assets.items():
        encoded = subprocess.check_output([
            "magick", str(master), "(", "+clone", "-colorspace", "Gray", "-negate",
            "-level", "7%,92%", ")", "-alpha", "off", "-compose", "CopyOpacity",
            "-composite", "-trim", "+repage", "-resize", "152x152>",
            "-background", "none", "-gravity", "center", "-extent", "160x160", "png:-",
        ])
        assets[path] = (encoded, asset_record(encoded, master, "transparent PNG", 160))
    with TemporaryDirectory() as scratch:
        thumbnail = Path(scratch) / "risk.png"
        for path, master in risk_assets.items():
            subprocess.run(["sips", "-Z", "192", str(master), "--out", str(thumbnail)],
                           check=True, stdout=subprocess.DEVNULL)
            encoded = thumbnail.read_bytes()
            assets[path] = (encoded, asset_record(encoded, master, "PNG thumbnail", 192))
    for n, (path, (encoded, evidence)) in enumerate(sorted(assets.items()), 1):
        assert f"OEBPS/{path}" not in payload, path
        assert evidence["transparent"] and max(evidence["outputPixels"]) <= evidence["constraint"], path
        payload[f"OEBPS/{path}"] = encoded
        checks["imageSources"][PurePosixPath(path).name] = evidence
        ET.SubElement(manifest, tag(OPF, "item"), {
            "id": f"guide-art-{n}", "href": path, "media-type": "image/png",
        })

    # Retain every unedited document and original image byte for byte.
    changed = set(report) | {OPENER, "index.xhtml", "nav.xhtml", "technique-142.xhtml"}
    payload.update({f"OEBPS/{name}": serialize(documents[name], XHTML) for name in sorted(changed)})
    payload["OEBPS/package.opf"] = serialize(package, OPF)
    payload["OEBPS/book.css"] += (CSS + RATINGS_AND_RISKS_CSS + DIFFICULTY_CSS + GUIDE_DETAILS_CSS).encode()
    spine, links, images = verify_package(payload, documents, package)
    assert len(spine) == 88 and "appendix.xhtml" not in spine
    assert sum(name.startswith("troubles-") for name in spine) == 14
    assert sum(name.startswith("technique-") for name in spine) == 22
    assert all(b"appendix.xhtml" not in payload[f"OEBPS/{name}"] for name in spine)
    assert sum(len(item["removedReminderPanel"]) // 2 for item in report.values()) == 102
    write_epub(EPUB, payload)
    summary = {
        "guideCount": len(report),
        "XHTMLDocuments": len(spine),
        "internalLinksVerified": links,
        "imageAssetsVerified": images,
        "finalTipsSectionsRetained": len(report),
        "reminderPanelsRemoved": len(report),
        "reminderPointsRemoved": sum(len(item["removedReminderPanel"]) // 2 for item in report.values()),
        "appendixRemoved": True,
        "indexEntriesRemoved": ["Appendix", "Colour groups"],
        "indexEntriesRetargeted": destinations,
        "quickFactsIcons": sum(r["quickFactIcons"] for r in report.values()),
        "riskIcons": sum(r["riskIcons"] for r in report.values()),
        "risksWithoutMatchingPrintIcon": sum(len(r["unillustratedRisks"]) for r in report.values()),
        "difficultyRatings": dict(Counter(item["difficulty"]["score"] for item in report.values())),
        "printFilesVerified": len(checks["printFilesVerified"]),
        "epubBytes": EPUB.stat().st_size,
    }
    checks["sourceDraft"] = {"path": BASE.relative_to(ROOT).as_posix(), **checks["epub"]}
    checks["epub"] = {"bytes": EPUB.stat().st_size, "sha256": file_digest(EPUB)}
    checks["assets"] = images
    checks["assetsBytes"] = sum(len(data) for name, data in payload.items() if name.startswith("OEBPS/images/"))
    checks["index"]["entries"] -= 2
    checks["guideEdition"] = summary
    (OUT / "BUILD-CHECKS.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2) + "\n")
    (OUT / "GUIDE-REVISION-INVENTORY.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    (OUT / "EPUB-CHECKS.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    print(EPUB)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
