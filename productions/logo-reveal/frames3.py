import asyncio, sys, pathlib, shutil
from playwright.async_api import async_playwright
D=pathlib.Path(__file__).resolve().parent; FPS=30
import urllib.parse
C=urllib.parse.quote(urllib.parse.quote((D/"contours.json").read_text()))
async def main():
    mode=sys.argv[1]
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--allow-file-access-from-files","--force-color-profile=srgb"])
        pg=await b.new_page(viewport={"width":1080,"height":1920},device_scale_factor=1)
        await pg.goto(f"file://{D}/reveal3.html?c={C}"); await pg.wait_for_function("document.body.dataset.ready==='1'"); await pg.wait_for_timeout(800)
        await pg.evaluate("document.fonts.ready")
        if mode=="stills":
            out=D/"stills"; out.mkdir(exist_ok=True)
            for t in sys.argv[2:]:
                await pg.evaluate(f"window.renderFrame({t})"); await pg.screenshot(path=str(out/f"{t}.jpg"),type="jpeg",quality=88)
        else:
            out=D/"frames"; shutil.rmtree(out,ignore_errors=True); out.mkdir()
            dur=await pg.evaluate("window.DURATION"); n=int(dur*FPS)
            for i in range(n):
                await pg.evaluate(f"window.renderFrame({i/FPS})"); await pg.screenshot(path=str(out/f"f{i:05d}.jpg"),type="jpeg",quality=94)
            print(n,"frames")
        await b.close()
asyncio.run(main())
