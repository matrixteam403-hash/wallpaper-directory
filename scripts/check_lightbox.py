import os, json
from pathlib import Path
os.environ.setdefault("LD_LIBRARY_PATH", os.path.expanduser("~/libs-wall/usr/lib/x86_64-linux-gnu"))
os.environ.setdefault("FONTCONFIG_FILE", str(Path(__file__).resolve().parent / "fonts.conf"))
from playwright.sync_api import sync_playwright

for w in (320, 390, 768, 1440):
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage", "--disable-crashpad"])
        pg = b.new_page(viewport={"width": w, "height": 900})
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("http://127.0.0.1:3002/", wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_timeout(900)
        pg.click('.card-thumb[data-preview="2"]')
        pg.wait_for_timeout(600)
        d = pg.evaluate("""() => {
          const lb = document.querySelector('#lightbox');
          const img = document.querySelector('#lightbox-img');
          const perf = performance.getEntriesByType('resource').map(r => r.name).filter(n => n.includes('/thumbs/') || n.includes('/favicons/'));
          return {open: !lb.hidden, src: img.getAttribute('src'), alt: img.alt,
                  prevDisabled: document.querySelector('#lightbox-prev').disabled,
                  nextDisabled: document.querySelector('#lightbox-next').disabled,
                  focused: document.activeElement.id,
                  loadedResources: perf.length, overflowX: document.documentElement.scrollWidth > document.documentElement.clientWidth};
        }""")
        print(w, json.dumps(d), "errors:", errs[:3])
        pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(400)
        print("  after ArrowRight:", pg.evaluate("document.querySelector('#lightbox-count').textContent"))
        pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
        print("  after Esc hidden:", pg.evaluate("document.querySelector('#lightbox').hidden"),
              "focus back on thumb:", pg.evaluate("document.activeElement.getAttribute('data-preview')"))
        b.close()
print("done")
