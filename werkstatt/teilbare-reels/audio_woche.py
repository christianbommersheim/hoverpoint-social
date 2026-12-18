# Ton für das Wochenpaket 22.–27.12.2026 (woche.html?v=a|b). Bausteine aus audio.py, keine Fremdmusik.
import numpy as np
exec(open('audio.py').read().split('import json,sys')[0])
def arp(b,ns,t,g,d=.07):
    for j,n in enumerate(ns):add(b,bell(n),t+j*d,g)
def pad(b,c,t,d,g=.06):
    x=T(d)
    for n in c:add(b,flt(np.sign(np.sin(2*np.pi*m(n)*x)),900)*np.sin(np.pi*x/d)**.6,t,g)
# a: Sichtweite – ruhig-luftig, Szenenwechsel mit Whoosh und Glocke
D=35.5;b=buf(D);CH=[[62,66,69,74],[59,62,66,71],[55,59,62,67],[57,61,64,69]]
cuts=[5,13.6,22,30.4]
for i,(a,e) in enumerate(zip([0]+cuts,cuts+[D])):
    beat(b,a,e,100,CH[i%4:]+CH[:i%4],.42 if i!=2 else .32);pad(b,[c-12 for c in CH[i%4]],a,e-a+.6,.025)  # Brummen leiser (Christian, 18.12.)
for k,t in enumerate(cuts):add(b,whoosh(.6),t-.35,.35);arp(b,[74+k*2,78+k*2,81+k*2],t+.1,.18)
for k in range(3):add(b,popp(560+80*k),5.9+k*1.3,.45);add(b,bell(79+k*3),5.95+k*1.3,.15)
for t in[23.5,27.6]:add(b,bell(86),t,.12)
for c in(0,1):b[:,c]-=.5*flt(b[:,c],120)  # Tiefen unter 120 Hz ca. 6 dB leiser
out(b,'wochea',D)
# b: Chat – Blasen-Plopps, Beat, Wetter-Check, Schluss
def chat(n,D,me,dr,cuts,bpm,ch):
    b=buf(D);beat(b,0,cuts[0],bpm,ch,.4)
    for t in me:add(b,popp(640),max(.02,t),.6,.3)
    for t in dr:add(b,popp(430),t,.6,-.3);add(b,popp(610),t+.07,.5,-.3)
    for t in cuts:add(b,whoosh(.5),t-.3,.4);sub(b,t,.35)
    beat(b,cuts[0],cuts[1],bpm,ch[1:]+ch[:1],.45);arp(b,[72,76,79],cuts[0]+.2,.2)
    beat(b,cuts[1],D,bpm,ch,.5);arp(b,[76,79,84],cuts[1]+.2,.22);out(b,n,D)
chat('wocheb',35,[0,3.6,7.0,10.2,13.6,17.0],[2.0,5.0,8.4,11.6,15.0,18.2],[21.4,30.6],98,[[60,64,67,71],[57,60,64,67],[53,57,60,64],[55,59,62,65]])
