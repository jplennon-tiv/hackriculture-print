"""Build the first local reflowable draft against the exact approved print sources."""
from __future__ import annotations

import calendar
from collections import defaultdict
from dataclasses import dataclass
from hashlib import file_digest
from html import escape
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from lxml import etree
from PIL import Image
import pymupdf
from artwork import Master, compose, compose_compost_bins, photo_sources, remove_print_paper, sequence_sources
from flow import apply_flow

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'output/kindle/full-draft-2026-12-02-compost-caption'
SAMPLE=ROOT/'output/kindle/sample-2026-12-01/epub-source/OEBPS'
DOCUMENT=ROOT/'docs/publication/interior-corrected-refresh-2026-11-30'
APPROVAL=DOCUMENT/'SET-APPROVAL.json'
EPUB_NAME='The-Vegetable-Guru-Kindle-Draft-Compost-Caption-Revision.epub'
ARTWORK=ROOT/'public/images/heroes/richer-a'
NS='http://www.w3.org/1999/xhtml'
SECTION_OPENERS={'guides.xhtml','troubles.xhtml','techniques.xhtml'}
LIGATURES=str.maketrans({'ﬁ':'fi','ﬂ':'fl','ﬃ':'ffi','ﬀ':'ff','ﬄ':'ffl','\u00ad':''})


def read(path):
    return json.loads(path.read_text())


def sha(path):
    with path.open('rb') as file:
        return file_digest(file,'sha256').hexdigest()


def clean(text):
    return ' '.join(text.translate(LIGATURES).split()).replace('12 in..', '12 in.')


def joined(parts):
    text=''
    for value in parts:
        value=clean(value)
        if value:
            text+=('' if not text or text.endswith(('-', '‑')) else ' ')+value
    return text


def slug(text):
    return re.sub(r'[^a-z0-9]+','-',text.lower()).strip('-')


def h(level,text,id=None):
    anchor=f' id="{id}"' if id else ''
    return f'<h{level}{anchor}>{escape(text)}</h{level}>'


def p(text,style=None):
    css=f' class="{style}"' if style else ''
    return f'<p{css}>{escape(text)}</p>' if text else ''


def link(target,text):
    return f'<a href="{target}">{escape(text)}</a>'


def listing(rows):
    rows=list(rows)
    return '<ul>'+''.join(f'<li>{item}</li>' for item in rows)+'</ul>' if rows else ''


def term(label,text):
    return f'<p><strong>{escape(label)}</strong> {escape(text)}</p>'


def table(headings, rows, *, kind='', widths=(), caption='', row_ids=()):
    """Render HTML cell fragments with native column and row headers."""
    assert rows and all(len(row)==len(headings) for row in rows), (headings,rows)
    assert not widths or len(widths)==len(headings)
    head=''.join(f'<th scope="col"'+(f' style="width: {widths[i]}%;"' if widths else '')+
                 f'>{escape(label)}</th>' for i,label in enumerate(headings))
    body=[]
    for i,(label,*cells) in enumerate(rows):
        id_attr=f' id="{row_ids[i]}"' if row_ids else ''
        values=''.join(cell if cell.startswith('<td ') else f'<td>{cell}</td>' for cell in cells)
        body.append(f'<tr{id_attr}><th scope="row">{label}</th>{values}</tr>')
    title=f'<caption>{escape(caption)}</caption>' if caption else ''
    return f'<table class="book-table {kind}">{title}<thead><tr>{head}</tr></thead><tbody>'+''.join(body)+'</tbody></table>'


def calendar_table(rows):
    legend=p('● Usual · ○ Less usual · – Outside the indicated months','calendar-key')
    panels=[]
    for first,last,period in ((0,6,'January to June'),(6,12,'July to December')):
        data=[]
        for label,months in rows:
            marks=[]
            season=' harvest' if 'harvest' in label.lower() else ''
            for month in months[first:last]:
                status,mark={1:('Usual','●'),2:('Less usual','○'),0:('Outside the indicated months','–')}[month]
                marks.append(f'<td class="month mark-{month}{season}" aria-label="{status}">{mark}</td>')
            data.append((escape(label),*marks))
        headings=('Task',*calendar.month_abbr[first+1:last+1])
        panels.append(table(headings,data,kind='months',widths=(28,12,12,12,12,12,12),caption=period))
    return legend+''.join(panels)


def image(name,alt='',size='figure'):
    return f'<p class="image {size}"><img src="images/{name}" alt="{escape(alt)}" /></p>'


def doc(title,content):
    return f'''<?xml version="1.0" encoding="utf-8"?>
<html xmlns="{NS}" xmlns:epub="http://www.idpf.org/2007/ops" lang="en-GB" xml:lang="en-GB">
<head><meta charset="utf-8"/><title>{escape(title)}</title><link rel="stylesheet" type="text/css" href="book.css"/></head>
<body>{content}</body></html>
'''


@dataclass(frozen=True)
class Line:
    id: int
    block: int
    text: str
    box: tuple
    size: float
    font: str
    spans: tuple

    @property
    def x(self): return self.box[0]

    @property
    def y(self): return self.box[1]

    @property
    def display(self): return 'Lilita' in self.font


class Folio:
    def __init__(self,page):
        self.page=page
        self.lines=[]
        self.used=set()
        flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES
        for index,block in enumerate(page.get_text('dict',flags=flags)['blocks']):
            for line in block.get('lines',[]):
                spans=tuple(span for span in line['spans'] if span['text'].strip())
                text=clean(''.join(span['text'] for span in line['spans']))
                if text and spans:
                    self.lines.append(Line(len(self.lines),index,text,tuple(line['bbox']),
                                           max(span['size'] for span in spans),spans[0]['font'],spans))

    def select(self,low=0,high=680,left=0,right=525,condition=lambda x:True):
        return [x for x in self.lines if low<=x.y<high and left<=x.x<right and condition(x)]

    def sorted(self,lines):
        return sorted(lines,key=lambda l:(round(l.y/3),l.x,l.id))

    def mark(self,lines):
        self.used.update(x.id for x in lines)
        return lines

    def plain(self,lines):
        return joined(x.text for x in self.mark(lines))

    def get(self,low,high,left=0,right=525):
        return self.plain(self.sorted(self.select(low,high,left,right)))

    def head(self,text):
        return next((x for x in self.lines if x.text==text and x.display),None)

    def leftovers(self,low,high):
        return [x.text for x in self.lines if low<=x.y<high and x.id not in self.used]


def paragraphs(folio,lines):
    """Recover paragraphs from native blocks, honouring true list and display starts."""
    result=[]
    group=[]
    last=None
    role=None

    def flush():
        nonlocal group
        if group:
            text=folio.plain(group)
            result.append(h(3,text) if role=='heading' else p(text))
            group=[]

    for line in lines:
        new_role='heading' if line.display and line.size>=10.3 else 'body'
        block_changed=last is not None and last.block!=line.block
        list_start=re.match(r'^(?:\d+[.·]\s|\d+\s*·\s)',line.text)
        line_break=last is not None and (line.y-last.y>16 or line.y<last.y-1 or abs(line.x-last.x)>35)
        # Print display type often has greater leading than the body threshold.
        # A second line in the same native block and at the same inset belongs
        # to the existing heading, even when its leading exceeds 16 points.
        continued_heading=(last is not None and role==new_role=='heading'
                           and not block_changed and not list_start
                           and last.font==line.font and abs(last.size-line.size)<.1
                           and abs(last.x-line.x)<1
                           and .9*last.size<=line.y-last.y<=1.3*last.size)
        if group and not continued_heading and (new_role!=role or line_break or block_changed or list_start):
            flush()
        group.append(line)
        role=new_role
        last=line
    flush()
    return ''.join(result)


def strip_copy_notes(text):
    return re.sub(r'(?:,?\s+pages?\s+\d+(?:[–-]\d+)?)\s*([.,]|$)',r'\1',text)


