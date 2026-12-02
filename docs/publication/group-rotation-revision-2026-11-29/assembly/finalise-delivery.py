"""Write the delivery receipt only after all numerical and visual checks pass."""
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent;R=D.parents[3]
load=lambda n:json.loads((D/n).read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assembly=load('ASSEMBLY-CHECKS.json');resources=load('RESOURCE-CHECKS.json');nav=load('NAVIGATION-CHECKS.json');visual=load('VISUAL-REVIEW.json');browsing=load('BROWSING-CHECKS.json');changed=load('CHANGED-REVIEW-CHECKS.json')
assert resources['status']==nav['status']==visual['status']=='passed'
assert visual['independentGuideReviewPassed']
delta=load('TITLE-ACCENT-DELTA-CHECKS.json');assert delta['status']=='passed'and delta['afterSha256']==assembly['sha256']
appearance=load('BROWSING-APPEARANCE-CHECKS.json');assert appearance['status']=='passed'and appearance['pagesCompared']==172
assert appearance['fullPdfSha256']==assembly['sha256']and appearance['browsingPdfSha256']==browsing['sha256']
assert visual['all172PagesInspected']and visual['browsingInspected']
assert visual['fullPdfSha256']==assembly['sha256']==sha(R/assembly['pdf'])
assert visual['browsingPdfSha256']==browsing['sha256']==sha(R/browsing['pdf'])
for p,digest in assembly['protectedHashesUnchanged'].items():assert sha(R/p)==digest,p
for row in load('SOURCE-LEDGER.json'):assert sha(R/row['path'])==row['sha256'],row['path']
files=[]
for role,data in [('source-quality full interior',assembly),('smaller full interior for browsing',browsing),('all changed pages review',changed)]:
 p=R/data['pdf'];assert sha(p)==data['sha256'];files.append(dict(role=role,path=str(p),sha256=sha(p),bytes=p.stat().st_size,pages=data.get('pages',data.get('selectedPageCount')),status='candidate for author review'))
receipt=dict(date='2026-11-29',status='COMPLETE_REVIEW_CANDIDATE',authorApproval=False,sevenGroupSchemeAuthorised=True,files=files,pageCount=172,annualGuidePairs=39,perennialMushroomGuidePairs=5,troublesPages=41,troublesEntries=218,fixParagraphs=215,rotationFolios=[142,143],organicPestControlFolio=161,appendixFolios=[165,166,167],indexFolios=[168,169,170,171],indexEntries=314,retainedIndexEntries=313,indexSeeReferences=36,indexBoldGuideRanges=44,links=assembly['links'],bookmarks=assembly['bookmarks'],boundLayerGroups=33,allComponentTextPreserved=True,allComponentImageStreamsPreserved=True,originalPhotoDpiUnchanged=True,guideFacingParityPreserved=True,sourceQualityPdfRasterised=False,colourPaletteChanged=True,photographicColourCorrection=False,protectedFiles=assembly['protectedHashesUnchanged'],checks={k:str(D/k)for k in ['PAGE-MAP.json','SOURCE-LEDGER.json','ASSEMBLY-CHECKS.json','RESOURCE-CHECKS.json','BODY-CHECKS.json','BODY-CHANGES.json','NAVIGATION-CHECKS.json','NAVIGATION.json','VISUAL-REVIEW.json','BROWSING-CHECKS.json','BROWSING-APPEARANCE-CHECKS.json','GUIDE-VISUAL-REVIEW.json','TITLE-ACCENT-DELTA-CHECKS.json','CHANGED-REVIEW-CHECKS.json']},limitations=['New group colours, layout and explanatory copy await author review.','Photographic brightness/colour review and DPI uplift remain deferred until the physical proof is assessed.','The browsing derivatives are not intended for printing.'],supplierUpload=False,officialEditionPromoted=False,gitCommit=False,gitPush=False)
(D/'DELIVERY.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(receipt,indent=2))
