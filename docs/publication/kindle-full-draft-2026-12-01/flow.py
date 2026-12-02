"""Apply bounded keep-together groups to the approved reflowable content."""
from collections import Counter
from pathlib import PurePosixPath

from lxml import etree


XHTML = '{http://www.w3.org/1999/xhtml}'
HEADINGS = {XHTML + name for name in ('h1', 'h2', 'h3')}

# In the print layout these pictures sit beside the named topic. Put the
# topic first when linearising the pair for a reader.
PHOTO_TOPICS = {
    'technique-144.xhtml': {'folio-144-application.jpg': 'Adding lime — only if needed'},
    'technique-146.xhtml': {
        'folio-146-conventional-paths.jpg': 'Conventional paths',
        'folio-146-keyhole-beds.jpg': 'Keyhole beds',
    },
    'technique-156.xhtml': {
        'folio-157-bottle-and-canes.jpg': 'Bottles over canes',
        'folio-157-manufactured-frame.jpg': 'Manufactured frame systems',
        'folio-157-tennis-balls.jpg': 'Canes and tennis balls',
    },
    'technique-158.xhtml': {
        'folio-158-pea-support.jpg': 'Give peas plenty to catch',
        'tomato-cage.png': 'Outdoor tomatoes in cages',
    },
    'technique-161.xhtml': {'folio-161-slug-habitat.jpg': '1. Slugs and snails'},
    'technique-163.xhtml': {'folio-163-pots-growbags.jpg': '1. Pots and growbags'},
}

PHOTO_LINES = {
    'technique-145.xhtml': {'folio-145-starter-plot.jpg': 'Start with a patch'},
    'technique-160.xhtml': {'folio-160-watering.jpg': 'Aim at the soil.'},
    'technique-161.xhtml': {'folio-161-rabbit-fence.png': 'Rabbit fence: base detail'},
}

# These figures depict several stages or methods. Their short text labels
# apply to the whole comparison, rather than to its first picture alone.
COMPARISON_LABELS = {
    'technique-150.xhtml': ('digging-comparison.png', (
        'Digging', 'Turn soil and mix in compost.',
        'No-dig', 'Leave soil intact; compost on top.',
    )),
}

COMPOST_STAGES = (
    ('Filling', 'Add new material', 'here as it arrives.'),
    ('Rotting', 'Leave the full bin', 'to break down.'),
    ('Ready', 'Keep finished compost until needed.'),
)


def text(node):
    return ''.join(node.itertext()).strip()


def artwork(node):
    if node is not None and node.tag in (XHTML + 'p', XHTML + 'figure'):
        image = node.find(XHTML + 'img')
        if image is not None:
            return PurePosixPath(image.get('src')).name
    return None


def wrap(parent, nodes, role, counts):
    group = etree.Element(XHTML + 'div', {'class': role})
    parent.insert(parent.index(nodes[0]), group)
    group.extend(nodes)
    counts[role] += 1
    return group


