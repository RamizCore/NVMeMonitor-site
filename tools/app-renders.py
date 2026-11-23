#!/usr/bin/env python3
"""Crop the app's proof renders into the images the site uses.

Usage: tools/app-renders.py <renders-dir> [locale ...]

<renders-dir> holds the PNG attachments exported from the app's render tests,
named as the tests name them: <lang>-collapsed-light.png, <lang>-temperature-dark.png,
<lang>-health-light.png, <lang>-settings-alerts-recommended-light.png, and the
widget renders prefixed with the language, <lang>-widget-small-warm-light.png.
A Fahrenheit popover is expected as <lang>-collapsed-light-f.png.

Writes WebP files to public/assets/app/<locale>/ and their pixel sizes to
app-renders.json, which build.mjs reads. Needs Pillow and cwebp.
"""
import json
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'public/assets/app'
MANIFEST = ROOT / 'app-renders.json'
THEMES = ('light', 'dark')


def runs(values, test, minimum):
    """Index ranges where test(value) holds for at least `minimum` items."""
    found, start = [], None
    for index, value in enumerate(list(values) + [None]):
        if value is not None and test(value):
            if start is None:
                start = index
        elif start is not None:
            if index - start >= minimum:
                found.append((start, index))
            start = None
    return found


def popover_cards(image):
    """The bordered cards of a popover render: (left, right, [(top, bottom), ...])."""
    pixels = image.load()
    background = pixels[2, 2]
    column = [pixels[44, y] for y in range(image.height)]
    cards = runs(column, lambda colour: colour != background, 110)
    middle = (cards[0][0] + cards[0][1]) // 2
    row = [pixels[x, middle] for x in range(image.width)]
    left = next(x for x, colour in enumerate(row) if colour != background)
    right = image.width - next(x for x, colour in enumerate(reversed(row)) if colour != background)
    return left, right, cards


def card_sections(image, top, bottom):
    """Split a card at its full-width dividers; returns the inner (top, bottom) of each section."""
    pixels = image.load()
    column = [pixels[44, y] for y in range(top, bottom)]
    fill = Counter(column).most_common(1)[0][0]
    lines = runs(column, lambda colour: colour != fill, 1)
    edges = [(top + a, top + b) for a, b in lines]
    return [(edges[i][1], edges[i + 1][0]) for i in range(len(edges) - 1)]


def notification_settings(image):
    """The Notifications group and the Focus panel of the Settings > Alerts render."""
    pixels = image.load()
    width, height = image.size
    # The detail pane is the widest stretch of one colour along the top edge.
    row = [pixels[x, 5] for x in range(width)]
    pane = Counter(row).most_common(1)[0][0]
    start, end = max(runs(row, lambda colour: colour == pane, 200), key=lambda r: r[1] - r[0])
    # Groups sit 54 px inside the pane; their left border is a long vertical line.
    edge = start + 54
    column = [not (pixels[edge, y] == pane == pixels[edge + 1, y]) for y in range(height)]
    groups = runs(column, bool, 100)
    top, bottom = groups[-2][0], groups[-1][1]
    # A tight crop keeps the headings above and below out; the pane colour is added back as padding.
    inset, padding = 10, 30
    crop = image.crop((edge - inset, top - inset, end - 54 + inset, bottom + inset))
    framed = Image.new('RGBA', (crop.width + 2 * padding, crop.height + 2 * padding), pane)
    framed.paste(crop, (padding, padding))
    return framed


def webp(image, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix='.png') as source:
        image.save(source.name)
        subprocess.run(['cwebp', '-quiet', '-lossless', '-z', '9', '-exact', source.name, '-o', str(path)], check=True)
    return list(image.size)


def crop_locale(renders, lang):
    out = OUT / lang.lower()
    sizes = {}

    def source(name):
        return Image.open(renders / f'{lang}-{name}.png').convert('RGBA')

    for theme in THEMES:
        collapsed = source(f'collapsed-{theme}')
        sizes[f'hero-{theme}-c'] = webp(collapsed, out / f'hero-{theme}-c.webp')
        sizes[f'hero-{theme}-f'] = webp(source(f'collapsed-{theme}-f'), out / f'hero-{theme}-f.webp')

        left, right, cards = popover_cards(collapsed)
        top, bottom = cards[1]
        sizes[f'summary-{theme}'] = webp(collapsed.crop((left + 2, top + 2, right - 2, bottom - 2)),
                                         out / f'summary-{theme}.webp')

        for name, index in (('temperature', 0), ('health', 1)):
            render = source(f'{name}-{theme}')
            left, right, cards = popover_cards(render)
            top, bottom = card_sections(render, *cards[2])[index]
            sizes[f'{name}-{theme}'] = webp(render.crop((left + 2, top, right - 2, bottom)),
                                            out / f'{name}-{theme}.webp')

        settings = source(f'settings-alerts-recommended-{theme}')
        sizes[f'alerts-{theme}'] = webp(notification_settings(settings), out / f'alerts-{theme}.webp')

        for family in ('small', 'medium'):
            sizes[f'widget-{family}-{theme}'] = webp(source(f'widget-{family}-warm-{theme}'),
                                                     out / f'widget-{family}-{theme}.webp')
    return sizes


def main():
    renders = Path(sys.argv[1])
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    for lang in sys.argv[2:] or sorted({p.name.split('-collapsed-')[0] for p in renders.glob('*-collapsed-light.png')}):
        manifest[lang] = crop_locale(renders, lang)
        print(lang, len(manifest[lang]), 'images')
    MANIFEST.write_text(json.dumps(dict(sorted(manifest.items())), indent=2) + '\n')


if __name__ == '__main__':
    main()
