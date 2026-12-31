# EINST=B|A|C|W|H|D python3 probe.py  (ein Bild) oder python3 probe.py alle  (holt Vorlagen, verteilt auf die Karten)
# Umgebung: W Breite, SP Strahlen, RAUSCH, GPU=1, ZIEL Ausgabeordner, HIMMEL 4k|8k
import os,sys,subprocess,time
HI_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HI_)
def vorlagen():
  os.makedirs('/home/claude/ph',exist_ok=True);L=[('hdri','abandoned_tank_farm_05',os.environ.get('HIMMEL','4k')),('hdri','poly_haven_studio','4k')]
  L+=[('tex',n,r) for n,r in(('american_walnut_veneer','4k'),('leather_white','2k'),('brick_wall_006','4k'),('concrete_wall_008','2k'),('asphalt_02','4k'),('gravel_floor','1k'),('bitumen','4k'),('brown_mud_leaves_01','2k'),('concrete_pavers','2k'))]
  L+=[('model',n,'2k') for n in('desk_lamp_arm_01','modified_thermos','potted_plant_04','binder_notebook','stationery_supplies','exterior_aircon_unit','utility_box_01','security_light','modular_chainlink_fence')]
  for a,n,r in L:
    m=f'/home/claude/ph/{n}/.fertig_{r}'
    if not os.path.exists(m):subprocess.run([sys.executable,HI_+'/hol.py',a,n,r],cwd='/home/claude/ph',check=True);open(m,'w').write('1')
if len(sys.argv)>1:
  vorlagen();K=sys.argv[2].split(',') if len(sys.argv)>2 else list('BACWHD');n=int(os.environ.get('CLOUD_RUN_TASK_COUNT',1));i=int(os.environ.get('CLOUD_RUN_TASK_INDEX',0));r=0
  for k in K[i::n]:r|=subprocess.run([sys.executable,HI_+'/probe.py'],env=dict(os.environ,EINST=k)).returncode
  sys.exit(r)
t0=time.time();exec(open(HI_+'/grund.py').read())
E=os.environ['EINST'];exec(open(HIER+('/buero.py' if E in'ABC' else '/werk.py')).read());print('Aufbau %.0f s'%(time.time()-t0),flush=True);rechnen(E,EXP)
