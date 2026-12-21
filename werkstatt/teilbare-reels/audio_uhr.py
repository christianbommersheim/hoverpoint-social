# Ton für die Uhr-Reels (uhr.html?v=a|b). Bausteine aus audio.py, keine Fremdmusik, Brummen zurückhaltend (Vorgabe 18.12.2026).
import numpy as np
exec(open('audio.py').read().split('import json,sys')[0])
def arp(b,ns,t,g,d=.07):
    for j,n in enumerate(ns):add(b,bell(n),t+j*d,g)
def pad(b,c,t,d,g=.025):
    x=T(d)
    for n in c:add(b,flt(np.sign(np.sin(2*np.pi*m(n)*x)),900)*np.sin(np.pi*x/d)**.6,t,g)
def buzz(b,t,g=.35):
    x=T(.45);add(b,np.sin(2*np.pi*170*x)*(np.sin(2*np.pi*28*x)>0)*np.exp(-x*3),t,g)
def reel(n,D,cuts,ch,bpm,buzzes,taps):
    b=buf(D)
    for i,(a,e) in enumerate(zip([0]+cuts,cuts+[D])):
        beat(b,a,e,bpm,ch[i%4:]+ch[:i%4],.4);pad(b,[c-12 for c in ch[i%4]],a,e-a+.6)
    for k,t in enumerate(cuts):add(b,whoosh(.6),t-.35,.35);arp(b,[74+k,78+k,81+k],t+.1,.16)
    for t in buzzes:buzz(b,t)
    for t in taps:add(b,popp(620),t,.5)
    for c in(0,1):b[:,c]-=.5*flt(b[:,c],120)
    out(b,n,D)
CH=[[62,66,69,74],[59,62,66,71],[55,59,62,67],[57,61,64,69]]
cutsA=[5+6.3*i for i in range(11)]+[5+6.3*10+6]
reel('uhra',5+63+12+.5,cutsA,CH,104,[1.0,3.0,5+6.3*6+1.3,5+6.3*6+3.4,5+6.3*7+2.6],[5+6.3*5+2.4,5+6.3*9+2.6,68+1.7])
reel('uhrb',52.5,[5,15,23,33,41,46],[[57,60,64,67],[53,57,60,64],[55,59,62,65],[52,55,59,62]],96,[],[5.8,6.7,7.6,15+1.8]+[9.2+k for k in range(5)])
def chatr(n,D,me,dr,cuts,bpm,ch):
    b=buf(D);beat(b,0,cuts[0],bpm,ch,.4)
    for t in me:add(b,popp(640),max(.02,t),.6,.3)
    for t in dr:add(b,popp(430),t,.6,-.3);add(b,popp(610),t+.07,.5,-.3)
    for i,(a,e) in enumerate(zip(cuts,cuts[1:]+[D])):
        add(b,whoosh(.5),a-.3,.4);beat(b,a,e,bpm,ch[i%4:]+ch[:i%4],.45);arp(b,[72+i,76+i,79+i],a+.2,.2)
    buzz(b,cuts[0]+1.2);buzz(b,cuts[0]+3.4);add(b,popp(620),cuts[1]+2.6,.5)
    for c in(0,1):b[:,c]-=.5*flt(b[:,c],120)
    out(b,n,D)
chatr('uhrc',44.5,[2.4,7.2,10.8,14.0,18.4],[.8,3.8,5.4,8.8,12.2,15.4,20.0],[24,32,38],98,[[60,64,67,71],[57,60,64,67],[53,57,60,64],[55,59,62,65]])
reel('uhrd',36.5,[5,13,21,29],[[64,67,71,76],[60,64,67,72],[57,60,64,69],[62,65,69,74]],92,[14.4,16.2],[])
reel('uhre',42.5,[5,15,23,31,36],[[57,60,64,69],[53,57,60,65],[50,53,57,62],[52,56,59,64]],100,[16.0,17.6,19.2],[])
reel('uhrf',47.5,[5,14,23,31,39],[[50,57,62,66],[52,59,64,67],[55,62,67,71],[48,55,60,64]],88,[1.2,3.0,23+4.0],[])
reel('uhrg',44.5,[5,14,24,32,38],[[60,64,67,72],[62,65,69,74],[57,60,64,69],[65,69,72,77]],104,[],[5+2.4,32+1.0])
reel('uhrh',40.5,[5,22,30,35],[[57,61,64,69],[59,62,66,71],[55,59,62,67],[52,56,59,64]],112,[30+1.0,30+2.8],[5+1.3]+[5+t for t in(1.8,3.6,6.0,8.0,9.6,11.6)])
reel('uhri',52.5,[5,13,23,31,39,45],[[57,61,64,69],[54,57,61,66],[52,57,61,64],[59,62,66,69]],92,[2.2,13+6.2],[13+1.8])
reel('uhrj',50.5,[5,13,21,29,37,44],[[60,64,67,71],[57,60,64,67],[62,65,69,72],[55,59,62,67]],104,[1.0,2.6,5.8],[5+3.0])
