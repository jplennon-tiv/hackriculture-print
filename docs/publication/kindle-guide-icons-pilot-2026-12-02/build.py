"""Package two-guide EPUBs for reviewing layout and navigation changes."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "kindle-full-draft-2026-12-01"))
from guide_presentation import (CSS, DC, DIFFICULTY_CSS, EPUB_NS, FACT_ICONS, GUIDE_DETAILS_CSS,
                                HEADER_FACTS, NEEDS_ICONS, OPENER, OPF, RATINGS_AND_RISKS_CSS,
                                RETURN, RETURN_TEXT, XHTML, add_difficulty_scale, add_guide_details,
                                add_icons, add_rating_bars, content_text, find, serialize, tag)

KINDLE = ROOT / "output/kindle"
BASE = (KINDLE / "full-draft-2026-12-02-compost-caption"
        / "The-Vegetable-Guru-Kindle-Draft-Compost-Caption-Revision.epub")
PILOTS = {
    "icons": ("guide-icons", "Guide Icons Pilot", "68b26bf7-8360-4c54-b6d5-7bad3c8092a7"),
    "ratings": ("guide-ratings-and-risks", "Ratings and Risks Pilot", "7db4728f-1f90-4300-bbbc-0f81cdc314fb"),
    "difficulty": ("guide-difficulty-scale", "Difficulty Scale Pilot", "51120252-9b25-43b0-9563-eded1e8ffbad"),
    "details": ("guide-details", "Guide Details Pilot", "e6641616-752e-4239-953a-abec80cb00cb"),
}
GUIDES = ("guide-52.xhtml", "guide-92.xhtml")
CROP_KEYS = {"guide-52.xhtml": "florence_fennel", "guide-92.xhtml": "tomato_outdoor"}
def add_risk_icons(body, crop, risk_assets):
    children = list(body)
    section = next(i for i, child in enumerate(children)
                   if any(heading.text == "Key risks" for heading in child.findall(tag(XHTML, "h2"))))
    headings = [find(children[section], "x:h3")]
    for child in children[section + 1:]:
        if child.get("id") or child.tag == tag(XHTML, "h2"):
            break
        if child.tag == tag(XHTML, "h3"):
            headings.append(child)
    labels = [heading.text for heading in headings]
    lookup = """