class Book:
    def __init__(self):
        receipt=read(APPROVAL)
        printed=receipt['files']
        self.approved_hashes={}
        for record in printed:
            for field in ('workingPath','approvedPath'):
                path=ROOT/record[field]
                assert sha(path)==record['sha256'],path
                self.approved_hashes[record[field]]=record['sha256']
        baseline=ROOT/next(r['approvedPath'] for r in printed if 'Browsing' not in r['approvedPath'])
        self.baseline=str(baseline.relative_to(ROOT))
        tomato_receipt=read(ROOT/'docs/publication/outdoor-tomato-variety-2026-12-01/APPROVAL.json')
        for field in ('pdf','frozenPdf'):
            path=ROOT/tomato_receipt[field]
            assert sha(path)==tomato_receipt['pdfSha256'],path
            self.approved_hashes[tomato_receipt[field]]=tomato_receipt['pdfSha256']
        self.pdf=pymupdf.open(baseline)
        self.tomato=pymupdf.open(ROOT/tomato_receipt['frozenPdf'])
        assert len(self.pdf)==170
        self.files={}
        self.flow={}
        self.assets={}
        self.artwork={}
        self.photos=photo_sources()
        self.sequences=sequence_sources()
        self.figures=[]
        self.unassigned=[]
        self.diagnostics=[]
        self.condition_links={}
        self.art_by_group=json.loads(subprocess.check_output(
            ["node",str(Path(__file__).with_name("trouble-artwork.mjs"))]))
        self.index={}
        toc=self.pdf.get_toc()
        self.guides=[(t,n) for _,t,n in toc if 8<=n<=94]
        self.troubles=[(t,n) for _,t,n in toc if 98<=n<=138]
        trouble_keys=('bean_and_pea','beetroot','brassica','carrot_and_parsnip','celery',
                      'cucurbit','florence_fennel','lettuce','onion_and_leek','oriental_leaves',
                      'potato','spinach','tomato','turnip_swede_radish')
        self.trouble_keys={n:f'{key}_troubles' for (_,n),key in zip(self.troubles,trouble_keys,strict=True)}
        self.techniques=[(t,n) for _,t,n in toc if 140<=n<=164]
        assert len(self.guides)==44 and len(self.troubles)==14
        self.names={n:t for _,t,n in toc}
        self.folio_keys={}
        self.link_routes={}
        self.reading=[]
        for _,n in self.guides:
            self.folio_keys[n]=self.folio_keys[n+1]=f'guide-{n}.xhtml'
        for i,(_,n) in enumerate(self.troubles):
            end=self.troubles[i+1][1] if i+1<len(self.troubles) else 139
            for f in range(n,end):
                self.folio_keys[f]=f'troubles-{n}.xhtml'
        for i,(_,n) in enumerate(self.techniques):
            end=self.techniques[i+1][1] if i+1<len(self.techniques) else 165
            for f in range(n,end):
                self.folio_keys[f]=f'technique-{n}.xhtml'
        self.folio_keys.update({1:'title.xhtml',2:'nav.xhtml',3:'nav.xhtml',5:'introduction.xhtml',
                                7:'guides.xhtml',97:'troubles.xhtml',139:'techniques.xhtml',165:'appendix.xhtml'})
        self.folio_keys.update({n:'index.xhtml' for n in range(166,170)})

    def add(self,file,title,content):
        assert file not in self.files
        self.files[file],self.flow[file]=apply_flow(file,doc(title,content))
        self.reading.append(file)

    def folio(self,n):
        return Folio(self.tomato[0] if n==92 else self.pdf[n-1])

    def dest(self,n):
        file=self.folio_keys[n]
        if n in range(166,170):
            return f'{file}#f{n}'
        return file if n in (1,2,3,5,7,97,139) else f'{file}#f{n}'

    def save_art(self,name,im,size,quality=88,*,sources,vector=False):
        original_size=im.size
        im.thumbnail((size,size),Image.Resampling.LANCZOS)
        transparent='A' in im.getbands() and im.getchannel('A').getextrema()[0]<255
        filename=name+('.png' if transparent else '.jpg')
        if filename in self.assets:
            return filename
        buffer=BytesIO()
        if transparent:
            if vector:
                im=im.quantize(colors=256,method=Image.Quantize.FASTOCTREE,
                               dither=Image.Dither.NONE)
            im.save(buffer,format='PNG',optimize=True)
        else:
            im.convert('RGB').save(buffer,format='JPEG',quality=quality,subsampling=0,optimize=True)
        self.assets[filename]=buffer.getvalue()
        self.artwork[filename]={
            'sources':sources,'inputPixels':original_size,'outputPixels':im.size,
            'transparent':transparent,'bytes':len(self.assets[filename]),
        }
        return filename

    def master_art(self,name,master,size,quality=88,*,vector=False):
        return self.save_art(name,master.load(),size,quality,sources=[master.source()],vector=vector)

    def image_xref(self,xref,document=None):
        document=self.pdf if document is None else document
        info=document.extract_image(xref)
        image=Image.open(BytesIO(info['image'])).convert('RGB')
        if info['smask']>0:
            mask=document.extract_image(info['smask'])
            alpha=Image.open(BytesIO(mask['image'])).convert('L')
            if alpha.size==image.size:
                image.putalpha(alpha)
                if image.getbbox(): image=image.crop(image.getbbox())
        return image

    def pdf_art(self,folio,**location):
        return {'path':self.baseline,'folio':folio,**location}

    def crop(self,n,suffix,box,alt,size=1400,role='figure'):
        page=self.folio(n).page if n==92 else self.pdf[n-1]
        area=pymupdf.Rect(box)&page.rect
        assert area.width>=25 and area.height>=20,(n,box)
        scale=min(8,size/max(area.width,area.height))
        pix=page.get_pixmap(matrix=pymupdf.Matrix(scale,scale),clip=area,alpha=False)
        artwork=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
        clear_paper=suffix in ('planting','compost-loop','rabbit-fence','greenhouse-footprint')
        if clear_paper:
            artwork=remove_print_paper(artwork)
        filename=self.save_art(f'folio-{n}-{suffix}',artwork,size,
                               sources=[self.pdf_art(n,renderBox=list(area),paperRemoved=clear_paper)],
                               vector=clear_paper)
        self.figures.append({'file':filename,'folio':n,'sourceBox':[round(x,1) for x in area], 'purpose':alt})
        return image(filename,alt,role)

    def sequence(self,name,alt,role='figure'):
        tiles=self.sequences[name]
        artwork=compose([(tile.load(),label,detail) for tile,label,detail in tiles],
                         arrows=name in ('peas-cabbages-carrots','broad-beans-to-kale','outdoor-tomatoes-planting'))
        filename=self.save_art(name,artwork,1500,sources=[tile.source() for tile,_,_ in tiles])
        self.figures.append({'file':filename,'purpose':alt})
        return image(filename,alt,role)

    def photo(self,n,name,box,alt,role='figure'):
        """Prefer the approved standalone exposure, retaining composed diagrams."""
        if name in self.sequences:
            return self.sequence(name,alt,role)
        if source:=self.photos.get((n,name)):
            if (n,name)==(148,'three-bins'):
                filename=self.save_art('folio-148-three-bins-numbered',compose_compost_bins(source.load()),
                                       1200,sources=[source.source()])
            else:
                filename=self.master_art(f'folio-{n}-{name}',source,1200)
            self.figures.append({'file':filename,'folio':n,'purpose':alt})
            return image(filename,alt,role)
        page=self.pdf[n-1]
        bg=next((i for i in page.get_image_info(xrefs=True)
                 if i['xref'] and i['bbox'][3]-i['bbox'][1]>600 and i['bbox'][2]-i['bbox'][0]>490),None)
        if not bg or name in {'compost-loop',
                              'rabbit-fence','greenhouse-footprint'}:
            return self.crop(n,name,box,alt,role=role)
        ix0,iy0,ix1,iy1=bg['bbox']
        original=self.image_xref(bg['xref'])
        w,h=original.size
        x0,y0,x1,y1=box
        cropped=original.crop((round((x0-ix0)*w/(ix1-ix0)),round((y0-iy0)*h/(iy1-iy0)),
                              round((x1-ix0)*w/(ix1-ix0)),round((y1-iy0)*h/(iy1-iy0))))
        filename=self.save_art(f'folio-{n}-{name}',cropped,1200,
                               sources=[self.pdf_art(n,embeddedObject=bg['xref'],sourceBox=box,
                                                     sourcePagePixels=original.size)])
        self.figures.append({'file':filename,'folio':n,'sourceBox':list(box),'purpose':alt})
        return image(filename,alt,role)

    def calendar_rows(self,f,top,bottom,*,example=False):
        rows=defaultdict(dict)
        for drawing in f.page.get_drawings():
            b=drawing['rect']
            fill=drawing['fill']
            if not fill or not (top<=b.y0<bottom and 5<b.height<9 and 7<b.width<25):
                continue
            if example and not (130<b.x0<310 and 12<b.width<14):
                continue
            if not example and not (7.95<b.height<8.45 and b.x0<260):
                continue
            colour=''.join(f'{round(channel*255):02x}' for channel in fill)
            if colour in ('d6ea9b','d7e8b1','ff781f','6b9069','ae7950','ffffff'):
                rows[round(b.y0,1)][round(b.x0,1)]=colour
        output=[]
        for y,points in sorted(rows.items()):
            if len(points)!=12:
                continue
            nearby=f.select(y-(4 if example else 2.5),y+3,left=55 if example else 0,right=min(points),
                            condition=lambda line:line.size<9 if example else line.size<8)
            label=f.plain(nearby).capitalize()
            if not label:
                continue
            colours=[points[x] for x in sorted(points)]
            values=tuple(1 if c in {'d6ea9b','d7e8b1','ff781f'} else 2 if c in {'6b9069','ae7950'} else 0
                         for c in colours)
            if any(values):
                output.append((label,values))
        return list(dict.fromkeys(output))

    def related(self,f,exclude=()):
        def label(n):
            if 98<=n<=138:
                owner=max(start for _,start in self.troubles if start<=n)
                return self.names[owner]+' troubles'
            if 140<=n<=164:
                owner=max(start for _,start in self.techniques if start<=n)
                return self.names[owner]
            return self.names.get(n,'Appendix' if n==165 else '')
        pages=list(dict.fromkeys(l.get('page',-1)+1 for l in f.page.get_links()))
        chosen=[link(self.dest(n),label(n)) for n in pages if n in self.folio_keys and n not in exclude and label(n)]
        return '<p class="related">See also · '+' · '.join(chosen)+'</p>' if chosen else ''

    def start(self):
        cover_path=ROOT/'docs/publication/cover-versions/version-1-1/layered-master/Layered-Master-Preview.png'
        cover=self.master_art('cover',Master(cover_path),1600,90)
        self.add('cover.xhtml','Cover',image(cover,'The Vegetable Guru by John Lennon, cream cover showing harvested vegetables.','cover'))
        intro=self.folio(1)
        legal=intro.get(611,645)
        self.add('title.xhtml','Title and copyright',h(1,'The Vegetable Guru')+
                 p('Your at-a-glance growing companion')+p('John Lennon')+p('Traditional measurements edition')+
                 p('Text © John Lennon.')+p(legal))
        self.add('nav.xhtml','Contents','')
        intro_source=ROOT/'docs/publication/artwork-proposals/2026-11-25-introduction-oval-layout-01/Introduction-Text.txt'
        folio=self.folio(5)
        body=h(1,'Introduction')
        body+=''.join(p(paragraph) for paragraph in intro_source.read_text().strip().split('\n\n'))
        for i in sorted(folio.page.get_image_info(xrefs=True),key=lambda i:i['bbox'][1]):
            xref=i['xref']
            lower=i['bbox'][1]>100
            caption='The author’s first food garden, 1991.' if lower else 'Still from the author’s YouTube channel 2026'
            body+=image(self.save_art('first-food-garden' if lower else 'from-the-author',
                                      self.image_xref(xref),1200,
                                      sources=[self.pdf_art(5,embeddedObject=xref)]),
                        'John Lennon’s first food garden.' if lower else 'John Lennon in the garden with a basket of tomatoes.','photo')+p(caption,'caption')
        self.add('introduction.xhtml','Introduction',body)

    def group_page(self,name,file,n,sections):
        body=h(1,name)
        backgrounds=ROOT/'docs/publication/artwork-proposals'
        openers={
            7:backgrounds/'2026-11-24-section-opener-layered-masters-01/guides-007/Background.png',
            97:backgrounds/'2026-11-24-section-opener-layered-masters-01/troubles-097/Background.png',
            139:backgrounds/'2026-11-24-growing-techniques-jeans-12/assets/Background-Old-Jeans.png',
        }
        body+=image(self.master_art(f'section-{n}',Master(openers[n]),1250),'','opener')
        body+=listing(link(self.dest(f),title) for title,f in sections)
        self.add(file,name,body)

    def guide_front(self,f,title,n):
        label=next(x.text for x in f.select(10,27,condition=lambda x:not x.display and 9.1<x.size<10.3))
        if label=='PERENNIALS & MUSHROOMS':
            label='PERENNIAL CROPS'
        heading={name:f.head(name) for name in ['Quick facts','Growing calendar','Core needs','Recommended varieties','Key risks']}
        q,c,core,var,risk=heading.values()
        intro=f.plain(f.sorted(f.select(82,q.y,condition=lambda x:not x.text.startswith('Rotation groups:'))))
        result=h(1,title,f'f{n}')+p(label,'label')+p(intro)
        if n==68:
            note=next(x.text for x in f.lines if x.text.startswith('Rotation groups:'))
            result+=f'<p>{escape(note.removesuffix("See Appendix."))}See {link(self.dest(165),"Appendix")}.</p>'
        result+='<p class="related">'+' · '.join(link('#'+target,caption) for target,caption in
          [('quick-facts','Quick facts'),('calendar','Growing calendar'),('planting','Sowing & planting'),('pests','Pests & diseases')])+'</p>'
        name=slug(title).replace('-','_')
        if title in ('Courgettes and Marrows','Squashes and Pumpkins','Onions and Shallots','Tomato, Greenhouse'):
            name={'Courgettes and Marrows':'marrow_courgette','Squashes and Pumpkins':'squash_pumpkin',
                  'Onions and Shallots':'onion-shallot','Tomato, Greenhouse':'tomato-greenhouse'}[title]
        master=Master(ARTWORK/f'{name}.png')
        hero=master.load().convert('RGBA')
        hero=hero.crop(hero.getbbox())
        result+=image(self.save_art(f'crop-{n}',hero,760,sources=[master.source()],vector=True),
                       f'Illustration of {title.lower()}.','hero')
        result+=h(2,'Quick facts','quick-facts')
        difficulty=f.select(10,82,left=345,condition=lambda x:x.text!='DIFFICULTY' and (x.display and 10<x.size<16 or re.fullmatch(r'[1-5]/5',x.text)))
        season=f.select(34,85,condition=lambda x:not x.display and x.size>=8 and
                        re.fullmatch(r'(?:Spring|Summer|Autumn|Winter)(?: / (?:Spring|Summer|Autumn|Winter))*',x.text,re.I) is not None)
        items=[]
        if difficulty: items.append(('Difficulty',f.plain(f.sorted(difficulty))))
        if season: items.append(('Harvest seasons',f.plain(f.sorted(season))))

        # The normal quick-fact box has one native block per fact. Keep each fact
        # intact when it wraps and remove the separate low/high score legend.
        qlines=f.select(q.y+1,min(c.y,core.y)-0.5,condition=lambda x: '1 = low' not in x.text)
        facts=defaultdict(list)
        for x in qlines: facts[x.block].append(x)
        for lines in sorted(facts.values(),key=lambda lines:(round(lines[0].y/11),lines[0].x)):
            first,*remaining=lines
            label=clean(first.spans[0]['text'])
            value=joined([*(span['text'] for span in first.spans[1:]),*(line.text for line in remaining)])
            f.mark(lines)
            items.append((label,value))
        result+=table(('Growing fact','Details'),[tuple(map(escape,row)) for row in items],widths=(39,61))
        result+=h(2,'Growing calendar','calendar')
        cal=self.calendar_rows(f,c.y, (var or risk).y)
        assert cal,(n,'No native month rows decoded')
        result+=calendar_table(cal)
        if n==60:
            result+=p(next(x.text for x in f.lines if x.text.startswith('Early: sow indoors late winter')) )
        result+=h(2,'Core needs')+p('1 = low · 5 = high','label')
        ratings=[]
        for word in ['Sun','Water','Nutrition']:
            text=next((line for line in f.lines if line.text==word and line.y>core.y),None)
            if text:
                score=next((line for line in f.lines if abs(line.y-text.y)<2 and re.fullmatch(r'[1-5]/5',line.text)),None)
                if score: ratings.append((word,escape(f.plain([score]))))
        if ratings:
            result+=table(('Need','Rating'),ratings,widths=(52,48))
        section=var or next((x for x in f.lines if x.display and core.y+40<x.y<risk.y-1 and x.size>14.5),None)
        if section:
            result+=h(2,section.text)
            lines=f.select(section.y+2,risk.y-1)
            if var:
                result+=self.varieties(f,lines)
            else:
                result+=paragraphs(f,lines)
        if risk:
            result+=h(2,'Key risks')
            lines=f.select(risk.y+1,645)
            heads=[x for x in lines if x.display and x.size>=9]
            for top in sorted({round(x.x) for x in heads}):
                title_lines=f.sorted([x for x in heads if abs(x.x-top)<3])
                index=sorted({round(x.x) for x in heads}).index(top)
                borders=sorted({round(x.x) for x in heads})
                right=borders[index+1]-28 if index+1<len(borders) else 525
                group=[x for x in lines if not x.display and top-30<=x.x<right]
                if title_lines:
                    result+=h(3,f.plain(title_lines))+p(f.plain(f.sorted(group)))
        return result,len(cal)

    def varieties(self,f,lines):
        headings=[x for x in lines if x.display and 10<x.size<15]
        striped=sorted({round(x.x) for x in headings})
        columns=[]
        for left in striped:
            if not columns or left-columns[-1]>24: columns.append(left)
        cards=[]
        for j,left in enumerate(columns):
            right=columns[j+1]-4 if j+1<len(columns) else 525
            near=f.sorted([x for x in lines if left-5<=x.x<right])
            heads=[]
            for x in near:
                if x in headings:
                    if heads and x.y-heads[-1][-1].y<16 and abs(x.x-heads[-1][-1].x)<6:
                        heads[-1].append(x)
                    else:
                        heads.append([x])
            for pos,titles in enumerate(heads):
                title_y=titles[0].y
                next_y=heads[pos+1][0].y if pos+1<len(heads) else 680
                prior=[x for x in near if title_y-14<=x.y<title_y-1 and not x.display and x.size<7.8]
                content=[x for x in near if titles[-1].y+2<x.y<next_y-1 and not x.display
                         and not (x.size<7.8 and next_y-14<x.y<next_y)]
                cards.append((title_y,left,h(3,f.plain(titles))+p(f.plain(prior),'label')+p(f.plain(content))))
        return ''.join(part for _,_,part in sorted(cards,key=lambda card:(round(card[0]/9),card[1])))

    def crop_planting(self,f,n,head,upper,left,right):
        lower=head.y+2
        content=f.select(lower,upper,left,right)
        found=[i for i in f.page.get_image_info(xrefs=True)
               if i['xref'] and lower <= i['bbox'][1] and i['bbox'][3]<upper
               and head.x-15<=i['bbox'][0]<right and i['bbox'][2]<=right+8 and i['bbox'][3]-i['bbox'][1]>=18]
        alt=''
        art=''
        if found:
            last=max(i['bbox'][3] for i in found)
            labels=f.sorted([l for l in content if l.y>=min(i['bbox'][1] for i in found) and l.y<last+19 and l.size<8.1])
            alt=joined(x.text for x in labels)
            if n==93:
                art=self.sequence('outdoor-tomatoes-planting',
                    'Grow on and harden the tomato seedling, then plant it beside a support.')
            else:
                low=min(i['bbox'][1] for i in found)
                left=min(i['bbox'][0] for i in found)
                end=max(i['bbox'][2] for i in found)
                # Combine only the native strip within the planting panel, with
                # captions aligned to the original instructional drawings.
                box=(min([left]+[x.x for x in labels])-1,low-1,
                     max([end]+[x.box[2] for x in labels])+1,
                     max([last]+[x.box[3] for x in labels])+1)
                art=self.crop(n,'planting',box, alt or 'Planting illustrations for this crop.')
            f.mark(labels)
            content=[x for x in content if x not in labels]
            # In Chicory the forcing title must precede its diagram.
            if n==43:
                before=[x for x in content if x.y<low]
                return paragraphs(f,f.sorted(before))+art+paragraphs(f,f.sorted([x for x in content if x not in before]))
        return art+paragraphs(f,f.sorted(content))

    def guide_back(self,f,title,n):
        names=['Soil & preparation','Sowing & planting','Starting a mushroom kit',
               'Looking after the crop','Harvesting & storage','Pests & diseases','Final tips']
        heads={name:line for name in names if (line:=f.head(name))}
        pest=heads.get('Pests & diseases')
        tips=heads.get('Final tips')
        lower=min(x.y for x in heads.values())
        result=f'<div id="f{n}"></div>'+paragraphs(f,f.select(76,lower))
        f.mark(heads.values())
        major=[line for name,line in heads.items() if name not in ('Pests & diseases','Final tips')]
        divide=min(line.x for line in major if line.x>180)-3
        for name in names[:5]:
            head=heads.get(name)
            if not head: continue
            left_col=head.x<divide
            right=divide if left_col else 525
            left=0 if left_col else divide
            end=min([x.y-.6 for x in major if (x.x<divide)==left_col and x.y>head.y+2]+[(pest or tips).y-1])
            result+=h(2,head.text,'planting' if name in ('Sowing & planting','Starting a mushroom kit') else None)
            if name in ('Sowing & planting','Starting a mushroom kit'):
                result+=self.crop_planting(f,n,head,end,left,right)
            else:
                section=f.select(head.y+1,end,left,right,condition=lambda x:x.id not in f.used)
                if n==15 and name=='Soil & preparation':
                    section+=f.select(head.y+1,heads['Looking after the crop'].y-1,divide,525)
                result+=paragraphs(f,f.sorted(section))
        if pest:
            result+=h(2,pest.text,'pests')+self.pest_table(f,pest,tips)
        else:
            result+=h(2,'Pests & diseases','pests')
        if tips:
            result+=h(2,tips.text)
            tip_lines=f.select(tips.y-32,644,condition=lambda x:not x.display and x.x>138 and x.id not in f.used)
            groups=defaultdict(list)
            for x in tip_lines: groups[(x.block, x.x>315)].append(x)
            result+=listing(escape(f.plain(lines)) for lines in sorted(groups.values(),key=lambda a:(round(a[0].y/10),a[0].x)))
        result+=self.related(f)
        unused=f.leftovers(77,642)
        if unused:self.unassigned.append({'folio':n,'unassigned':unused})
        return result

    @staticmethod
    def pest_table(f,pest,tips,*,bottom=None):
        head=f.select(pest.y+9,pest.y+42,condition=lambda x:x.text in
                      ('Problem','What to look for','What to do','Problem · what to look for'))
        head=f.sorted(head)
        if not head:
            return paragraphs(f,f.sorted(f.select(pest.y+2,tips.y-13 if tips else 643)))
        f.mark(head)
        left=head[0].x
        right=head[-1].x
        mid=head[1].x if len(head)>=3 else None
        low=max(x.y for x in head)+3
        # Each first cell starts at the same x. A wrapped cell uses the
        # within-cell leading (about 10 pt), rather than the row pitch.
        if bottom is None:
            bottom=tips.y-(25 if f.page.number==78 else 5) if tips else 642
        all_rows=f.select(low,bottom,condition=lambda x:not x.display and abs(x.size-8.2)<.55)
        milestones=[]
        last=None
        for x in sorted([x for x in all_rows if abs(x.x-left)<3],key=lambda l:l.y):
            if last is None or x.y-last.y>11:
                milestones.append(x.y)
            last=x
        out=[]
        for j,y in enumerate(milestones):
            end=milestones[j+1]-1 if j+1<len(milestones) else y+31
            values=f.sorted([x for x in all_rows if y-2<=x.y<end and x.id not in f.used])
            first=f.plain([x for x in values if x.x<(mid or right)-5])
            symptom=f.plain([x for x in values if mid and mid-5<=x.x<right-5])
            fix=f.plain([x for x in values if x.x>=right-5])
            if first:
                out.append((first,symptom,fix) if mid else (first,fix))
        return table(tuple(x.text for x in head),[tuple(map(escape,row)) for row in out],
                     kind='pest-grid',widths=(24,32,44) if mid else (49,51))

    def make_guides(self):
        self.group_page('Vegetable Guides','guides.xhtml',7,self.guides)
        for title,n in self.guides:
            f=self.folio(n)
            front,cal=self.guide_front(f,title,n)
            back=self.guide_back(self.folio(n+1),title,n+1)
            self.add(self.folio_keys[n],title,front+back)
            self.diagnostics.append({'folio':n,'guide':title,'calendarRows':cal})

    def entries_for(self,f,n,group):
        columns=defaultdict(list)
        heads=f.select(65,642,condition=lambda x:x.display and 13.5<=x.size<=17.5)
        for x in heads:
            columns[x.x>=246].append(x)
        captions=[]
        for col in sorted(columns):
            heads=f.sorted(columns[col])
            singles=[]
            for x in heads:
                if singles and x.y-singles[-1][-1].y<17 and abs(x.x-singles[-1][-1].x)<10:
                    singles[-1].append(x)
                else: singles.append([x])
            for i,header in enumerate(singles):
                low=header[0].y-15
                high=singles[i+1][0].y-17 if i+1<len(singles) else 647
                rows=f.sorted(f.select(low,high,246 if col else 0,525 if col else 246))
                title=f.plain(header)
                markers=[(x,re.match(r'^(IDENTIFICATION|FIX|PREVENTION)\b',x.text)) for x in rows]
                markers=[(x,m[1]) for x,m in markers if m]
                baseline=lambda x:x.spans[0]['origin'][1]
                codes=[]
                for k,(startline,code) in enumerate(markers):
                    first=baseline(startline)-.8
                    last=baseline(markers[k+1][0])-.8 if k+1<len(markers) else 680
                    data=[x for x in rows if x not in header and x not in [v[0] for v in markers]
                          and first<=baseline(x)<last]
                    data=sorted(data,key=lambda x:(round(baseline(x),1),x.x))
                    codes.append((code,[startline,*data]))
                meta=f.sorted(f.select(header[0].y-29,header[0].y-1,246 if col else 0,525 if col else 246,
                             condition=lambda x:not x.display and x.size<8.5 and x.text.isupper()
                             and not x.text.startswith(('FIX','PREVENTION','IDENTIFICATION'))))
                badge=f.select(header[0].y-37,header[0].y-3,246 if col else 0,525 if col else 246,
                               condition=lambda x:x.text in ('Common Pest','Common Disease','Common Problem'))
                descriptor=[x for x in rows if header[-1].y+1<x.y and not x.display and
                            x.size<8.1 and (not markers or baseline(x)<baseline(markers[0][0])-.8)]
                if not codes:
                    self.unassigned.append({'folio':n,'condition':title,'problem':'No advice labels'})
                local_id=f'f{n}-{slug(title)}'
                symptom=f.plain(descriptor)
                illustration=self.trouble_image(f,n,group,title,local_id,symptom)
                place=(h(2,title,local_id)+illustration+
                       p(f.plain(meta),'label')+p(f.plain(badge),'label')+p(symptom))
                values=[]
                for code,items in codes:
                    text=f.plain(items)
                    values.append((code,text.removeprefix(code).lstrip()))
                for code,advice in values:
                    place+=h(3,code.title())+p(advice)
                self.link_routes[(n,slug(title))]=local_id
                self.diagnostics.append({'folio':n,'condition':title,'advice':len(values),
                                         'illustration':bool(illustration)})
                captions.append((title,place))
        return captions

    def trouble_image(self,f,n,group,title,anchor,descriptor):
        def artwork_identity(name):
            return re.sub(r'[^a-z0-9]','',name.lower())
        matches=[a for a in self.art_by_group[group]
                 if artwork_identity(a['title'])==artwork_identity(title)]
        if len(matches)!=1:
            self.unassigned.append({'folio':n,'condition':title,'artworkMatches':len(matches)})
            return ''
        asset=matches[0]
        self.condition_links[(n,asset['key'])]=anchor
        if not asset['src']:
            self.unassigned.append({'folio':n,'condition':title,'problem':'No illustration in source record'})
            return ''
        path=ROOT/'public'/asset['src'].lstrip('/')
        assert path.is_file(),(n,title,path)
        assert not asset['sha256'] or sha(path)==asset['sha256'],(n,title,path)
        im=Image.open(path).convert('RGBA')
        if im.getbbox(): im=im.crop(im.getbbox())
        filename=self.save_art(f'folio-{n}-{slug(title)}',im,760,
                               sources=[Master(path,expected_sha=asset['sha256']).source()],vector=True)
        description=descriptor or asset.get('description')
        alt=f'{title}: {description}.' if isinstance(description,str) and description else f'Diagnostic illustration for {title}.'
        self.figures.append({'file':filename,'folio':n,'purpose':'Diagnostic illustration for '+title,
                             'source':str(path.relative_to(ROOT)),'sourceSha256':sha(path)})
        return image(filename,alt,'diagnostic')

    def make_troubles(self):
        self.group_page('Vegetable Troubles','troubles.xhtml',97,self.troubles)
        for i,(title,first) in enumerate(self.troubles):
            end=self.troubles[i+1][1] if i+1<len(self.troubles) else 139
            f=self.folio(first)
            intro=f.plain(f.select(48,100,condition=lambda x:not x.display and 8.5<=x.size<=10.5))
            guide=h(1,title+' troubles',f'f{first}')+p(intro)
            pages=[]
            for n in range(first,end):
                f=self.folio(n)
                pairs=self.entries_for(f,n,self.trouble_keys[first])
                if n!=first: guide+=f'<div id="f{n}"></div>'
                pages.extend(pairs)
                guide+=''.join(body for _,body in pairs)
            self.add(self.folio_keys[first],title+' troubles',guide)

    def rotation(self):
        root=etree.parse(str(SAMPLE/'rotation.xhtml'))
        section=root.find(f'{{{NS}}}body')
        # Pull the tested live tables, notes and two figures, omitting sample
        # navigation and retaining anchors compatible with the full-book index.
        parts=[]
        skip_year_list=False
        for n in section:
            if re.fullmatch(r'year-[1-4]',n.get('id','')):
                if n.get('id')=='year-1':
                    parts.append(self.rotation_grid())
                skip_year_list=True
                continue
            if skip_year_list and n.tag==f'{{{NS}}}ul':
                skip_year_list=False
                continue
            cls=n.get('class','')
            if cls=='links' and 'Outdoor tomatoes' in ''.join(n.itertext()):
                continue
            if cls=='links':
                links=[]
                for a in n:
                    source=a.get('href')
                    if source and source.startswith('rotation.xhtml#'):
                        links.append(link('#'+source.split('#',1)[1],a.text))
                parts.append('<p class="related">'+' · '.join(links)+'</p>')
                continue
            if n.tag==f'{{{NS}}}table':
                n.set('class','book-table families')
            if n.tag==f'{{{NS}}}p' and n.text and 'Year 5 repeats Year 1.' in n.text:
                n.text=n.text.replace('Year 5 repeats Year 1.',
                                      'Read across for one year, down for one bed. Year 5 repeats Year 1.')
            s=etree.tostring(n,encoding='unicode')
            if n.tag.endswith('}h1'):
                n.set('id','f142')
                s=etree.tostring(n,encoding='unicode')
            if 'One bed, two complementary crops' in ''.join(n.itertext()) and n.tag.endswith('}h2'):
                parts.append('<div id="f143"></div>')
                n.set('id','two-crops')
                s=etree.tostring(n,encoding='unicode')
            if n.tag.endswith('}p') and ''.join(n.itertext()).startswith('After early broad beans,'):
                s=p(n.text)+f'<p class="related">See {link(self.dest(56),"Kale")}.</p>'
            for img in n.findall(f'.//{{{NS}}}img'):
                new=self.sequence(Path(img.get('src')).stem,img.get('alt'))
                match=re.search(r'src="([^"]+)"',new)
                img.set('src',match[1])
                s=etree.tostring(n,encoding='unicode')
            parts.append(s)
        content=''.join(parts)
        for wording in ['Main vegetable families','Perennial Crops',
                        'The table shows one practical way to fit the six rotating groups into the four traditional blocks.']:
            assert wording in content
        self.add('technique-142.xhtml','Rotation & planning',content)

    def rotation_grid(self):
        f=self.folio(143)
        rows=self.print_cells(f,[(293,309),(310,327),(327,344),(344,361)],
                              [53,98,201,305,410,500])
        colours={'Peas & beans':'peas','Brassicas':'brassicas','Potatoes':'potatoes',
                 'Onions & roots':'roots'}
        assert all(set(row[1:])==set(colours) for row in rows),rows
        marked=[(year,*(f'<td class="rotation-{colours[value]}">{escape(value)}</td>' for value in values))
                for year,*values in rows]
        return table(('Year','Bed A','Bed B','Bed C','Bed D'),marked,
                     kind='rotation-grid',widths=(14,21.5,21.5,21.5,21.5),
                     row_ids=tuple(f'year-{row[0]}' for row in marked))

    @staticmethod
    def print_cells(f,specs,xs):
        """Read the approved print cells by row and column boundaries."""
        rows=[tuple(f.get(low,high,left,right) for left,right in zip(xs,xs[1:]))
              for low,high in specs]
        assert all(all(row) for row in rows),rows
        return rows

    def caption_technique_photos(self,n,body,specs):
        fragment=etree.fromstring(f'<div>{body}</div>')
        for _,name,*photo in specs:
            caption=technique_captions[n][name]
            matches=[]
            nodes=list(fragment)
            for start,node in enumerate(nodes):
                if node.tag!='p' or not node.text or not caption.text.startswith(clean(node.text)):
                    continue
                parts=[]
                for part in nodes[start:]:
                    if part.tag!='p' or not part.text:
                        break
                    parts.append(part)
                    text=joined(''.join(p.itertext()) for p in parts)
                    if text==caption.text:
                        matches.append(parts)
                        break
                    if not caption.text.startswith(text):
                        break
            assert len(matches)==1,(n,name,caption.text)
            parts=matches[0]
            figure=etree.Element('figure',{'class':'captioned-photo'})
            image_wrapper=etree.fromstring(self.photo(n,name,*photo))
            figure.append(image_wrapper[0])
            etree.SubElement(figure,'figcaption').text=caption.text
            if caption.explanation:
                (explanation,)=[p for p in fragment.findall('p')
                                if ''.join(p.itertext()).startswith(caption.explanation)]
                example=etree.Element('div',{'class':'illustrated-example'})
                fragment.replace(explanation,example)
                example.extend((figure,explanation))
            elif caption.heading:
                (heading,)=[h for h in fragment.findall('h3') if ''.join(h.itertext())==caption.heading]
                fragment.insert(fragment.index(heading)+1,figure)
            else:
                fragment.replace(parts.pop(0),figure)
            for part in parts:
                fragment.remove(part)
        return ''.join(etree.tostring(child,encoding='unicode') for child in fragment)

    def technique(self,n,title):
        f=self.folio(n)
        content=h(1,technique_headings.get(n,title),f'f{n}')
        title_lines=f.select(22,119,condition=lambda x:x.display and x.size>20)
        stop=max([x.y+6 for x in title_lines]+[61])
        f.mark(title_lines)
        f.mark(f.select(20,49,condition=lambda x:x.text.startswith('GROWING TECHNIQUES')))
        # Area-specific handling for tables and a few narratives where the
        # accepted PDF's native paint order interleaves independent columns.
        if n==141:
            content+=paragraphs(f,f.select(stop,130,condition=lambda x:x.id not in f.used))
            f.mark(f.select(130,150))
            rows=self.print_cells(f,[(147,188),(188,251),(251,333),(333,378)],[49,127,270,507])
            nutrients=[]
            for name,*values in rows:
                symbol,_,label=name.partition(' ')
                title=f'<span class="nutrient-code">{symbol}</span><br />{escape(label)}' if label else escape(name)
                nutrients.append((title,*map(escape,values)))
            content+=table(('Nutrient','What it does','Capture, store and use it'),nutrients,
                           kind='nutrient-grid',widths=(26,28,46))
            stop=378
        if n==150:
            intro=f.select(stop,142,condition=lambda x:x.id not in f.used)
            content+=paragraphs(f,intro)
            figure=next(iter(technique_art[n]))
            content+=self.photo(n,*figure[1:])
            for low,high,left,right in [(245,283,20,250),(245,283,250,510)]:
                content+=paragraphs(f,f.select(low,high,left,right))
            content+=h(2,'What are the trade-offs?')
            f.mark(f.select(284,341))
            rows=self.print_cells(f,[(341,386),(386,418),(418,450),(450,482),(482,515),(515,550)],
                                  [22,78,180,280,382,508])
            comparison=[(escape(topic),term('Pro.',dig_pro)+term('Con.',dig_con),
                         term('Pro.',no_dig_pro)+term('Con.',no_dig_con))
                        for topic,dig_pro,dig_con,no_dig_pro,no_dig_con in rows]
            content+=table(('Topic','Digging','No-dig'),comparison,
                           kind='trade-offs',widths=(19,40,41))
            stop=551
        remaining=[x for x in f.lines if stop<=x.y<645 and x.id not in f.used]
        if n==140:
            # The process language remains live with the arrows in the figure.
            f.mark(x for x in remaining if 178<=x.y<210)
            remaining=[x for x in remaining if x.id not in f.used]
        if n==148:
            # The late-painted stage labels follow the photograph and precede
            # the two main advice columns.
            stage=[x for x in remaining if 287<=x.y<329]
            others=[x for x in remaining if x not in stage]
            stage=sorted(stage,key=lambda x:(int(x.x//90),x.y,x.x))
            remain_before=[x for x in others if x.y<135]
            remaining=remain_before+stage+[x for x in others if x not in remain_before]
        if n in (151,152,153,155):
            # Omit stand-alone visual panel numbers when their native headings
            # will immediately follow the same ordered figure.
            f.mark([x for x in remaining if x.size<8.6 and re.fullmatch('[1-5]',x.text)])
            remaining=[x for x in remaining if x.id not in f.used]
        if n in (154,161,162):
            # Fine technical labels inside the crops are repeated below as
            # searchable text. Read them in local visual order.
            pass
        # Append native paragraphs by block, inserting artwork into its
        # associated caption or heading, leaving independent methods separate.
        specs=technique_art.get(n,[]) if n!=150 else []
        captions=technique_captions.get(n,{})
        captioned=[spec for spec in specs if spec[1] in captions]
        assert len(captioned)==len(captions),n
        blocks=[]
        for x in remaining:
            if blocks and blocks[-1][0].block==x.block:
                blocks[-1].append(x)
            else:
                blocks.append([x])
        pending=[spec for spec in specs if spec[1] not in captions]
        body=''
        for b in blocks:
            text=joined(x.text for x in b)
            for spec in list(pending):
                prefix,*photo=spec
                if prefix and prefix.startswith('BEFORE ') and re.search(prefix[7:],text,re.I):
                    body+=self.photo(n,*photo)
                    pending.remove(spec)
            body+=paragraphs(f,b)
            if n==140 and 'Keep useful material in the garden' in text:
                body+=p('Grow → Harvest → Compost → Return to soil.')
            for spec in list(pending):
                prefix,*photo=spec
                if prefix and not prefix.startswith('BEFORE ') and re.search(prefix,text,re.I):
                    body+=self.photo(n,*photo)
                    pending.remove(spec)
        for _,*photo in pending:
            body+=self.photo(n,*photo)
        if captioned:
            body=self.caption_technique_photos(n,body,captioned)
        if n==141:
            body=re.sub(r'<p>142–143</p>','',body)
            body,nrefs=re.subn(r'— see pages(?:\s*142–143)?(?:</p><p>|\s*)\.',
                               f'— see {link(self.dest(142),"Rotation & planning")}.',body)
            assert nrefs==1,body
        return content+body+self.related(f,exclude=(n,))

    def make_techniques(self):
        self.group_page('Growing Techniques','techniques.xhtml',139,self.techniques)
        for i,(title,n) in enumerate(self.techniques):
            if n==142:
                self.rotation()
                continue
            end=self.techniques[i+1][1] if i+1<len(self.techniques) else 165
            content=self.technique(n,title)
            for number in range(n+1,end):
                content+=self.technique(number,technique_titles[number])
            self.add(self.folio_keys[n],title,content)

    def appendix(self):
        f=self.folio(165)
        body=h(1,'Reading the vegetable guides','f165')+h(2,'Reading the calendar')
        body+=h(3,'Runner beans · example')
        months=self.calendar_rows(f,168,220,example=True)
        assert len(months)==4,months
        body+=calendar_table(months)
        body+=p(f.get(185,236,330,500))
        body+=p(f.get(235,290))
        body+=h(2,'Vegetable groups')
        text=f.get(315,352).split('See Organic growing')[0].strip()
        body+=p(text)+f'<p>See {link(self.dest(142),"Rotation & planning")}.</p>'
        groups=[]
        for y in (362,396,430,464,498,532,566):
            segment=f.select(y-1,y+31)
            label=f.plain([x for x in segment if x.x<187]).replace('Perennials & Mushrooms','Perennial Crops')
            content=f.plain([x for x in segment if x.x>=187])
            groups.append((escape(label),escape(content)))
        body+=table(('Vegetable group','Growing needs'),groups,widths=(33,67))
        self.add('appendix.xhtml','Appendix',body)

    def make_index(self):
        index_dir=ROOT/'docs/publication/interior-refresh-2026-11-30/index'
        entries=read(index_dir/'ENTRIES.json')
        links=read(index_dir/'LINKS.json')
        pages={record['entry_id']:record['source_folio'] for record in links}
        cross=defaultdict(list)
        for record in links:
            if record['destination_entry_id']:
                cross[record['entry_id']].append(record)
        body=h(1,'Index')
        previous=None
        letters={}
        seen_folios=set()
        for entry in entries:
            key=entry['id']
            n=pages.get(key)
            if n and n not in seen_folios:
                body+=f'<div id="f{n}"></div>'
                seen_folios.add(n)
            letter=entry['letter']
            if letter!=previous:
                body+=h(2,letter,'index-'+letter)
                letters[letter]='index-'+letter
                previous=letter
            title='Perennial crops' if key=='perennials-and-mushrooms' else entry['term']
            text=escape(title)
            if cross[key]:
                labels=[link('#entry-'+ref['destination_entry_id'],ref['text']) for ref in cross[key]]
                text+=' · See '+', '.join(labels)
            else:
                dests=[]
                for record in entry.get('displayReferences',[]):
                    target=record['destination_folio']
                    ident=self.link_routes.get((target,slug(title)))
                    exact=next((self.condition_links.get((r['folio'],r.get('condition')))
                                for r in entry.get('references',[]) if r['folio']==target and
                                self.condition_links.get((r['folio'],r.get('condition')))),None)
                    ident=exact or ident
                    href=self.folio_keys[target]+'#'+ident if ident else self.dest(target)
                    owner=max((z for z in self.names if z<=target and z in self.folio_keys),default=target)
                    label=self.names.get(owner,'Read')
                    if 98<=target<=138: label+=' troubles'
                    if ident: href=self.folio_keys[target]+'#'+ident
                    if not any(u==href for u,_ in dests):dests.append((href,label))
                if dests:
                    text+=' · '+' · '.join(link(href,label) for href,label in dests)
            body+=f'<p id="entry-{key}" class="index-entry">{text}</p>'
        assert seen_folios=={166,167,168,169}
        navigation='<p class="related">'+' · '.join(link('#'+target,letter) for letter,target in letters.items())+'</p>'
        body=body.replace('</h1>','</h1>'+navigation,1)
        self.index={'entries':len(entries),'seeReferences':sum(bool(x) for x in cross.values())}
        self.add('index.xhtml','Index',body)

    def navigation(self):
        def entries(specs):
            result=[]
            for name,folio,children in specs:
                result.append('<li>'+link(self.dest(folio),name)+(entries(children) if children else '')+'</li>')
            return '<ol>'+''.join(result)+'</ol>'
        def children(records):return [(t,n,[]) for t,n in records]
        chapters=[('Introduction',5,[]),('Vegetable Guides',7,children(self.guides)),
                  ('Vegetable Troubles',97,children(self.troubles)),('Growing Techniques',139,children(self.techniques)),
                  ('Appendix',165,[]),('Index',166,[])]
        nav='<nav epub:type="toc" id="contents">'+h(1,'Contents')+entries(chapters)+'</nav>'
        nav+='<nav epub:type="landmarks" hidden="hidden"><h2>Landmarks</h2><ol><li><a epub:type="cover" href="cover.xhtml">Cover</a></li><li><a epub:type="toc" href="nav.xhtml">Contents</a></li><li><a epub:type="bodymatter" href="introduction.xhtml">Introduction</a></li></ol></nav>'
        self.files['nav.xhtml'],self.flow['nav.xhtml']=apply_flow('nav.xhtml',doc('Contents',nav))

    def package(self):
        src=OUT/'epub-source'
        folder=src/'OEBPS'
        (src/'META-INF').mkdir(parents=True,exist_ok=True)
        (folder/'images').mkdir(parents=True,exist_ok=True)
        nc='<?xml version="1.0" encoding="utf-8"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/package.opf" media-type="application/oebps-package+xml"/></rootfiles></container>'
        items=['<item id="css" href="book.css" media-type="text/css"/>']
        spine=[]
        for i,f in enumerate(self.reading,1):
            nav=' properties="nav"' if f=='nav.xhtml' else ''
            items.append(f'<item id="doc-{i}" href="{f}" media-type="application/xhtml+xml"{nav}/>')
            # Each opener is already a separate reading document. Start it on
            # the next left page when the reader displays synthetic spreads.
            spread=' properties="page-spread-left rendition:page-spread-left"' if f in SECTION_OPENERS else ''
            spine.append(f'<itemref idref="doc-{i}"{spread} />')
        for i,f in enumerate(self.assets,1):
            ftype='jpeg' if f.endswith('.jpg') else 'png'
            cover=' properties="cover-image"' if f=='cover.jpg' else ''
            items.append(f'<item id="image-{i}" href="images/{f}" media-type="image/{ftype}"{cover}/>')
        opf=f'''<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="book-id" xml:lang="en-GB">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="book-id">urn:uuid:e6e4cd16-f88a-4807-8cad-6f3eaa2f5ce4</dc:identifier>
<dc:title>The Vegetable Guru</dc:title><dc:creator>John Lennon</dc:creator><dc:language>en-GB</dc:language>
<meta property="dcterms:modified">2026-12-02T00:00:00Z</meta></metadata>
<manifest>{''.join(items)}</manifest><spine>{''.join(spine)}</spine></package>'''
        payload={'mimetype':b'application/epub+zip','META-INF/container.xml':nc.encode(),'OEBPS/package.opf':opf.encode(),
                 'OEBPS/book.css':CSS.encode()}
        payload.update({f'OEBPS/{name}':value.encode() for name,value in self.files.items()})
        payload.update({f'OEBPS/images/{name}':value for name,value in self.assets.items()})
        name=OUT/EPUB_NAME
        if name.exists():
            with ZipFile(name) as previous:
                retired_images=set(previous.namelist())-payload.keys()
            for old_path in retired_images:
                if old_path.startswith('OEBPS/images/') and Path(old_path).parent==Path('OEBPS/images'):
                    (src/old_path).unlink(missing_ok=True)
        for path,data in payload.items():
            (src/path).write_bytes(data)
        with ZipFile(name,'w') as z:
            z.writestr('mimetype',payload['mimetype'],compress_type=ZIP_STORED)
            for file,data in sorted(payload.items()):
                if file!='mimetype':
                    compression=ZIP_STORED if file.startswith('OEBPS/images/') else ZIP_DEFLATED
                    z.writestr(file,data,compress_type=compression)
        (OUT/'BUILD-CHECKS.json').write_text(json.dumps({
            'sampleMarkupSource':str(SAMPLE),'productionSource':self.baseline,
            'guides':len(self.guides),'troublesGroups':len(self.troubles),
            'troublesEntries':sum('condition' in x for x in self.diagnostics),
            'techniqueChapters':len(self.techniques),'index':self.index,'assets':len(self.assets),
            'assetsBytes':sum(map(len,self.assets.values())),
            'epub':{'bytes':name.stat().st_size,'sha256':sha(name)},
            'printFilesVerified':self.approved_hashes,'placement':self.figures,'imageSources':self.artwork,
            'sections':self.diagnostics,'extractionReview':self.unassigned},ensure_ascii=False,indent=2)+'\n')
        (OUT/'FLOW-INVENTORY.json').write_text(json.dumps(self.flow,ensure_ascii=False,indent=2)+'\n')
        print(name,name.stat().st_size,len(self.assets),len(self.files),self.index)


@dataclass(frozen=True)
class TechniqueCaption:
    text:str
    heading:str=''
    explanation:str=''


# Native print captions and, where the PDF paints columns out of order, their reading anchors.
technique_captions={
    146:{
        'conventional-paths':TechniqueCaption('Straight paths connect across the plot.'),
        'keyhole-beds':TechniqueCaption('A short path opens into a working space.'),
    },
    147:{
        'finger-paths':TechniqueCaption('Finger paths enter from one side.',
                                        explanation='Finger paths are short paths'),
        'leaf-pattern':TechniqueCaption('A leaf pattern branches from a central path.',
                                        explanation='A plant leaf maximises photosynthesis area'),
    },
    148:{
        'brick-and-wood':TechniqueCaption('Brick sides and a wooden lid'),
        'all-timber':TechniqueCaption('Timber sides and a wooden lid'),
    },
    149:{
        'compost-ready':TechniqueCaption('A mixture going in; dark, crumbly compost coming out. Return coarse pieces to the active bin.'),
    },
    154:{
        'lift-turf':TechniqueCaption('Slice beneath the root mat.',heading='Lift it in manageable pieces'),
        'stack-turf':TechniqueCaption('Cover folded back to show the layers.',heading='Stack it for later'),
        'bury-turf':TechniqueCaption('Turf goes above the loosened subsoil.',heading='Or bury it as you dig'),
    },
    156:{
        'fruit-cage':TechniqueCaption('A timber frame, wire-mesh sides and door, with bird netting over the roof.'),
    },
    157:{
        'bottle-and-canes':TechniqueCaption('Smooth bottle bases support the covering without exposed cane tips.'),
        'manufactured-frame':TechniqueCaption('A modular frame and socket joint, shown without the cover.'),
        'tennis-balls':TechniqueCaption('Snug holes join the canes; the ball covers their ends.'),
    },
    158:{
        'traditional-beans':TechniqueCaption('Two rows of crossed poles, joined by one ridge cane.'),
        'wigwam':TechniqueCaption('A circular footprint and one firmly tied apex.'),
        'pea-support':TechniqueCaption('Open climbing net gives pea tendrils something to grip.'),
        'broad-bean-support':TechniqueCaption('Strings steady both rows.',heading='Broad beans need less'),
    },
    159:{
        'staking':TechniqueCaption('Drive in the stake, then add soft stem ties.',heading='A stake for tall brassicas'),
        'tomato-cage':TechniqueCaption('Join the curved mesh and peg it down.'),
        'bracing':TechniqueCaption('Diagonals brace the long side and the end.',heading='Brace a frame against the wind'),
    },
    161:{
        'slug-habitat':TechniqueCaption('Short grass beside the beds leaves fewer damp hiding places. Clear away the clippings.'),
    },
    163:{
        'pots-growbags':TechniqueCaption('A solid floor with containers above it.'),
        'brick-beds':TechniqueCaption('Raised beds open to the soil below.',heading='2. Raised brick beds'),
    },
    164:{
        'floor-level-bed':TechniqueCaption('Compost on earth, with a woodchip path.'),
    },
}


# Art-only regions of the print sources, keyed to the paragraphs they explain.
# The opening/ending coordinates are folio points on the accepted compact proof.
technique_art={
    140:[('Keep useful material','compost-loop',(27,163,470,241),'The grow, harvest, compost and return-to-soil cycle.')],
    141:[('Beans and peas before','beans',(52,383,141,454),'Pea and bean plants.'),
         ('Turn plant waste','plant-waste',(52,466,141,537),'Garden material being returned to the soil.'),
         ('If you live near','seaweed',(52,550,141,627),'Seaweed for the garden.')],
    144:[('Testing your soil','soil-test',(339,228,446,313),'Testing garden soil.'),
         ('Adding lime','application',(340,436,450,523),'Applying lime to soil.')],
    145:[('BEFORE Start with a patch','starter-plot',(211,161,354,267),'A small plot with room for expansion.')],
    146:[('BEFORE Straight paths connect','conventional-paths',(23,170,246,303),'Straight wide paths between rectangular beds.'),
         ('BEFORE A short path opens','keyhole-beds',(23,346,246,476),'Keyhole beds with a short path into the centre.')],
    147:[('BEFORE Finger paths enter','finger-paths',(53,147,262,298),'Finger paths that enter the bed from one side.'),
         ('BEFORE A leaf pattern','leaf-pattern',(282,147,492,298),'A leaf pattern with small branches from a central path.')],
    148:[('BEFORE Filling','three-bins',(23,128,474,328),'Three compost bins labelled from left to right: 1 Filling, 2 Rotting, 3 Ready.'),
         ('BEFORE Brick sides','brick-and-wood',(23,525,232,612),'A compost bin with brick sides and a wooden lid.'),
         ('BEFORE Timber sides','all-timber',(259,525,475,612),'A compost bin with timber sides and a wooden lid.')],
    149:[('BEFORE A maturing heap','compost-ready',(49,128,497,248),'Maturing compost in a bin and finished compost ready to use.')],
    150:[('','digging-comparison',(23,145,473,280),'Comparison of digging bare ground and a no-dig bed with compost on top.')],
    151:[('BEFORE Cover the ground','no-dig-sequence',(48,173,500,315),'No-dig bed preparation: cover the ground with cardboard, add compost, then start growing.')],
    152:[('BEFORE Open the first trench','double-digging',(23,195,473,351),'Double digging: open the first trench, loosen the soil underneath, then move along the bed.')],
    153:[('BEFORE Cut back and cover','smothering',(58,337,490,479),'Smother weeds: cut back and cover, give the cover time to work, then lift and clear.')],
    154:[('Lift it in manageable pieces','lift-turf',(294,135,473,238),'Cutting underneath a piece of turf.'),
         ('Stack it for later','stack-turf',(293,281,473,389),'Turf folded back so the grass is inside the stack.'),
         ('Or bury it as you dig','bury-turf',(294,426,473,524),'A soil section showing turf laid grass-side down above loosened subsoil.')],
    155:[('Direct into the bed','direct-sowing',(48,154,191,266),'Sowing seeds straight into the bed.'),
         ('Start under cover','raise-and-transplant',(205,154,502,266),'Start seedlings under cover and then plant them out.')],
    156:[('Open netting','open-netting',(34,167,175,235),'Open netting suspended over crops.'),
         ('Insect-proof mesh','mesh',(182,167,323,235),'Fine insect-proof mesh over hoops.'),
         ('Horticultural fleece','fleece',(329,167,471,235),'Horticultural fleece covering a bed.'),
         ('A permanent fruit cage','fruit-cage',(23,443,226,603),'A permanent fruit cage with a door and netted frame.')],
    157:[('BEFORE Smooth bottle','bottle-and-canes',(48,140,245,234),'Smooth bottles on cane tops to protect the netting.'),
         ('BEFORE A modular','manufactured-frame',(48,275,245,382),'A manufactured modular netting frame.'),
         ('BEFORE Snug holes','tennis-balls',(48,410,245,511),'Tennis balls on cane tops supporting netting.')],
    158:[('The traditional bean row','traditional-beans',(23,149,233,257),'A crossed-cane frame for a long row of beans.'),
         ('A wigwam','wigwam',(258,149,474,257),'Canes tied together into a bean wigwam.'),
         ('BEFORE Open climbing','pea-support',(23,391,202,488),'Open netting for pea tendrils.'),
         ('BEFORE String along','broad-bean-support',(23,528,201,617),'String supporting broad beans.')],
    159:[('A stake for tall','staking',(49,128,215,212),'Driving in a stake and tying a tall brassica loosely.'),
         ('BEFORE Join the curved','tomato-cage',(49,248,215,351),'A round wire cage for outdoor tomatoes.'),
         ('BEFORE Diagonal braces','bracing',(49,401,216,498),'Diagonal bracing on a garden frame.')],
    160:[('BEFORE Aim at the soil','watering',(127,131,365,256),'Water applied at soil level beneath the leaves.')],
    161:[('BEFORE Short grass','slug-habitat',(48,199,199,293),'A garden margin away from vulnerable plants.'),
         ('BEFORE Rabbit fence','rabbit-fence',(45,497,209,613),'Cross-section of a rabbit fence showing the buried mesh apron.')],
    162:[('Check the footprint','greenhouse-footprint',(23,402,195,545),'A greenhouse floor plan with a middle path and two growing beds.')],
    163:[('BEFORE A solid floor','pots-growbags',(48,126,258,276),'Pots and growbags on a solid greenhouse floor.'),
         ('BEFORE Raised beds keep','brick-beds',(48,304,258,464),'Raised brick beds and a path inside a greenhouse.')],
    164:[('BEFORE Compost on earth','floor-level-bed',(23,119,225,267),'A no-dig greenhouse bed with compost on soil and a woodchip path.')]
}
technique_titles={157:'Netting · Temporary netting frames',159:'Supports · Stakes, cages and wind'}
technique_headings={140:'Organic growing · The core ideas',141:'Organic growing · Nutrient cycles',
                    144:'Organic growing · Testing and adjusting pH',145:'Choosing the right spot',
                    147:'Beds and paths continued',148:'Making compost · The secret’s in the bin',
                    149:'Making compost · Feed it, leave it, use it',150:'Cultivation · Dig or No-Dig?',
                    151:'Cultivation · No-Dig',152:'Cultivation · Digging',153:'Cultivation · Digging continued',
                    155:'Sowing and planting · A sound start',156:'Netting · Keep pests outside',
                    158:'Supports · Beans and peas',160:'Watering · Read the soil, water the roots',
                    162:'Greenhouses · What, where & how big?',163:'Greenhouses · Pots and raised beds',
                    164:'Greenhouses · No-dig beds and seasons',**technique_titles}

CSS='''
h1, h2, h3 { font-family: sans-serif; text-align: left; break-inside: avoid; page-break-inside: avoid; }
h1, h2, h3, .calendar-key, thead, caption { break-after: avoid; page-break-after: avoid; }
.heading-and-figure, .illustration-with-label, .trouble-heading, .heading-stack, thead, caption {
  break-inside: avoid; page-break-inside: avoid;
}
.heading-and-figure, .illustration-with-label, .trouble-heading, .heading-stack { display: block; }
.trouble-heading { page-break-before: always; break-before: page; }
.heading-stack { break-after: avoid; page-break-after: avoid; }
.illustration-with-label p { margin-bottom: 0.4em; }
.tall-diagram .captioned-photo { max-width: 22em; }
h1 { font-size: 1.75em; margin: 0.6em 0 0.4em; }
h2 { font-size: 1.33em; margin: 1.15em 0 0.35em; }
h3 { font-size: 1.08em; margin: 0.9em 0 0.2em; }
p { margin: 0 0 0.7em; text-indent: 0; }
.label, .related { font-family: sans-serif; font-size: 0.95em; }
.label { font-weight: bold; }
.related { margin: 0.8em 0; }
.caption { font-style: italic; text-align: center; }
.image { text-align: center; margin: 0.5em auto 0.8em; }
.image img { width: 100%; height: auto; }
.image.hero { width: 54%; max-width: 17em; }
.image.diagnostic { width: 76%; max-width: 25em; }
.image.cover { max-width: 34em; }
.image.figure, .image.sequence-figure { max-width: 36em; }
.image.photo, .image.opener { width: 80%; max-width: 28em; }
.captioned-photo { display: block; width: 90%; max-width: 30em; margin: 0.6em auto 0.8em;
  text-align: center; break-inside: avoid; page-break-inside: avoid; }
.captioned-photo img { display: block; width: 100%; height: auto; }
.captioned-photo figcaption { display: block; margin: 0.35em 0 0; font-style: italic; }
.illustrated-example { break-inside: avoid; page-break-inside: avoid; }
.illustrated-example.beginning { break-inside: auto; page-break-inside: auto; }
.compost-bin-stages { max-width: 36em; margin: 0.5em auto 0.9em;
  break-inside: avoid; page-break-inside: avoid; }
.compost-bin-stages img { display: block; width: 100%; height: auto; }
.compost-bin-stages ol { margin: 0.45em 0 0; padding-left: 1.6em; }
.compost-bin-stages li { margin-bottom: 0.25em; break-inside: avoid; page-break-inside: avoid; }
table { width: 100%; max-width: 100%; table-layout: fixed; border-collapse: collapse; margin: 0.5em 0 1em; }
th, td { padding: 0.32em 0.34em; border: 1px solid #a3ada3; text-align: left;
  vertical-align: top; overflow-wrap: break-word; overflow-wrap: anywhere; hyphens: auto; }
thead th { background-color: #153f30; color: #fff; }
tbody th { background-color: #e8ede0; color: #152e22; }
caption { text-align: left; font-weight: bold; margin-bottom: .26em; }
td p { margin: 0 0 .42em; }
td p:last-child { margin-bottom: 0; }
.nutrient-code { color: #8b3815; }
.families thead th:first-child { width: 40%; }
.months th, .months td { padding: .28em .12em; }
.months thead th, .month, .rotation-grid th { text-align: center; }
.months tbody th { padding-left: .24em; }
.months { font-size: .88em; }
.mark-1, .mark-2 { background-color: #e8ede0; color: #153f30; }
.mark-1.harvest, .mark-2.harvest { background-color: #f9e7ce; color: #823513; }
.calendar-key { margin-bottom: .35em; }
.rotation-peas { background-color: #edf0d4; color: #152e22; }
.rotation-brassicas { background-color: #dbece4; color: #152e22; }
.rotation-potatoes { background-color: #f7e7ce; color: #302116; }
.rotation-roots { background-color: #efe1d7; color: #302116; }
@media (max-width: 460px) {
  .book-table { font-size: .90em; line-height: 1.22; }
  .book-table th, .book-table td { padding-left: .23em; padding-right: .23em; }
  .book-table.months { font-size: .85em; }
  .book-table.months th, .book-table.months td { padding-left: .09em; padding-right: .09em; }
}
.index-entry { margin: 0.4em 0; }
'''


def main():
    book=Book()
    book.start()
    book.make_guides()
    book.make_troubles()
    book.make_techniques()
    book.appendix()
    book.make_index()
    book.navigation()
    book.package()


if __name__=='__main__':
    main()
