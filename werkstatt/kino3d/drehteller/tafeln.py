# Matte, Teller und Leuchttafeln als Bilder
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import math,random,sys
F='/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf';f=lambda s:ImageFont.truetype(F,s)
T=(13,181,203)
def matte():
    im=Image.new('RGB',(3000,2000),(0,0,0));d=ImageDraw.Draw(im);cx,cy=1500,1000
    for r in range(760,1900,95):d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(4,48,55),width=4)
    for a in range(0,360,5):
        q=math.radians(a);r0,r1=770,(830 if a%30 else 890);d.line((cx+r0*math.cos(q),cy+r0*math.sin(q),cx+r1*math.cos(q),cy+r1*math.sin(q)),fill=T if a%30==0 else (9,100,112),width=7 if a%30==0 else 4)
    random.seed(4)
    for _ in range(900):
        x,y=random.random()*3000,random.random()*2000;d.ellipse((x-2,y-2,x+2,y+2),fill=(20,110,122))
    d.text((90,1840),'HOVERPOINT',font=f(110),fill=(235,248,250));d.text((2350,1850),'120 M',font=f(96),fill=T);d.rectangle((24,24,2975,1975),outline=(8,86,97),width=6);im.save('matte.png')
def rad():
    im=Image.new('RGB',(2048,2048),(0,0,0));d=ImageDraw.Draw(im)
    for a in range(0,360,3):
        q=math.radians(a);r0=(905 if a%15 else 880);d.line((1024+r0*math.cos(q),1024+r0*math.sin(q),1024+935*math.cos(q),1024+935*math.sin(q)),fill=T if a%15==0 else (150,170,175),width=6 if a%15==0 else 3)
    im.save('teller.png')
def tafel(name,ort,antwort,col):
    im=Image.new('RGB',(1000,1200),(1,9,12));d=ImageDraw.Draw(im);d.rectangle((0,0,999,20),fill=col)
    def fit(t,w,s):
        while f(s).getlength(t)>w:s-=4
        return f(s)
    d.text((70,90),ort,font=fit(ort,860,170),fill=(240,250,251));y=330
    for z in antwort.split('\n'):d.text((70,y),z,font=fit(z,860,150),fill=col);y+=165
    d.text((70,1090),'Beispiel',font=f(56),fill=(110,150,156));im.save(name)
matte()
tafel('t0.png','FLUGHAFEN','STOPP',(255,70,60));tafel('t1.png','KÜSTE','ERST\nPRÜFEN',(255,176,40));tafel('t2.png','BERGSEE','FREI BIS\n120 M',(57,240,140))
