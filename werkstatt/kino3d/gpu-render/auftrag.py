# Laeuft in GitHub Actions: liest neue Auftraege (render-auftraege/*.json) und startet, prueft oder holt Laeufe.
import json,os,re,subprocess,sys,zipfile,shutil
PROJ='hoverpoint-backend';REG='europe-west4';JOB='render-gpu';BU='gs://hoverpoint-backend-render';PROBE=os.environ.get('PROBE')=='1'
def sh(*a,ein=None,ok=False):
    print('+',' '.join(a)[:400],flush=True)
    if PROBE and a[0]=='gcloud':return ''
    r=subprocess.run(a,input=ein,text=True,capture_output=True);print(r.stdout[-3000:],r.stderr[-3000:],flush=True)
    if r.returncode and not ok:raise SystemExit(f'Fehler bei: {" ".join(a)[:200]}')
    return r.stdout
def pruefe(b,t):
    if not b:raise SystemExit('Auftrag abgelehnt: '+t)
def pfade_holen(ps):
    # nur die noetigen Dateien aus dem grossen Repo laden
    if os.environ.get('GITHUB_ACTIONS'):sh('git','sparse-checkout','set','--no-cone','/render-auftraege/','/werkstatt/kino3d/gpu-render/',*['/'+p for p in ps])
def ergebnis(name,ordner):
    # Ergebnis auf eigenen Zweig, ersetzt das vorige (blaeht den Hauptzweig nicht auf)
    z='render-ergebnis/'+name
    if PROBE:print('Zweig',z,sorted(os.listdir(ordner)));return
    alt=os.getcwd();T=os.environ.get('GITHUB_TOKEN');u=f"https://x-access-token:{T}@github.com/{os.environ['GITHUB_REPOSITORY']}.git"
    os.chdir(ordner);[sh(*c) for c in(('git','init','-q','-b','e'),('git','config','user.name','render'),('git','config','user.email','render@users.noreply.github.com'),('git','add','-A'),('git','commit','-qm',f'Ergebnis {name}'))]
    r=subprocess.run(['git','push','-f','-q',u,f'e:refs/heads/{z}'],capture_output=True,text=True);os.chdir(alt)
    if r.returncode:raise SystemExit('Hochladen fehlgeschlagen: '+r.stderr.replace(T or '-','***')[-500:])
def lage():
    if PROBE:return []
    L=json.loads(sh('gcloud','run','jobs','executions','list','--job',JOB,'--region',REG,'--project',PROJ,'--limit','25','--format','json') or '[]')
    return [dict(name=e['metadata']['name'],start=e['metadata'].get('creationTimestamp'),ende=e['status'].get('completionTime'),fertig=e['status'].get('succeededCount',0),laeuft=e['status'].get('runningCount',0),fehler=e['status'].get('failedCount',0),aufgaben=e['spec'].get('taskCount')) for e in L]
def start(a,n):
    wdh=a.get('aufgaben',1);pruefe(isinstance(wdh,int) and 1<=wdh<=9,'aufgaben 1 bis 9');mi=a.get('minuten',60);pruefe(isinstance(mi,int) and 1<=mi<=60,'minuten 1 bis 60')
    env={'PAKET':f'pakete/{n}.zip','ZIEL':f'/daten/film-{n}','BEFEHL':a['befehl'],'ORDNER':a.get('ordner','/home/claude'),'LAUF':a.get('lauf','lauf')}
    for k,v in a.get('umgebung',{}).items():pruefe(re.fullmatch('[A-Z][A-Z0-9_]{0,30}',k) and k not in('PAKET','ZIEL'),'umgebung '+k);env[k]=str(v)
    pruefe(not any('~' in v or '\n' in v for v in env.values()),'Zeichen ~ oder Zeilenumbruch')
    if a.get('inhalt'):
        pfade_holen(list(a['inhalt'].values()));p='/tmp/paket.zip'
        with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as f:
            for ziel,q in a['inhalt'].items():
                pruefe(not q.startswith('/') and '..' not in q and '..' not in ziel and os.path.exists(q),'Datei fehlt: '+q)
                if os.path.isdir(q):[f.write(os.path.join(d,x),os.path.join(ziel,os.path.relpath(os.path.join(d,x),q))) for d,_,X in os.walk(q) for x in X]
                else:f.write(q,ziel)
        print('Paket',os.path.getsize(p)//1000,'kB');sh('gcloud','storage','cp',p,f'{BU}/pakete/{n}.zip','--project',PROJ)
    if a.get('paket_datei'):
        q=a['paket_datei'];pruefe(q.endswith('.zip') and not q.startswith('/') and '..' not in q,'paket_datei');pfade_holen([q]);pruefe(os.path.exists(q),'Datei fehlt: '+q);sh('gcloud','storage','cp',q,f'{BU}/pakete/{n}.zip','--project',PROJ)
    if a.get('leeren'):sh('gcloud','storage','rm','-r',f'{BU}/film-{n}','--project',PROJ,ok=True)
    sh('gcloud','run','jobs','execute',JOB,'--region',REG,'--project',PROJ,'--async','--tasks',str(wdh),'--task-timeout',f'{mi}m','--update-env-vars','^~^'+'~'.join(f'{k}={v}' for k,v in env.items()))
def holen(a,n):
    o='/tmp/erg';shutil.rmtree(o,ignore_errors=True);os.makedirs(o)
    S={'laeufe':lage(),'dateien':[x.split('/')[-1] for x in sh('gcloud','storage','ls',f'{BU}/film-{n}/','--project',PROJ,ok=True).split() if not x.endswith((':','/'))]}
    S['bilder']=sum(x.endswith(('.jpg','.png')) for x in S['dateien']);S['dateien']=S['dateien'][:50];json.dump(S,open(o+'/stand.json','w'),indent=1)
    sh('gcloud','storage','cp','-r',f'{BU}/film-{n}/protokoll',o+'/','--project',PROJ,ok=True)
    for d in a.get('dateien',[]):
        pruefe(re.fullmatch(r'[\w.\-/]+',d) and '..' not in d,'Dateiname '+d);sh('gcloud','storage','cp',f'{BU}/film-{n}/{d}',o+'/','--project',PROJ,ok=True)
    for f in os.listdir(o):
        q=f'{o}/{f}'
        if os.path.isfile(q) and os.path.getsize(q)>95_000_000:sh('split','-b','90M',q,q+'.teil');os.remove(q)   # GitHub nimmt hoechstens 100 MB je Datei
    ergebnis(n,o)
def stopp(a,n):
    for e in lage():
        if e['laeuft'] and (not a.get('lauf_name') or e['name']==a['lauf_name']):sh('gcloud','run','jobs','executions','cancel',e['name'],'--region',REG,'--project',PROJ,'--quiet')
fehler=0
for p in sys.argv[1:]:
    if not p.endswith('.json') or not os.path.exists(p):continue
    try:
        a=json.load(open(p));n=a['name'];pruefe(re.fullmatch('[a-z0-9][a-z0-9-]{1,40}',n),'name');print('==',p,a['art'],n,flush=True);{'start':start,'holen':holen,'stopp':stopp}[a['art']](a,n)
    except (SystemExit,Exception) as e:print('FEHLER',p,repr(e),flush=True);fehler=1
sys.exit(fehler)
