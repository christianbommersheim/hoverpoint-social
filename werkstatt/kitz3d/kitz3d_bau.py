# Einstieg (jedes 2. Bild gerechnet) auf 30 Bilder/s ergänzen, alles in Reihenfolge nach kz/ verlinken
import os,glob,subprocess,shutil
B='/home/claude/b3/outk/';Z='/tmp/kzi/';shutil.rmtree(Z,ignore_errors=True);os.makedirs(Z+'o')
half=[f for f in range(1,1181,2) if os.path.exists(f'{B}f{f:04d}.jpg') and not os.path.exists(f'{B}f{f+1:04d}.jpg') and f<217]
last=half[-1]+2
for i,f in enumerate(half+[last,last+2,last+4]):os.symlink(f'{B}f{f:04d}.jpg',f'{Z}{i+1:04d}.jpg')
subprocess.run(f'ffmpeg -v error -framerate 15 -i {Z}%04d.jpg -vf "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none" -q:v 2 -start_number 1 {Z}o/%04d.jpg',shell=True,check=True)
for p in glob.glob('kz/*'):os.remove(p)
miss=[]
for f in range(1,1181):
  p=f'{B}f{f:04d}.jpg'
  if not os.path.exists(p):p=f'{Z}o/{f:04d}.jpg'
  if not os.path.exists(p):miss.append(f);continue
  os.symlink(p,f'kz/f{f:04d}.jpg')
print('ergänzt bis',last,'fehlen',miss[:20],len(miss))
