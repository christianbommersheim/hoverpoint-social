from faster_whisper import WhisperModel
import json,sys,numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
def ld(f):
    r,x=wavfile.read(f);x=resample_poly(x/32768.,320,441).astype('float32');return np.concatenate([np.zeros(4000,'float32'),x,np.zeros(8000,'float32')])
m=WhisperModel('wh',device='cpu',compute_type='int8')
if __name__=='__main__':
    L=json.load(open('lines.json'))
    for k,l in L.items():
        if len(sys.argv)>1 and k not in sys.argv[1:]:continue
        s,_=m.transcribe(ld(f'vo/{k}.wav'),language='de');print(k,l[0],'|',l[1],'|',' '.join(x.text for x in s))
