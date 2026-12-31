# Traktor mit Frontmähwerk, eigene Form, in Metern -> traktor.blend. Vorn = -Y
import bpy,math,random,bmesh
from mathutils import Vector,Matrix
sq=open('/home/claude/mh/drohne.py').read()
i=sq.index('bpy.ops.wm.read');j=sq.index('\nMt=dict(\n');exec(sq[i:j])
Mt=dict(lack=mat('t_lack','#2F6B3A',.32,coat=.6,sc=3,am=.06),dunkel=mat('t_dunkel','#1C2022',.55,sc=12,am=.15),gummi=mat('t_gummi','#17181A',.88,sc=20,am=.2,bump=.3,bs=60),felge=mat('t_felge','#C9B24A',.4,sc=9,am=.08),glas=mat('t_glas','#1B2A2E',.05,coat=1),stahl=mat('t_stahl','#8F979A',.35,me=.9,sc=14,am=.1),maeh=mat('t_maeh','#B5482A',.45,sc=5,am=.1),licht=mat('t_licht','#FFE3B0',.3,em=60))
i=sq.index('TEILE=[]');j=sq.index('# ---- Rumpf');exec(sq[i:j])
def rad(x,y,r,b,ns):
  # Reifen mit Stollen, Felge
  Q=[]
  for a in range(25):
    t=math.pi*a/24;Q.append(((x-b/2*math.cos(t)*1.0,y,r),Y,Z,r*(.80+.16*math.sin(t)**.5),r*(.80+.16*math.sin(t)**.5),r*(.80+.16*math.sin(t)**.5),2))
  loft('reifen',Q,'gummi',N=72,su=0)
  for k in range(ns):
    for s in(-1,1):
      t=2*math.pi*(k+(.5 if s>0 else 0))/ns;o=rbox('stolle',(x+s*b*.24,y+math.sin(t)*r*.965,r+math.cos(t)*r*.965),(b*.52,r*.055,r*.085),'gummi',.012,(-t,0,s*.55),2)
  zyl('felge',(x+(b*.36 if x>0 else -b*.36),y,r),r*.62,b*.2,'felge',(0,math.pi/2,0),.02);zyl('nabe',(x+(b*.5 if x>0 else -b*.5),y,r),r*.16,.10,'dunkel',(0,math.pi/2,0),.01)
for x in(-1,1):rad(x*.88,.95,.88,.52,20);rad(x*.86,-1.35,.62,.42,18)
# Haube, Kühler, Kabine
loft('haube',[((0,-1.85,1.18),X,Z,.33,.24,.42,4),((0,-1.72,1.20),X,Z,.39,.32,.46,4),((0,-1.0,1.27),X,Z,.42,.36,.46,4),((0,-.12,1.34),X,Z,.44,.38,.46,4)],'lack',su=2)
rbox('grill',(0,-1.86,1.12),(.50,.06,.50),'dunkel',.03);rbox('rahmen',(0,-.5,.72),(.55,2.3,.34),'dunkel',.05)
for k in range(5):rbox('lamelle',(0,-1.895,.94+k*.085),(.46,.012,.018),'stahl',.004,seg=2)
rbox('kab_u',(0,.62,1.16),(1.30,1.30,.62),'lack',.10)
rbox('glas',(0,.60,1.92),(1.36,1.26,1.02),'glas',.10)
for x in(-1,1):
  for y in(.0,1.2):rbox('holm',(x*.67,y,1.92),(.07,.07,1.08),'dunkel',.02)
  loft('kotfl',[((x*.88,.95-1.0*math.cos(t),.90+.98*math.sin(t)),X,Vector((0,-math.cos(t),math.sin(t))),.30,.03,.03,4) for t in [math.pi*(.12+.70*k/12) for k in range(13)]],'lack',N=20)
  rbox('spiegel',(x*1.02,-.12,2.05),(.20,.05,.30),'dunkel',.03);zyl('spa',(x*.85,-.08,2.05),.014,.36,'dunkel',(0,math.pi/2,0));rbox('tritt',(x*.72,.05,.62),(.26,.30,.04),'dunkel',.01)
  zyl('sw',(x*.27,-1.87,1.36),.085,.05,'licht',(math.pi/2,0,0),.01);zyl('dach_l',(x*.50,-.06,2.42),.065,.05,'licht',(math.pi/2,0,0),.01)
rbox('dach',(0,.60,2.50),(1.46,1.46,.15),'lack',.06);zyl('ausp',(.50,-.25,1.95),.045,1.1,'dunkel');zyl('rundum',(-.45,.9,2.64),.06,.14,'maeh')
# Mähwerk vorn
rbox('mw_arm',(0,-2.25,.60),(.60,.75,.12),'dunkel',.03);rbox('mw_h',(0,-2.80,.52),(2.95,.62,.10),'maeh',.04);rbox('mw_t',(0,-3.08,.30),(2.95,.05,.40),'maeh',.02);rbox('mw_b',(0,-2.85,.13),(2.90,.42,.09),'stahl',.03)
for x in(-1,1):rbox('mw_s',(x*1.49,-2.80,.32),(.05,.66,.46),'maeh',.02)
for k in range(7):zyl('teller',(-1.24+k*.413,-2.90,.10),.20,.03,'stahl')
W=D.objects.new('TRAKTOR',None);S.collection.objects.link(W)
for o in list(S.objects):
  if o.parent is None and o is not W:o.parent=W
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/mh/traktor.blend');print('FERTIG')
