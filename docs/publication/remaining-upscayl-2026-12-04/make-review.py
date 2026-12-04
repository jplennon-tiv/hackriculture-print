from pathlib import Path
import json,hashlib,io,math
import pypdfium2 as pdfium
from pypdf import PdfReader
from PIL import Image,ImageOps,ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
R=Path('/Users/johnlennon/Documents/web_site/hackriculture-print');T=Path(__file__).resolve().parent;O=R/'output/pdf/remaining-upscayl-2026-12-04';P=O/'previews';records=json.loads((O/'COMPONENTS.json').read_text());jobs=json.loads((T/'JOBS.json').read_text());MM=72/25.4

def render(path,index=0,scale=2.5):
 doc=pdfium.PdfDocument(str(path));page=doc[index];bitmap=page.render(scale=scale);im=bitmap.to_pil().convert('RGB').copy();bitmap.close();page.close();doc.close();return im

def jpg(im):
 b=io.BytesIO();im.save(b,format='JPEG',quality=96,subsampling=0);b.seek(0);return ImageReader(b)

def thumb(im,wh):return ImageOps.contain(im,wh,Image.Resampling.LANCZOS)

pdf=O/'Vegetable-Guru-Remaining-Uplifts-Before-After.pdf';assert not pdf.exists();c=canvas.Canvas(str(pdf),pagesize=(420*MM,297*MM),pageCompression=1,invariant=1);c.setTitle('The Vegetable Guru - remaining Upscayl image uplifts');contact=Image.new('RGB',(1500,1510),'#ececec');draw=ImageDraw.Draw(contact)
for idx,r in enumerate(records):
 before=render(R/r['before']);after=render(R/r['path']);before.save(P/f"{r['name']}-Before.png");after.save(P/f"{r['name']}-After.png")
 c.setFont('Helvetica-Bold',14);c.drawString(15*MM,283*MM,r['name'].replace('-',' '));c.setFont('Helvetica',9);c.drawString(15*MM,276*MM,'Before');c.drawString(215*MM,276*MM,'After - Upscayl High Fidelity')
 for x,im in [(15,before),(215,after)]:c.drawImage(jpg(im),x*MM,30*MM,width=185*MM,height=240*MM);c.setLineWidth(.25);c.rect(x*MM,30*MM,185*MM,240*MM)
 details=', '.join(f"{i['ppiBefore'][0]:.1f} to {i['ppiAfter'][0]:.1f} ppi" for i in r['images']);c.setFont('Helvetica',9);c.drawString(15*MM,20*MM,details+'; native text, layout and framing unchanged.');c.drawString(15*MM,14*MM,'Print at 100% for actual page size. Comparison uses 180 ppi page previews; see enlarged detail sheets.');c.showPage()
 x=(idx%3)*500;y=(idx//3)*755;tile=thumb(after,(480,700));contact.paste(tile,(x+10,y+35));draw.text((x+10,y+10),r['name'],fill='black')
contact.save(P/'Revised-Pages-Contact-Sheet.png')
regions={'Contents-2':(70,190,310,430),'Contents-3':(90,200,340,450),'Vegetable-Guides-7':(350,850,650,1150),'Vegetable-Troubles-97':(400,470,700,770),'Growing-Techniques-139':(670,40,970,340),'Cover-Upper':(700,100,1100,500),'Cover-Lower':(450,150,850,550)}
for k,j in enumerate(jobs):
 old=Image.open(R/j['input']).convert('RGB');new=Image.open(R/j['output']).convert('RGB');rect=regions[j['name']];scaled=tuple(v*j['scale'] for v in rect)
 if j['alpha']:
  alpha=Image.open(R/j['alpha']).convert('L');old.putalpha(alpha);new=Image.open(O/'upscaled'/f"{j['name']}-High-Fidelity-{j['scale']}x-RGBA.png")
 def crop(im,box):
  im=im.crop(box)
  if 'A' in im.getbands():
   back=Image.new('RGBA',im.size,'#f9f4e9');back.alpha_composite(im);im=back.convert('RGB')
  return im.resize((720,720),Image.Resampling.LANCZOS)
 left,right=crop(old,rect),crop(new,scaled);panel=Image.new('RGB',(1480,760),'white');panel.paste(left,(10,35));panel.paste(right,(750,35));d=ImageDraw.Draw(panel);d.text((10,10),j['name']+' - BEFORE',fill='black');d.text((750,10),'AFTER - High Fidelity',fill='black');panel.save(P/f"{j['name']}-Detail.png")
 # Two detail pairs per A3 page; crops shown at identical dimensions.
 row=k%2
 if row==0:
  c.setFont('Helvetica-Bold',14);c.drawString(15*MM,284*MM,'Enlarged image details - before / after')
 y=153 if row==0 else 24;c.setFont('Helvetica',10);c.drawString(15*MM,(y+113)*MM,j['name'].replace('-',' ')+' - same field of view')
 c.drawImage(jpg(left),15*MM,y*MM,width=110*MM,height=110*MM);c.drawImage(jpg(right),135*MM,y*MM,width=110*MM,height=110*MM)
 c.setFont('Helvetica',9);c.drawString(260*MM,(y+80)*MM,f"High Fidelity {j['scale']}x");c.drawString(260*MM,(y+73)*MM,f"Original: {j['pixels'][0]} x {j['pixels'][1]}");c.drawString(260*MM,(y+66)*MM,f"Upscaled: {new.width} x {new.height}");c.drawString(260*MM,(y+52)*MM,'Reconstructed texture; original composition retained.')
 if row==1 or k==len(jobs)-1:c.showPage()
c.save();assert len(PdfReader(pdf).pages)==10
# Actual adjacent-page checks; +2 preliminary pages preserves all parity.
base=R/'output/pdf/interior-corrected-refresh-2026-11-30/Vegetable-Guru-Interior-Corrected-2026-11-30.pdf'
for leftfolio,rightfolio in [(2,3),(6,7),(96,97),(138,139)]:
 ims=[]
 for folio in [leftfolio,rightfolio]:
  r=next((r for r in records if r['folio']==folio),None);ims.append(render(R/r['path'],scale=2) if r else render(base,folio-1,scale=2))
 spread=Image.new('RGB',(ims[0].width+ims[1].width+20,max(im.height for im in ims)+35),'#ddd');spread.paste(ims[0],(0,35));spread.paste(ims[1],(ims[0].width+20,35));d=ImageDraw.Draw(spread);d.text((10,10),f'Actual facing pages: logical {leftfolio}-{rightfolio}; physical {leftfolio+2}-{rightfolio+2}',fill='black');spread.save(P/f'Facing-{leftfolio}-{rightfolio}.png')
print(json.dumps({'comparison':str(pdf.relative_to(R)),'sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'bytes':pdf.stat().st_size,'pages':10,'pagePreviewsPpi':180,'facingPairs':[[2,3],[6,7],[96,97],[138,139]]},indent=2))