def apply_flow(filename, content):
    root = etree.fromstring(content.encode())
    body = root.find(XHTML + 'body')
    counts = Counter()

    for asset, title in PHOTO_TOPICS.get(filename, {}).items():
        (picture,) = [node for node in body if artwork(node) == asset]
        heading = picture.getnext()
        assert heading.tag in HEADINGS and text(heading) == title, (filename, asset)
        heading.addnext(picture)
        counts['heading moved before illustration'] += 1

    for asset, opening in PHOTO_LINES.get(filename, {}).items():
        (picture,) = [node for node in body if artwork(node) == asset]
        line = picture.getnext()
        assert line.tag == XHTML + 'p' and text(line).startswith(opening), (filename, asset)
        wrap(body, [picture, line], 'illustration-with-label', counts)

    if labels := COMPARISON_LABELS.get(filename):
        asset, expected = labels
        (picture,) = [node for node in body if artwork(node) == asset]
        position = body.index(picture)
        parts = list(body)[position + 1:position + 1 + len(expected)]
        assert tuple(map(text, parts)) == expected, filename
        wrap(body, [picture, *parts], 'illustration-with-label', counts)

    if filename == 'technique-148.xhtml':
        (picture,) = [node for node in body if artwork(node) == 'folio-148-three-bins-numbered.jpg']
        expected = tuple(line for stage in COMPOST_STAGES for line in stage)
        position = body.index(picture)
        parts = list(body)[position + 1:position + 1 + len(expected)]
        assert tuple(map(text, parts)) == expected, filename
        figure = etree.Element(XHTML + 'figure', {'class': 'compost-bin-stages'})
        figure.append(picture[0])
        caption = etree.SubElement(figure, XHTML + 'figcaption')
        ordered = etree.SubElement(caption, XHTML + 'ol')
        for stage, *description in COMPOST_STAGES:
            item = etree.SubElement(ordered, XHTML + 'li')
            label = etree.SubElement(item, XHTML + 'strong')
            label.text = stage
            label.tail = ' — ' + ' '.join(description)
        body.replace(picture, figure)
        for part in parts:
            body.remove(part)
        counts['compost-bin-stages'] += 1

    if filename == 'guide-42.xhtml':
        (picture,) = [node for node in body if artwork(node) == 'folio-43-planting.png']
        line = picture.getprevious()
        assert line.tag == XHTML + 'p' and text(line) == 'Forcing winter chicons'
        wrap(body, [line, picture], 'illustration-with-label', counts)

    if filename == 'technique-147.xhtml':
        (first_example,) = body.xpath('./*[contains(@class,"illustrated-example")][1]')
        heading = first_example.getprevious()
        assert text(heading) == 'Borrowing from nature'
        assert artwork(first_example[0]) == 'folio-147-finger-paths.jpg'
        first_example.insert(0, heading)
        wrap(first_example, list(first_example)[:2], 'heading-and-figure', counts)
        first_example.set('class', 'illustrated-example beginning')

    if filename == 'technique-140.xhtml':
        (picture,) = [node for node in body if artwork(node) == 'folio-140-compost-loop.png']
        line = picture.getprevious()
        heading = line.getprevious()
        assert line.tag == XHTML + 'p' and text(line).startswith('Grow → Harvest')
        assert heading.tag == XHTML + 'h3' and text(heading) == 'Keep useful material in the garden'
        wrap(body, [heading, line, picture], 'heading-and-figure', counts)

    for node in list(body):
        if node.getparent() is not body or node.tag not in HEADINGS:
            continue
        following = node.getnext()
        if following is None:
            continue

        trouble_title = filename.startswith('troubles-') and node.tag == XHTML + 'h2'
        if trouble_title and following.get('class') == 'image diagnostic':
            previous = node.getprevious()
            group = wrap(body, [node, following], 'trouble-heading', counts)
            folio = node.get('id', '').partition('-')[0]
            # A standalone folio marker can land on its own page just before
            # the forced break. Keep the link on the opening it points to.
            if (previous is not None and previous.tag == XHTML + 'div'
                and previous.get('id') == folio and not len(previous) and not text(previous)):
                group.set('id', folio)
                body.remove(previous)
            continue

        # Hierarchy headings travel with a shared opening illustration.
        if artwork(following):
            unit = [node, following]
            previous = node.getprevious()
            while previous is not None and previous.tag in HEADINGS:
                unit.insert(0, previous)
                previous = previous.getprevious()
            group = wrap(body, unit, 'heading-and-figure', counts)
            if artwork(following) == 'folio-154-bury-turf.jpg':
                group.set('class', 'heading-and-figure tall-diagram')
            continue

        # An entry without artwork starts with the crop/status/symptom labels.
        if trouble_title and following.get('class') == 'label':
            unit = [node]
            while following is not None and following.get('class') == 'label':
                unit.append(following)
                following = following.getnext()
            if following is not None and following.tag == XHTML + 'p' and not following.get('class'):
                unit.append(following)
            wrap(body, unit, 'trouble-heading', counts)

    # Keep text headings together through their heading hierarchy, while
    # allowing the body copy and native tables to split at natural points.
    for node in list(body):
        if node.getparent() is not body or node.tag not in HEADINGS:
            continue
        unit = [node]
        following = node.getnext()
        while following is not None and following.tag in HEADINGS:
            unit.append(following)
            following = following.getnext()
        if len(unit) > 1:
            wrap(body, unit, 'heading-stack', counts)

    updated = etree.tostring(root, encoding='UTF-8', xml_declaration=True).decode() if counts else content
    return updated, dict(counts)
