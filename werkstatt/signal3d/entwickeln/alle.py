# alle.py ein-ordner aus-ordner : entwickelt alle fertigen EXR, überspringt vorhandene
import sys,os,glob
sys.path.insert(0,'/home/claude/b3/kino');from entw import lauf
a,b=sys.argv[1:3];os.makedirs(b,exist_ok=True);J=[]
for p in sorted(glob.glob(a+'/f*.exr')):
  n=os.path.basename(p)[:-4];q=f'{b}/{n}.jpg'
  if not os.path.exists(q):J.append((os.path.abspath(p),q,int(n[1:])/24,724,1286))
print(len(J));lauf(J)
