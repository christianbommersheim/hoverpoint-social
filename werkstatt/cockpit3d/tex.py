# Texturen aus den echten Demo-Aufnahmen (3x) mit runden Ecken
from PIL import Image,ImageDraw,ImageFont
import glob,os
S='/home/claude/rw/img/cockpit/'
def rnd(im,r,border=None):
  im=im.convert('RGBA');m=Image.new('L',(im.width*2,im.height*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,im.width*2-1,im.height*2-1),r*2,fill=255);im.putalpha(m.resize(im.size,Image.LANCZOS))
  if border:ImageDraw.Draw(im).rounded_rectangle((1,1,im.width-2,im.height-2),r,outline=border,width=4)
  return im
def cut(f,r,name,rad=36):
  im=Image.open(S+f+'.png').convert('RGB').crop([v*3 for v in(r[0],r[1],r[0]+r[2],r[1]+r[3])]);rnd(im,rad).save(f'tex/{name}.png');return im
B=(140,220,232,90)
rnd(Image.new('RGB',(1680,2034),(9,45,54)),48,B).save('tex/base1.png');rnd(Image.new('RGB',(1680,2265),(9,45,54)),48,B).save('tex/base2.png')
cut('p_cockpit',(2,2,556,56),'c_head',10);cut('p_cockpit',(2,60,556,57),'c_tabs',4);cut('p_cockpit',(12,128,300,40),'c_hello',4)
for n,r in{'t1':(17,176,259,74),'t2':(284,176,259,74),'t3':(17,258,259,74),'t4':(284,258,259,74)}.items():cut('p_cockpit',r,'c_'+n)
cut('p_cockpit',(17,348,526,179),'c_att');cut('p_cockpit2',(17,348,526,143),'c_att2');cut('p_cockpit',(17,543,526,91),'c_last')
cut('p_piloten',(2,2,556,56),'p_head',10);cut('p_piloten',(2,60,556,57),'p_tabs',4);cut('p_piloten',(12,124,540,44),'p_title',4)
for n,r in{'jana':(17,172,526,154),'tom':(17,338,526,206),'mira':(17,555,526,154)}.items():cut('p_piloten',r,'p_'+n)
for f in('s_cockpit','s_phone2','s_phone3'):
  im=Image.open(S+f+'.png').convert('RGB').crop((36,36,864,1810));rnd(im,96).save(f'tex/{f}.png')
im=Image.open(S+'s_sent.png').convert('RGB').crop((54,142,844,397));rnd(im,44,(28,195,216,160)).save('tex/push.png')
# Chaos-Gegenstände
F=lambda s,w=600:(lambda f:(f.set_variation_by_axes([w]) if hasattr(f,'set_variation_by_axes') else 0,f)[1])(ImageFont.truetype('tex/plex.ttf',s))
def bub(t,n,name,bg,fg):
  f=F(74);w=int(f.getlength(t))+110;im=Image.new('RGB',(w,220),bg);d=ImageDraw.Draw(im);d.text((52,30),n,font=F(44,700),fill=tuple((a*6+b*4)//10 for a,b in zip(fg,bg)));d.text((52,92),t,font=f,fill=fg);rnd(im,60).save(f'tex/{name}.png')
W=(246,249,250);D=(8,56,66)
bub('Ich dachte, Jana?','Tom','b1',W,(18,38,43));bub('Ich dachte, Mira?','Jana','b2',D,W);bub('Steht doch in der Excel.','Mira','b3',W,(18,38,43));bub('In welcher Excel?','Jana','b4',D,W)
im=Image.new('RGB',(1200,760),W);d=ImageDraw.Draw(im);d.rectangle((0,0,1200,110),fill=(31,122,69));d.text((40,22),'Einsatzplan_NEU_final3.xlsx',font=F(56,700),fill=W)
for i,(a,b,c) in enumerate([('Mo','Halle B','Jana'),('Di 9:00','Heizwerk','???'),('Mi','–','–'),('Do 8:00','Neubau','Mira')]):
  y=110+i*162
  if i==1:d.rectangle((0,y,1200,y+162),fill=(255,236,179))
  for x,t in zip((40,380,860),(a,b,c)):d.text((x,y+40),t,font=F(64,700 if t=='???' else 500),fill=(211,48,47) if t=='???' else (18,38,43))
  d.line((0,y,1200,y),fill=(200,210,214),width=4)
for x in(340,820):d.line((x,110,x,760),fill=(200,210,214),width=4)
rnd(im,20).save('tex/xl.png')
im=Image.new('RGB',(620,620),(255,205,84));d=ImageDraw.Draw(im);d.multiline_text((50,60),'Heizwerk\n9 Uhr!\nTom?\nJana??',font=F(104,700),fill=(60,36,0),spacing=14);im.save('tex/note.png')
for p in sorted(glob.glob('tex/*.png')):print(os.path.basename(p),Image.open(p).size,end=' ')
