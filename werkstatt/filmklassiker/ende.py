import asyncio,subprocess
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport=dict(width=1080,height=1920));await pg.goto('http://localhost:8123/endcard.html');await pg.evaluate("Promise.all([600,700,800,900].flatMap(w=>[document.fonts.load(w+' 40px Arch'),document.fonts.load(w+' 40px Plex')]).concat([...document.images].map(i=>i.decode())))")
        await pg.add_style_tag(content='html{background:#12151A}body{transform-origin:480px 210px;transform:translateY(24px) scale(.925)}')
        ff=subprocess.Popen('ffmpeg -v error -y -f image2pipe -framerate 24 -c:v mjpeg -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 15 -preset veryfast -colorspace bt709 -color_primaries bt709 -color_trc bt709 out/ende.mp4',shell=True,stdin=subprocess.PIPE)
        for i in range(144):
            await pg.evaluate(f'draw({i/24})');ff.stdin.write(await pg.screenshot(type='jpeg',quality=93))
        ff.stdin.close();print(ff.wait());await b.close()
asyncio.run(main())
