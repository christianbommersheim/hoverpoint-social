import json,numpy as np,sys,asyncio,subprocess,os
from playwright.async_api import async_playwright
# shot.py name mode ; mode: t1,t2,..  -> Kontaktbogen | full
name,mode=sys.argv[1:3]
W=json.load(open('warp.json')).get(name);page={'chat2':'chat','shopa':'shop','shopb':'shop','shopc':'shop','pfca':'pfc','pfcb':'pfc','pfcc':'pfc','pfcd':'pfc','bvcpa':'bvcp','bvcpb':'bvcp','bvcpc':'bvcp','bvcpd':'bvcp','neua':'neu','neub':'neu','uhra':'uhr','uhrb':'uhr','uhrc':'uhr','uhrd':'uhr','uhre':'uhr','uhrf':'uhr','uhrg':'uhr','uhrh':'uhr','uhri':'uhr','uhrj':'uhr','d95':'dekaden','d05':'dekaden','d15':'dekaden','d25':'dekaden','d75':'dekaden','d65':'dekaden','d55':'dekaden','d27':'dekaden','d30':'dekaden','d40':'dekaden','d10':'dekaden','d1527':'dekaden','dus85':'dekaden','dgb77':'dekaden','dfr85':'dekaden','des85':'dekaden','dse75':'dekaden','d1489':'dekaden','d1027':'dekaden','d0080':'dekaden','dv2560':'dekaden','dhoehle':'dekaden','ddino':'dekaden','derde':'dekaden','d2127':'dekaden','d2527':'dekaden','d05x':'dekaden','d1895':'dekaden'}.get(name,name)
def wi(T):return float(np.interp(T,[w[1] for w in W],[w[0] for w in W])) if W else T
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport=dict(width=1080,height=1920));pg.on('console',lambda m:print('C',m.text) if m.type=='error' else 0);pg.on('pageerror',lambda e:print('E',e))
        await pg.goto(f'http://localhost:8123/{page}.html'+('?v=2' if name=='chat2' else '?v='+name[1:] if page.startswith('dekaden') else '?v='+name[-1] if name.startswith('shop') or name.startswith('pfc') or name.startswith('bvcp') or name.startswith('neu') or name.startswith('uhr') else ''));await pg.evaluate('document.fonts.ready')
        if name in('signal','sicht'):await pg.wait_for_function('window.ready',timeout=120000)
        await pg.evaluate("Promise.all(['froh','winkt','schreck','traurig','cool','herz','lacht','zwinkert','griff','schlaf','daumen'].map(n=>{const i=new Image;i.src='img/'+n+'.png';(window.K??=[]).push(i);return i.decode()}))")
        await pg.evaluate("Promise.all(['Right','Shrik','Yell','VT','Alfa','Orb'].map(f=>document.fonts.load('40px '+f)).concat([400,600,700,800,900].flatMap(w=>[document.fonts.load(w+' 40px Arch'),document.fonts.load(w+' 40px Plex')])))")
        go=lambda t:pg.evaluate("async([T,t])=>{window.RT=T;draw(t);await Promise.all([...document.images].map(i=>i.src?i.decode().catch(()=>0):0))}",[t,wi(t)])
        if mode!='full':
            fs=[]
            for t in mode.split(','):
                await go(float(t));f=f'/tmp/l/{name}_{t}.png';await pg.screenshot(path=f);fs.append(f)
            from PIL import Image
            c=Image.new('RGB',(400*min(5,len(fs)),711*((len(fs)+4)//5)))
            for i,f in enumerate(fs):c.paste(Image.open(f).convert('RGB').resize((396,704)),(i%5*400,i//5*711))
            c.save(f'/tmp/l/{name}.jpg',quality=88)
        else:
            D=await pg.evaluate('typeof DUR!=="undefined"?DUR:window.DUR');D=W[-1][1] if W else D;N=round(D*30);i0,i1,suf=(int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]) if len(sys.argv)>3 else (0,N,'')
            ff=subprocess.Popen(f'ffmpeg -v error -y -f image2pipe -framerate 30 -c:v mjpeg -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 17 -preset medium -colorspace bt709 -color_primaries bt709 -color_trc bt709 out/{name}{suf}.tmp.mp4',shell=True,stdin=subprocess.PIPE)
            for i in range(i0,i1):
                await go(i/30);ff.stdin.write(await pg.screenshot(type='jpeg',quality=93))
            ff.stdin.close();assert ff.wait()==0;os.rename(f'out/{name}{suf}.tmp.mp4',f'out/{name}{suf}.mp4');print(name,N)
        await b.close()
asyncio.run(main())
