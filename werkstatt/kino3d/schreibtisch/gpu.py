# Verteilt alle Bilder des Teasers auf die Aufgaben eines Cloud-Run-Jobs.  python3 gpu.py rechnen|schnitt
# Umgebung: ZIEL, FPS, BREITE, STRAHLEN, HOEHE (Film), SZENEN; Aufteilung ueber CLOUD_RUN_TASK_INDEX/COUNT oder TEIL=i/n
import os,sys,subprocess,time,shutil
E=os.environ;PY=sys.executable;HIER='/home/claude/geo';ZIEL=E.get('ZIEL','/home/claude/film');FPS=int(E.get('FPS','12'));B=E.get('BREITE','1280');SP=E.get('STRAHLEN','64');SZ=E.get('SZENEN','zuerich,wind,see').split(',')
LICHT=dict(zuerich=dict(AZ='215',EL='34',EX='0',BW='1000'),wind=dict(AZ='215',EL='34',EX='0',BW='1300'),see=dict(AZ='238',EL='33',EX='.5',HR='170',BW=E.get('WALD','1300')));LAND=dict(zuerich='zuerich',wind='windpark',see='oeschinen')
WE=E.get('WELT','welt')      # wie TISCH, fuer die Weltbilder
TI=E.get('TISCH','tisch')      # Unterordner der Tischbilder, neuer Name = nur den Tisch neu rechnen
def liste():
    q='import sys;sys.path.insert(0,%r);import bpy,weg1 as W;n=int(sys.argv[1]);F=int(sys.argv[2])\nfor f in range(n):\n    k=W.anteil(f/F)\n    if k<1:print("tisch",f)\n    if k>0:print("welt",f)'%HIER;L=[]
    for z in SZ:
        o=subprocess.run([PY,'-c',q,str(27*FPS),str(FPS)],env=dict(E,SZ=z),capture_output=True,text=True,check=True).stdout;p=[(z,a,int(b)) for a,b in (l.split() for l in o.splitlines() if l[:4] in('tisc','welt'))];L+=sorted(p,key=lambda x:(x[1],x[2]))
    return L
