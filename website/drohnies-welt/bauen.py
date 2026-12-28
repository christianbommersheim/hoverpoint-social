# Baut aus quelle.html die Seite im Plugin. Aufruf: python3 bauen.py
import re,os,shutil,zipfile
H=os.path.dirname(os.path.abspath(__file__));P=H+'/plugin/drohnies-welt'
U='/wp-content/plugins/drohnies-welt/'
s=open(H+'/quelle.html',encoding='utf-8').read()
s=s.replace('/*MALBUCH*/',open(H+'/malbuch.js',encoding='utf-8').read())
s=s.replace('/*WIESE*/',open(H+'/wiese.js',encoding='utf-8').read())
s=re.sub(r'(?<=["\'(`])(a|dl)/(?=[\w$])',U+r'\1/',s)
s=s.replace('https://hoverpoint.info'+U,'https://hoverpoint.info'+U)
open(P+'/seite.html','w',encoding='utf-8').write(s)
z=H+'/drohnies-welt.zip'
if os.path.exists(z):os.remove(z)
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as Z:
    for r,_,fs in os.walk(P):
        for f in sorted(fs):
            q=os.path.join(r,f);Z.write(q,os.path.relpath(q,H+'/plugin'))
print(len(s),os.path.getsize(z))
