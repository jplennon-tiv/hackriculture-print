"""Bounded Kindle-only layout revision requested by John, 3 December 2026."""
from pathlib import Path
import json, copy, xml.etree.ElementTree as ET
from zipfile import ZipFile
from guide_edition import ROOT,KINDLE,file_digest,verify_package,write_epub
from guide_presentation import XHTML,OPF,DC,EPUB_NS,find,serialize

BASE=KINDLE/'full-draft-2026-12-03-isbn-and-cover/The-Vegetable-Guru-Traditional-Kindle-Review.epub'
BASE_HASH='f9fc90294e9bd5dc28ed18d8ba4152c05861e94e1b997a80193abc435706a563'
OUT=KINDLE/'full-draft-2026-12-03-compact-layout-v6'
EPUB=OUT/'The-Vegetable-Guru-Traditional-Kindle-Compact-Layout.epub'
CSS='''
/* Kindle layout revision: compact linked contents, restrained guide heroes,
   and semantic calendars with unbroken month abbreviations. */
.book-contents ol, .book-contents li,
.section-index-list, .section-index-list li {
  margin: 0; padding: 0; text-indent: 0; list-style-type: none;
}
.contents-link-grid, .section-index-list { display: block; margin: 0; padding: 0; }
.contents-link-grid li, .section-index-list li {
  display: block; width: auto; max-width: none;
  margin: 0 0 .12em; padding: 0;
  text-indent: 0; line-height: 1.15; vertical-align: top;
  break-inside: avoid; page-break-inside: avoid;
}
.book-contents .contents-section, .section-index-panel { padding: .45em .5em; margin: 0 0 .65em; }
.book-contents .contents-section-title, .section-index-title { margin: 0 0 .3em; }
.guide-start h1 { margin-top: .15em; margin-bottom: .25em; }
.guide-start .guide-details { margin: .2em 0 .4em; }
.guide-intro { margin: 0 0 .25em; break-after: avoid; page-break-after: avoid; }
p.image.hero { width: 100%; max-width: none; margin: .2em 0 .35em; text-align: center;
  break-before: avoid; page-break-before: avoid; }
p.image.hero img { width: 26%; max-width: 6.5em; height: auto; }
.book-table.months { width: 100%; font-size: .88em; line-height: 1.15;
  margin-top: .25em; margin-bottom: .65em; table-layout: auto; }
.book-table.months th, .book-table.months td {
  padding: .12em .04em; vertical-align: middle;
  word-break: normal; overflow-wrap: normal; hyphens: none;
}
.book-table.months thead th { white-space: nowrap; text-align: center; }
.book-table.months tbody th { padding-left: .18em; white-space: nowrap; }
.book-table.months .calendar-dot { font-size: 1.15em; }
'''

