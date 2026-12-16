import sys, asyncio
from playwright.async_api import async_playwright
# shot2.py <modus slide|print> <ordner> id …
mode, out, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
W, H = (1080, 1350) if mode == 'slide' else (900, 1257)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': W, 'height': H})
        pg.on('pageerror',lambda e:print('FEHLER',e))
        for i in ids:
            print(i, flush=True)
            await pg.goto(f'http://localhost:8124/card2.html?m={mode}&s={i}')
            await pg.wait_for_selector('body[data-ok]', state='attached')
            await pg.wait_for_timeout(200)
            await pg.screenshot(path=f'{out}/{i}.png')
        await b.close()
asyncio.run(main())
