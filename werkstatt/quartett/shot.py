import sys, asyncio
from playwright.async_api import async_playwright
# shot.py <ausgabeordner> id1 id2 ...  -> <ordner>/<id>.png (1080x1350)
out, ids = sys.argv[1], sys.argv[2:]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1080, 'height': 1350})
        for i in ids:
            await pg.goto(f'http://localhost:8124/card.html?s={i}')
            await pg.wait_for_selector('body[data-ok]')
            await pg.wait_for_timeout(250)
            await pg.screenshot(path=f'{out}/{i}.png')
        await b.close()
asyncio.run(main())
