import json,cv2,numpy as np
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont as inst
from fontTools.pens.recordingPen import DecomposingRecordingPen
f=TTFont('/home/claude/w/ov/node_modules/@fontsource-variable/archivo/files/archivo-latin-standard-normal.woff2')
f=inst(f,{'wght':860,'wdth':90});gs=f.getGlyphSet();cm=f.getBestCmap();x=0;G=[]
for ch in 'Hoverpoint':
    n=cm[ord(ch)];p=DecomposingRecordingPen(gs);gs[n].draw(p);G.append(dict(x=x,w=gs[n].width,ops=[[o,[list(q) for q in a if q]] for o,a in p.value]));x+=gs[n].width-14
im=cv2.imread('/home/claude/w/ov/img/logo0.png',-1);al=im[...,3]>128;b,g,r=[im[...,i].astype(int) for i in range(3)]
dark=al&(g<90)&(b<90);mid=al&~dark&(g<162);te=al&~dark&~mid;L={}
for k,m in dict(dark=dark,mid=mid,teal=te).items():
    m=m.astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));cs,h=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);out=[]
    s=lambda c:[[float(q[0][0]),float(-q[0][1])] for q in cv2.approxPolyDP(c,1.1,True)]
    for i,c in enumerate(cs):
        if h[0][i][3]>=0 or cv2.contourArea(c)<300:continue
        ho=[];j=h[0][i][2]
        while j>=0:
            if cv2.contourArea(cs[j])>200:ho.append(s(cs[j]))
            j=h[0][j][0]
        out.append([s(c),ho])
    L[k]=out;print(k,len(out),sum(len(o[0]) for o in out))
open('wort.js','w').write('const WORT='+json.dumps(dict(w=x+14,g=G,l=L),separators=(',',':'))+';\n')
