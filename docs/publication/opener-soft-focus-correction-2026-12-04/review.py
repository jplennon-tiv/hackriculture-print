from pathlib import Path
import json,io,hashlib
from PIL import Image,ImageOps,ImageDraw
import pypdfium2 as pdfium
from pypdf import PdfReader
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
R=Path('/Users/johnlennon/Documents/web_site/hackriculture-print');O=R/'output/pdf/opener-soft-focus-correction-2026-12-04';P=O/'previews';P.mkdir(exist_ok=True);old=json.loads((R/'docs/publication/remaining-upscayl-2026-12-04/REVIEW.json').read_text());new=json.loads((O/'COMPONENTS.json').read_text());MM=72/25.4
pdf=O/'Vegetable-Guru-Soft-Focus-Corrections-Review.pdf';assert not pdf.exists();c=canvas.Canvas(str(pdf),pagesize=(420*MM,297*MM),pageCompression=1,invariant=1);c.setTitle('The Vegetable Guru - restored soft-focus backgrounds')
def render(path,scale=2.5,index=0):
 d=pdfium.PdfDocument(str(path));p=d[index];b=p.render(scale=scale);im=b.to_pil().convert('RGB').copy();b.close();p.close();d.close();return im
def jpg(im):
 b=io.BytesIO();im.save(b,format='JPEG',quality=96,subsampling=0);b.seek(0);return ImageReader(b)
regions={'Vegetable-Guides-7':(770,0,1105,450),'Vegetable-Troubles-97':(710,0,1120,390)}
for rec in new:
 name=rec['name'];before=next(r for r in old['components'] if r['name']==name);j=rec['images'][0];b=render(R/before['path']);a=render(R/rec['path']);a.save(P/f'{name}-Corrected-Page.png');c.setFont('Helvetica-Bold',14);c.drawString(15*MM,283*MM,name.replace('-',' '));c.setFont('Helvetica',10);c.drawString(15*MM,276*MM,'Rejected Upscayl version');c.drawString(215*MM,276*MM,'Corrected - original pixels, cubic enlargement')
 for x,im in [(15,b),(215,a)]:c.drawImage(jpg(im),x*MM,30*MM,width=185*MM,height=240*MM)
 c.setFont('Helvetica',9);c.drawString(15*MM,21*MM,'Soft focus restored; no AI reconstruction, sharpening or added blur. Native text and layout unchanged.');c.drawString(15*MM,15*MM,'Actual page size at 100% print scale. Enlargement adds pixels, not newly recovered photographic detail.');c.showPage()
 box=regions[name];w,h=box[2]-box[0],box[3]-box[1];files=[R/j['input'],R/j['rejectedOutput'],R/j['output']];labels=['Original source','Rejected Upscayl','Corrected enlargement'];c.setFont('Helvetica-Bold',14);c.drawString(15*MM,280*MM,name.replace('-',' ')+' - soft-focus background detail');panel=Image.new('RGB',(1230,580),'white');draw=ImageDraw.Draw(panel)
 for idx,(file,label) in enumerate(zip(files,labels)):
  im=Image.open(file).convert('RGB');scale=1 if idx==0 else 3;crop=im.crop(tuple(v*scale for v in box));view=crop.resize((400,round(400*h/w)),Image.Resampling.BICUBIC);panel.paste(view,(idx*410,35));draw.text((idx*410+4,10),label,fill='black');height=120*h/w;y=250-height;c.setFont('Helvetica',11);c.drawString((15+idx*135)*MM,258*MM,label);c.drawImage(jpg(view),(15+idx*135)*MM,y*MM,width=120*MM,height=height*MM)
 c.setFont('Helvetica',10);c.drawString(15*MM,35*MM,'All three show the same area at the same size. The corrected version preserves the original blur.');c.drawString(15*MM,28*MM,'Original detail remains approximately '+str(round(j['ppiBefore'][0],1))+' ppi; delivered pixel density is '+str(round(j['ppiAfter'][0],1))+' ppi.');c.showPage();panel.save(P/f'{name}-Background-Comparison.png')
 # The two opening pages remain rectos, facing blank pages in the approved book.
 blank=render(R/'output/pdf/interior-corrected-refresh-2026-11-30/Vegetable-Guru-Interior-Corrected-2026-11-30.pdf',scale=2,index=rec['folio']-2);page=render(R/rec['path'],scale=2);spread=Image.new('RGB',(blank.width+page.width+16,max(blank.height,page.height)+30),'#ddd');spread.paste(blank,(0,30));spread.paste(page,(blank.width+16,30));ImageDraw.Draw(spread).text((10,8),f"Logical {rec['folio']-1}-{rec['folio']}; physical {rec['folio']+1}-{rec['folio']+2}",fill='black');spread.save(P/f"Facing-{rec['folio']-1}-{rec['folio']}.png")
c.save();assert len(PdfReader(pdf).pages)==4
board=Image.new('RGB',(1200,850),'#ddd');draw=ImageDraw.Draw(board)
for i in range(4):
 im=ImageOps.contain(render(pdf,scale=.6,index=i),(580,390));x=i%2*600;y=i//2*425;board.paste(im,(x+10,y+25));draw.text((x+10,y+8),str(i+1),fill='black')
board.save(P/'Review-PDF-Contact-Sheet.png')
print(json.dumps({'path':str(pdf.relative_to(R)),'sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'bytes':pdf.stat().st_size,'pages':4},indent=2))
