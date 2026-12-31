import bpy,sys,os
os.makedirs('/tmp/mpfbuser',exist_ok=True)
bpy.utils.extension_path_user=lambda *a,**k:'/tmp/mpfbuser'
sys.path.insert(0,'/home/claude/mh/mpfb2/src')
import mpfb
P={'mpfb_shelf_label':'MPFB','mpfb_codependency':False}
def gp(n):
  if n in P:return P[n]
  return '' if any(k in n for k in('data','path','label','root')) else False
mpfb.get_preference=gp
