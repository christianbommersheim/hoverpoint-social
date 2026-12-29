import json,re,difflib,numpy as np
import vo;from asr import m,ld
from scipy.io import wavfile
vo.V['D']=(vo.EM,0,1.06,4.0,vo.V['D'][4]);vo.V['X']=(vo.EM,6,1.06,4.0,vo.V['X'][4]);vo.V['K']=(vo.EM,6,1.02,7,vo.V['K'][4])
alt={'D':(vo.TH,None,1.0,4.2,vo.V['D'][4]),'K':(vo.TH,None,.98,7,vo.V['K'][4])};alt['X']=alt['D']
L=json.load(open('lines.json'));D=json.load(open('dur.json'));S=json.load(open('script.json'));mx={}
for r in S.values():
    for i,x in enumerate(r):mx[x[1]]=(r[i+1][0] if i+1<len(r) else 84)-x[0]-.14
Z={'neunzigste':'90','neunzigsten':'90','fünfundvierzig':'45','fünfundsechzig':'65','zwanzig':'20','dreißig':'30','hundertzwanzig':'120','null':'0','hundert':'100','fünfzig':'50','sechzig':'60','vierzig':'40','zehn':'10','drei':'3','zwei':'2'}
def n(s):
    s=s.lower().replace('%',' prozent').replace('hower-peunt','hoverpoint').replace('hover point','hoverpoint').replace('läpptopp','laptop');return ' '.join(Z.get(w,w) for w in re.sub(r'[^a-zäöüß0-9 ]',' ',s).split())
def score(f,t):
    s,_=m.transcribe(ld(f),language='de');return difflib.SequenceMatcher(None,n(' '.join(x.text for x in s)),n(t)).ratio()
for k,l in L.items():
    t=l[2] if len(l)>2 else l[1];s0=score(f'vo/{k}.wav',t);b=s0;V0=dict(vo.V)
    for j in range(9):
        if b>.965:break
        if j>=5 and l[0] in alt:vo.V[l[0]]=alt[l[0]]
        x=vo.say(l[0],t)
        if len(x)/vo.SR>mx[k]:continue
        wavfile.write('/tmp/c.wav',vo.SR,(x*32767).astype(np.int16));s=score('/tmp/c.wav',t)
        if s>b+.01:b=s;D[k]=round(len(x)/vo.SR,2);wavfile.write(f'vo/{k}.wav',vo.SR,(x*32767).astype(np.int16))
    vo.V.update(V0);print(k,round(s0,2),'->',round(b,2),flush=True)
json.dump(D,open('dur.json','w'))
