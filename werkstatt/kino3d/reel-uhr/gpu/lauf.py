# Testlauf Grafikkarte: drei typische Bilder in zwei Guetestufen, mit Zeiten. Ergebnis nach $ZIEL/test
import os,time,shutil,bpy
import szene,look
Z=os.environ.get('ZIEL','/daten')+'/test';os.makedirs(Z,exist_ok=True);B=os.environ.get('BILDER','EGH');log=[]
def sag(t):print(t,flush=True);log.append(t);open('/tmp/zeiten.txt','w').write('\n'.join(log)+'\n');shutil.copyfile('/tmp/zeiten.txt',Z+'/zeiten.txt')
stufen=[tuple(map(int,s.split('x'))) for s in os.environ.get('STUFEN','720x80,1080x192').split(',')]
for w,sp in stufen:
    szene.W_,szene.HH,szene.SP=w,w*16//9,sp
    for k in B:
        p=f'/tmp/t_{k}_{w}.png';t=time.time();szene.bild(k,p);a=time.time()-t
        t=time.time();bpy.ops.render.render(write_still=True);b=time.time()-t   # zweites Bild: Szene schon geladen, wie im Film
        look.ent(p,f'/tmp/t_{k}_{w}.jpg');shutil.copyfile(f'/tmp/t_{k}_{w}.jpg',f'{Z}/{k}_{w}.jpg')
        sag(f'Bild {k}  {w}x{w*16//9}  {sp} Strahlen  erstes {a:.1f} s  weiteres {b:.1f} s  Geraet {bpy.context.scene.cycles.device}')
sag('FERTIG')
