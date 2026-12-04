"""Resolve approved standalone masters and compose Kindle sequences."""
from dataclasses import dataclass
from hashlib import file_digest
from io import BytesIO
from pathlib import Path
import json

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps
import pymupdf

ROOT = Path(__file__).resolve().parents[3]
PUBLICATION = ROOT / 'docs/publication'
TECHNIQUES = PUBLICATION / 'overnight-2026-11-19/techniques'
PHOTO_PROOF = TECHNIQUES / 'Vegetable-Guru-Growing-Techniques-Photographic-Proof.pdf'
PHOTO_PROOF_SHA = '39d7a01184891444b016db5e1f8d138bfe6a407e3375a2a4d4caa8529da22fa8'


def read(path):
    return json.loads(path.read_text())


def checksum(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def square_box(spec):
    left, top, side = spec
    return left, top, left + side, top + side


@dataclass(frozen=True)
class Master:
    path: Path
    crop: tuple = ()
    expected_sha: str = ''
    ranges: tuple = ()

    def load(self):
        digest = checksum(self.path)
        assert not self.expected_sha or digest == self.expected_sha, self.path
        with Image.open(self.path) as raw:
            artwork = ImageOps.exif_transpose(raw)
        if self.crop:
            x0, y0, x1, y1 = self.crop
            assert 0 <= x0 < x1 <= artwork.width and 0 <= y0 < y1 <= artwork.height, self
            artwork = artwork.crop(self.crop)
        if self.ranges:
            lut = [round(low * (255 - i) + high * i)
                   for low, high in zip(self.ranges[::2], self.ranges[1::2], strict=True)
                   for i in range(256)]
            artwork = artwork.convert('RGB').point(lut)
        return artwork

    def source(self):
        result = {'path': str(self.path.relative_to(ROOT)), 'sha256': checksum(self.path)}
        if self.crop:
            result['cropPixels'] = self.crop
        if self.ranges:
            result['approvedColourRanges'] = self.ranges
        return result


@dataclass(frozen=True)
class EmbeddedPhoto:
    page: int
    xref: int

    def load(self):
        with pymupdf.open(PHOTO_PROOF) as proof:
            assert self.xref in [item[0] for item in proof[self.page - 1].get_images()], self
            photo = proof.extract_image(self.xref)
        with Image.open(BytesIO(photo['image'])) as image:
            return image.convert('RGB')

    def source(self):
        return {'path': str(PHOTO_PROOF.relative_to(ROOT)), 'sha256': PHOTO_PROOF_SHA,
                'sourcePage': self.page, 'embeddedObject': self.xref}


def remove_print_paper(image):
    """Clear the known flat paper visible on each corner of a diagram strip."""
    source = image.convert('RGB')
    corners = [source.getpixel((x, y))
               for x in (0, source.width - 1) for y in (0, source.height - 1)]
    paper = max(corners, key=corners.count)
    assert paper == tuple(max(channel,190) for channel in paper) and corners.count(paper) >= 2, corners
    delta = ImageChops.difference(source, Image.new('RGB', source.size, paper)).split()
    mask = ImageChops.lighter(ImageChops.lighter(delta[0], delta[1]), delta[2])
    source.putalpha(mask.point(lambda value: 0 if value <= 7 else 255))
    return source.crop(source.getbbox())


def photo_sources():
    """The master files named in the approved 19–22 November Techniques proofs."""
    nutrient_dir = TECHNIQUES / 'page-149-square-review'
    nutrient_crop = read(nutrient_dir / 'ARTWORK.json')
    nutrient_photos = read(nutrient_dir / 'APPROVAL.json')['photos']
    approved_ph = read(TECHNIQUES / 'page-152-trowel-review/APPROVAL.json')['photos']
    approved_coverings = read(TECHNIQUES / 'page-164-cover-review/APPROVAL.json')['photos']
    paths = read(PUBLICATION / 'planning-your-plot-photo-trial/revision-03/trial.json')
    greenhouse = read(TECHNIQUES / 'page-170-171-greenhouse-review/APPROVAL.json')['photos']
    cane_edit = read(TECHNIQUES / 'page-170-171-greenhouse-review/cane-correction/ARTWORK.json')['output']
    starter = read(TECHNIQUES / 'page-153-whole-bed-review/no-dig-camera-redraw/APPROVAL.json')['photograph_illustration']
    watering = read(TECHNIQUES / 'page-168-watering-review/camera-redraw/APPROVAL.json')['photograph_illustration']

    sources = {}
    for name, frame, approved in zip(('beans', 'plant-waste', 'seaweed'),
                                    nutrient_crop, nutrient_photos, strict=True):
        assert frame['master'] == approved['master_path']
        crop = frame['square_crop_xy_side']
        sources[141, name] = Master(ROOT / frame['master'],
                                    () if crop == 'full-square' else square_box(crop),
                                    approved['master_sha256'], tuple(approved['rgb_decode_ranges']))
    for name, frame in zip(('soil-test', 'application'), approved_ph, strict=True):
        sources[144, name] = Master(ROOT / frame['master'], expected_sha=frame['sha256'])
    sources[145, 'starter-plot'] = Master(ROOT / starter['path'], expected_sha=starter['sha256'])
    for key, frame in zip(((146,'conventional-paths'),(146,'keyhole-beds'),
                           (147,'finger-paths'),(147,'leaf-pattern')), paths['four_page_images'], strict=True):
        sources[key] = Master(ROOT / frame['path'], expected_sha=frame['sha256'])
    for name, frame in zip(('open-netting', 'mesh', 'fleece'), approved_coverings, strict=True):
        sources[156, name] = Master(ROOT / frame['file'], expected_sha=frame['sha256'])
    sources[160, 'watering'] = Master(ROOT / watering['path'], expected_sha=watering['sha256'])
    sources[161, 'slug-habitat'] = Master(
        PUBLICATION / 'topic-pages/organic-pest-control/approved/assets/short-grass-230s.jpg',
        expected_sha='ad0cee61e148dcb75f1df76c883534de11acca0e54dc52512de5f45e9948995b')
    sources[163, 'pots-growbags'] = Master(ROOT / cane_edit['file'], expected_sha=cane_edit['sha256'])
    for key, frame in zip(((163, 'brick-beds'), (164, 'floor-level-bed')), greenhouse, strict=True):
        sources[key] = Master(ROOT / frame['file'], expected_sha=frame['sha256'])

    for key, directory, filename in [
        ((148, 'brick-and-wood'), 'compost-bins-photo-trial/revision-04', '02-building-the-brick-bin.jpg'),
        ((148, 'all-timber'), 'compost-bins-photo-trial/revision-04', '03-building-the-timber-bin.jpg'),
        ((148, 'three-bins'), 'compost-bins-photo-trial/revision-04', '01-three-bins-front-garden.png'),
        ((154, 'lift-turf'), 'lifting-and-using-turf-photo-trial/revision-01', '01-lift-beneath-the-root-mat.png'),
        ((154, 'stack-turf'), 'lifting-and-using-turf-photo-trial/revision-01', '02-stack-grass-side-down.png'),
        ((154, 'bury-turf'), 'lifting-and-using-turf-photo-trial/revision-01', '03-buried-turf-trench-face.png'),
        ((155, 'direct-sowing'), 'sowing-and-planting-photo-trial/revision-04', '01-direct-into-the-bed.png'),
        ((156, 'fruit-cage'), 'netting-photo-trial/permanent-fruit-cage-03', 'A-Permanent-Fruit-Cage.png'),
        ((157, 'bottle-and-canes'), 'netting-photo-trial/bottles-over-canes-01', 'Bottles-over-Canes.png'),
        ((157, 'tennis-balls'), 'netting-photo-trial/canes-and-tennis-balls-allotment-06', 'Canes-and-Tennis-Balls.png'),
        ((158, 'traditional-beans'), 'supports-photo-trial/bean-row-04', 'Traditional-bean-row.png'),
        ((158, 'wigwam'), 'supports-photo-trial/remaining-canes-02', 'artwork/02-bean-wigwam.jpg'),
        ((158, 'pea-support'), 'supports-photo-trial/remaining-canes-02', 'artwork/03-pea-net.jpg'),
        ((158, 'broad-bean-support'), 'supports-photo-trial/allotment-beans-and-bracing-03', 'artwork/04-broad-beans-on-the-allotment.jpg'),
        ((159, 'bracing'), 'supports-photo-trial/allotment-beans-and-bracing-03', 'artwork/09-braced-pea-frame.png'),
    ]:
        sources[key] = Master(PUBLICATION / directory / filename)
    sources[157, 'manufactured-frame'] = EmbeddedPhoto(20, 752)
    return sources


def sequence_sources():
    """Approved source artwork in reading order, retaining explanatory labels."""
    rotation = read(TECHNIQUES / 'page-150-crop-review/SQUARE-ARTWORK.json')['artwork']
    same_bed = read(TECHNIQUES / 'page-151-same-bed-review/camera-grounded-winter-review/APPROVAL.json')['photos']
    rotation = [
        Master(ROOT / item['master'], square_box(item['square_crop_xy_side_px'])
               if item.get('square_crop_xy_side_px') else (),
               item.get('master_sha256', item.get('sha256')))
        for item in [*rotation, *same_bed]
    ]

    def series(folder, *tiles):
        return [(Master(PUBLICATION / folder / file), heading, '') for file, heading in tiles]

    plant = ROOT / 'public/images/planting/tomato_outdoor'
    assert checksum(PHOTO_PROOF) == PHOTO_PROOF_SHA, PHOTO_PROOF
    return {
        'peas-cabbages-carrots': [(m, name, f'Year {i}') for i, (m, name) in enumerate(
            zip(rotation[:3], ('Peas', 'Cabbages', 'Carrots'), strict=True), 1)],
        'broad-beans-to-kale': [(rotation[3], 'Broad beans', 'Legumes'),
                               (rotation[4], 'Kale', 'Brassicas')],
        'outdoor-tomatoes-planting': [
            (Master(plant / 'grow-on-in-pot-v1.png'), 'Grow on and harden', ''),
            (Master(plant / 'plant-beside-support-v1.png'), 'Plant beside support', '')],
        'no-dig-sequence': series('no-dig-photo-trial/revision-09',
                                  ('01-cover-the-ground.png', '1. Cover the ground'),
                                  ('02-add-the-compost.png', '2. Add compost'),
                                  ('03-start-growing.png', '3. Start growing')),
        'double-digging': series('digging-photo-trial/revision-04',
                                 ('01-open-the-first-trench.png', '1. Open a trench'),
                                 ('02-loosen-underneath.png', '2. Loosen underneath'),
                                 ('03-move-along-the-bed.png', '3. Move along')),
        # The three steps immediately follow this undivided photographic pair in live text.
        'smothering': series('smothering-photo-trial/revision-06',
                             ('01-cut-back-and-cover.png', ''), ('02-lift-and-clear.png', '')),
        'raise-and-transplant': series('sowing-and-planting-photo-trial/revision-04',
                                       ('02-start-under-cover.png', '1. Start under cover'),
                                       ('03-plant-them-out.png', '2. Plant out')),
        'staking': series('supports-photo-trial/brassica-stakes-02/artwork',
                          ('05-drive-the-stake.jpg', '1. Drive the stake'),
                          ('06-tie-the-sprout.jpg', '2. Tie loosely')),
        'tomato-cage': [
            (Master(PUBLICATION/'supports-photo-trial/tomato-cages-02/artwork/07-form-the-cage.jpg'),
             '1. Form the cage', ''),
            (Master(PUBLICATION/'supports-photo-trial/tomato-cages-03/artwork/08-tomato-in-cage.jpg'),
             '2. Support the plant', '')],
        'compost-ready': [(EmbeddedPhoto(12, 492), 'Maturing heap', ''),
                          (EmbeddedPhoto(12, 493), 'Finished compost', '')],
        'digging-comparison': [(EmbeddedPhoto(13, 516), 'Digging', ''),
                               (EmbeddedPhoto(13, 517), 'No-dig', '')],
    }


FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'


def number_photo(picture, points):
    """Place caption key numbers at relative positions on a copy of an approved photo."""
    canvas = picture.convert('RGB')
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(FONT, round(canvas.width * 0.044))
    radius = round(canvas.width * 0.031)
    border = round(canvas.width * 0.0045)
    for number, (left, top) in enumerate(points, 1):
        x, y = round(canvas.width * left), round(canvas.height * top)
        draw.ellipse((x - radius, y - radius, x + radius, y + radius),
                     fill='#153f30', outline='white', width=border)
        label = str(number)
        left, top, right, bottom = draw.textbbox((0, 0), label, font=font)
        draw.text((x - (left + right) / 2, y - (top + bottom) / 2),
                  label, fill='white', font=font)
    return canvas


def compose_compost_bins(picture):
    """Place the Kindle caption keys on the three doors of the approved photo."""
    return number_photo(picture, ((left, 0.735) for left in (0.378, 0.568, 0.756)))


def compose(tiles, arrows=False):
    """Lay individually cropped masters on a transparent canvas without print paper."""
    cell_w = 600 if len(tiles) == 2 else 420
    max_height = 490 if len(tiles) == 2 else 395
    gap = 70 if arrows else 30
    scaled = []
    for picture, heading, subheading in tiles:
        picture = picture.convert('RGBA')
        picture = picture.crop(picture.getbbox())
        picture.thumbnail((cell_w, max_height), Image.Resampling.LANCZOS)
        scaled.append((picture, heading, subheading))
    cell_h = max(picture.height for picture, _, _ in scaled)
    label_area = 114 if any(detail for _, _, detail in scaled) else (
        65 if any(title for _, title, _ in scaled) else 0)
    canvas = Image.new('RGBA', (len(tiles) * cell_w + (len(tiles) - 1) * gap, cell_h + label_area))
    draw = ImageDraw.Draw(canvas)
    for i, (picture, heading, subheading) in enumerate(scaled):
        left = i * (cell_w + gap)
        centre = left + cell_w // 2
        canvas.alpha_composite(picture, (centre - picture.width // 2, (cell_h - picture.height)//2))
        if heading:
            size = 49 if len(tiles) == 2 else 46
            font = ImageFont.truetype(FONT, size)
            while draw.textlength(heading, font=font) > cell_w - 8:
                size -= 1
                font = ImageFont.truetype(FONT, size)
            # A thin white outline keeps labels legible on light and dark readers.
            draw.text((centre, cell_h + 12), heading, font=font, anchor='mt',
                      fill='#173e2c', stroke_width=1, stroke_fill='#ffffff')
        if subheading:
            draw.text((centre, cell_h + 71), subheading, font=ImageFont.truetype(FONT, 36),
                      anchor='mt', fill='#173e2c', stroke_width=1, stroke_fill='#ffffff')
        if arrows and i < len(tiles) - 1:
            x, y = left + cell_w + 8, cell_h // 2
            draw.polygon([(x,y-7), (x+30,y-7), (x+30,y-19), (x+54,y),
                          (x+30,y+19), (x+30,y+7), (x,y+7)], fill='#92370b')
    return canvas.crop(canvas.getbbox())
