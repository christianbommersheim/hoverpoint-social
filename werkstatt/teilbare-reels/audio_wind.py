# Ton für das teilbare Reel 25.12.2026 (wind.html): „Hinflug 15 s, Rückflug 75 s“. Bausteine aus audio.py, keine Fremdmusik.
# Mischung nach Vorgabe 18.12.: Fläche leise (.025), Tiefen unter 120 Hz ca. −6 dB; danach im Ablauf Musik −6 dB (≈ −20 LUFS).
import numpy as np
exec(open('audio.py').read().split('import json,sys')[0])
def arp(b,ns,t,g,d=.07):
    for j,n in enumerate(ns):add(b,bell(n),t+j*d,g)
def pad(b,c,t,d,g=.025):
    x=T(d)
    for n in c:add(b,flt(np.sign(np.sin(2*np.pi*m(n)*x)),900)*np.sin(np.pi*x/d)**.6,t,g)
def wind(d,g,lo=250,hi=1400):
    x=T(d);n=flt(r.standard_normal(len(x)),[lo,hi],'band');w=.6+.4*np.sin(2*np.pi*.7*x)*np.sin(2*np.pi*.23*x+1)
    return n*w*np.sin(np.pi*x/d)**.5*g
D=42;b=buf(D);CH=[[57,60,64,67],[53,57,60,64],[55,59,62,65],[52,55,59,64]]
cuts=[6,18,25.5,32.5,38]
for i,(a,e) in enumerate(zip([0]+cuts,cuts+[D])):
    g=.4 if i not in(1,) else .3
    beat(b,a,e,104,CH[i%4:]+CH[:i%4],g);pad(b,[c-12 for c in CH[i%4]],a,e-a+.6)
for k,t in enumerate(cuts):add(b,whoosh(.6),t-.35,.35);arp(b,[72+k*2,76+k*2,79+k*2],t+.1,.16)
add(b,wind(5.5,.5),.2,0)                       # Hook: leiser Wind
add(b,whoosh(1.4),6.6,.55,.2);add(b,whoosh(1.6),7.9,.45,-.2)  # Hinflug: schnell mit dem Wind
add(b,wind(7.2,.9,200,1200),10.3)               # Rückflug: Gegenwind
for j in range(4):add(b,popp(380),10.4+j*1.65,.35)  # Akku 20 → 16 %
for k in range(2):add(b,popp(560+80*k),20.5+k*.9,.45);add(b,bell(79+k*3),20.55+k*.9,.14)
for k in range(3):add(b,popp(520+60*k),26.5+k*.35,.35)
for k in range(3):add(b,bell(84+k*2),33.1+k*.25,.12)
for c in(0,1):b[:,c]-=.5*flt(b[:,c],120)       # Tiefen unter 120 Hz ca. 6 dB leiser
out(b,'wind',41.5)