def main():
 assert not OUT.exists(), 'Choose a new destination for every revision.'
 assert file_digest(BASE)==BASE_HASH
 previous=json.loads((BASE.parent/'BUILD-CHECKS.json').read_text())
 with ZipFile(BASE) as z:
  assert z.testzip() is None
  original={n:z.read(n) for n in z.namelist()}
 payload=dict(original);payload['OEBPS/book.css']+=CSS.encode()
 ET.register_namespace('epub',EPUB_NS);ET.register_namespace('dc',DC)
 for name in ['OEBPS/nav.xhtml','OEBPS/guides.xhtml','OEBPS/troubles.xhtml','OEBPS/techniques.xhtml']:
  root=ET.fromstring(original[name])
  for el in root.iter():
   if el.get('class') in ('contents-link-grid','section-index-list'):
    el.set('style','display: block; margin: 0; padding: 0; list-style-type: none;')
    for li in el:
     li.set('style','display: block; width: auto; max-width: none; margin: 0 0 .12em; padding: 0; text-indent: 0; line-height: 1.15; list-style-type: none;')
  payload[name]=serialize(root,XHTML)
  assert list(ET.fromstring(payload[name]).itertext())==list(ET.fromstring(original[name]).itertext())
 troubles=0
 for name in original:
  if not name.startswith('OEBPS/troubles-') or not name.endswith('.xhtml'):continue
  root=ET.fromstring(original[name])
  hero=next(el for el in root.iter() if el.get('class')=='image trouble-group-hero')
  hero.set('style','width: 100%; max-width: none; margin: .4em 0 .6em; text-align: center;')
  img=find(hero,'x:img');img.set('style','display: inline; width: 40%; max-width: 11em; height: auto; max-height: none;')
  payload[name]=serialize(root,XHTML)
  assert list(ET.fromstring(payload[name]).itertext())==list(ET.fromstring(original[name]).itertext())
  troubles+=1
 assert troubles==14
 guides=0;calendars=0;intro_lengths=[]
 for name in original:
  if not name.startswith('OEBPS/guide-') or not name.endswith('.xhtml'):continue
  root=ET.fromstring(original[name]);body=find(root,'x:body');children=list(body)
  hero=next(el for el in children if el.get('class')=='image hero')
  intro=children[children.index(hero)-1]
  assert intro.tag==f'{{{XHTML}}}p' and not intro.get('class')
  intro.set('class','guide-intro')
  img=find(hero,'x:img');img.set('style','width: 26%; height: auto; max-width: 6.5em;')
  for table in root.iter(f'{{{XHTML}}}table'):
   if 'months' not in table.get('class','').split():continue
   # John approved three columns. Combine establishment tasks without losing any dates.
   header=find(table,'x:thead/x:tr');old_headers=list(header)
   body_rows=list(find(table,'x:tbody'));assert len(old_headers)==7 and 2<=len(body_rows)<=4
   months=[''.join(h.itertext()) for h in old_headers[1:]]
   tasks=[''.join(list(row)[0].itertext()) for row in body_rows];assert tasks[-1]=='Harvest'
   marks=[[copy.deepcopy(cell) for cell in list(row)[1:]] for row in body_rows]
   header.clear()
   for label in ['Month',tasks[0] if len(tasks)==2 else 'Sow / plant','Harvest']:
    th=ET.SubElement(header,f'{{{XHTML}}}th',{'scope':'col'})
    # Explicit zero-indent paragraphs and indivisible words avoid Kindle's
    # cell text layout breaking Month/Harvest even with white-space: nowrap.
    para=ET.SubElement(th,f'{{{XHTML}}}p',{'style':'margin: 0; padding: 0; text-indent: 0; text-align: center; font-size: .8em; line-height: 1.1;'})
    for k,word in enumerate(label.split(' ')):
     span=ET.SubElement(para,f'{{{XHTML}}}span',{'style':'display: inline-block; white-space: nowrap; word-break: keep-all; hyphens: none;'});span.text=word
     if k<len(label.split(' '))-1:span.tail=' '

   tbody=find(table,'x:tbody');tbody.clear()
   for j,month in enumerate(months):
    row=ET.SubElement(tbody,f'{{{XHTML}}}tr')
    th=ET.SubElement(row,f'{{{XHTML}}}th',{'scope':'row'});th.text=month
    if len(tasks)==2:
     row.append(marks[0][j])
    else:
     jobs=ET.SubElement(row,f'{{{XHTML}}}td',{'class':'calendar-jobs','aria-label':'; '.join(task+': '+task_marks[j].get('aria-label','') for task,task_marks in zip(tasks[:-1],marks[:-1]))})
     active=0
     for task,task_marks in zip(tasks[:-1],marks[:-1]):
      source=task_marks[j];mark=''.join(source.itertext())
      if mark=='–':continue
      entry=ET.SubElement(jobs,f'{{{XHTML}}}p',{'class':'calendar-task','data-task':task,'data-mark':mark,'style':'margin: 0; padding: 0; text-align: left;'})
      entry.text=mark+' '+task;active+=1
     if not active:jobs.text='–'
     # Reconstruct the original task states: an unlisted task is outside its months.
     represented={entry.get('data-task'):entry.get('data-mark') for entry in jobs}
     assert [represented.get(task,'–') for task in tasks[:-1]]==[''.join(task_marks[j].itertext()) for task_marks in marks[:-1]]
    row.append(marks[-1][j])
   table.set('style','width: 100%; max-width: 100%; table-layout: auto; font-size: 1em; line-height: 1.15; border-spacing: 0;')
   for cell in table.iter():
    if cell.tag in (f'{{{XHTML}}}th',f'{{{XHTML}}}td'):
     cell.set('style','padding: .12em .15em; word-break: normal; overflow-wrap: normal; hyphens: none;')
   for i,th in enumerate(header):
    th.set('style',f'width: {[28,34,38][i]}%; font-size: 1em; line-height: 1.1; text-indent: 0; padding: .12em .02em; white-space: nowrap; word-break: normal; overflow-wrap: normal; hyphens: none;')
   calendars+=1
  payload[name]=serialize(root,XHTML)
  # All prose outside calendars remains byte-for-byte equivalent as text.
  before=ET.fromstring(original[name]);after=ET.fromstring(payload[name])
  for tree in (before,after):
   for node in tree.iter():
    if node.tag==f'{{{XHTML}}}table' and 'months' in node.get('class','').split():node.clear()
  assert list(before.itertext())==list(after.itertext())
  guides+=1;intro_lengths.append(len(' '.join(intro.itertext()).split()))
 assert (guides,calendars)==(44,88),(guides,calendars)
 package=ET.fromstring(payload['OEBPS/package.opf'])
 find(package,'o:metadata/dc:identifier').text='urn:uuid:f8266e5f-ef27-4efd-9be1-4abfbd55b08c'
 find(package,'o:metadata/o:meta[@property="dcterms:modified"]').text='2026-12-03T18:00:00Z'
 payload['OEBPS/package.opf']=serialize(package,OPF)
 docs={n.removeprefix('OEBPS/'):ET.fromstring(b) for n,b in payload.items() if n.endswith('.xhtml')}
 spine,links,images=verify_package(payload,docs,package)
 assert (len(spine),links,images)==(89,1524,544)
 for n,b in original.items():
  if n.startswith('OEBPS/images/'):assert payload[n]==b
 OUT.mkdir(parents=True);write_epub(EPUB,payload)
 for p,h in previous['printFilesVerified'].items():assert file_digest(ROOT/p)==h,p
 changed=[n for n in payload if payload[n]!=original[n]];assert len(changed)==64
 report={'status':'Layout review candidate; not published; conversion and visual check pending','sourceEpub':{'path':str(BASE.relative_to(ROOT)),'sha256':BASE_HASH},'epub':{'path':str(EPUB.relative_to(ROOT)),'sha256':file_digest(EPUB),'bytes':EPUB.stat().st_size},'guidesChanged':guides,'troublesOpeningsChanged':troubles,'calendarsChanged':calendars,'changedMembers':changed,'unchangedMembers':len(payload)-len(changed),'readingDocuments':len(spine),'internalLinksVerified':links,'imageAssetsVerified':images,'contentChecks':['All non-calendar XHTML text unchanged; calendars transposed with identical months, task labels, marks and mark labels','All image bytes unchanged','All 1524 links preserved','All 88 calendars remain HTML tables with column/row headers, captions and existing mark labels','Six approved print hashes preserved'],'printFilesVerified':previous['printFilesVerified'],'changes':['Troubles opening illustrations reduced to 40% capped at 11em; diagnostic images unchanged','Compact single-column main and section contents lists with inline block/margin styles for Kindle','Guide image width set on the image itself: 26%, capped at 6.5em; intro kept with following image where space allows','John-approved three-column calendars: Month / sow-or-plant tasks / Harvest; multiple establishment tasks combined with original symbols and dates, in two six-month tables, with normal-sized text and compact .12em/.15em padding'],'guideIntroWords':{'min':min(intro_lengths),'max':max(intro_lengths)},'accessibilitySource':'https://kdp.amazon.com/en_US/help/topic/GBPE3QVZ2J3HLQ4B'}
 (OUT/'BUILD-CHECKS.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(report['epub'],indent=2))
if __name__=='__main__':main()
