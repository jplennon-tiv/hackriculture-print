from pathlib import Path
import json,subprocess,time
from PIL import Image
R=Path('/Users/johnlennon/Documents/web_site/hackriculture-print');T=Path(__file__).resolve().parent;O=R/'output/pdf/remaining-upscayl-2026-12-04'
for j in json.loads((T/'JOBS.json').read_text()):
 out=R/j['output'];assert not out.exists(),out
 cmd=['/Applications/Upscayl.app/Contents/Resources/bin/upscayl-bin','-i',str(R/j['input']),'-o',str(out),'-s',str(j['scale']),'-m','/Applications/Upscayl.app/Contents/Resources/models','-n','high-fidelity-4x','-f','png','-c','0']
 print('Starting',j['name'],flush=True);start=time.monotonic()
 with (O/'logs'/f"{j['name']}.log").open('w') as f:subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,check=True)
 im=Image.open(out);assert list(im.size)==[v*j['scale'] for v in j['pixels']]
 print('Completed',j['name'],im.size,round(time.monotonic()-start,1),'seconds',flush=True)
print('All seven outputs complete',flush=True)
