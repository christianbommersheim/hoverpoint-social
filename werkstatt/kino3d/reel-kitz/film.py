# Kitzrettung auf der Grafikkarte: python3 film.py EINSTELLUNG|alle|probe T,T,…|schnitt
# Umgebung: W Breite, SP Strahlen, RAUSCH, ZIEL Ausgabeordner. Szenenbausteine aus kitz_film.py, Welt = Foto-Sonnenaufgang (Poly Haven, CC0), Gras = gescannte Vorlagen
import sys,os,subprocess
HIER=os.path.dirname(os.path.abspath(__file__));os.chdir(HIER);sys.path.insert(0,HIER)
REIHE='ADMEFGHKPZ'
def vorlagen():
  os.makedirs('/home/claude/ph',exist_ok=True)
  for a,n,r in(('hdri','spruit_sunrise',os.environ.get('HIMMEL','16k')),('model','grass_medium_01','2k'),('model','grass_medium_02','2k'),('model','dandelion_01','2k'),('model','weed_plant_02','2k'),('model','celandine_01','2k'),('tex','weathered_planks','2k')):
    m=f'/home/claude/ph/{n}/.fertig_{r}'
    if not os.path.exists(m):subprocess.run([sys.executable,HIER+'/hol.py',a,n,r],cwd='/home/claude/ph',check=True);open(m,'w').write('1')
