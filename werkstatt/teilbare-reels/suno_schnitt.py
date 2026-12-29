# Schneidet Suno-Stücke auf die Szenenschnitte: Taktschläge finden, je Szene leicht strecken (rubberband), Finale = echtes Ende des Stücks
import numpy as np,librosa,subprocess,soundfile as sf,sys
S=48000
EQ={'75':'lowshelf=g=-6:f=130,','40':'lowshelf=g=-3:f=130,'}
#  Kürzel: Datei, Wunschtempo, Schläge je 6-s-Szene
P={'75':('Hoverpoint 1975 Disco',120),'65':('Hoverpoint 1965 Beat',160),'55':('Hoverpoint 1955 Rock n Roll',160),'27':('Hoverpoint 1927 Charleston',200),'30':('Hoverpoint 30er Revue',160),'40':('Hoverpoint 40er Film Noir',120)}
def stretch(x,n):
    sf.write('/tmp/l/a.wav',x,S);r=len(x)/n
    subprocess.run(f'ffmpeg -v error -y -i /tmp/l/a.wav -af rubberband=tempo={r:.6f}:pitchq=quality:transients=crisp -ar {S} /tmp/l/b.wav',shell=True,check=True)
    y=sf.read('/tmp/l/b.wav',always_2d=True)[0];return (np.pad(y,((0,max(0,n-len(y))),(0,0)))[:n],r)
for d in sys.argv[1:] or P:
    f,b0=P[d];x=librosa.load(f'musik/{f}.mp3',sr=S,mono=False)[0].T;y=librosa.resample(x.mean(1),orig_sr=S,target_sr=22050)
    o=librosa.onset.onset_strength(y=y,sr=22050,hop_length=128);bt=librosa.beat.beat_track(onset_envelope=o,sr=22050,hop_length=128,start_bpm={'55':174,'27':210}.get(d,b0),tightness=400,units='time')[1]
    bpm=60/np.median(np.diff(bt))
    if bpm<b0*.7:bt=np.interp(np.arange(0,len(bt)-.5,.5),np.arange(len(bt)),bt);bpm*=2
    # Taktanfang: Phase mit stärkstem Bass-Einsatz
    lo=librosa.onset.onset_strength(y=y,sr=22050,hop_length=128,fmax=180);v=np.interp(bt,np.arange(len(lo))*128/22050,lo);ph=int(np.argmax([v[k::4].mean() for k in range(4)]))
    n6=round(6*b0/60);nc=int(6.75*b0/60)
    st=ph
    out=np.zeros((int(43.5*S),2));log=[];XF=int(.012*S)
    def put(i0,i1,t0,t1):
        a,e=int(bt[i0]*S),int(bt[i1]*S);seg,r=stretch(x[a:min(len(x),e+int(.05*S))],int((t1-t0)*S)+int(.05*S));i=int(t0*S);n=min(len(seg),len(out)-i);seg=seg[:n].copy();seg[:XF]*=np.linspace(0,1,XF)[:,None]
        if i>0:out[i:i+XF]*=np.linspace(1,0,XF)[:,None];out[i+XF:]=0
        out[i:i+n]+=seg;log.append(round(r,3))
    for k in range(4):put(st+k*n6,st+(k+1)*n6,k*6,(k+1)*6)
    # Flug-Check bis 30,75 s, dann kurzer Atemzug
    put(st+4*n6,st+4*n6+nc,24,24+nc*60/b0);e=int(31.0*S);q=int(.5*S);out[e-q:e]*=(np.linspace(1,0,q)**1.5)[:,None];out[e:]=0
    # Finale: so, dass der letzte starke Einsatz bei etwa 42,7 s liegt
    rm=librosa.feature.rms(y=y,frame_length=2048,hop_length=512)[0];tt=np.arange(len(rm))*512/22050;last=tt[np.where(rm>.45*np.median(rm))[0][-1]]
    ons=librosa.onset.onset_detect(onset_envelope=o,sr=22050,hop_length=128,units='time');ons=ons[ons<last];end=ons[-1]
    n12=round(12*b0/60);cand=[i for i in range(len(bt)) if (i-ph)%4==0 and i+n12<len(bt)+12];tgt=end-11.0*bpm and end-11.0*b0/bpm;i0=min(cand,key=lambda i:abs(bt[i]-tgt))
    a=int(bt[i0]*S);r0=b0/bpm;src=x[a:min(len(x),a+int(12*r0*S)+S)];src=np.pad(src,((0,max(0,int(12.5*r0*S)-len(src))),(0,0)));seg,r=stretch(src,int(len(src)/r0));n=min(len(seg),int(12*S));out[int(31.5*S):int(31.5*S)+n]+=seg[:n];log.append(round(r,3))
    q=int(.45*S);out[-q:]*=np.linspace(1,0,q)[:,None]
    sf.write(f'out/d{d}.wav',out/abs(out).max()*.95,S)
    subprocess.run(f'ffmpeg -v error -y -i out/d{d}.wav -af {EQ.get(d,'')}loudnorm=I=-20:TP=-2:LRA=9 -ar 48000 out/d{d}_n.wav',shell=True,check=True)
    z=sf.read(f'out/d{d}_n.wav',always_2d=True)[0].mean(1);F=np.abs(np.fft.rfft(z))**2;fr=np.fft.rfftfreq(len(z),1/S);bd=lambda a,b:10*np.log10(F[(fr>=a)&(fr<b)].sum())
    print(d,f'{bpm:.1f}→{b0}','Start',round(bt[st],2),'Finale ab',round(bt[i0],2),'Ende bei',round(31.5+(end-bt[i0])/r0,2),'Streckung',log,'<120',round(bd(20,120)-bd(300,1000),1),'120-300',round(bd(120,300)-bd(300,1000),1))
    print('  RMS',' '.join(f'{np.sqrt((z[i*S:(i+1)*S]**2).mean())*100:.0f}' for i in range(44)))
