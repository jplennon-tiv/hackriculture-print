"""Repair Growing Techniques navigation and figure context in the full Kindle draft."""
from io import BytesIO
import json
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from PIL import Image

from apply_guide_design import check_print_files
from detail_fixes_revision import EPUB as BASE, start_technique_page
from front_matter_revision import element, read_document
from guide_edition import KINDLE, file_digest, verify_package, write_epub
from guide_presentation import DC, EPUB_NS, OPF, XHTML, content_text, find, serialize, tag

OUT = KINDLE / "full-draft-2026-12-02-techniques-audit"
EPUB = OUT / "The-Vegetable-Guru-Kindle-Draft-Techniques-Audit.epub"
NEEDS_BOUND = {
    141: ("folio-141-plant-waste.jpg", "folio-141-seaweed.jpg"),
    147: ("folio-147-finger-paths.jpg",),
    155: ("folio-155-direct-sowing.jpg",),
    158: ("folio-158-wigwam.jpg", "folio-158-pea-support.jpg", "staking.png"),
    162: ("folio-162-greenhouse-footprint.png",),
}
CSS = """
.technique-continuation-start { page-break-before: always; break-before: page; }
.technique-image-group { display: inline-block; width: 100%; vertical-align: top; }
.technique-image-group img {
  display: block; width: auto; height: auto; max-width: 100%;
  max-height: 23em; max-height: min(23em, 52vh); margin: 0 auto;
}
.technique-paired-figure {
  display: block; width: 100%; max-width: 36em; margin: .5em auto .8em;
  break-inside: avoid; page-break-inside: avoid;
}
.technique-paired-figure img { display: block; width: 100%; height: auto; }
.technique-pair-key { text-align: center; margin-top: .35em; }
.technique-pair-key p { display: inline-block; width: 46%; vertical-align: top; margin: 0; }
@supports (display: grid) {
  .technique-pair-key { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .7em; }
  .technique-pair-key p { width: auto; }
}
"""


def single_photo_group(body, name):
    image = find(body, f".//x:img[@src='images/{name}']")
    parents = {child: node for node in body.iter() for child in node}
    parent = parents[image]
    group = parents[parent]
    assert group.get("class") == "heading-and-figure" and group.find(tag(XHTML, "h3")) is not None
    return group


def deduplicate_compost_key(body):
    key = "Grow → Harvest → Compost → Return to soil."
    group = single_photo_group(body, "folio-140-compost-loop.png")
    duplicate = find(group, f"x:p[.='{key}']")
    group.remove(duplicate)
    find(group, ".//x:img").set("alt", key)


def paired_figure(image, variant, columns):
    figure = element("figure", {"class": f"technique-paired-figure {variant}"})
    figure.append(image)
    key = element("figcaption", {"class": "technique-pair-key"})
    for title, line in columns:
        para = element("p")
        para.append(element("strong", text=title))
        if line:
            para.append(element("br"))
            para[-1].tail = line
        key.append(para)
    figure.append(key)
    return figure


def revise_digging(body, manifest, payload):
    old = find(body, "x:div[@class='illustration-with-label']")
    photo, dig, dig_details, no_dig, no_dig_details = list(old)
    assert (dig.text, no_dig.text) == ("Digging", "No-dig")
    image = find(photo, "x:img")
    source = image.attrib["src"]
    assert source == "images/digging-comparison.png"
    # compose() reserved this 65-pixel strip for baked labels. Replace the
    # labels with selectable, aligned captions while retaining all photo pixels.
    with Image.open(BytesIO(payload.pop(f"OEBPS/{source}"))) as original:
        assert original.size == (1230, 396)
        strip = original.crop((0, 0, original.width, original.height - 65))
        png = BytesIO()
        strip.save(png, format="PNG", optimize=True)
    new = "images/digging-comparison-live-key.png"
    payload[f"OEBPS/{new}"] = png.getvalue()
    next(item for item in manifest if item.get("href") == source).set("href", new)
    image.set("src", new)
    image.set("alt", "Left, a spade turns bare soil. Right, compost has been added to a no-dig bed.")
    comparison = paired_figure(
        image, "digging-comparison-figure",
        ((dig.text, dig_details.text), (no_dig.text, no_dig_details.text)),
    )
    index = list(body).index(old)
    body.remove(old)
    body.insert(index, comparison)
    return {"source": source, "output": new, "removedLabelStripPx": 65}


def revise_smothering(body):
    picture = next(n for n in body
                   if n.find(f"{tag(XHTML, 'img')}[@src='images/smothering.png']") is not None)
    image = find(picture, "x:img")
    stages = [find(body, f"x:h3[.='{name}']") for name in ("Cut back and cover", "Give it time", "Lift and clear")]
    for number, stage in enumerate(stages, 1):
        stage.text = f"{number}. {stage.text}"
    figure = paired_figure(image, "smothering-figure", ((stages[0].text, ""), (stages[2].text, "")))
    image.set("alt", "Left, the patch is covered with a tarpaulin. Right, the cover has been removed and the dead growth is being cleared.")
    index = list(body).index(picture)
    body.remove(picture)
    body.insert(index, figure)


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
    find(package, "o:metadata/dc:identifier").text = "urn:uuid:9d8aeeb3-4588-4cf5-93f3-a1155ae3e78c"
    supports = read_document(docs, "technique-158.xhtml")
    start_technique_page(supports, "f159", "Supports · Stakes, cages and wind",
                         "Some plants need a steadying hand", "technique-continuation-start")
    deduplicate_compost_key(read_document(docs, "technique-140.xhtml"))
    comparison = revise_digging(read_document(docs, "technique-150.xhtml"), find(package, "o:manifest"), payload)
    revise_smothering(read_document(docs, "technique-153.xhtml"))
    changed = {"technique-140.xhtml", "technique-150.xhtml", "technique-153.xhtml"}
    for folio, names in NEEDS_BOUND.items():
        filename = f"technique-{folio}.xhtml"
        body = read_document(docs, filename)
        for name in names:
            grouping = single_photo_group(body, name)
            grouping.set("class", grouping.get("class") + " technique-image-group")
        changed.add(filename)
    payload.update({f"OEBPS/{name}": serialize(docs[name], XHTML) for name in sorted(changed)})
    payload["OEBPS/package.opf"] = serialize(package, OPF)
    payload["OEBPS/book.css"] += CSS.encode()
    spine, links, images = verify_package(payload, docs, package)
    techniques = [doc for name, doc in docs.items() if name.startswith("technique-")]
    count = lambda selector: sum(len(doc.findall(selector)) for doc in techniques)
    assert len(spine) == 89 and links == prior["internalLinksVerified"] and images == prior["imageAssetsVerified"]
    assert len(techniques) == 22 and count(".//{*}h1") == 24 and count(".//{*}img") == 47
    write_epub(EPUB, payload)
    check_print_files(prior["printFilesVerified"])
    report = {
        "sourceEpub": prior["epub"], "epub": {"bytes": EPUB.stat().st_size, "sha256": file_digest(EPUB)},
        "techniqueDocuments": len(techniques), "topicOpenings": 24, "figures": 47,
        "supportsPageStart": "technique-158.xhtml#f159", "alignedDiggingCaptions": comparison,
        "retiedImageHeadings": NEEDS_BOUND, "documentsChanged": sorted(changed),
        "internalLinksVerified": links, "imageAssetsVerified": images, "printFilesVerified": prior["printFilesVerified"],
    }
    (OUT / "BUILD-CHECKS.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(EPUB)


if __name__ == "__main__":
    main()
