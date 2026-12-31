# Allgemeiner Render-Start: holt ein Paket aus dem Bucket und fuehrt den Befehl darin aus.
# PAKET=pakete/uhr.zip (Zip mit Pfaden ab /home/claude), ORDNER=Arbeitsordner, BEFEHL=Shell-Befehl
import os,subprocess,zipfile,time,sys
p='/daten/'+os.environ['PAKET'];t=time.time();zipfile.ZipFile(p).extractall('/home/claude');print('Paket',p,round(time.time()-t,1),'s',flush=True)
t=time.time();r=subprocess.run(['bash','-c',os.environ['BEFEHL']],cwd=os.environ.get('ORDNER','/home/claude')).returncode;print('Ende',r,'nach',round((time.time()-t)/60,1),'Minuten',flush=True);sys.exit(r)
