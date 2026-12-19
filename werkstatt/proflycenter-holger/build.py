import subprocess, json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D='/mnt/user-data/uploads/Downloads/'
V={k:D+f'WhatsApp Video 2026-12-18 at 16.03.{k}.mp4' for k in ['15','22','24','30']}
PHOTO=D+'WhatsApp Image 2026-12-18 at 16.03.19.jpeg'
FB='/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf'
def run(c): subprocess.run(c,check=True)
ENC=['-r','30','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p']
AUD=['-c:a','aac','-ar','48000','-ac','2','-b:a','192k']
def F(s): return ImageFont.truetype(FB,s)
# --- header overlay
def header(path):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(im)
    # soft top gradient
    g=Image.new('L',(1,420));[g.putpixel((0,y),int(170*(1-y/420)**1.6)) for y in range(420)]
    im.paste(Image.new('RGBA',(1080,420),(0,0,0,255)),(0,0),g.resize((1080,420)))
    lg=Image.open('../img/logo1.png').convert('RGBA').resize((96,80));im.alpha_composite(lg,(60,135))
    d.text((168,150),'Hoverpoint',font=F(44),fill='white')
    d.text((440,150),'×',font=F(44),fill='#F5B23E')
    pf=Image.open('../img/pfc_w.png').convert('RGBA');pf=pf.resize((int(pf.width*60/pf.height),60));im.alpha_composite(pf,(500,148))
    tw=d.textlength('WERBUNG',font=F(26));d.rounded_rectangle((1020-tw-48,150,1020,202),radius=26,fill=(255,255,255,46))
    d.text((1020-tw-24,160),'WERBUNG',font=F(26),fill='white')
    im.save(path)
header('hdr.png')
def card(path,lines,photo=False):
    im=Image.new('RGB',(1080,1920),'#0B0E12');d=ImageDraw.Draw(im)
    glow=Image.new('RGB',(1080,1920),'#0B0E12');gd=ImageDraw.Draw(glow);gd.ellipse((500,-300,1500,700),fill='#0D5560');gd.ellipse((-400,1300,500,2200),fill='#4A3A14')
    im=glow.filter(ImageFilter.GaussianBlur(160));d=ImageDraw.Draw(im)
    y=520
    for txt,size,col in lines:
        for ln in txt.split('\n'):
            d.text((70,y),ln,font=F(size),fill=col);y+=int(size*1.18)
        y+=30
    im.save(path)
card('cta.png',[('Lust, sie selbst\nzu fliegen?',96,'white'),('Kurse beim ProFlyCenter,\nder offiziellen DJI Academy.',50,'#F5B23E'),('Jeden Flug planen\nmit Hoverpoint.',50,'#0DB5CB'),('Link in der Beschreibung',40,'#9AA5B1')])
# photo as vertical still
p=Image.open(PHOTO).convert('RGB');s=1920/p.height;p=p.resize((int(p.width*s),1920));x=(p.width-1080)//2;p.crop((x,0,x+1080,1920)).save('photo.png')
def clip(src,a,b,out,audio=True):
    c=['ffmpeg','-v','error','-y','-ss',str(a),'-to',str(b),'-i',src,'-vf','scale=1080:1920,setsar=1,fps=30']+ENC
    c+=(AUD if audio else ['-an']);run(c+[out])
def still(img,dur,out,zoom=True):
    n=int(dur*30)
    vf=f"scale=4320:7680:flags=lanczos,zoompan=z='1+0.05*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps=30" if zoom else 'fps=30'
    run(['ffmpeg','-v','error','-y','-loop','1','-i',img,'-t',str(dur),'-vf',vf]+ENC+['-an',out])
def ass_time(t):
    h=int(t//3600);m=int(t%3600//60);s=t%60;return f"{h}:{m:02d}:{s:05.2f}"
def make_ass(path,subs,titles,style_y=1430):
    hdr=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Archivo Black,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,6,2,2,70,70,{1920-style_y},1
Style: Title,Archivo Black,82,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,3,8,70,70,300,1
Style: Lower,Archivo Black,40,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,0,0,0,0,100,100,0,0,3,14,0,1,70,70,640,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    L=[]
    for a,b,t in subs: L.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Sub,,0,0,0,,{{\\fad(60,60)}}{t}")
    for a,b,st,t in titles: L.append(f"Dialogue: 1,{ass_time(a)},{ass_time(b)},{st},,0,0,0,,{{\\fad(120,120)}}{t}")
    open(path,'w').write(hdr+'\n'.join(L)+'\n')
AM='{\\c&H3EB2F5&}';W='{\\c&HFFFFFF&}'  # amber (BGR) / white
def concat(parts,out):
    open('list.txt','w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','list.txt','-c','copy',out])
def finish(vid,ass,out,music,music_vol_expr,speech=True):
    fc=f"[0:v][2:v]overlay=0:0,subtitles={ass}:fontsdir=/usr/share/fonts/truetype/google-fonts/ofl/archivoblack[v]"
    if speech:
        fc+=f";[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[sp];[1:a]volume='{music_vol_expr}':eval=frame,aresample=48000[mu];[sp][mu]amix=inputs=2:duration=first:normalize=0[a]"
    else:
        fc+=f";[1:a]volume='{music_vol_expr}':eval=frame,aresample=48000,apad[a]"
    c=['ffmpeg','-v','error','-y','-i',vid,'-i',music,'-i','hdr.png','-filter_complex',fc,'-map','[v]','-map','[a]']+ENC+AUD+['-shortest' if speech else '-t',]
    if not speech: c.append(str(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',vid]))))
    run(c+[out])
