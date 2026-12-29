import json,sys,subprocess,wave,numpy as np
from piper import PiperVoice,SynthesisConfig
from pedalboard import Pedalboard,PitchShift,Reverb,Compressor,HighpassFilter,LowpassFilter,Gain,Distortion,Chorus
from scipy.io import wavfile
TH=PiperVoice.load('th.onnx');EM=PiperVoice.load('em.onnx');SR=22050
# Stimme: Modell, Sprecher, Tempo, Tonhöhe, Klang
V={'A':(TH,None,1.16,-4.0,[Compressor(-22,4),Gain(3),Reverb(room_size=.35,wet_level=.10,dry_level=.9)]),   # Trailer
'F':(EM,0,1.05,-.5,[Compressor(-20,3),Reverb(room_size=.2,wet_level=.05,dry_level=.95)]),                 # Familienfilm
'S':(TH,None,1.08,-1,[Compressor(-26,6),HighpassFilter(320),LowpassFilter(3600),HighpassFilter(320)]),     # Ansager alt
'D':(EM,0,.98,4.6,[Compressor(-20,3),Chorus(rate_hz=5,depth=.05,mix=.18),HighpassFilter(150)]),            # Drohnie
'X':(EM,6,.98,4.6,[Compressor(-20,3),Chorus(rate_hz=5,depth=.05,mix=.18),HighpassFilter(150)]),            # Drohnie erstaunt
'G':(EM,5,1.08,-2,[Compressor(-22,4),HighpassFilter(200)]),                                                # Gast
'V':(EM,1,1.05,-5,[Compressor(-22,4)]),'L':(EM,7,1.0,2.5,[Compressor(-28,6),Gain(5)]),'K':(EM,6,.92,8.5,[Compressor(-20,3),HighpassFilter(250)])}
def say(v,txt):
    m,sp,ls,ps,fx=V[v]
    x=np.concatenate([c.audio_float_array for c in m.synthesize(txt,SynthesisConfig(speaker_id=sp,length_scale=ls,noise_scale=.6,noise_w_scale=.6))]).astype(np.float32)
    x=Pedalboard([PitchShift(ps)]+fx)(np.concatenate([x,np.zeros(int(.35*SR),np.float32)]),SR)
    a=np.abs(x);on=np.where(a>.02*a.max())[0];x=x[max(0,on[0]-400):on[-1]+2500];return x/np.abs(x).max()*.9
if __name__=='__main__':
    L=json.load(open('lines.json'));D={}
    only=sys.argv[1:]
    try:D=json.load(open('dur.json'))
    except:pass
    for k,l in L.items():
        if only and k not in only:continue
        best=None
        x=say(l[0],l[2] if len(l)>2 else l[1]);wavfile.write(f'vo/{k}.wav',SR,(x*32767).astype(np.int16));D[k]=round(len(x)/SR,2)
    json.dump(D,open('dur.json','w'));print(D)
