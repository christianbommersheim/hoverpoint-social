import sys,os
sys.path.insert(0,'/home/claude/b3/kino');from entw import lauf,LOOK
for a,b,ex in((399,472,1.95),(169,254,1.42)):
  J=[(f'/home/claude/b3/outsm/f{f:04d}.exr',f'/home/claude/b3/outsm_j/f{f:04d}.jpg',f/24,724,1286) for f in range(a,b+1)]
  if len(sys.argv)>1:J=[J[len(J)//2]]
  lauf(J,dict(LOOK,ex=ex))
