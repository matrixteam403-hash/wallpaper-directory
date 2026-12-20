"""Build favicons/*.webp for sites without a card preview.

Run `python3 scripts/favicons.py` after adding raw icons to scripts/fav/.
The raw folder is not committed; only favicons/*.webp are.
Icons that are a plain placeholder (one colour) are skipped.
Requires Pillow.
"""
from pathlib import Path

from PIL import Image

RAW = Path(__file__).resolve().parent / 'fav'
OUT = Path(__file__).resolve().parent.parent / 'favicons'
END = '};\n'


def main():
    OUT.mkdir(exist_ok=True)
    icons = sorted(RAW.glob('*.ico')) + sorted(RAW.glob('*.png'))
    if not icons:
        raise SystemExit(f'No icons in {RAW}; nothing changed.')
    kept = []
    for p in icons:
        im = Image.open(p).convert('RGBA')
        colors = im.convert('RGB').getcolors(maxcolors=100000) or []
        if len(colors) <= 1:
            continue
        bbox = im.getchannel('A').getbbox()
        if bbox:
            im = im.crop(bbox)
        scale = min(48 / im.width, 48 / im.height)
        if scale > 1:
            im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        canvas = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        canvas.paste(im, ((64 - im.width) // 2, (64 - im.height) // 2), im)
        canvas.save(OUT / f'{p.stem}.webp', 'WEBP', quality=92, method=6)
        kept.append(p.stem)
    html = OUT.parent / 'index.html'
    s = html.read_text()
    start = s.index('const FAVICONS = {') + len('const FAVICONS = {')
    stop = s.index(END, start)
    struct = '\n' + ',\n'.join(f"  '{h}': 1" for h in kept) + '\n'
    html.write_text(s[:start] + struct + s[stop:])
    assert html.read_text().count('const FAVICONS = {') == 1
    print(f'{len(kept)} icons, {sum(f.stat().st_size for f in OUT.glob("*.webp")) // 1024} KB total')


if __name__ == '__main__':
    main()
