"""Build review comparisons, verify preservation, and record audit scope.

Reads existing four trial PDFs. Does not build or alter the complete book.
"""
from pathlib import Path
import hashlib, json, collections, logging, math
from PIL import Image
import numpy as np
import pdfplumber
import pypdfium2 as pdfium
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader

logging.getLogger('pdfminer').setLevel(logging.ERROR)
D=Path(__file__).resolve().parent; R=D.parents[2]
O=R/'output/pdf/interior-detail-fixes-2026-11-30'; C=O/'comparisons'; C.mkdir(exist_ok=True)
checks=json.loads((D/'CHECKS.json').read_text())
audit=json.loads((D/'AUDIT-INVENTORY.json').read_text())
src=Path(audit['source']); backups=json.loads((D/'BACKUPS.json').read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
for b in backups:
    assert sha(b['backup'])==b['sha256'], b['backup']
    if not b['source'].endswith('.css'): assert sha(b['source'])==b['sha256'], b['source']

names={10:'Jerusalem artichoke',71:'Parsnip',81:'Salsify & Scorzonera',110:'Carrot & Parsnip troubles'}
proofs={p['folio']:R/p['pdf'] for p in checks['pages']}
verification=[]
with pdfplumber.open(src) as old:
    for f,p in proofs.items():
        with pdfplumber.open(p) as new:
            a,b=old.pages[f-1].chars,new.pages[0].chars
            assert len(a)==len(b), (f,len(a),len(b))
            err=0
            for x,y in zip(a,b):
                assert (x['text'],x['fontname'])==(y['text'],y['fontname'])
                err=max(err,*[abs(x[k]-y[k]) for k in ('x0','x1','top','bottom','size')])
            assert err<.001,(f,err)
            verification.append({'folio':f,'nativeCharacters':len(a),'fontNamesUnchanged':True,'maximumGeometryDifferencePt':err})

# Original RGB sources for the four proof backgrounds, kept as independent
# backup pages. This also retains all original graphics/resources for rollback.
rgb=R/'output/pdf/whole-book-order-preview/the-vegetable-guru-order-preview.pdf'
native_backup=O/'backups-before-corrections/Original-RGB-Source-Pages-10-71-81-111.pdf'
reader=PdfReader(rgb)
if not native_backup.exists():
    w=PdfWriter()
    for f in (10,71,81,111): w.add_page(reader.pages[f+1])
    w.write(native_backup)
source_hashes={}
for f in (10,71,81,111):
    source_hashes[f]=[(i.image.size,hashlib.sha256(i.indirect_reference.get_object()._data).hexdigest()) for i in reader.pages[f+1].images]
for v in verification:
    f=v['folio']; images=list(PdfReader(proofs[f]).pages[0].images)
    hashes={hashlib.sha256(i.indirect_reference.get_object()._data).hexdigest() for i in images}
    original=source_hashes[111 if f==110 else f]
    assert all(digest in hashes for size,digest in original), f
    v['allOriginalEncodedImageStreamsPresent']=True
    v['originalImageCount']=len(original)
assert sha(src)==audit['sourceSHA256']==checks['sourceSHA256']
assert sha(rgb)==checks['rgbSourceSHA256']
(D/'VERIFICATION.json').write_text(json.dumps({'fullReviewUnchanged':True,'originalArtworkFilesUnchanged':True,'backupsVerified':len(backups),'nativeSourceBackup':str(native_backup),'nativeSourceBackupSHA256':sha(native_backup),'pages':verification},indent=2)+'\n')

W,H=185*72/25.4,240*72/25.4
cache={}
def render(file,index,scale=5):
    key=(str(file),index,scale)
    if key not in cache:
        doc=pdfium.PdfDocument(file); pg=doc[index]; bm=pg.render(scale=scale)
        cache[key]=bm.to_pil().convert('RGB').copy(); bm.close(); pg.close(); doc.close()
    return cache[key]
def crop(f,bounds,label):
    box=(max(0,bounds[0]-1),max(0,bounds[1]-1),min(W,bounds[2]+1),min(H,bounds[3]+1))
    paths=[]
    for side,file,index in [('before',src,f-1),('after',proofs[f],0)]:
        im=render(file,index); scale=im.width/W
        sub=im.crop(tuple(round(t*scale) for t in box))
        path=C/f'{f}-{label}-{side}.png'; sub.save(path); paths.append(path)
    return paths

labels={10:['Small crop icon','Header illustration','Risk icon 1','Risk icon 2','Risk icon 3','Autumn symbol','Winter symbol'],71:['Sowing illustration','Thinning illustration','Header illustration'],81:['Sowing illustration','Thinning illustration','Header illustration'],110:['Carrot fly and grub inset','Sclerotinia rot','Carrot-willow aphid','Black rot','Carrot motley dwarf']}
pairs=[]
for f in names:
    regions=next(p for p in audit['pages'] if p['folio']==f)['imageRegions']
    assert len(regions)==len(labels[f]), (f,len(regions))
    for j,(region,label) in enumerate(zip(regions,labels[f])):
        box=region['bounds']
        if f==10 and j==1: box=[310,0,W,120] # visible part of clipped hero
        paths=crop(f,box,f'image-{j+1:02d}')
        pairs.append({'folio':f,'label':label,'before':str(paths[0]),'after':str(paths[1]),'kind':'image','sourceImage':region['sourceImage']})

details=[(10,'Calendar and Core Needs',[23,248,500,450]),(71,'Reminder panel',[44,79,504,129]),(81,'Table separators',[46,455,504,550]),(110,'Header oval and sticker',[328,0,W,72]),(110,'Right-hand edge',[480,70,W,190]),(110,'Troubles panel and separators',[20,56,250,313])]
detailpairs=[]
for j,(f,label,box) in enumerate(details):
    paths=crop(f,box,f'detail-{j+1:02d}')
    detailpairs.append({'folio':f,'label':label,'before':str(paths[0]),'after':str(paths[1]),'kind':'page graphics'})
(D/'IMAGE-REVIEW.json').write_text(json.dumps({'status':'Unapproved comparison proofs only','originalAssetFilesModified':False,'imagePlacementPairs':pairs,'pageDetailPairs':detailpairs,'rejectedGeneratedCandidate':'Generated cleanup changed the appearance and was not used.'},indent=2)+'\n')

groups=collections.defaultdict(list)
for p in audit['pages']:
    if p['category']:groups[p['category']].append(p['folio'])
findings=[
 {'id':'panel-edges','scope':'All seven category palettes; guide and Troubles panels','status':'Confirmed recurring','examples':[9,17,27,43,45,71,81,98,110,114,121,127],'cause':'Eroded recolour masks retain old antialias edges around flattened graphics.'},
 {'id':'season-squares','scope':'Season symbols in vegetable guide headers','status':'Confirmed recurring','examples':[8,10,28,30,44,54,56],'cause':'Faint frame and light pixels in source icons are not removed by the colour stencil.'},
 {'id':'separators','scope':'Tables, Quick Facts and Troubles rules across categories','status':'Confirmed recurring','examples':[10,17,27,43,45,71,81,98,110,114,121,127],'cause':'Hard-coded original line colours plus retained raster fringes.'},
 {'id':'artwork-fringes','scope':'Botanical and planting illustrations across converted pages','status':'Confirmed recurring','examples':[9,27,29,43,45,55,57,110,114,117,120,121,126,127],'cause':'Old paper-coloured matte visible at artwork edges; not evidence that all these images need redrawing.'},
 {'id':'checkerboard','scope':'Carrot-fly grub inset, folio 110','status':'Confirmed source defect','examples':[110],'cause':'Neutral checkerboard baked into the source illustration; proof changes coverage only.'},
 {'id':'bleed-strip','scope':'Old narrow bleed image resources occur on 85 pages; presence alone does not establish a visible line','status':'Visible line confirmed on folio 110','examples':[110],'cause':'Shifted old bleed strip and a subpixel strip of original browser canvas sit inside the new trim edge.'},
 {'id':'calendar-core-needs','scope':'Muted calendar blocks and inactive Core Needs indicators','status':'Additional colour-conversion fault','examples':[8,10,12,24,38,54],'cause':'Original muted fills/edges survived colour replacement; no schedule or rating data has been changed.'}
]
findings_report={'source':str(src),'fullBookUnchanged':True,'overviewPagesScreened':170,'palettePagesInspectedStructurally':129,'categories':[{'category':k,'count':len(v),'folios':v} for k,v in groups.items()],'findings':findings,'limits':['Whole-book overview screening is not a pixel-by-pixel certification.','1026 extracted crop candidates include retained and clipped source resources; they are not a count of visible illustrations or defects.','Detailed visual checks sampled each palette and the reported defects; four pages have correction proofs.','No additional missing photograph was apparent in the overview of the title, introduction, dividers and Techniques pages. Existing print brightness/DPI tasks remain deferred.'],'nextStep':'Review the paired proofs before extending the compositing correction. No full-book refresh is authorised.'}
(D/'AUDIT-FINDINGS.json').write_text(json.dumps(findings_report,indent=2)+'\n')

target=O/'Vegetable-Guru-Rendering-Comparison-Review.pdf'
PW,PH=landscape(A4); pdf=canvas.Canvas(str(target),pagesize=(PW,PH)); pdf.setTitle('Vegetable Guru - rendering comparison review, 30 November 2026')
page_number=0
def page(title,sub=''):
    global page_number
    page_number+=1;pdf.setFillColorRGB(.075,.23,.17);pdf.setFont('Helvetica-Bold',17);pdf.drawString(28,PH-33,title)
    pdf.setFont('Helvetica',9);pdf.setFillColorRGB(.25,.25,.25);pdf.drawString(28,PH-50,sub)
    pdf.setFont('Helvetica',8);pdf.drawString(28,16,'30 November 2026 | Review candidates | Complete book unchanged');pdf.drawRightString(PW-28,16,str(page_number))
def paragraph(text,y,width=PW-60,size=11):
    words=text.split();line='';pdf.setFont('Helvetica',size);pdf.setFillColorRGB(.15,.15,.15)
    for word in words:
        test=(line+' '+word).strip()
        if pdf.stringWidth(test,'Helvetica',size)>width:
            pdf.drawString(30,y,line);y-=size*1.4;line=word
        else:line=test
    if line:pdf.drawString(30,y,line);y-=size*1.4
    return y-8
def picture(path,x,y,w,h):
    im=Image.open(path);iw,ih=im.size;factor=min(w/iw,h/ih);dw,dh=iw*factor,ih*factor
    pdf.drawImage(ImageReader(im),x+(w-dw)/2,y+(h-dh)/2,dw,dh)
def pairrow(item,y,h):
    pdf.setFillColorRGB(.075,.23,.17);pdf.setFont('Helvetica-Bold',11)
    pdf.drawString(30,y+h+23,f"Page {item['folio']} - {item['label']}")
    width=(PW-80)/2
    for k,label in [('before','Current review'),('after','Proposed correction')]:
        x=30 if k=='before' else PW/2+10
        pdf.setFont('Helvetica',9);pdf.setFillColorRGB(.3,.3,.3);pdf.drawString(x,y+h+9,label)
        picture(item[k],x,y,width,h)

page('Rendering review and comparison pairs','Backups verified. Four isolated proofs; no changes to the complete book PDF.')
y=PH-88
for text in [
 'The background-colour conversion explains most of the recurring borders, separators and pale image fringes. The grub inset also has a checkerboard in its original source image.',
 'These four trials rebuild the graphics from the original PDF layers and retain the current native lettering. The original encoded illustration colours are preserved. Only the season-symbol coverage and the neutral backdrop inside the grub inset receive targeted opacity masks.',
 'Review the overall appearance as well as the edges: recompositing original RGB artwork can look slightly different from the flattened CMYK version. The proposed PDFs are visual review proofs, not final printer-ready exports.',
 'This pack contains four full-page pairs, 18 image-placement pairs and six enlarged page-detail pairs. Every raster illustration placement on the four trial pages is included, even where the visible change is slight.',
 'The original images, complete PDFs and earlier CSS are backed up. Text, font names and character positions match the current review on all four pages. No crop advice, page numbering or layout has been changed.',
 'The generated cleanup experiment was rejected because it altered the artwork. It is not used in these proofs.'
]:y=paragraph(text,y)
pdf.showPage()
page('Whole-book sweep','All 170 pages screened at overview scale; all 129 recoloured pages inventoried.')
y=PH-83
for k,v in groups.items():y=paragraph(f'{k}: {len(v)} pages in the recolouring pass.',y,size=10)
y=paragraph('Additional findings: old colours remain in some calendar blocks and inactive Core Needs indicators. Planting illustrations and Troubles leaves/roots show similar pale edge remnants in several palettes.',y)
y=paragraph('The right-hand line on page 110 comes from a shifted bleed strip and a sliver of the original page backdrop. Similar strip resources occur on 85 pages, but a resource can be fully clipped: this is a check list, not 85 confirmed visible faults.',y)
y=paragraph('No additional missing photograph was apparent in the overview of the title, introduction, section dividers and Techniques pages. This is screening rather than pixel-level certification; print brightness and resolution work remain separate.',y)
y=paragraph('Only pages 10, 71, 81 and 110 have proposed corrections in this pack. Other recurring instances are recorded for a consistent follow-on pass after review.',y)
pdf.showPage()
for f in names:
    page(f'Page {f} - {names[f]}','Current review on the left; proposed correction on the right. Zoom in for detailed inspection.')
    picture(O/f'before-{f}.png',25,32,PW/2-37,PH-100)
    picture(O/f'after-{f}.png',PW/2+12,32,PW/2-37,PH-100)
    pdf.showPage()
for collection,title in [(pairs,'Image comparison pairs'),(detailpairs,'Page graphics comparison pairs')]:
    for start in range(0,len(collection),2):
        page(title,'Same page region and scale within each pair. Current review left; proposed correction right.')
        for j,item in enumerate(collection[start:start+2]):pairrow(item,PH-287-j*244,183)
        pdf.showPage()
pdf.save()
assert len(PdfReader(target).pages)==18
edge=Image.open(C/'110-detail-05-after.png').convert('RGB')
assert edge.getcolors(maxcolors=1)==[(edge.width*edge.height,(250,243,246))], 'Residual right-margin line'
calendar=np.array(Image.open(C/'10-detail-01-after.png').convert('RGB'))
orange=(calendar[:,:,0]>250)&(calendar[:,:,1]>=116)&(calendar[:,:,1]<=124)&(calendar[:,:,2]>=27)&(calendar[:,:,2]<=35)
assert orange.sum()>1000, 'Calendar harvest orange must retain its semantic meaning'
v=json.loads((D/'VERIFICATION.json').read_text())
v['renderChecks']={'rightMarginUniformPaper':True,'harvestOrangeRetained':True,'comparisonPages':18,'imagePlacementPairs':18}
(D/'VERIFICATION.json').write_text(json.dumps(v,indent=2)+'\n')
print(target,flush=True)
print('Verified text geometry, font names, image streams, backups and unchanged full review.',flush=True)
