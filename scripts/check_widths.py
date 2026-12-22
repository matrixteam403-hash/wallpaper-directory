import os, json
from pathlib import Path
os.environ.setdefault("LD_LIBRARY_PATH", os.path.expanduser("~/libs-wall/usr/lib/x86_64-linux-gnu"))
os.environ.setdefault("FONTCONFIG_FILE", str(Path(__file__).resolve().parent / "fonts.conf"))
from playwright.sync_api import sync_playwright

for lang in ("fa", "en"):
  for w in (320, 390, 768, 1440):
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage", "--disable-crashpad"])
        ctx = b.new_context(viewport={"width": w, "height": 900})
        pg = ctx.new_page()
        if lang == "en":
            pg.add_init_script("try{localStorage.setItem('wallgallery-language','en')}catch(e){}")
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("http://127.0.0.1:3002/", wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_timeout(800)
        d = pg.evaluate("""() => {
          const imgs = [...document.querySelectorAll('.card img')];
          const broken = imgs.filter(i => i.complete && i.naturalWidth === 0).length;
          const noAlt = imgs.filter(i => !i.getAttribute('alt')).length;
          const cards = document.querySelectorAll('.card').length;
          const thumbs = document.querySelectorAll('.card .thumb').length;
          const favs = document.querySelectorAll('.card img.fav').length;
          const fallbacks = document.querySelectorAll('.card .initials').length;
          return {cards, thumbs, favs, fallbacks, imgs: imgs.length, broken, noAlt,
                  overflowX: document.documentElement.scrollWidth > document.documentElement.clientWidth,
                  scrollW: document.documentElement.scrollWidth, clientW: document.documentElement.clientWidth};
        }""")
        print(lang, w, json.dumps(d), "consoleErrors:", errs[:3])
        ctx.close()
        b.close()
print("done")
