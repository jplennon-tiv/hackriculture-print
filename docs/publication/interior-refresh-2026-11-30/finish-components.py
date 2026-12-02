"""Finish dependent native components after the palette receipt is committed."""
from pathlib import Path
import subprocess,sys,time
D=Path(__file__).resolve().parent;R=D.parents[2];O=R/'output/pdf/interior-refresh-2026-11-30'
while not (D/'palette/DELIVERY.json').exists():time.sleep(3)
steps=[['palette/fix-title-dots.py'],['palette/check-title-dots.py'],['palette/check-preservation.py'],['add-oriental-note.py',str(O/'palette/Vegetable-Guru-Colour-Components.pdf'),'60',str(O/'Oriental-Leaves-Rotation-Note.pdf')],['assemble.py']]
for args in steps:
 print('Starting',args[0],flush=True)
 subprocess.run([sys.executable,str(D/args[0]),*args[1:]],cwd=R,check=True)
print('Native full interior assembled.',flush=True)
