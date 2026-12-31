# Reel „Wer fliegt morgen?“: python3 film.py probe T,T,… | alle | schnitt   (EINST=X BILDER=… intern)
# Umgebung: W Breite, SP Strahlen, RAUSCH, GPU=1, ZIEL Ausgabeordner, HIMMEL 4k|8k. Bild f zeigt Sekunde (f-1)/24
import os,sys,subprocess,time
HI_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HI_)
TD=4*1.96721;PLAN=dict(B=(0,3.90),A=(3.90,TD),K=(TD,13.85),C=(13.85,20.05),P=(20.05,24.45),S=(24.45,28.10),H=(28.10,31.10),D=(31.10,35.35),W=(35.35,944/24));REIHE='BAKCPSHDW'
def bilder(k):a,b=PLAN[k];return range(round(a*24)+1,round(b*24)+1)
def vorlagen():
  os.makedirs('/home/claude/ph',exist_ok=True);L=[('hdri','abandoned_tank_farm_05',os.environ.get('HIMMEL','4k')),('hdri','poly_haven_studio','4k')]
  L+=[('tex',n,r) for n,r in(('american_walnut_veneer','4k'),('leather_white','2k'),('brick_wall_006','4k'),('concrete_wall_008','2k'),('asphalt_02','4k'),('gravel_floor','4k'),('bitumen','2k'),('brown_mud_leaves_01','2k'),('concrete_pavers','2k'))]
  L+=[('model',n,'2k') for n in('desk_lamp_arm_01','modified_thermos','potted_plant_04','binder_notebook','stationery_supplies','exterior_aircon_unit','utility_box_01','security_light','modular_chainlink_fence')]
  for a,n,r in L:
    m=f'/home/claude/ph/{n}/.fertig_{r}'
    if not os.path.exists(m):subprocess.run([sys.executable,HI_+'/hol.py',a,n,r],cwd='/home/claude/ph',check=True);open(m,'w').write('1')
if 'EINST' not in os.environ:
  A=sys.argv[1];Z=os.environ.get('ZIEL','/tmp/film');os.makedirs(Z,exist_ok=True);n=int(os.environ.get('CLOUD_RUN_TASK_COUNT',1));i=int(os.environ.get('CLOUD_RUN_TASK_INDEX',0));r=0
  if A=='schnitt':
    import shutil;fe=[f for f in range(1,945) if not os.path.exists(f'{Z}/f{f:04d}.jpg')];print('fehlende Bilder',len(fe),fe[:20],flush=True)
    if fe:sys.exit(1)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','24','-i',f'{Z}/f%04d.jpg','-frames:v','944','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','medium','-crf','12','/tmp/roh.mp4'],check=True);shutil.copyfile('/tmp/roh.mp4',f'{Z}/roh.mp4');print('roh',os.path.getsize('/tmp/roh.mp4')//10**6,'MB',flush=True);sys.exit()
  if not os.environ.get('NUR_PLAN'):vorlagen()
  if A=='probe':
    J={}
    for t in map(float,sys.argv[2].split(',')):f=round(t*24)+1;J.setdefault(next(k for k in REIHE if f in bilder(k)),[]).append(f)
    J={k:J[k] for k in sorted(J)[i::n]}
  else:
    L=[(k,f) for k in REIHE for f in bilder(k)];assert len(L)==944
    # Aussenaufnahmen brauchen je Bild laenger: nach Gewicht teilen, zusammenhaengend
    g=dict(B=1,A=1,K=1,C=1,P=1,S=1,H=1.6,D=1.4,W=1.8);s=sum(g[k] for k,_ in L);a=0;J={}
    for k,f in L:
      if int(a/s*n)==i and not os.path.exists(f'{Z}/f{f:04d}.jpg'):J.setdefault(k,[]).append(f)
      a+=g[k]
    print('Karte',i,'von',n,{k:(v[0],v[-1]) for k,v in J.items()},flush=True)
  if os.environ.get('NUR_PLAN'):sys.exit()
  for k,b in J.items():r|=subprocess.run([sys.executable,HI_+'/film.py','x'],env=dict(os.environ,EINST=k,BILDER=','.join(map(str,b)))).returncode
  sys.exit(r)
t0=time.time();EI=os.environ['EINST'];T0,T1=PLAN[EI];exec(open(HI_+'/grund.py').read());exec(open(HIER+('/buero.py' if EI in'BAKCPS' else '/werk.py')).read());F=[int(x) for x in os.environ['BILDER'].split(',')];print('Aufbau',EI,'%.0f s'%(time.time()-t0),len(F),'Bilder',flush=True);rechnen(EI,F,EXP)
