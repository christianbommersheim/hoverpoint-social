from PIL import Image,ImageDraw,ImageFont
f=lambda s,w=500:(lambda x:(x.set_variation_by_axes([w,100]),x)[1])(ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf',s))
T=[('A','1  Perfektes Licht'),('B','2  Alles ruhig'),('C','3  Nur noch das Bild'),('D','4  Die Uhr vibriert: Enthüllung'),('E','5  Er kommt näher'),('F','6  Erst jetzt hört man ihn'),('H','7  Die Drohne ist längst unten'),('G','8  Er donnert vorbei')]
b,h=640,1138;W=Image.new('RGB',(4*b+5*24,2*(h+84)+24),(12,14,16));d=ImageDraw.Draw(W)
for i,(k,t) in enumerate(T):
    x=24+i%4*(b+24);y=24+i//4*(h+84);W.paste(Image.open(f'/tmp/f_{k}.jpg').resize((b,h),Image.LANCZOS),(x,y));d.text((x+4,y+h+14),t,font=f(34),fill=(235,235,230))
W.save('/tmp/Uhr-Reel_Probebilder.jpg',quality=91)