def himmel_putzen():
  # Stromleitungen aus dem Himmel nehmen: oberhalb der Bäume weichzeichnen, Sonne und Horizont bleiben
  z='/home/claude/ph/spruit_sunrise/sauber2.hdr'
  if os.path.exists(z):return
  import cv2,numpy as np
  i=cv2.imread('/home/claude/ph/spruit_sunrise/spruit_sunrise.hdr',-1).astype(np.float32);H,W=i.shape[:2];k=W/16384;u0,u1=int(.44*W),int(.84*W);t=int(.462*H);g=np.log1p(i[:t,u0:u1]);kl=cv2.resize(g,None,fx=1/16/k,fy=1/16/k,interpolation=cv2.INTER_AREA);kl=cv2.medianBlur(kl,5);kl=cv2.GaussianBlur(kl,(0,0),4);b=np.expm1(cv2.resize(kl,(g.shape[1],g.shape[0]),interpolation=cv2.INTER_CUBIC))
  u=np.linspace(.44,.84,u1-u0);gr=np.interp(u,[.44,.50,.555,.575,.620,.638,.665,.685,.70,.79,.84],[.36,.36,.375,.405,.405,.450,.451,.451,.453,.453,.42])*H   # Grenze je Richtung, knapp über den Baumkronen
  y=np.arange(t)[:,None];m=np.clip((gr[None]-y)/(.004*H),0,1)[...,None].astype(np.float32);m*=np.clip(np.minimum((u-.44)/.01,(.84-u)/.01),0,1)[None,:,None].astype(np.float32);i[:t,u0:u1]=i[:t,u0:u1]*(1-m)+b*m;
  alt=i.copy()
  # Rest: dünne dunkle Linien (Leitungen) und ferne Masten durch Schließen entfernen, dicke Baumkronen bleiben
  def zu(u_a,u_b,y_a,y_b,kw,kh,fu,fy,bl):
    X0,X1,Y0,Y1=int(u_a*W),int(u_b*W),int(y_a*H),int(y_b*H);q=np.log1p(i[Y0:Y1,X0:X1]);e=lambda v:max(1,int(v*k*4)|1)
    c=cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((e(kh),e(kw)),np.uint8));c=cv2.GaussianBlur(c,(0,0),bl*k*4)
    if c.ndim==2:c=c[...,None]
    h,w=q.shape[:2];mx=np.clip(np.minimum(np.arange(w),w-1-np.arange(w))/(fu*k*4),0,1);my=np.clip(np.minimum(np.arange(h),h-1-np.arange(h))/(fy*k*4),0,1);m=(my[:,None]*mx[None])[...,None].astype(np.float32);i[Y0:Y1,X0:X1]=np.expm1(q*(1-m)+c*m)
  for u_,ya,yb,br in((.5793,.458,.4775,.0065),(.594,.460,.503,.0065),(.6092,.464,.503,.0065),(.4545,.425,.4535,.002)):zu(u_-br,u_+br,ya,yb,27 if br>.003 else 9,1,7 if br>.003 else 2,3,2)
  # Leitungen im ganzen Himmelsstück bis knapp über die Baumkronen
  X0,X1,Y0,Y1=int(.565*W),int(.79*W),int(.375*H),int(.487*H);q=np.log1p(i[Y0:Y1,X0:X1]);e=lambda v:int(v*k*4)|1;c=cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((e(13),1),np.uint8));c=cv2.GaussianBlur(c,(0,0),3*k*4);u=np.linspace(.565,.79,X1-X0)
  g2=np.interp(u,[.565,.568,.574,.576,.580,.583,.602,.612,.616,.627,.631,.634,.637,.643,.650,.6615,.6632,.669,.676,.6785,.686,.690,.697,.701,.705,.712,.730,.741,.748,.757,.764,.7685,.776,.783,.790],[.457,.459,.463,.469,.474,.482,.482,.478,.4735,.4725,.470,.4655,.470,.474,.474,.473,.459,.4545,.4545,.472,.466,.465,.464,.458,.463,.464,.467,.463,.4595,.462,.470,.466,.469,.464,.464])*H-Y0+.0007*H
  y=np.arange(Y1-Y0)[:,None];m=np.clip((g2[None]-y)/(.002*H),0,1)*np.clip(y/(.01*H),0,1)*np.clip(np.minimum((u-.565)/.004,(.79-u)/.006),0,1)[None];m=m[...,None].astype(np.float32);i[Y0:Y1,X0:X1]=np.expm1(q*(1-m)+c*m)
  # Sonnenscheibe unverändert lassen, sonst verliert die Szene ihr Licht
  sy,sx=np.unravel_index(np.argmax(cv2.GaussianBlur(alt[int(.40*H):int(.485*H),int(.58*W):int(.62*W)].mean(2),(0,0),2*k*4)),(int(.485*H)-int(.40*H),int(.62*W)-int(.58*W)));sy+=int(.40*H);sx+=int(.58*W);R_=int(.0065*W);yy,xx=np.mgrid[sy-R_:sy+R_,sx-R_:sx+R_];m=np.clip((R_-np.hypot(yy-sy,xx-sx))/(.0025*W),0,1)[...,None].astype(np.float32);f_=np.s_[sy-R_:sy+R_,sx-R_:sx+R_];i[f_]=i[f_]*(1-m)+alt[f_]*m
  b_=np.s_[int(.3*H):H//2,int(.55*W):int(.65*W)];print('Sonne bei',sx/W,sy/H,'Licht vorher/nachher',alt[b_].mean(),i[b_].mean(),flush=True)
  cv2.imwrite(z,i);print('Himmel geputzt',i.shape,flush=True)
if __name__=='__main__' and 'EINST' not in os.environ:
  vorlagen();himmel_putzen();A=sys.argv[1];Zi=os.environ.get('ZIEL','/tmp/film');os.makedirs(Zi,exist_ok=True)
  if A=='schnitt':   # zwei Rohfilme ohne die Wärmebilder 248 bis 307, die kommen am Rechner dazu
    fe=[i for i in range(1,945) if not 248<=i<=307 and not os.path.exists(f'{Zi}/f{i:04d}.jpg')];print('fehlende Bilder',len(fe),fe[:20],flush=True)
    if fe:sys.exit(1)
    import shutil
    for n,a,z in(('roh1',1,247),('roh2',308,944)):
      subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','24','-start_number',str(a),'-i',f'{Zi}/f%04d.jpg','-frames:v',str(z-a+1),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','medium','-crf','12',f'/tmp/{n}.mp4'],check=True);shutil.copyfile(f'/tmp/{n}.mp4',f'{Zi}/{n}.mp4');print(n,os.path.getsize(f'/tmp/{n}.mp4')//10**6,'MB',flush=True)
    sys.exit()
  if A=='probe':
    PL=dict(A=(0,7.869),D=(7.869,10.3),M=(12.8,17.2),E=(17.2,20.8),F=(20.8,24.5),G=(24.5,28.2),H=(28.2,31.3),K=(31.3,33.6),P=(33.6,35.3),Z=(35.3,39.34));J={}
    for t in map(float,sys.argv[2].split(',')):J.setdefault(next(k for k,(a,b) in PL.items() if a<=t<b),[]).append(round(t*24)+1)
    # jede Karte nimmt sich eigene Einstellungen
    ks=sorted(J);n=int(os.environ.get('CLOUD_RUN_TASK_COUNT',1));i=int(os.environ.get('CLOUD_RUN_TASK_INDEX',0));r=0
    for k in ks[i::n]:r|=subprocess.run([sys.executable,HIER+'/film.py','x'],env=dict(os.environ,EINST=k,BILDER=','.join(map(str,J[k])))).returncode
    sys.exit(r)
  if A=='alle':
    # Bilder zusammenhängend auf die Karten verteilen, damit jede Karte nur zwei bis drei Szenen aufbaut
    TD=4*1.96721;PL=dict(A=(0,TD),D=(TD,10.3),M=(12.8,17.2),E=(17.2,20.8),F=(20.8,24.5),G=(24.5,28.2),H=(28.2,31.3),K=(31.3,33.6),P=(33.6,35.3),Z=(35.3,944/24))
    L=[(k,f) for k in REIHE for f in range(round(PL[k][0]*24+1),round(PL[k][1]*24+1))];n=int(os.environ.get('CLOUD_RUN_TASK_COUNT',1));i=int(os.environ.get('CLOUD_RUN_TASK_INDEX',0));L=L[len(L)*i//n:len(L)*(i+1)//n];r=0;print('Karte',i,'von',n,L[0],L[-1],len(L),flush=True)
    for k in REIHE:
      b=[f for q,f in L if q==k and not os.path.exists(f'{Zi}/f{f:04d}.jpg')]
      if b and not os.environ.get('NUR_PLAN'):r|=subprocess.run([sys.executable,HIER+'/film.py','x'],env=dict(os.environ,EINST=k,BILDER=','.join(map(str,b)))).returncode
    sys.exit(r)
  r=0
  for k in(REIHE if A=='alle' else A.split(',')):r|=subprocess.run([sys.executable,HIER+'/film.py','x'],env=dict(os.environ,EINST=k)).returncode
  sys.exit(r)
import time,shutil;t_start=time.time()
sys.argv=['film.py','film'];s=open('kitz_film.py').read()
def r(a,b,n=1):
  global s
  assert a in s,a[:80]
  s=s.replace(a,b,n)
r("/home/claude/b3/signal_m.py",HIER+"/signal_m.py");s=s.replace('/home/claude/b3/tex/',HIER+'/tex/')
s=s.replace("s_[:s_.index('PLAN=dict(')]","s_[:s_.index('PLAN=dict(')].replace('/home/claude/b3/signal_kino.py','"+HIER+"/signal_kino.py')")
# alte Landschaft weg: Gelände, Bäume, Büsche, Grasfliesen, Mulden, Blumen
i=s.index("ge=teil('# ---------- Gelände'");j=s.index("exec(compile(teil('def hole(p,wurzel):'",i);s=s[:i]+"KZ=Vector((0,0,0))\n"+s[j:]
s=s.replace("  if EI in'EFP':mulde(0,-.02,.22,.20,.4)\n","")
# Kameras so drehen, dass nur der schöne Teil des Panoramas zu sehen ist
r("D=[[TD,fe(-.62,-.45,1.10)","D=[[TD,fe(1.62,-.10,1.12)");r("[10.3,fe(-.30,-.55,1.38)","[10.3,fe(1.50,-.22,1.36)")
r("H=[[28.2,fe(-.30,-.95,.44),fe(.10,.05,.27),38,3.2],[31.3,fe(-.14,-.62,.34),fe(.03,-.02,.135),40,4]]","H=[[28.2,fe(.24,-.98,.44),fe(.0,.05,.27),38,3.2],[31.3,fe(.12,-.66,.33),fe(.01,-.02,.135),42,4]]");r("'H':(.36,1.05,0)","'H':(-.95,2.35,0)")
for a_,b_ in(('#4F6A2A','#46562A'),('#6F7E30','#5F6A33'),('#A8935A','#8F8058')):s=s.replace(a_,b_)
i=s.index("li=teil('# ---------- Licht'");j=s.index("if 'SCHIRM' in globals()",i);s=s[:i]+"print('Szene %.0f s'%(__import__('time').time()-t_start),flush=True);exec(open('wiese.py').read());exec(open('licht.py').read())\n"+s[j:]
i=s.index("END=F1;i=q_.index('# ---------- Render')");s=s[:i]+"exec(open('rechnen.py').read())\n"
exec(compile(s,'kitz_film','exec'))
