"""Compare Gujarati drawings with the system's Kohinoor Gujarati, on a 100-unit grid.

    PYTHONPATH=. uv run python tools/gujcheck.py "ખઘચ" build/guj-check.png

Three rows: Kohinoor Regular (the reference), ours at Regular, ours at Bold. Units are font units; the baseline
is the red line. A character with no drawing yet leaves its cell empty."""
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFont
from fieldtype import gujarati, mono
from fieldtype.engine import Glyph
from fieldtype.sans import _Flat

REF = '/System/Library/Fonts/KohinoorGujarati.ttc'
S, CELL, TOP, BOT, X0 = 0.34, 1000, 820, 320, 60       # scale, cell width, units above and below the baseline, left margin


def ours(ch, weight):
    """The drawing as polygons, or None."""
    fn = gujarati.LETTERS.get(ch)
    if fn is None:
        return None
    mono.set_weight(*weight)
    try:
        g = Glyph(mono.P, 1.0); g.K = mono.P.K
        fn(g)
        pen = _Flat(); g.path().draw(pen)
        return pen.polys
    finally:
        mono.set_weight(*mono.REG)


def main(chars, out):
    cw, rh = int(CELL * S), int((TOP + BOT) * S)
    rows = [('Kohinoor', None), ('Regular', mono.REG), ('Bold', mono.BOLD)]
    im = Image.new('RGB', (cw * len(chars), rh * len(rows)), 'white')
    d = ImageDraw.Draw(im)
    lab = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 10)
    ref = ImageFont.truetype(REF, int(1000 * S), index=3)
    for r, (name, weight) in enumerate(rows):
        base = r * rh + int(TOP * S)
        for i, ch in enumerate(chars):
            ox = i * cw + int(X0 * S)
            for u in range(0, CELL - X0, 100):
                d.line((ox + u * S, r * rh, ox + u * S, (r + 1) * rh), fill=(228, 228, 250))
                d.text((ox + u * S + 1, (r + 1) * rh - 11), str(u), font=lab, fill=(130, 130, 200))
            for u in range(-300, TOP, 100):
                d.line((i * cw, base - u * S, (i + 1) * cw, base - u * S), fill=(255, 150, 150) if u == 0 else (228, 228, 250))
                d.text((i * cw + 1, base - u * S - 10), str(u), font=lab, fill=(130, 130, 200))
            if weight is None:
                d.text((ox, base), ch, font=ref, fill='black', anchor='ls')
            else:
                polys = ours(ch, weight)
                if polys:
                    k = 3
                    m = Image.new('1', (cw * k, rh * k), 0)
                    for poly in polys:
                        t = Image.new('1', m.size, 0)
                        ImageDraw.Draw(t).polygon([((X0 + x) * S * k, (TOP - y) * S * k) for x, y in poly], fill=1)
                        m = ImageChops.logical_xor(m, t)
                    m = m.convert('L').resize((cw, rh), Image.LANCZOS)
                    im.paste((0, 0, 0), (i * cw, r * rh), m)
        d.text((3, r * rh + 2), name, font=lab, fill=(200, 60, 60))
    im.save(out)
    print(out, im.size)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
