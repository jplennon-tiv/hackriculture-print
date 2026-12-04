from layout import *
from io import BytesIO
from pypdf.generic import ArrayObject,ByteStringObject,FloatObject,DecodedStreamObject,TextStringObject,RectangleObject
from pypdf.annotations import Link
from pypdf import PageObject
def remove_chars(obj,reader,records,index,selection):
 stream=u.get_stream(obj,reader);ops=stream.operations
 for rid,cis in selection.items():
  rec=records[index[rid]];a,op=ops[rec['op']];font=obj['/Resources']['/Font'][rec['fonts'][0]].get_object();enc,width=u.font_codec(font)
  atoms=[a[0]]if op==b'Tj'else a[0];new=[];at=0
  for atom in atoms:
   if not isinstance(atom,(str,bytes)):new.append(atom);continue
   raw=u.raw(atom);unit=2 if font.get('/Subtype')=='/Type0'else 1
   for j in range(0,len(raw),unit):
    b=raw[j:j+unit];text=u.decode(ByteStringObject(b),font)
    assert rec['chars'][at]['text']==text,(rid,at,text,rec['chars'][at]['text'])
    new.append(FloatObject(-width[text]) if at in cis else ByteStringObject(b));at+=1
  assert at==len(rec['chars']),(rid,at)
  ops[rec['op']]=([ArrayObject(new)],b'TJ')
 stream.operations=ops;u.put_stream(obj,stream)
def components(edition):
 pdf=PdfReader(O/'Selected-Components.pdf');records,index=load_records();plan=json.loads((T/'LAYOUT.json').read_text())
 edits=plan['traditional']if edition=='Traditional'else [e for e in plan['traditional']if e['folio']not in [118,121]]+plan['metric']
 w=PdfWriter();painter=make_painter(pdf,w,records);by=defaultdict(list)
 for e in edits:by[e['folio']].append(e)
 mapping={}
 for f,rows in sorted(by.items()):
  page=w.add_page(pdf.pages[f-1],excluded_keys=['/Annots']);mapping[f]=len(w.pages)-1;objects=defaultdict(lambda:defaultdict(set))
  for e in rows:
   for rid,ci in e['picks']:objects[tuple(records[index[rid]]['path'])][rid].add(ci)
  for path,selection in objects.items():
   obj=page
   for name in path:obj=obj['/Resources']['/XObject'][name].get_object()
   remove_chars(obj,w,records,index,selection)
  for e in rows:
   if e.get('glyphPreserve'):
    for g in e['glyphs']:painter.text(g['text'],e['ref'],g['size'],g['x'],g['baseline'],g['colour'])
   else:
    for i,line in enumerate(e['lines']):painter.text(line,e['ref'],e['fontSize'],e['firstX']if i==0 else e['left'],e['baseline']+i*e['leading'],e['colour'],tracking=e.get('tracking',0))
  overlay=PageObject.create_blank_page(width=W,height=H);painter.finish(overlay);page.merge_page(overlay)
  if len(mapping)%20==0:print(edition,'adapted pages',len(mapping),flush=True)
 path=O/(edition+'-Adapted-Components.pdf');w.write(path);save(T/(edition+'-COMPONENT-MAP.json'),mapping)
 print(edition,'adapted components saved',flush=True)
