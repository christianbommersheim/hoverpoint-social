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
    P=pg.locator('#PORTAL');L=pg.locator('[data-tour=live-search]').first
    async def shot(n):
      await pg.mouse.move(5,5);await pg.wait_for_timeout(450);await L.screenshot(path=f'kl_{n}.png');print(n,await L.bounding_box())
    async def clk(t,root='[data-tour=live-search]'):
      r=await pg.evaluate("([r,n])=>{const x=[...document.querySelectorAll(r+' button')].filter(b=>b.textContent.trim().startsWith(n)&&!b.disabled);x[0]&&x[0].click();return x.length}",[root,t]);print('klick',t,r);await pg.wait_for_timeout(350)
    await P.screenshot(path='kp.png');await shot('0')
    await clk('Fund setzen')
    async def find(fx,fy):
      bb=await L.locator('svg[role=img]').bounding_box();await pg.mouse.click(bb['x']+bb['width']*fx,bb['y']+bb['height']*fy);await pg.wait_for_timeout(300)
    await find(.62,.36);await clk('Fund setzen: an') ;await shot('1')
    await clk('Fund setzen');await find(.38,.70);await clk('Fund setzen: an');await shot('2')
    g=L.locator('svg[role=img] g')
    await g.nth(0).dispatch_event('click');await pg.wait_for_timeout(300);print(await L.inner_text())
    await pg.evaluate("()=>{const x=[...document.querySelectorAll('[data-tour=live-search] button')].find(b=>/Anna/.test(b.textContent));x&&x.click()}");await shot('3');print(await L.inner_text())
    await clk('Gesichert');await shot('4')
    await g.nth(1).dispatch_event('click');await pg.wait_for_timeout(300);await clk('Gesichert');await shot('5');print(await L.inner_text())
    await clk('Ins Ergebnis');await pg.wait_for_timeout(500);await P.screenshot(path='kp2.png');await pg.locator('#SIDE').screenshot(path='ks.png')
    print(json.dumps(await pg.evaluate("""()=>{const o=document.getElementById('PORTAL').getBoundingClientRect();return [...document.querySelectorAll('#PORTAL section,#PORTAL dl,#PORTAL [data-tour]')].map(e=>{const r=e.getBoundingClientRect();return [Math.round(r.x-o.x),Math.round(r.y-o.y),Math.round(r.width),Math.round(r.height),e.innerText.slice(0,40).replace(/\\n+/g,'|')]})}"""),ensure_ascii=False))
    await b.close()
asyncio.run(main())
