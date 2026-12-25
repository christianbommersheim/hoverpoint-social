import asyncio,os
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport=dict(width=1080,height=1920));pg.on('pageerror',lambda e:print('E',e))
        for k in('Grundlagen','STS','BOS','A2','Refresh'):
            await pg.goto(f'http://localhost:8123/kurs.html?k={k}');await pg.evaluate("Promise.all([500,600,700,800,900].flatMap(w=>[document.fonts.load(w+' 40px Arch'),document.fonts.load(w+' 40px Plex')])).then(()=>Promise.all([...document.images].map(i=>i.decode())))")
            os.makedirs('lay/'+k,exist_ok=True)
            for l in await pg.evaluate('keys'):
                await pg.evaluate('k=>show(k)',l);await pg.screenshot(path=f'lay/{k}/{l}.png',omit_background=True)
        await pg.goto('http://localhost:8123/pfcend.html');await pg.evaluate("Promise.all([500,700,800,900].flatMap(w=>[document.fonts.load(w+' 40px Arch'),document.fonts.load(w+' 40px Plex')]))")
        os.makedirs('lay/end',exist_ok=True)
        for i in range(75):
            await pg.evaluate("async t=>{draw(t);await Promise.all([...document.images].map(i=>i.decode().catch(()=>0)))}",i/30);await pg.screenshot(path=f'lay/end/{i:03d}.jpg',type='jpeg',quality=95)
        await b.close()
asyncio.run(m())