def assemble(edition):
 nativepdf=PdfReader(O/'Selected-Components.pdf');adapted=PdfReader(O/(edition+'-Adapted-Components.pdf'));mapping=json.loads((T/(edition+'-COMPONENT-MAP.json')).read_text())
 prelimpath=R/'output/pdf/plain-title-leaf-2026-12-04/Vegetable-Guru-Plain-Title-and-Blank-Reverse.pdf';prelim=PdfReader(prelimpath)
 if edition=='Metric':
  stream=prelim.pages[0].get_contents();changed=0
  for a,op in stream.operations:
   if op==b'Tj'and a[0]=='Traditional measurements edition':a[0]=TextStringObject('Metric measurements edition');changed+=1
  assert changed==1;stream.operations=stream.operations;prelim.pages[0].replace_contents(stream)
 seaweed=PdfReader(R/'output/pdf/seaweed-units-2026-12-04/Vegetable-Guru-Nutrient-Cycles-Metric.pdf')if edition=='Metric'else None
 w=PdfWriter();ocgs=[];seen=set();visited=set()
 def register(obj,physical):
  key=obj.indirect_reference.idnum if obj.indirect_reference else id(obj)
  if key in visited:return
  visited.add(key);res=obj.get('/Resources',{})
  for name,ref in list(res.get('/Properties',{}).items()):
   layer=ref.get_object()
   if layer.get('/Type')!='/OCG':continue
   if not hasattr(ref,'idnum'):ref=w._add_object(layer);res['/Properties'][name]=ref
   if ref.idnum not in seen:
    seen.add(ref.idnum);ocgs.append(ref)
  for ref in res.get('/XObject',{}).values():
   x=ref.get_object()
   if x.get('/Subtype')=='/Form':register(x,physical)
 for p in prelim.pages:register(w.add_page(p,excluded_keys=['/Annots']),len(w.pages))
 for f in range(1,171):
  source=adapted.pages[mapping[str(f)]]if str(f)in mapping else nativepdf.pages[f-1]
  if edition=='Metric'and f==141:source=seaweed.pages[0]
  p=w.add_page(source,excluded_keys=['/Annots']);register(p,f+2)
 a=ArrayObject(ocgs);w._root_object[NameObject('/OCProperties')]=DictionaryObject({NameObject('/OCGs'):a,NameObject('/D'):DictionaryObject({NameObject('/Order'):a,NameObject('/ON'):a,NameObject('/BaseState'):NameObject('/ON')})})
 base=PdfReader(BASE)
 if '/OutputIntents'in base.trailer['/Root']:w._root_object[NameObject('/OutputIntents')]=base.trailer['/Root']['/OutputIntents'].clone(w)
 ids={p.indirect_reference.idnum:i for i,p in enumerate(base.pages)};links=0
 for i,p in enumerate(base.pages):
  for ref in p.get('/Annots',[]):
   a=ref.get_object()
   if a.get('/Subtype')!='/Link':continue
   dest=a.get('/Dest')or a.get('/A',{}).get('/D');rect=list(map(float,a['/Rect']))
   if dest:w.add_annotation(i+2,Link(rect=rect,target_page_index=ids[dest[0].idnum]+2));links+=1
   elif a.get('/A',{}).get('/S')=='/URI':w.add_annotation(i+2,Link(rect=rect,url=str(a['/A']['/URI'])));links+=1
 def outlines(nodes,parent=None):
  previous=None;count=0
  for item in nodes:
   if isinstance(item,list):count+=outlines(item,previous)
   else:
    title=item.title.replace('Lifting and using turf','Digging – lifting turf').replace('Perennials & mushrooms','Perennial crops')
    previous=w.add_outline_item(title,base.get_destination_page_number(item)+2,parent=parent);count+=1
  return count
 w.add_outline_item('Plain title',0);bookmarks=1+outlines(base.outline)
 w.page_layout='/TwoPageRight';w.page_mode='/UseOutlines';w.set_page_label(0,1,prefix='Preliminary ');w.set_page_label(2,171,style='/D',start=1)
 w.add_metadata({'/Title':f'The Vegetable Guru — {edition} measurements — final review — 4 December 2026','/Author':'John Lennon','/Subject':'172-page print interior for final review. Approved corrections and selected image treatments integrated. Logical folios retained after two unnumbered preliminary pages. Not a supplier release.'})
 w.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True)
 target=O/f'The-Vegetable-Guru-{edition}-Final-Review-2026-12-04.pdf';w.write(target)
 save(T/(edition+'-ASSEMBLY.json'),{'path':str(target.relative_to(R)),'sha256':sha(target),'bytes':target.stat().st_size,'physicalPages':172,'logicalFolios':170,'links':links,'bookmarks':bookmarks,'layers':len(ocgs),'adaptedFolios':sorted(map(int,mapping)),'supplierRelease':False})
 print(edition,'assembled',links,'links',bookmarks,'bookmarks',len(ocgs),'layers',flush=True)
if __name__=='__main__':
 edition=sys.argv[1];assert edition in ['Traditional','Metric'];components(edition);assemble(edition)
