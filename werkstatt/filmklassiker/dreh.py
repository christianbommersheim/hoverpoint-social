import sys,asyncio,subprocess,os,time
from playwright.async_api import async_playwright
# dreh.py <v> t1,t2,..  -> Kontaktbogen /tmp/l/<v>.jpg | dreh.py <v> full von bis endung
v,mode=sys.argv[1:3]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport=dict(width=1080,height=1920));pg.on('console',lambda m:print('C',m.text[:600]) if m.type=='error' else 0);pg.on('pageerror',lambda e:print('E',str(e)[:600]))
        await pg.goto(f'http://localhost:8123/film.html?v={v}'+os.environ.get('Q',''));await pg.wait_for_function('window.ready',timeout=120000)
        if mode!='full':
            fs=[];t0=time.time()
            for t in mode.split(','):
                await pg.evaluate(f'draw({t})');f=f'/tmp/l/{v}_{t}.png';await pg.screenshot(path=f);fs.append(f)
            print('s/Bild',(time.time()-t0)/len(fs))
            from PIL import Image
            n=int(os.environ.get('N','4'));w=int(1600/n);h=int(w*16/9);c=Image.new('RGB',(w*min(n,len(fs)),h*((len(fs)+n-1)//n)))
            for i,f in enumerate(fs):c.paste(Image.open(f).convert('RGB').resize((w-4,h-4)),(i%n*w,i//n*h))
            c.save(f'/tmp/l/{v}.jpg',quality=88)
        else:
            i0,i1,s=int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
            ff=subprocess.Popen(f'ffmpeg -v error -y -f image2pipe -framerate 24 -c:v mjpeg -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 15 -preset veryfast -threads 1 -colorspace bt709 -color_primaries bt709 -color_trc bt709 out/{v}{s}.tmp.mp4',shell=True,stdin=subprocess.PIPE)
            for i in range(i0,i1):
                await pg.evaluate(f'draw({i/24})');ff.stdin.write(await pg.screenshot(type='jpeg',quality=93))
            ff.stdin.close();assert ff.wait()==0;os.rename(f'out/{v}{s}.tmp.mp4',f'out/{v}{s}.mp4');print(v,s,'fertig')
        await b.close()
asyncio.run(main())
