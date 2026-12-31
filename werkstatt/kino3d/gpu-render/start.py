# Allgemeiner Render-Start im Container: holt ein Paket aus dem Bucket, fuehrt den Befehl aus, schreibt das Protokoll in den Bucket.
# PAKET=pakete/uhr.zip (Zip mit Pfaden ab /home/claude), ORDNER=Arbeitsordner, BEFEHL=Shell-Befehl, ZIEL=/daten/film-NAME
import os,subprocess,zipfile,time,sys
H=os.environ.get('HEIM','/home/claude');B=os.environ.get('BUCKET','/daten');Z=os.environ.get('ZIEL',B+'/test');nr=os.environ.get('CLOUD_RUN_TASK_INDEX','0');lauf=os.environ.get('LAUF','lauf');os.makedirs(Z+'/protokoll',exist_ok=True)
zeilen=[];letzte=0
def sag(s,sofort=False):
    global letzte
    s=s.rstrip('\n');print(s,flush=True)
    if 'Fra:' in s or 'Saved:' in s or ' render  ' in s:return
    zeilen.append(s)
    if sofort or time.time()-letzte>60:open(f'{Z}/protokoll/{lauf}-{nr}.txt','w').write('\n'.join(zeilen[-400:])+'\n');letzte=time.time()
p=f"{B}/{os.environ['PAKET']}";t=time.time();zipfile.ZipFile(p).extractall(H);sag(f'Paket {p} {time.time()-t:.1f} s',True)
t=time.time();pr=subprocess.Popen(['bash','-c',os.environ['BEFEHL']],cwd=os.environ.get('ORDNER',H),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace')
for s in pr.stdout:sag(s)
r=pr.wait();sag(f'ENDE {r} nach {(time.time()-t)/60:.1f} Minuten',True);sys.exit(r)
