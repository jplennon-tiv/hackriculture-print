"""Apply the Kindle wording and navigation edits for Nutrient cycles and Rotation."""
import json
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from apply_guide_design import check_print_files
from front_matter_revision import read_document
from guide_edition import KINDLE, file_digest, verify_package, write_epub
from guide_lead_ins_revision import EPUB as BASE
from guide_presentation import DC, EPUB_NS, OPF, XHTML, content_text, find, serialize

OUT = KINDLE / "full-draft-2026-12-03-nutrients-and-rotation"
EPUB = OUT / "The-Vegetable-Guru-Kindle-Draft-Nutrients-and-Rotation.epub"
NUTRIENTS = "technique-141.xhtml"
ROTATION = "technique-142.xhtml"
ROTATION_TOPICS = (
    ("families", "Main vegetable families"),
    ("four-beds", "Four beds, four years"),
    ("extending", "Extending the four-block rotation"),
)


def pluralise_micronutrients(body):
    row = find(body, ".//x:li[x:h3='Micronutrients']")
    labels = (
        ("x:h3", "Micronutrients", "Micronutrients (various)"),
        ("x:p/x:strong[.='What it does:']", "What it does:", "What they do:"),
        ("x:p/x:strong[.='Capture, store and use it:']", "Capture, store and use it:",
         "Capture, store and use them:"),
    )
    for path, old, new in labels:
        label = find(row, path)
        assert label.text == old and len(label) == 0
        label.text = new
    return [new for _, _, new in labels]


def remove_rotation_shortcuts(body):
    expected = [(f"#{target}", label) for target, label in ROTATION_TOPICS]
    shortcuts, = [paragraph for paragraph in body.findall(f"{{{XHTML}}}p")
                  if paragraph.get("class") == "related"
                  and [(link.get("href"), content_text(link)) for link in paragraph] == expected]
    assert shortcuts.attrib == {"class": "related"}
    body.remove(shortcuts)
    for target, label in ROTATION_TOPICS:
        assert content_text(find(body, f".//x:h2[@id='{target}']")) == label
    return [label for _, label in ROTATION_TOPICS]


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

    labels = pluralise_micronutrients(read_document(docs, NUTRIENTS))
    removed_links = remove_rotation_shortcuts(read_document(docs, ROTATION))
    for name in (NUTRIENTS, ROTATION):
        payload[f"OEBPS/{name}"] = serialize(docs[name], XHTML)
    for name in ("nav.xhtml", "techniques.xhtml"):
        find(docs[name], f".//x:a[@href='{ROTATION}#f142']")

    package = ET.fromstring(payload["OEBPS/package.opf"])
    find(package, "o:metadata/dc:identifier").text = "urn:uuid:98434f2e-d06e-4250-b4b5-6e62e90756c2"
    payload["OEBPS/package.opf"] = serialize(package, OPF)
    spine, links, images = verify_package(payload, docs, package)
    assert len(spine) == 89 and links == prior["internalLinksVerified"] - len(removed_links)
    assert images == prior["imageAssetsVerified"]
    write_epub(EPUB, payload)
    check_print_files(prior["printFilesVerified"])
    report = {
        "sourceEpub": prior["epub"],
        "epub": {"bytes": EPUB.stat().st_size, "sha256": file_digest(EPUB)},
        "micronutrientLabels": labels,
        "rotationShortcutsRemoved": removed_links,
        "rotationTopicsRetained": [f"{ROTATION}#{target}" for target, _ in ROTATION_TOPICS],
        "internalLinksVerified": links,
        "imageAssetsVerified": images,
        "printFilesVerified": prior["printFilesVerified"],
    }
    (OUT / "BUILD-CHECKS.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(EPUB)


if __name__ == "__main__":
    main()
