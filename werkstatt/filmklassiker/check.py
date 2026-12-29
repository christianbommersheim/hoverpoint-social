import json,numpy as np
from scipy.io import wavfile
D=json.load(open('dur.json'));S=json.load(open('script.json'));env={}
for k,r in S.items():
    for i,x in enumerate(r):
        e=x[0]+D[x[1]];n=r[i+1][0] if i+1<len(r) else 84
        if e>n-.12:print('ZU LANG',x[1],round(e,2),'>',n)
        s,w=wavfile.read(f'vo/{x[1]}.wav');w=np.abs(w/32768.);h=s//24;env[x[1]]=[round(float(np.sqrt((w[j*h:(j+1)*h]**2).mean())),3) for j in range(len(w)//h+1) if len(w[j*h:(j+1)*h])]
    print(k,'Sprache',round(sum(D[x[1]] for x in r),1))
open('daten.js','w').write('const SCRIPT='+json.dumps(S,ensure_ascii=False)+';const DURS='+json.dumps(D)+';const ENV='+json.dumps(env))
