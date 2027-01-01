import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlparse
ROOT = Path(__file__).resolve().parent.parent
class DirectoryTests(unittest.TestCase):
    def test_data(self):
        data = json.loads((ROOT/'data.json').read_text())
        self.assertEqual(len(data), 110)
        self.assertEqual(len({x["url"] for x in data}), 110)
        self.assertEqual({x['category'] for x in data}, {'general','photo','minimal','stock','wide','gaming','art','live'})
        for item in data:
            self.assertTrue(all(item.get(k) for k in ('name','url','description','platform','category')))
            url=urlparse(item['url'])
            self.assertEqual(url.scheme, 'https')
            self.assertTrue(url.hostname)
    def test_names_unique_and_trimmed(self):
        data = json.loads((ROOT/'data.json').read_text())
        names = [x['name'].strip().lower() for x in data]
        self.assertEqual(len(names), len(set(names)))
        for item in data:
            self.assertEqual(item['name'], item['name'].strip())
            self.assertEqual(item['description'], item['description'].strip())
    def test_page_accessibility_basics(self):
        html = (ROOT/'index.html').read_text()
        self.assertIn('<html lang="fa" dir="rtl">', html)
        self.assertIn('viewport-fit=cover', html)
        for tag in re.findall(r'<img\b[^>]*>', html):
            self.assertIn('alt=', tag)
    def test_readme_and_meta_counts_match_data(self):
        n=len(json.loads((ROOT/'data.json').read_text()))
        html=(ROOT/'index.html').read_text()
        readme=(ROOT/'README.md').read_text()
        self.assertIn(f'directory of {n} wallpaper resources',readme)
        fa=str(n).translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹'))
        self.assertIn(f'>{fa}<',html)
        self.assertIn(f'directory of {n} wallpaper sites',html)
        self.assertEqual(len(re.findall(r'^- ',readme,re.M))>0,True)
    def test_embedded_data_synced(self):
        html=(ROOT/'index.html').read_text()
        data=re.search(r'const DATA = (.*?);\nconst descriptionsEN =',html,re.S).group(1)
        self.assertEqual(json.loads(data),json.loads((ROOT/'data.json').read_text()))
    def test_safety_and_assets(self):
        html=(ROOT/'index.html').read_text()
        self.assertIn('noopener noreferrer',html)
        self.assertIn('شرایط ثبت‌نام',html)
        self.assertTrue((ROOT/'icon.svg').exists())
        thumbs=re.search(r'const THUMBS = \{(.*?)\};',html,re.S).group(1)
        hosts=re.findall(r"'([^']+)': 1",thumbs)
        self.assertTrue(hosts)
        for host in hosts:
            self.assertTrue((ROOT/'thumbs'/f'{host}.webp').exists(),host)
        self.assertEqual(html.count('const THUMBS = {'),1)
        data=json.loads((ROOT/'data.json').read_text())
        urls={urlparse(x['url']).hostname.removeprefix('www.') for x in data}
        down=re.search(r'const DOWN = \{(.*?)\};',html,re.S).group(1)
        down_hosts=re.findall(r"'([^']+)': '\d{4}-\d{2}-\d{2}'",down)
        self.assertTrue(down_hosts)
        for host in down_hosts:
            self.assertTrue(host in urls,host)
            self.assertIn(host,re.search(r'const FAVICONS = \{(.*?)\};',html,re.S).group(1)+re.search(r'const THUMBS = \{(.*?)\};',html,re.S).group(1),host)
        self.assertEqual(html.count('const DOWN = {'),1)
        self.assertEqual(html.count('data-health="'),3)
        for key in ('all','up','down'):
            self.assertIn(f'data-health="{key}"',html)
        self.assertIn('<option value="visits"',html)
        self.assertIn("const VISIT_KEY = 'wallgallery-visits'",html)
        self.assertIn('function recordVisit(url)',html)
        self.assertIn('a[data-site]',html)
        self.assertIn('function refreshVisits()',html)
        self.assertIn('function visitsChip(t, seen, isTop = false)',html)
        self.assertIn('prefers-reduced-motion:no-preference',html)
        self.assertIn('id="clear-visits"',html)
        self.assertIn('data-clear-visits',html)
        self.assertIn('function lastSeenHtml(t, url)',html)
        self.assertIn("const raw = JSON.parse(localStorage.getItem(VISIT_KEY) || '{}') || {};",html)
        # both languages carry the new labels
        for key in ('lastVisit','lastVisitAria','clearVisits','clearVisitsConfirm','visitsCleared'):
            self.assertEqual(len(re.findall(rf'^\s{{4}}{key}:',html,re.M)),2,key)
        # round 13: fade masks the cut edge (opaque at the overflow edge)
        self.assertIn('inset-inline-end:0;width:44px;pointer-events:none;background:linear-gradient(to right,#0d1827,transparent)',html)
        self.assertIn('html[dir=ltr] .filters-fade::after{background:linear-gradient(to left,#0d1827,transparent)}',html)
        # round 13: language switch disarms the two-click clear-visits button
        self.assertIn('clearTimeout(armTimer);\n    delete clearVisits.dataset.armed;',html)
        # round 13: updateFade listeners are registered once
        self.assertEqual(html.count("addEventListener('scroll', updateFade"),1)
        self.assertEqual(html.count("addEventListener('resize', updateFade"),1)
        # round 14: lightbox preloads neighbours so arrows/swipes feel instant
        self.assertIn('function previewImageSrc(x)', html)
        self.assertIn('function preloadPreview(i)', html)
        self.assertIn('preloadPreview(previewIndex);', html)
        # round 14: focus trap skips disabled prev/next at the ends
        self.assertIn("!el.hidden && !el.disabled && el.offsetParent !== null", html)
        # round 14: filter fade recomputed after the webfont loads
        self.assertIn('document.fonts.ready.then(updateFade)', html)
        # lightbox: a stale slower load must not overwrite a newer image
        self.assertIn('let lightboxSeq = 0;', html)
        self.assertIn('const seq = ++lightboxSeq;', html)
        self.assertIn('if (seq !== lightboxSeq) return;', html)
        # lightbox: re-selecting the shown image also cancels a pending load
        self.assertIn("  // Re-selecting the shown image must also cancel any pending load for another one.\n  const seq = ++lightboxSeq;\n  if (img.getAttribute('src') === src) {", html)
        # lightbox: closing cancels a pending load and resets the fade styles
        self.assertIn('  // Cancel a pending load: a slow image must not paint after the box closes.\n  lightboxSeq++;', html)
        self.assertIn("  img.style.transition = '';\n  img.style.opacity = '';\n  box.hidden = true;", html)
        # lightbox: the initials fallback also cancels a pending load
        self.assertIn("    // Cancel a pending load: it must not paint over the initials fallback.\n    lightboxSeq++;", html)
        # lightbox reserves the right box: 480x300 for screenshots, 64x64 for icons
        self.assertIn('img.width = THUMBS[domain] ? 480 : 64;', html)
        self.assertIn('img.height = THUMBS[domain] ? 300 : 64;', html)
        self.assertIn('<img id="lightbox-img" alt="" width="480" height="300" decoding="async">', html)
        # round 13: lightbox swipe on touch devices
        self.assertIn('touch-action:pan-y',html)
        self.assertIn('const towardNext = rtl ? dx > 0 : dx < 0;',html)
        self.assertIn('lightboxBox.addEventListener(\'pointercancel\'',html)
        # lightbox swipe starts on the stage only, not on buttons or links
        self.assertIn("if (e.target.closest('button, a')) { swipeX = swipeY = null; return; }", html)
        # lightbox: a failed image switches the count to the no-preview text
        self.assertIn("  // Match the no-image branch: the count says there is no preview.\n  $('#lightbox-count').textContent = translations[lang].previewNone;", html)
        # lightbox: a rebuilt opener sends focus to the search box on close
        self.assertIn("  // The opener may have been rebuilt by a re-render; then focus the search box.\n  if (previewOpener && document.contains(previewOpener)) previewOpener.focus();\n  else if (previewOpener) $('#search').focus();", html)
        # first four cards load eagerly, the rest stay lazy
        self.assertEqual(html.count('loading="${i < 4 ? \'eager\' : \'lazy\'}"'), 2)
        # lightbox nav buttons keep the 44px touch target on small screens
        self.assertIn('.lightbox-nav{width:44px;height:44px}', html)
        self.assertNotIn('.lightbox-nav{width:38px;height:38px}', html)
        # lightbox count announces navigation to screen readers
        self.assertIn('<span class="lightbox-count" id="lightbox-count" aria-live="polite"></span>', html)
        # print stylesheet hides an open lightbox
        self.assertIn('.filters-fade::after,.lightbox{display:none!important}', html)
        # a failed hero image hides itself, leaving the mini background
        self.assertIn("// If the hero image fails, the blurred mini background underneath stays.\n$('#hero-img').addEventListener('error', e => { e.currentTarget.hidden = true; });", html)
        # render closes an open preview when the list shrinks past it
        self.assertIn("  // If the list shrank past the open preview, close it instead of pointing at the wrong site.\n  if (!$('#lightbox').hidden && previewIndex >= visibleItems.length) closePreview();", html)
        favs=re.search(r'const FAVICONS = \{(.*?)\};',html,re.S).group(1)
        fav_hosts=re.findall(r"'([^']+)': 1",favs)
        for host in fav_hosts:
            self.assertFalse(host in hosts,host)
            self.assertTrue((ROOT/'favicons'/f'{host}.webp').exists(),host)
        # screenshots: THUMBS map matches the files on disk, mostly real captures
        self.assertGreaterEqual(len(hosts),40)
        self.assertEqual(len(hosts),len(list((ROOT/'thumbs').glob('*.webp'))))
        self.assertIn('ultrawidewallpapers.net',hosts)
        self.assertIn('4kwallpapers.com',hosts)
        # alt text: previewAlt in both languages, used on card thumb and lightbox
        self.assertEqual(len(re.findall(r'^\s{4}previewAlt:',html,re.M)),2,'previewAlt')
        self.assertIn('alt="${esc(`${x.name} — ${t.previewAlt}`)}"',html)
        self.assertIn('img.alt = `${x.name} — ${t.previewAlt}`;',html)
        self.assertIn('alt="${esc(x.name)}"',html)
    def test_deep_links_a11y_and_errors(self):
        html = (ROOT/'index.html').read_text()
        # round 15: search, category, sort and status live in the URL and come back from it
        for key in ('URL_KEYS', 'readUrlState', 'syncUrl', 'applyUrlState', "addEventListener('popstate', applyUrlState)"):
            self.assertIn(key, html)
        self.assertIn("history.replaceState(null, '', location.pathname + (qs ? '?' + qs : '') + location.hash)", html)
        self.assertEqual(html.count('  syncUrl();'), 7)
        # filter chips follow the visual direction in RTL
        self.assertIn("if (e.key === 'ArrowRight') next = chips[rtl ? i - 1 : i + 1];", html)
        self.assertIn("else if (e.key === 'ArrowLeft') next = chips[rtl ? i + 1 : i - 1];", html)
        self.assertNotIn("if (e.key === 'ArrowRight') next = chips[i + 1];", html)
        # lightbox: page behind is inert, and arrows stop at the ends instead of wrapping
        self.assertIn('function setPageInert(on)', html)
        self.assertIn("['header.header', 'main', 'footer.footer', '.skip']", html)
        self.assertIn('function stepPreview(d)', html)
        self.assertIn("if (next < 0 || next >= visibleItems.length) return;", html)
        self.assertIn("else if (e.key === 'ArrowRight') { e.preventDefault(); stepPreview(rtl ? -1 : 1); }", html)
        self.assertIn("$('#lightbox-next').addEventListener('click', () => stepPreview(1));", html)
        self.assertNotIn('openPreview(previewIndex + 1)', html)
        self.assertNotIn('openPreview(previewIndex - 1)', html)
        # clear-filter button shows a focus ring
        self.assertIn('.clear-btn:focus-visible{outline:2px solid #9fd2ff;outline-offset:2px}', html)
        self.assertEqual(html.count('animation:chip-in'), 1)
        # startup failure shows a message and a reload button
        for key in ('loadErrorTitle', 'loadError', 'reload'):
            self.assertEqual(len(re.findall(rf'^\s{{4}}{key}:', html, re.M)), 2, key)
        self.assertIn('<div class="empty" role="alert">', html)
        self.assertIn("if (e.target.closest('[data-reload]')) { location.reload(); return; }", html)
    def test_search_and_shortcuts(self):
        html=(ROOT/'index.html').read_text()
        self.assertIn("e.key === '/'",html)
        self.assertIn("(e.ctrlKey || e.metaKey)",html)
        self.assertIn('aria-keyshortcuts="/ Control+K Meta+K"',html)
        self.assertIn('id="search-clear"',html)
        self.assertIn('function highlight(text, terms, raw = [])',html)
        self.assertIn('empty-query',html)
    def test_seo_metadata_and_structured_data(self):
        html = (ROOT/'index.html').read_text()
        canonical = re.search(r'<link rel="canonical" href="([^"]+)"', html).group(1)
        self.assertEqual(re.search(r'<meta property="og:url" content="([^"]+)"', html).group(1), canonical)
        self.assertEqual(re.search(r'<meta name="twitter:card" content="([^"]+)"', html).group(1), 'summary_large_image')
        self.assertEqual(re.search(r'<meta name="twitter:site" content="([^"]+)"', html).group(1), '@MatrixTeam403')
        schemas = [json.loads(block) for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]
        website = next(schema for schema in schemas if schema.get('@type') == 'WebSite')
        graph = next(schema for schema in schemas if '@graph' in schema)
        self.assertEqual(website['url'], canonical)
        self.assertEqual(website['inLanguage'], ['fa', 'en'])
        nodes = {item['@type']: item for item in graph['@graph']}
        self.assertEqual(nodes['WebPage']['url'], canonical)
        self.assertEqual(nodes['WebPage']['publisher']['@id'], nodes['Organization']['@id'])
        self.assertIn('https://github.com/matrixteam403-hash', nodes['Organization']['sameAs'])
    def test_borderless_refresh_and_overflow_guard(self):
        html=(ROOT/'index.html').read_text()
        self.assertIn('/* Design refresh 2026-12-29', html)
        self.assertIn('html,body{max-width:100%;overflow-x:clip}', html)
        # mobile bands go edge to edge and lose their rounded frame
        self.assertIn('.hero,.toolbar,.notice,.extra{margin-inline:calc(var(--gutter)*-1);border-radius:0}', html)
        for rule in ('.card{border:0;', '.toolbar{border:0;', '.hero{border:0;', '.notice{border:0;', '.extra{border:0;', '.header{border-bottom:0;', '.footer{border-top:0;'):
            self.assertIn(rule, html)
        # every listed site is https and names are unique
        data=json.loads((ROOT/'data.json').read_text())
        self.assertEqual(len({x['name'].lower() for x in data}), len(data))
        en=re.search(r'const descriptionsEN = \[(.*?)\n\];', html, re.S).group(1)
        self.assertEqual(len([l for l in en.split('\n') if l.strip()]), len(data))

    def test_device_filter_and_new_badge(self):
        html=(ROOT/'index.html').read_text()
        data=json.loads((ROOT/'data.json').read_text())
        # device / screen filter: a select, persisted in localStorage and the URL
        self.assertIn('<select id="device"', html)
        for v in ('all','desktop','mobile','tablet','ultrawide','dual'):
            self.assertIn(f'<option value="{v}"', html)
        self.assertIn("const URL_KEYS = ['q', 'cat', 'sort', 'health', 'device'];", html)
        self.assertIn('&& fitsDevice(x));', html)
        self.assertIn("localStorage.setItem('wallgallery-device', device)", html)
        # every platform word in the data is one the device filter knows
        words={p.strip() for x in data for p in x['platform'].split('،')}
        self.assertLessEqual(words,{'دسکتاپ','موبایل','تبلت','اولتراواید','دو مانیتوره'})
        # newest sort and "New" badge, driven by an ISO "added" date
        self.assertIn('<option value="newest"', html)
        self.assertIn("'newest'];", html)
        self.assertIn('class="badge new"', html)
        added=[x for x in data if 'added' in x]
        self.assertGreaterEqual(len(added),10)
        for x in added: self.assertRegex(x['added'], r'^\d{4}-\d{2}-\d{2}$')
        # dead entry removed, still-listed outage marked
        self.assertFalse(any('simpledesktops.com' in x['url'] for x in data))
        self.assertNotIn('simpledesktops.com', html.split('const DOWN = {')[1].split('};')[0])

    def test_bilingual_texts_match(self):
        html=(ROOT/'index.html').read_text()
        fa=html[html.find('  fa: {'):html.find('  en: {')]
        en=html[html.find('  en: {'):html.find('};\n\nconst $')]
        keys=lambda block: set(re.findall(r'^\s{4}(\w+):',block,re.M))
        self.assertEqual(keys(fa),keys(en))
        self.assertIn('dir="rtl"', html.split('<body')[0])

    def test_images_have_alt_and_external_links_are_safe(self):
        html=(ROOT/'index.html').read_text(encoding='utf-8')
        for tag in re.findall(r'<img\b[^>]*>',html):
            self.assertIn('alt=',tag,tag[:80])
        for tag in re.findall(r'<a\b[^>]*target="_blank"[^>]*>',html):
            self.assertIn('noopener',tag,tag[:80])

if __name__=='__main__': unittest.main()