import { getRiskIcon } from './src/lib/keyRiskIcons.ts';
const [crop, ...labels] = process.argv.slice(1);
console.log(JSON.stringify(labels.map(label => getRiskIcon(label, crop))));
"""
    sources = json.loads(subprocess.check_output(
        ["node", "--input-type=module", "-e", lookup, crop, *labels], cwd=ROOT, text=True,
    ))
    if not all(sources):
        raise ValueError(f"Missing print icon in Key Risks for {crop}: {labels}")
    for heading, source in zip(headings, sources, strict=True):
        source_path = ROOT / "public" / source.lstrip("/")
        asset = f"images/pilot-risk-{source_path.parent.name}-{source_path.name}"
        img = ET.Element(tag(XHTML, "img"), {"class": "risk-icon", "src": asset, "alt": ""})
        img.tail = heading.text
        heading.text = None
        heading.insert(0, img)
        risk_assets[asset] = source_path
    return dict(zip(labels, sources, strict=True))


def check_links(documents, files):
    count = 0
    for name, doc in documents.items():
        for el in doc.iter():
            if el.tag == tag(XHTML, "a"):
                file, _, anchor = el.attrib["href"].partition("#")
                target = documents[file or name]
                if anchor and not any(item.get("id") == anchor for item in target.iter()):
                    raise ValueError(f"{name} has a broken link to {file}#{anchor}")
                count += 1
            elif el.tag == tag(XHTML, "img") and el.attrib["src"] not in files:
                raise ValueError(f"{name} has a missing image {el.attrib['src']}")
    return count


def main(variant):
    ET.register_namespace("epub", EPUB_NS)
    ET.register_namespace("dc", DC)
    baseline = BASE
    check = {"sourceEpub": baseline.name, "guides": {}, "approvedIcons": {}}
    approval = json.loads((ROOT / "docs/assets/COLOURED-SET-APPROVAL.json").read_text())
    icons = {record["key"]: record for record in approval["icons"]}
    icon_paths = {}
    risk_assets = {}
    season_assets = {}
    directory, subtitle, book_id = PILOTS[variant]
    out = KINDLE / f"{directory}-pilot-2026-12-02"
    epub = out / f"The-Vegetable-Guru-{subtitle.replace(' ', '-')}.epub"
    ratings_and_risks = variant != "icons"
    difficulty_scale = variant in {"difficulty", "details"}

    with ZipFile(baseline) as source:
        def original(name):
            return source.read(f"OEBPS/{name}")

        documents = {name: ET.fromstring(original(name)) for name in (OPENER, *GUIDES)}
        opener = documents[OPENER]
        find(opener, ".//x:h1").set("id", "vegetable-guides")
        listing = find(opener, "x:body/x:ul")
        for item in list(listing):
            if find(item, "x:a").attrib["href"].split("#", 1)[0] not in GUIDES:
                listing.remove(item)

        for name in GUIDES:
            doc = documents[name]
            body = find(doc, "x:body")
            before = content_text(body)
            title = find(body, "x:h1")
            guide_start = ET.Element(tag(XHTML, "div"), {"class": "heading-stack guide-start", "id": title.attrib.pop("id")})
            return_line = ET.SubElement(guide_start, tag(XHTML, "p"), {"class": "guide-return"})
            ET.SubElement(return_line, tag(XHTML, "a"), {"href": RETURN}).text = RETURN_TEXT
            body.remove(title)
            guide_start.append(title)
            body.insert(0, guide_start)

            facts = find(body, "x:h2[@id='quick-facts']")
            needs = next(heading for heading in body.findall(tag(XHTML, "h2")) if heading.text == "Core needs")
            children = list(body)
            fact_table = children[children.index(facts) + 1]
            needs_table = children[children.index(needs) + 2]
            for table, expected in ((fact_table, "Growing fact"), (needs_table, "Need")):
                if table.tag != tag(XHTML, "table") or find(table, "x:thead/x:tr/x:th").text != expected:
                    raise ValueError(f"Unexpected {expected} table for {name}")
            facts_count = add_icons(fact_table, FACT_ICONS, icon_paths, unillustrated=HEADER_FACTS)
            needs_count = add_icons(needs_table, NEEDS_ICONS, icon_paths)
            risk_icons = add_risk_icons(body, CROP_KEYS[name], risk_assets) if ratings_and_risks else {}
            suppressed = 0
            for anchor in doc.iter(tag(XHTML, "a")):
                file, _, _ = anchor.attrib["href"].partition("#")
                if file and file not in documents:
                    anchor.tag = tag(XHTML, "span")
                    anchor.attrib.pop("href")
                    suppressed += 1
            if content_text(body).removeprefix(RETURN_TEXT) != before:
                raise ValueError(f"Unexpected wording change in {name}")
            check["guides"][title.text] = {
                "quickFactsIcons": facts_count, "coreNeedsIcons": needs_count,
                "outOfSampleLinksShownAsText": suppressed, "returnLink": RETURN,
            }
            if ratings_and_risks:
                check["guides"][title.text].update({
                    "coreNeedsRatings": add_rating_bars(needs_table), "keyRiskIcons": risk_icons,
                })
            if difficulty_scale:
                check["guides"][title.text]["difficulty"] = add_difficulty_scale(fact_table)
            if variant == "details":
                check["guides"][title.text]["harvestSeasons"] = add_guide_details(body, facts, fact_table, season_assets)

        nav = ET.fromstring(original("nav.xhtml"))
        nav_body = find(nav, "x:body")
        nav_body.clear()
        toc = ET.SubElement(nav_body, tag(XHTML, "nav"), {"id": "toc", tag(EPUB_NS, "type"): "toc"})
        ET.SubElement(toc, tag(XHTML, "h1")).text = "Contents"
        section = ET.SubElement(ET.SubElement(toc, tag(XHTML, "ol")), tag(XHTML, "li"))
        ET.SubElement(section, tag(XHTML, "a"), {"href": RETURN}).text = "Vegetable Guides"
        crops = ET.SubElement(section, tag(XHTML, "ol"))
        for item in listing:
            anchor = find(item, "x:a")
            ET.SubElement(ET.SubElement(crops, tag(XHTML, "li")), tag(XHTML, "a"), anchor.attrib).text = anchor.text
        documents["nav.xhtml"] = nav

        package = ET.fromstring(original("package.opf"))
        meta = find(package, "o:metadata")
        find(meta, "dc:title").text = f"The Vegetable Guru · {subtitle}"
        find(meta, "dc:identifier").text = f"urn:uuid:{book_id}"
        manifest = find(package, "o:manifest")
        spine = find(package, "o:spine")
        stylesheet = CSS + (RATINGS_AND_RISKS_CSS if ratings_and_risks else "")
        if difficulty_scale:
            stylesheet += DIFFICULTY_CSS
        if variant == "details":
            stylesheet += GUIDE_DETAILS_CSS
        files = {"book.css": original("book.css") + stylesheet.encode()}
        for doc in documents.values():
            for img in doc.iter(tag(XHTML, "img")):
                path = img.get("src")
                if path not in icon_paths.values() and path not in risk_assets and path not in season_assets:
                    files[path] = original(path)
        keep_spine = set()
        for item in list(manifest):
            path = item.attrib["href"]
            if path in (OPENER, *GUIDES):
                keep_spine.add(item.attrib["id"])
            if item.get("properties") == "cover-image":
                files[path] = original(path)
            if path not in documents and path not in files:
                manifest.remove(item)
        for item in list(spine):
            if item.attrib["idref"] not in keep_spine:
                spine.remove(item)

        for key, path in sorted(icon_paths.items()):
            asset = (ROOT / f"public/images/coloured-icons/style-a-v1/{key}.png").read_bytes()
            sha = hashlib.sha256(asset).hexdigest()
            if icons[key]["status"] != "approved" or sha != icons[key]["png_sha256"]:
                raise ValueError(f"Icon differs from its approval: {key}")
            files[path] = asset
            check["approvedIcons"][key] = sha
            ET.SubElement(manifest, tag(OPF, "item"), {"id": f"icon-{key}", "href": path, "media-type": "image/png"})

        if season_assets:
            check["seasonArtwork"] = {}
        for number, (path, master) in enumerate(sorted(season_assets.items()), 1):
            # Keep the dark print artwork and clear its faint square paper edge.
            files[path] = subprocess.check_output([
                "magick", str(master), "(", "+clone", "-colorspace", "Gray", "-negate",
                "-level", "7%,92%", ")", "-alpha", "off", "-compose", "CopyOpacity",
                "-composite", "-trim", "+repage", "-resize", "152x152>",
                "-background", "none", "-gravity", "center", "-extent", "160x160", "png:-",
            ])
            check["seasonArtwork"][path] = {
                "source": master.relative_to(ROOT).as_posix(),
                "sourceSha256": hashlib.sha256(master.read_bytes()).hexdigest(),
            }
            ET.SubElement(manifest, tag(OPF, "item"), {
                "id": f"season-icon-{number}", "href": path, "media-type": "image/png",
            })

        if risk_assets:
            check["keyRiskArtwork"] = {}
        with TemporaryDirectory() as scratch:
            thumbnail = Path(scratch) / "icon.png"
            for number, (path, master) in enumerate(sorted(risk_assets.items()), 1):
                subprocess.run(["sips", "-Z", "192", str(master), "--out", str(thumbnail)],
                               check=True, stdout=subprocess.DEVNULL)
                files[path] = thumbnail.read_bytes()
                check["keyRiskArtwork"][path] = {
                    "source": master.relative_to(ROOT).as_posix(),
                    "sourceSha256": hashlib.sha256(master.read_bytes()).hexdigest(),
                }
                ET.SubElement(manifest, tag(OPF, "item"), {
                    "id": f"risk-icon-{number}", "href": path, "media-type": "image/png",
                })

        check["verifiedInternalLinks"] = check_links(documents, files)
        files.update({name: serialize(doc, XHTML) for name, doc in documents.items()})
        files["package.opf"] = serialize(package, OPF)
        check["sourceEpubBytes"] = baseline.stat().st_size
        package_files = {"mimetype": source.read("mimetype"), "META-INF/container.xml": source.read("META-INF/container.xml")}
    package_files.update({f"OEBPS/{name}": content for name, content in files.items()})
    out.mkdir(parents=True, exist_ok=True)
    with ZipFile(epub.with_suffix(".partial"), "w") as output:
        for path, content in package_files.items():
            if path != "mimetype":
                output.writestr(path, content, compress_type=ZIP_DEFLATED)
            else:
                output.writestr(path, content)
            extracted = out / "epub-source" / path
            extracted.parent.mkdir(exist_ok=True, parents=True)
            extracted.write_bytes(content)
    epub.with_suffix(".partial").replace(epub)
    with ZipFile(epub) as result:
        if result.testzip() is not None:
            raise ValueError("EPUB ZIP integrity check failed")
    check["pilotEpubBytes"] = epub.stat().st_size
    (out / "PILOT-CHECKS.json").write_text(json.dumps(check, indent=2) + "\n")
    print(epub)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.set_defaults(variant="icons")
    variants = parser.add_mutually_exclusive_group()
    variants.add_argument("--ratings-and-risks", dest="variant", action="store_const", const="ratings")
    variants.add_argument("--difficulty-scale", dest="variant", action="store_const", const="difficulty")
    variants.add_argument("--guide-details", dest="variant", action="store_const", const="details")
    main(parser.parse_args().variant)
