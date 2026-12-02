"""XHTML and styling shared by the Kindle guide pilots and full edition."""
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
XHTML = "http://www.w3.org/1999/xhtml"
EPUB_NS = "http://www.idpf.org/2007/ops"
OPF = "http://www.idpf.org/2007/opf"
DC = "http://purl.org/dc/elements/1.1/"
OPENER = "guides.xhtml"
RETURN = f"{OPENER}#vegetable-guides"
RETURN_TEXT = "Back to Vegetable Guides"

FACT_ICONS = {
    "Harvest": "harvest",
    "Sowing depth": "depth",
    "Sow": "sow",
    "Sow indoors": "sow",
    "Row spacing": "row_spacing",
    "Plant spacing": "plant_spacing",
    "Plant out": "planting",
    "Ready in": "ready_in",
    "Yield (10 ft row)": "yield",
    "Yield per plant": "yield",
    "Germination": "germination",
}
NEEDS_ICONS = {"Sun": "sun", "Water": "water", "Nutrition": "feeding"}
HEADER_FACTS = {"Difficulty", "Harvest seasons"}

CSS = """
.guide-return {
  margin: .35em 0 .45em;
  font-family: sans-serif;
  font-size: .9em;
}
.guide-start h1 { margin-top: .25em; }
.fact-icon { width: 1.28em; height: 1.28em; margin-right: .3em; vertical-align: middle; }
"""

RATINGS_AND_RISKS_CSS = """
.rating-scale { display: inline-block; white-space: nowrap; font-size: .9em; letter-spacing: .08em; }
.rating-sun .rating-filled { color: #e7a823; }
.rating-water .rating-filled { color: #4a88bb; }
.rating-nutrition .rating-filled { color: #94632e; }
.rating-value { white-space: nowrap; }
.risk-icon { width: 1.8em; height: 1.8em; margin-right: .35em; vertical-align: middle; }
"""

DIFFICULTY_CSS = """
.difficulty-score { display: inline-block; white-space: nowrap; }
"""

GUIDE_DETAILS_CSS = """
.guide-details { margin: .65em 0 .4em; break-inside: avoid; page-break-inside: avoid; }
.guide-details p { margin: 0 0 .35em; }
.guide-details p:last-child { margin-bottom: 0; }
.guide-details + h2 { margin-top: .6em; }
.guide-details + h2 + table tbody tr:first-child { break-before: avoid; page-break-before: avoid; }
.season-detail { display: inline-block; white-space: nowrap; }
.season-icon { width: 1.4em; height: 1.4em; margin-right: .25em; vertical-align: middle; }
"""


def tag(ns, name):
    return f"{{{ns}}}{name}"


def find(node, pattern):
    result = node.find(pattern, {"x": XHTML, "o": OPF, "dc": DC})
    if result is None:
        raise ValueError(f"Missing {pattern}")
    return result


def serialize(doc, namespace):
    ET.register_namespace("", namespace)
    return ET.tostring(doc, encoding="utf-8", xml_declaration=True)


def content_text(node):
    return " ".join("".join(node.itertext()).split())


def add_icons(table, mapping, icon_paths, *, unillustrated=()):
    count = 0
    for row in table.findall("x:tbody/x:tr", {"x": XHTML}):
        heading = find(row, "x:th")
        label = heading.text
        if label in unillustrated:
            continue
        icon = mapping[label]
        path = f"images/pilot-icon-{icon}.png"
        img = ET.Element(tag(XHTML, "img"), {"class": "fact-icon", "src": path, "alt": ""})
        heading.text = None
        img.tail = label
        heading.insert(0, img)
        icon_paths[icon] = path
        count += 1
    return count


def rating_score(value):
    if value not in {"1/5", "2/5", "3/5", "4/5", "5/5"}:
        raise ValueError(f"Unexpected rating: {value}")
    return int(value[0])


def append_rating(parent, value, kind):
    score = rating_score(value)
    scale = ET.SubElement(parent, tag(XHTML, "span"), {
        "class": f"rating-scale rating-{kind}", "aria-hidden": "true",
    })
    fill = ET.SubElement(scale, tag(XHTML, "span"), {"class": "rating-filled"})
    fill.text = "■" * score
    fill.tail = "□" * (5 - score)
    scale.tail = " "
    ET.SubElement(parent, tag(XHTML, "span"), {"class": "rating-value"}).text = value
    return score


def add_rating_bars(table):
    ratings = {}
    for row in table.findall("x:tbody/x:tr", {"x": XHTML}):
        label = content_text(find(row, "x:th"))
        cell = find(row, "x:td")
        value = cell.text
        if len(cell):
            raise ValueError(f"Unexpected Core Needs rating for {label}: {value}")
        cell.text = None
        ratings[label] = append_rating(cell, value, label.lower())
    return ratings


def add_difficulty_scale(table):
    cell = find(table, "x:tbody/x:tr[x:th='Difficulty']/x:td")
    label, space, value = (cell.text or "").rpartition(" ")
    if len(cell) or not label:
        raise ValueError(f"Unexpected Difficulty cell: {cell.text}")
    cell.text = label + space
    group = ET.SubElement(cell, tag(XHTML, "span"), {"class": "difficulty-score"})
    return {"label": label, "score": append_rating(group, value, "difficulty")}


def add_guide_details(body, heading, table, season_assets):
    details = ET.Element(tag(XHTML, "div"), {"class": "guide-details"})
    body.insert(list(body).index(heading), details)
    rows = find(table, "x:tbody")

    difficulty = find(rows, "x:tr[x:th='Difficulty']")
    cell = find(difficulty, "x:td")
    line = ET.SubElement(details, tag(XHTML, "p"), {"class": "guide-difficulty"})
    label = ET.SubElement(line, tag(XHTML, "strong"))
    label.text = "Difficulty"
    label.tail = " " + cell.text
    line.extend(cell)
    rows.remove(difficulty)

    harvest = find(rows, "x:tr[x:th='Harvest seasons']")
    seasons = find(harvest, "x:td").text.split(" / ")
    if set(seasons).difference({"Spring", "Summer", "Autumn", "Winter"}):
        raise ValueError(f"Unrecognised harvest seasons: {seasons}")
    line = ET.SubElement(details, tag(XHTML, "p"), {"class": "guide-harvest-seasons"})
    label = ET.SubElement(line, tag(XHTML, "strong"))
    label.text = "Harvest seasons"
    label.tail = " "
    for position, season in enumerate(seasons, 1):
        master = ROOT / "public/images/header_chars" / f"season_{season.lower()}.png"
        asset = f"images/pilot-{master.name}"
        season_assets[asset] = master
        segment = ET.SubElement(line, tag(XHTML, "span"), {"class": "season-detail"})
        icon = ET.SubElement(segment, tag(XHTML, "img"), {"class": "season-icon", "src": asset, "alt": ""})
        icon.tail = season
        if position < len(seasons):
            icon.tail += " /"
            segment.tail = " "
    rows.remove(harvest)
    return seasons


