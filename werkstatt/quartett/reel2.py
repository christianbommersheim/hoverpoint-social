import sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont
# reel.py <teil> : 9:16-Bilder und Video ohne Schlussbild
n=sys.argv[1]
ids={'1':'cover1 rules A1 A2 A3 A4 B1 B2 B3 B4 C1 C2 C3 C4 end1','2':'cover2 rules D1 D2 D3 D4 E1 E2 E3 E4 F1 F2 F3 F4 end2'}[n].split()
F=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf',40)
bg=Image.new('RGB',(1080,1920),'#12151A'); d=ImageDraw.Draw(bg)
for y in range(1920):  # sanfter Verlauf
    t=y/1920; d.line([(0,y),(1080,y)],fill=(int(18+8*(1-t)),int(21+40*(1-t)**2),int(26+46*(1-t)**2)))
logo=Image.open('img/logo1.png').convert('RGBA'); logo=logo.resize((96,int(96*logo.height/logo.width)))
frames=[]
for k,i in enumerate(ids):
    im=bg.copy(); dr=ImageDraw.Draw(im)
    im.paste(logo,(60,150),logo)
    dr.text((176,160),'Hoverpoint-Quartett',font=F,fill='#FFFFFF')
    dr.text((176,206),f'Teil {n} von 2' + (f'  ·  Karte {k-1} von 12' if 1<k<len(ids)-1 else ''),font=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf',28),fill='#0DB5CB')
    c=Image.open(f's2/{i}.png').convert('RGB').resize((1000,1250),Image.LANCZOS)
    im.paste(c,(40,300))
    p=f'reel2/{n}_{k:02d}.png'; im.save(p); frames.append(p)
D=4.2; X=0.4
args=[]; 
for p in frames: args+=['-loop','1','-t',str(D),'-i',p]
fc=''; prev='0:v'
for k in range(1,len(frames)):
    out=f'v{k}'; fc+=f'[{prev}][{k}:v]xfade=transition=slideleft:duration={X}:offset={k*(D-X):.2f}[{out}];'; prev=out
fc+=f'[{prev}]format=yuv420p[v]'
subprocess.run(['ffmpeg','-v','error','-y',*args,'-filter_complex',fc,'-map','[v]','-r','30','-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p',f'reel2/teil{n}_v.mp4'],check=True)
print(len(frames)*(D-X)+X)
