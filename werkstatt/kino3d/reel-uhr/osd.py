from PIL import Image,ImageDraw,ImageFont
import glob
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
i=Image.new('RGBA',(1280,720),(0,0,0,0));d=ImageDraw.Draw(i)
def t(x,y,s,g=30,a='la',c='white'):d.text((x+2,y+2),s,font=F(g),fill=(0,0,0),anchor=a);d.text((x,y),s,font=F(g),fill=c,anchor=a)
t(40,34,'Flug',28);t(1240,34,'GPS 21   ▮▮▮▮   66 %',28,'ra','#7CF08A');t(40,640,'H 58 m',36);t(230,640,'D 212 m',36);t(440,640,'3,4 m/s',36)
d.ellipse((1150,310,1230,390),outline='white',width=5);d.ellipse((1163,323,1217,377),fill='#FF4438');t(1190,410,'04:12',24,'ma')
for a,b in((520,260),(760,260),(520,460),(760,460)):
    sx=1 if a<640 else -1;sy=1 if b<360 else -1;d.line((a,b,a+36*sx,b),fill='white',width=4);d.line((a,b,a,b+36*sy),fill='white',width=4)
i.save('/tmp/osd.png');p=Image.open('/tmp/live.png').convert('RGB');q=p.crop((640,0,1920,720));q.paste(i,(0,0),i);q.save('/tmp/fern.png')
