import asyncio,datetime,json
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    pg=await b.new_page(viewport=dict(width=1440,height=2600),device_scale_factor=3,locale='de-DE',timezone_id='Europe/Berlin')
    await pg.clock.install(time=datetime.datetime(2027,5,14,18,40))
    await pg.goto('https://web.hoverpoint.info/de/demo?art=kitz',wait_until='domcontentloaded',timeout=90000)
    await pg.wait_for_timeout(9000)
    try: await pg.get_by_role('button',name='Ablehnen').first.click(timeout=3000)
    except Exception: pass
    await pg.keyboard.press('Escape');await pg.wait_for_timeout(500)
    await pg.locator('main select').first.select_option(label='Live-Suche mit Helfern');await pg.wait_for_timeout(1500)
    await pg.evaluate("""()=>{let e=[...document.querySelectorAll('main p')].filter(x=>x.textContent.trim()=='Kitzrettung Musterdorf e. V.').pop();
      while(!(e.className+'').includes('@container'))e=e.parentElement;e.id='PORTAL';e.style.width='560px';e.style.height='2300px';e.parentElement.lastElementChild.id='SIDE';
      const s=document.querySelector('[data-tour=live-search]');let q=s;while(q&&q.id!='PORTAL'){const c=getComputedStyle(q);if(/auto|scroll|hidden/.test(c.overflowY)||c.maxHeight!='none'){q.style.maxHeight='none';q.style.overflow='visible'}q=q.parentElement}}""")
    await pg.wait_for_timeout(600)
    r=await pg.evaluate('''()=>{const h=[...document.querySelectorAll('#PORTAL *')].filter(e=>e.children.length==0&&e.textContent.trim()=='Kitzsuche Birkenhofwiese 2').pop();let m=h;while(m&&!m.querySelector('[data-tour=live-search]'))m=m.parentElement;m.id='MODAL';let q=m.parentElement;while(q.id!='PORTAL'){q.style.height='1900px';q.style.overflow='visible';q=q.parentElement}q.style.height='2200px';m.style.position='absolute';m.style.top='20px';m.style.transform='none';const o=m.getBoundingClientRect();return [...m.querySelectorAll('section,dl,h2,h3,p,div')].map(e=>{const r=e.getBoundingClientRect();return [e.tagName,Math.round(r.x-o.x),Math.round(r.y-o.y),Math.round(r.width),Math.round(r.height),e.innerText.slice(0,30).replace(/\\n+/g,'|')]}).slice(0,26)}''')
    for x in r:print(x)
    await pg.wait_for_timeout(500);await pg.locator('#MODAL').screenshot(path='km.png')
    await b.close()
asyncio.run(main())
