import asyncio,json,sys
from playwright.async_api import async_playwright
S=json.load(open('sizes.json'))
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for n,(w,h) in S.items():
            pg=await b.new_page(viewport={'width':w,'height':h},device_scale_factor=2)
            await pg.goto(f'file://{__import__('os').path.abspath(n+'.html')}'); await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'../img/{n}.jpg',type='jpeg',quality=85); await pg.close()
        await b.close()
asyncio.run(m())
