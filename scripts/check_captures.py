"""Flag blank or near-blank captures before they become card previews.

Run `python3 scripts/check_captures.py`. Prints one line per cached PNG:
OK or a reason (too few colours, too dark/light, wrong size).
"""
from pathlib import Path

from PIL import Image

CACHE = Path(__file__).resolve().parent / 'cache'
W, H = 1280, 800


def assess(p):
    im = Image.open(p).convert('RGB')
    if abs(im.width - W) > 2 or abs(im.height - H) > 2:
        return f'wrong size {im.width}x{im.height}'
    sample = im.resize((120, 75))
    # getcolors() yields (count, (r, g, b)) pairs.
    colors = sample.getcolors(maxcolors=100000) or []
    n = len(colors)
    total = sum(w for w, _ in colors)
    r = sum(w * c[0] for w, c in colors) / total
    g = sum(w * c[1] for w, c in colors) / total
    b = sum(w * c[2] for w, c in colors) / total
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    if n < 24:
        return f'flat ({n} colours)'
    if lum < 12 or lum > 246:
        return f'extreme brightness {lum:.0f}'
    return 'ok'


def main():
    bad = 0
    for p in sorted(CACHE.glob('*.png')):
        reason = assess(p)
        mark = 'OK  ' if reason == 'ok' else 'BAD '
        if reason != 'ok':
            bad += 1
        print(f'{mark} {p.stem:32s} {reason} {p.stat().st_size // 1024} KB')
    print(f'{bad} flagged')


if __name__ == '__main__':
    main()
