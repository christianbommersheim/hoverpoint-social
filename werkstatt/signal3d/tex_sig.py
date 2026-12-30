from PIL import Image,ImageDraw,ImageFont
def rnd(im,r,b=None):
  im=im.convert('RGBA');m=Image.new('L',(im.width*2,im.height*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,im.width*2-1,im.height*2-1),r*2,fill=255);im.putalpha(m.resize(im.size,Image.LANCZOS))
  if b:ImageDraw.Draw(im).rounded_rectangle((1,1,im.width-2,im.height-2),r,outline=b,width=4)
  return im
S='/home/claude/w/';B=(140,220,232,110)
for i in(0,1):im=Image.open(S+f'sq{i}.png').convert('RGB');im=im.crop((4,4,im.width-4,im.height-4));rnd(im,52,B).save(f'tex/sg_q{i}.png')
def tag(n,t,bg,fg=(255,255,255),b=None):
  f=ImageFont.truetype('tex/plex.ttf',150);f.set_variation_by_axes([700]);w=int(f.getlength(t))+130;im=Image.new('RGBA',(w,250),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((4,4,w-5,245),60,fill=bg+(255,),outline=(b or fg)+(255,),width=8);d.text((w/2,120),t,font=f,fill=fg+(255,),anchor='mm');im.save(f'tex/sg_{n}.png')
tag('kein','Kein Signal',(210,38,38));tag('r20','Rückkehrhöhe 20 m',(90,14,18),(255,205,200),(255,90,80));tag('w35','Wald 35 m',(70,44,6),(255,214,140),(245,158,11));tag('r60','Rückkehrhöhe 60 m',(6,60,40),(200,255,222),(34,197,94))
