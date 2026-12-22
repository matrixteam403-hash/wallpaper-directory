"""Capture a homepage screenshot for every site in data.json.

Run `python3 scripts/capture_thumbs.py` (needs Playwright + Chromium).
Output: scripts/cache/<domain>.png plus /tmp/thumbs_results.json with
status/title notes. Viewport is 1280x800 (16:10), matching the 480x300
crop in scripts/thumbs.py.
"""
import json
import os
import sys
import time
from pathlib import Path

# Headless shell runs against libraries extracted to /tmp/chromelibs
# (see the CI-less VM setup). Harmless if already set.
_LIB = '/tmp/chromelibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_LIB) and _LIB not in os.environ.get('LD_LIBRARY_PATH', ''):
    os.environ['LD_LIBRARY_PATH'] = _LIB + os.pathsep + os.environ.get('LD_LIBRARY_PATH', '')
if os.path.exists('/tmp/fc.conf'):
    os.environ.setdefault('FONTCONFIG_FILE', '/tmp/fc.conf')
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / 'data.json').read_text())
CACHE = ROOT / 'scripts' / 'cache'
CACHE.mkdir(parents=True, exist_ok=True)
RESULTS_PATH = Path('/tmp/thumbs_results.json')

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')
WIDTH, HEIGHT = 1280, 800

# Sites that load their main content slowly (JS grids, iframes).
SLOW = {
    'maps.google.com': 14,   # extra networkidle seconds
    'www.xbox.com': 12,
    'pexels.com': 10,
    'wall.alphacoders.com': 10,
    'wallpaperflare.com': 10,
    'zedge.net': 10,
    'peapix.com': 10,
    'metmuseum.org': 10,
}


def domain_of(url):
    host = urlparse(url).hostname or ''
    return host.removeprefix('www.')


def capture_page(page, url, domain, results):
    status = None
    title = ''
    try:
        resp = page.goto(url, wait_until='domcontentloaded', timeout=35000)
        status = resp.status if resp else None
    except Exception as e:
        results[domain] = {'url': url, 'status': status, 'error': str(e)[:160]}
        print(f'[{domain}] goto error: {str(e)[:120]}', flush=True)
        return False
    idle = SLOW.get(domain, 8)
    try:
        page.wait_for_load_state('networkidle', timeout=idle * 1000)
    except Exception:
        pass
    page.wait_for_timeout(2200)
    try:
        title = (page.title() or '')[:120]
    except Exception:
        pass
    results[domain] = {'url': url, 'status': status, 'title': title}
    print(f'[{domain}] status={status} title={title[:60]!r}', flush=True)
    return status is not None and status < 500


def main():
    from playwright.sync_api import sync_playwright
    only = sys.argv[1:]  # optional: domain filter
    targets = [
        (domain_of(x['url']), x['url']) for x in DATA
        if not only or domain_of(x['url']) in only
    ]
    results = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                '--no-sandbox',
                '--disable-gpu',
                '--hide-scrollbars',
                '--force-color-profile=srgb',
                '--disable-blink-features=AutomationControlled',
            ],
        )
        ctx = browser.new_context(
            viewport={'width': WIDTH, 'height': HEIGHT},
            user_agent=UA,
            locale='en-US',
            timezone_id='UTC',
            device_scale_factor=1,
            color_scheme='light',
        )
        for domain, url in targets:
            out = CACHE / f'{domain}.png'
            page = ctx.new_page()
            ok = False
            for attempt in (1, 2):
                if capture_page(page, url, domain, results):
                    try:
                        page.screenshot(path=str(out))
                        ok = True
                    except Exception as e:
                        results[domain]['error'] = f'screenshot: {str(e)[:120]}'
                if ok:
                    break
                page.wait_for_timeout(1500)
            if ok:
                results[domain]['saved'] = out.stat().st_size
                print(f'[{domain}] saved {out.stat().st_size // 1024} KB', flush=True)
            else:
                results[domain].setdefault('saved', 0)
            page.close()
            time.sleep(0.6)
        browser.close()
    RESULTS_PATH.write_text(json.dumps(results, indent=1))
    saved = sum(1 for r in results.values() if r.get('saved'))
    print(f'DONE {saved}/{len(targets)} saved', flush=True)


if __name__ == '__main__':
    main()
