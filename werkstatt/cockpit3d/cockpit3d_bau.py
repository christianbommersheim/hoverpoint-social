# lange Fassung: Bilder in Reihenfolge verlinken; schreibt die Zuordnung Filmzeit -> Szenenzeit
import os,glob,json
B='/home/claude/b3/';WI=[('a',6.1,7.3),('b',8.55,9.75),('c',11.3,12.2),('d',13.45,14.2),('e',14.5,14.95),('f',15.9,17.2),('g',17.9,19.5)]
L=[(p,None) for p in sorted(glob.glob(B+'out2/hook_*.jpg'))];f=119;mk={'T0':len(L)/30}
for n,a,b in WI:
  fa,fb=round(a*30),round(b*30)
  while f<=fa:L.append((f'{B}out/f{f:04d}.jpg',f));f+=1
  mk[n]=len(L)/30;L+=[(p,None) for p in sorted(glob.glob(f'{B}out2/{n}_*.jpg'))];f=fb+1;mk[n+'e']=len(L)/30
while f<=590:L.append((f'{B}out/f{f:04d}.jpg',f));f+=1
for p in glob.glob('b3/*'):os.remove(p)
miss=[p for p,_ in L if not os.path.exists(p)];print(len(L),'Bilder',len(L)/30,'s, fehlen',len(miss));print(json.dumps({k:round(v,2) for k,v in mk.items()}))
for i,(p,_) in enumerate(L):os.symlink(p,f'b3/f{i+1:04d}.jpg')
