"""Second capture pass for sites blocked by bot checks or transient errors.

Run `python3 scripts/capture_retry.py [domain ...]`.
Waits out Cloudflare "Just a moment" style challenges (up to 18 s), gives
heavy JS pages (maps.google.com) a long settle time, and re-saves the PNG.
"""
import json
import re
import sys
from pathlib import Path

from capture_thumbs import CACHE, domain_of  # noqa: F401  (env setup lives there)

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / 'data.json').read_text())
RESULTS = json.loads(Path('/tmp/thumbs_results.json').read_text()) if Path('/tmp/thumbs_results.json').exists() else {}

BLOCK_RE = re.compile(r'just a moment|attention required|checking your browser|temporarily unavailable|502|error 5', re.I)
SETTLE = {
    'maps.google.com': 18000,
    'ultrawidewallpapers.net': 6000,
}


def main():
    only = sys.argv[1:]
    targets = [
        (domain_of(x['url']), x['url']) for x in DATA
        if not only or domain_of(x['url']) in only
    ]
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=['--no-sandbox', '--disable-gpu', '--hide-scrollbars',
                  '--force-color-profile=srgb',
                  '--disable-blink-features=AutomationControlled'],
        )
        for domain, url in targets:
            ctx = browser.new_context(
                viewport={'width': 1280, 'height': 800},
                user_agent=('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                            '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'),
                locale='en-US',
                timezone_id='UTC',
                extra_http_headers={'Accept-Language': 'en-US,en;q=0.9'},
            )
            page = ctx.new_page()
            ok = False
            try:
                resp = page.goto(url, wait_until='domcontentloaded', timeout=35000)
                status = resp.status if resp else None
                # Wait out bot challenges: poll the title until it changes.
                for _ in range(12):
                    try:
                        title = (page.title() or '')
                    except Exception:
                        break
                    if not BLOCK_RE.search(title):
                        break
                    page.wait_for_timeout(1500)
                page.wait_for_timeout(SETTLE.get(domain, 2500))
                title = (page.title() or '')[:120]
                page.screenshot(path=str(CACHE / f'{domain}.png'))
                RESULTS[domain] = {'url': url, 'status': status, 'title': title,
                                   'saved': (CACHE / f'{domain}.png').stat().st_size}
                ok = not BLOCK_RE.search(title)
                print(f'[{domain}] status={status} title={title[:70]!r} -> {"saved" if ok else "still blocked"}', flush=True)
            except Exception as e:
                print(f'[{domain}] error: {str(e)[:120]}', flush=True)
            ctx.close()
        browser.close()
    Path('/tmp/thumbs_results.json').write_text(json.dumps(RESULTS, indent=1))


if __name__ == '__main__':
    main()
