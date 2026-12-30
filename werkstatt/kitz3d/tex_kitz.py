from PIL import Image,ImageDraw,ImageFont
S='/home/claude/w/'
def rnd(im,r,b=None):
  im=im.convert('RGBA');m=Image.new('L',(im.width*2,im.height*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,im.width*2-1,im.height*2-1),r*2,fill=255);im.putalpha(m.resize(im.size,Image.LANCZOS))
  if b:ImageDraw.Draw(im).rounded_rectangle((1,1,im.width-2,im.height-2),r,outline=b,width=4)
  return im
B=(140,220,232,110)
km=Image.open(S+'km.png').convert('RGB');rnd(km.crop((4,5,1340,1085)),44,B).save('tex/kz_info.png')
for i in range(6):
  im=Image.open(S+f'kl_{i}.png').convert('RGB');im=im.crop((4,4,im.width-4,im.height-4));print(i,im.size);rnd(im,40,B).save(f'tex/kz_l{i}.png')
im=Image.open(S+'kl_3.png').convert('RGB');k=im.width/489;  # Anzeige-Koordinaten aus der Vorschau
c=im.crop((int(16*k),int(618*k),int(473*k),int(676*k)));print('anna',c.size);rnd(c,24,(242,169,0,220)).save('tex/kz_anna.png')
F=ImageFont.truetype('tex/plex.ttf',170);F.set_variation_by_axes([700])
for n in(1,2):
  for t,col in(('r',(239,68,68)),('a',(245,158,11)),('g',(34,197,94))):
    im=Image.new('RGBA',(512,512),(0,0,0,0));d=ImageDraw.Draw(im);d.ellipse((36,36,476,476),fill=(255,255,255,255));d.ellipse((60,60,452,452),fill=col+(255,))
    F2=ImageFont.truetype('tex/plex.ttf',270);F2.set_variation_by_axes([700]);d.text((256,250),str(n),font=F2,fill=(17,24,39,255),anchor='mm');im.save(f'tex/kz_p{n}{t}.png')
