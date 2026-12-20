"""Build card previews from cached screenshots and write the THUMBS map into index.html.

Run `python3 scripts/thumbs.py` after new screenshots are added to scripts/cache/.
Requires Pillow. The cache is not committed; only thumbs/*.webp are.
Screenshots must be real pages: drop bot-check or error captures first.
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / 'scripts' / 'cache'
OUT = ROOT / 'thumbs'
W, H = 480, 300
HTML = ROOT / 'index.html'
START = 'const THUMBS = {'
END = '};\n'


def main():
    OUT.mkdir(exist_ok=True)
    if not list(CACHE.glob('*.png')):
        raise SystemExit(f'No screenshots in {CACHE}; nothing changed.')
    entries = {}
    for png in sorted(CACHE.glob('*.png')):
        host = png.stem
        im = Image.open(png).convert('RGB')
        # Crop to 16:10 from the top of the page, then scale down.
        ratio = W / H
        width, height = im.size
        if width / height > ratio:
            new_w = int(height * ratio)
            im = im.crop(((width - new_w) // 2, 0, (width + new_w) // 2, height))
        else:
            new_h = int(width / ratio)
            im = im.crop((0, 0, width, new_h))
        im = im.resize((W, H), Image.LANCZOS)
        im.save(OUT / f'{host}.webp', 'WEBP', quality=62, method=6)
        entries[host] = True
    for old in OUT.glob('*.webp'):
        if old.stem not in entries and entries:
            old.unlink()
    body = ',\n'.join(f"  '{k}': 1" for k in sorted(entries))
    html = HTML.read_text()
    i = html.index(START)
    j = html.index(END, i + len(START))
    old = html[i:j + len(END)]
    if not old.rstrip().endswith('};'):
        raise SystemExit('THUMBS block looks unbalanced; nothing written')
    if html.count('const THUMBS = {') != 1 or html.count('const DATA = [') != 1:
        raise SystemExit('index.html is missing a data block; nothing written')
    html = html[:i] + START + '\n' + body + '\n' + END + html[j + len(END):]
    HTML.write_text(html)
    print(f'{len(entries)} previews, {sum(p.stat().st_size for p in OUT.glob("*.webp")) // 1024} KB total')


if __name__ == '__main__':
    main()
