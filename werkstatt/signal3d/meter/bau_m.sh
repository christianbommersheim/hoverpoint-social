set -e
cd /home/claude/b3; python3 kino/alle.py outsm outsm_j | tail -1
python3 /tmp/hell.py; python3 - <<'P'
import os,glob
d='/home/claude/b3/outsm_j';a,b=473,518
for i,f in enumerate(range(a,b+1)):
  u=(i+1)/(b-a+1);u=u*u*(3-2*u);s=round(472-u*(472-90));p=f'{d}/f{f:04d}.jpg'
  if os.path.lexists(p):os.remove(p)
  os.symlink(f'{d}/f{s:04d}.jpg',p)
fe=[f for f in range(1,976) if not os.path.exists(f'{d}/f{f:04d}.jpg')];print('fehlend',fe[:10],len(fe));assert not fe
P
cd /home/claude/rw; rm -f sgk/*; for f in /home/claude/b3/outsm_j/*.jpg; do ln -s $f sgk/; done
bash fertig24.sh signal3d_k signal3d Hoverpoint-Reel-Kein-Signal-3D.mp4; echo FERTIG
