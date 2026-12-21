import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport=dict(width=1080,height=1350))
        for i in range(9):
            await pg.goto(f'http://localhost:8123/uhrpost.html?s={i}');await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'final/Hoverpoint-Post-Uhr-{i+1}.jpg',type='jpeg',quality=92)
        await b.close()
asyncio.run(main())