def rechnen():
    ti,tn=(int(E['CLOUD_RUN_TASK_INDEX']),int(E['CLOUD_RUN_TASK_COUNT'])) if 'CLOUD_RUN_TASK_INDEX' in E else map(int,E.get('TEIL','0/1').split('/'))
    L=liste();g=[dict(tisch=1.,welt=2.4 if z!='see' else 4.8)[a] for z,a,_ in L];s=sum(g);c=0;M=[]
    for x,w in zip(L,g):
        if ti<=(c+w/2)/s*tn<ti+1:M.append(x)
        c+=w
    if E.get('PROBE'):M=[x for i,x in enumerate(M) if i%max(1,len(M)//int(E['PROBE']))==0]
    fehl=0
    for z in SZ:
        for a in('tisch','welt'):
            O=f'{ZIEL}/{z}/{TI if a=="tisch" else WE}';os.makedirs(O,exist_ok=True);F=[f for q,b,f in M if q==z and b==a and not os.path.exists(f'{O}/{f:04d}.png')]
            if not F:continue
            t=time.time();e=dict(E,SZ=z,SZ1=','.join(map(str,F)),FPS=str(FPS),**LICHT[z]);k=[PY,'tisch.py',B,SP,O,'(0,0,1)','(0,1,0)','25','(0,1,0)'] if a=='tisch' else [PY,'flughafen.py',LAND[z],B,SP,O]
            p=subprocess.Popen(k,cwd=HIER,env=e,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
            for l in p.stdout:
                if any(w in l for w in('BILD','Karte','KEINE','Error','rror:','Baeume')) or l.startswith('  File'):print(z,a,l.rstrip(),flush=True)
            r=p.wait();da=sum(os.path.exists(f'{O}/{f:04d}.png') for f in F);print(f'## {z} {a}: {da}/{len(F)} Bilder in {(time.time()-t)/60:.1f} Minuten, {(time.time()-t)/max(1,da):.1f} s je Bild, Ende {r}',flush=True);fehl+=len(F)-da
    sys.exit(1 if fehl else 0)
def lin():
    "Nur der Flug durch die Linse: 3 x 63 Bilder aussen (LIN=1), 45 Bilder Objektiv"
    ti,tn=(int(E['CLOUD_RUN_TASK_INDEX']),int(E['CLOUD_RUN_TASK_COUNT'])) if 'CLOUD_RUN_TASK_INDEX' in E else map(int,E.get('TEIL','0/1').split('/'));fe=FPS/24;LO=E.get('LINO','lin7');L=[('linse',j,1.) for j in range(round(516*fe)-round(471*fe))]+[(z,f,2. if z!='see' else 4.) for z in SZ for f in range(round(408*fe),round(471*fe))];s=sum(x[2] for x in L);c=0;M=[];fehl=0
    for x in L:
        if ti<=(c+x[2]/2)/s*tn<ti+1:M.append(x)
        c+=x[2]
    for z in['linse']+SZ:
        O=f'{ZIEL}/{z}/{LO}';os.makedirs(O,exist_ok=True);na=(lambda f:f'{O}/linse_{f:04d}.png') if z=='linse' else (lambda f:f'{O}/{f:04d}.png');F=[f for q,f,_ in M if q==z and not os.path.exists(na(f))]
        if not F:continue
        t=time.time();w=','.join(map(str,F));k=[PY,'linse.py',B,str(int(SP)*3),O,w] if z=='linse' else [PY,'flughafen.py',LAND[z],B,SP,O];e=dict(E,FPS=str(FPS)) if z=='linse' else dict(E,SZ=z,SZ1=w,LIN='1',FPS=str(FPS),**LICHT[z]);p=subprocess.Popen(k,cwd=HIER,env=e,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        for l in p.stdout:
            if any(w_ in l for w_ in('BILD','Karte','KEINE','Error','rror:')) or l.startswith('  File'):print(z,'lin',l.rstrip(),flush=True)
        r=p.wait();da=sum(os.path.exists(na(f)) for f in F);print(f'## {z} lin: {da}/{len(F)} Bilder in {(time.time()-t)/60:.1f} Minuten, {(time.time()-t)/max(1,da):.1f} s je Bild, Ende {r}',flush=True);fehl+=len(F)-da
    sys.exit(1 if fehl else 0)
NA,NM=138,32      # Bilder Flug ins Objektiv (makro.py), Bilder aus dem Monitor heraus (tisch.py MON), bei 24 Bildern/s
def makro():
    "Neuer Linsenflug: je Szene NA Bilder makro.py und NM Bilder tisch.py MON. Rundumbilder muessen da sein (pano)"
    ti,tn=(int(E['CLOUD_RUN_TASK_INDEX']),int(E['CLOUD_RUN_TASK_COUNT'])) if 'CLOUD_RUN_TASK_INDEX' in E else map(int,E.get('TEIL','0/1').split('/'));MO=E.get('MAKO','mak14');L=[(z,a,f,1. if a=='mon' else 1.2 if f<80 else 2.2) for z in SZ for a,n in(('mon',NM),('mak',NA)) for f in range(n)];s=sum(x[3] for x in L);c=0;M=[];fehl=0
    for x in L:
        if ti<=(c+x[3]/2)/s*tn<ti+1:M.append(x)
        c+=x[3]
    alt=f'{ZIEL}/zuerich/mak10_mak'      # Flug im Objektiv der Probe passt unveraendert, nur 18 Bilder spaeter
    if 'zuerich' in SZ and ti==0 and os.path.isdir(alt):
        os.makedirs(f'{ZIEL}/zuerich/{MO}_mak',exist_ok=True)
        for f in range(68,120):
            q=f'{ZIEL}/zuerich/{MO}_mak/{f+18:04d}.png'
            if not os.path.exists(q) and os.path.exists(f'{alt}/{f:04d}.png'):shutil.copyfile(f'{alt}/{f:04d}.png',q+'.t');os.replace(q+'.t',q)
    L=[x for x in L if not(x[0]=='zuerich' and x[1]=='mak' and 86<=x[2]<138 and os.path.exists(f'{alt}/{x[2]-18:04d}.png'))];s=sum(x[3] for x in L);c=0;M=[]
    for x in L:
        if ti<=(c+x[3]/2)/s*tn<ti+1:M.append(x)
        c+=x[3]
    for z in SZ:
        for a in('mon','mak'):
            O=f'{ZIEL}/{z}/'+('mon11' if a=='mon' else f'{MO}_mak');os.makedirs(O,exist_ok=True);F=[f for q,b,f,_ in M if q==z and b==a and not os.path.exists(f'{O}/{f:04d}.png')]
            if not F:continue
            t=time.time();w=','.join(map(str,F));e=dict(E,SZ=z,SZ1=w,FPS='24',PANOF=f'{ZIEL}/{z}/{E.get("PANOO","pano9")}/pano.exr',**LICHT[z])
            if a=='mon':e['MON']=str(NM)
            k=[PY,'tisch.py',B,SP,O,'(0,0,1)','(0,1,0)','25','(0,1,0)'] if a=='mon' else [PY,'makro.py',B,str(int(int(SP)*1.6)),O,w];p=subprocess.Popen(k,cwd=HIER,env=e,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
            for l in p.stdout:
                if any(w_ in l for w_ in('BILD','Karte','KEINE','Error','rror:')) or l.startswith('  File'):print(z,a,l.rstrip(),flush=True)
            r=p.wait();da=sum(os.path.exists(f'{O}/{f:04d}.png') for f in F);print(f'## {z} {a}: {da}/{len(F)} Bilder in {(time.time()-t)/60:.1f} Minuten, {(time.time()-t)/max(1,da):.1f} s je Bild, Ende {r}',flush=True);fehl+=len(F)-da
    sys.exit(1 if fehl else 0)
def pano():
    "Rundumbilder der drei Landschaften fuer makro.py"
    for z in SZ:
        O=f'{ZIEL}/{z}/{E.get("PANOO","pano9")}';os.makedirs(O,exist_ok=True)
        if os.path.exists(f'{O}/klein.hdr'):continue
        r=subprocess.run([PY,'flughafen.py',LAND[z],'1920',SP,O],cwd=HIER,env=dict(E,SZ=z,PANO=E.get('PANO','10240'),SZ1='0',FPS='24',**LICHT[z]),capture_output=True,text=True);print(z,(r.stdout+r.stderr)[-600:],os.listdir(O),flush=True)
def see_neu():
    "Urlaubsszene Lungernsee und die neuen Uebergaenge fuer Wind und See. Ordner welt7, tisch7, was7, auf7, bla7_w, bla7_t"
    ti,tn=(int(E['CLOUD_RUN_TASK_INDEX']),int(E['CLOUD_RUN_TASK_COUNT'])) if 'CLOUD_RUN_TASK_INDEX' in E else map(int,E.get('TEIL','0/1').split('/'));LI=dict(AZ='130',EL='40',EX='.35',HR='65');D7=alle7();NUR=E.get('NUR','').split(',') if E.get('NUR') else list(D7);L=[(k,f) for k in D7 if k in NUR for f in D7[k][1]]
    if E.get('JEDES'):L=[x for i,x in enumerate(L) if x[1]%int(E['JEDES'])==0]
    ge=dict(a=4,b=4,c=2,d=4,e=4,was=1.5,auf=1,tisch=1,bw=1.6,bt=1);s=sum(ge[k] for k,_ in L);c=0;M=[];fehl=0
    for x in L:
        if ti<=(c+ge[x[0]]/2)/s*tn<ti+1:M.append(x)
        c+=ge[x[0]]
    TA=['(0,0,1)','(0,1,0)','25','(0,1,0)']
    for k in D7:
        O=f'{ZIEL}/{D7[k][0]}';F=[f for a,f in M if a==k and not os.path.exists(f'{O}/{f:04d}.png')]
        if not F:continue
        os.makedirs(O,exist_ok=True);w=','.join(map(str,F));t=time.time()
        if k in'abcde':q,e=[PY,'flughafen.py','lungern',B,SP,O],dict(LI,SZ='see',SCH='' if k=='a' else k,BW=dict(a='1300',b='600',c='60',d='1100',e='900')[k])
        elif k=='was':q,e=[PY,'wasser.py',B,SP,O,w],{}
        elif k=='bw':q,e=[PY,'flughafen.py','windpark',B,SP,O],dict(LICHT['wind'],SZ='wind',BLATT='1')
        else:q=[PY,'tisch.py',B,SP,O]+TA;e=dict(tisch=dict(SZ='see',EX='.5'),auf=dict(SZ='see',EX='.5',MODUS='see',MON='36'),bt=dict(SZ='wind',EX='0',MODUS='blatt',MON='52'))[k]
        p=subprocess.Popen(q,cwd=HIER,env=dict(E,SZ1=w,FPS='24',**e),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        for l in p.stdout:
            if any(w_ in l for w_ in('BILD','Karte','KEINE','Error','rror:')) or l.startswith('  File'):print(k,l.rstrip(),flush=True)
        r=p.wait();da=sum(os.path.exists(f'{O}/{f:04d}.png') for f in F);print(f'## {k}: {da}/{len(F)} Bilder in {(time.time()-t)/60:.1f} Minuten, {(time.time()-t)/max(1,da):.1f} s je Bild, Ende {r}',flush=True);fehl+=len(F)-da
    sys.exit(1 if fehl else 0)
def alle7():
    q='import sys;sys.path.insert(0,%r);import bpy,weg1 as W\nfor f in range(648):\n    k=W.anteil(f/24)\n    if k<1 and (f<200 or f>=451):print("tisch",f)\n    if k>0 and f<168:print("welt",f)'%HIER;o=[l.split() for l in subprocess.run([PY,'-c',q],env=dict(E,SZ='see'),capture_output=True,text=True,check=True).stdout.splitlines() if l[:4] in('tisc','welt')];R=range
    return dict(a=('see/welt7',[int(f) for a,f in o if a=='welt']),b=('see/welt7',R(168,238)),c=('see/welt7',R(238,291)),d=('see/welt7',R(291,375)),e=('see/welt7',R(375,402)),was=('see/was7',R(28)),auf=('see/auf7',R(36)),tisch=('see/tisch7',[int(f) for a,f in o if a=='tisch']),bw=('wind/bla7_w',R(408,464)),bt=('wind/bla7_t',R(52)))
def schnitt():
    MO=E.get('MAKO','mak14');fl=[f'{z}/{a}/{f}' for z in['zuerich'] for a,n in(('mon',NM),('mak',NA)) for f in range(n) if not os.path.exists(f'{ZIEL}/{z}/'+('mon11' if a=='mon' else f'{MO}_mak')+f'/{f:04d}.png')]
    f=[x for x in liste() if x[0]!='see' and (x[1]=='tisch' or x[2]<408*FPS//24) and not os.path.exists(f'{ZIEL}/{x[0]}/{TI if x[1]=="tisch" else WE}/{x[2]:04d}.png')]+([] if 'BIS' in E else [(a,i) for a,F in alle7().values() for i in F if not os.path.exists(f'{ZIEL}/{a}/{i:04d}.png')]);print('fehlende Bilder',len(f),f[:10],'Linsenflug',len(fl),fl[:10],flush=True)
    if (f or fl) and 'VON' not in E:sys.exit(1)
    subprocess.run([PY,'schnitt.py','/tmp/film.mp4','/home/claude/geo/musik.mp3'],cwd=HIER,env=dict(E,BILDER=ZIEL),check=True);import shutil;shutil.copyfile('/tmp/film.mp4',f'{ZIEL}/'+E.get('FILM','teaser.mp4'));print('FERTIG',E.get('FILM','teaser.mp4'),os.path.getsize('/tmp/film.mp4')//1000000,'MB',flush=True)
{'rechnen':rechnen,'lin':lin,'pano':pano,'makro':makro,'neu':see_neu,'schnitt':schnitt}[sys.argv[1]]()
