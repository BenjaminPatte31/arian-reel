"""Usage : python3 frames.py stills t1 t2 ...   -> stills/t.jpg
          python3 frames.py video                -> frames/fNNNNN.jpg (30 fps)
Voix de synthèse : lines.json + vo/durations.json. Voix d'Enzo : words.json (caler.py) s'il existe."""
import asyncio, json, sys, urllib.parse, pathlib, shutil
from playwright.async_api import async_playwright
D = pathlib.Path(__file__).resolve().parent
FPS = 30
TL = json.load(open(D / "timeline.json"))
q = lambda o: urllib.parse.quote(urllib.parse.quote(json.dumps(o, ensure_ascii=False)))
if (D / "words.json").exists():
    ARGS = f"tl={q(TL)}&words={q(json.load(open(D / 'words.json')))}"
else:
    ARGS = f"tl={q(TL)}&lines={q(json.load(open(D / 'lines.json')))}&vo={q(json.load(open(D / 'vo/durations.json')))}"

async def main():
    mode = sys.argv[1]
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--allow-file-access-from-files", "--force-color-profile=srgb"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        await pg.goto(f"file://{D}/reel.html?{ARGS}")
        await pg.wait_for_function("document.body.dataset.ready==='1'")
        await pg.wait_for_timeout(500)
        if mode == "stills":
            out = D / "stills"; out.mkdir(exist_ok=True)
            for t in sys.argv[2:]:
                await pg.evaluate(f"window.renderFrame({t})")
                await pg.screenshot(path=str(out / f"{t}.jpg"), type="jpeg", quality=88)
        else:
            out = D / "frames"; shutil.rmtree(out, ignore_errors=True); out.mkdir()
            n = int(TL["_end"] * FPS)
            for i in range(n):
                await pg.evaluate(f"window.renderFrame({i / FPS})")
                await pg.screenshot(path=str(out / f"f{i:05d}.jpg"), type="jpeg", quality=92)
            print(n, "frames")
        await b.close()

asyncio.run(main())
