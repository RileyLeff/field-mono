"""Render PNG proofs of the built font, alone and next to reference monos."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OURS = os.path.join(ROOT, 'build', 'FieldMono-Regular.otf')
HOME = os.path.expanduser('~/Library/Fonts/')
REFS = {'Berkeley Mono': HOME + 'BerkeleyMonoTrial-Regular.otf', 'Commit Mono': HOME + 'CommitMono-400-Regular.otf'}

RUST = """impl<'a, T: Deref<Target = [u8]> + ?Sized> Probe<'a, T> {
    pub fn sap_flux(&self, dt: f64, k: f64) -> Result<f64, Error> {
        // Granier 1985: Fd = 119e-6 * K^1.231
        if dt <= 0.0 { return Err(Error::Probe(0x1F)); }
        Ok(119e-6 * k.powf(1.231))
    }
}
0O 1lI| `'" {}[]() != => <= -> :: #[derive] @ $ % & * ~ ^ _"""

SHEET = ["abcdefghijklm", "nopqrstuvwxyz", "ABCDEFGHIJKLM", "NOPQRSTUVWXYZ", "0123456789 .,:;!?", "'\"`()[]{}<>/\\|-_+=", "*#%&@$^~"]


def sheet(path, out, size=120, lines=SHEET):
    f = ImageFont.truetype(path, size)
    lh = int(size * 1.32); w = int(size * 0.6 * max(len(l) for l in lines)) + 80
    im = Image.new('L', (w, lh * len(lines) + 60), 255); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        d.text((40, 30 + i * lh), l, font=f, fill=0)
    im.save(out)


def compare(out, size=26, text=RUST):
    fonts = [('Field Mono', OURS)] + list(REFS.items())
    lab = ImageFont.truetype(OURS, 18)
    lines = text.split('\n'); lh = int(size * 1.5)
    block = lh * len(lines) + 70
    im = Image.new('L', (int(size * 0.62 * max(len(l) for l in lines)) + 80, block * len(fonts) + 20), 255); d = ImageDraw.Draw(im)
    for j, (name, path) in enumerate(fonts):
        y = 20 + j * block
        d.text((40, y), name.upper(), font=lab, fill=120)
        f = ImageFont.truetype(path, size)
        for i, l in enumerate(lines):
            d.text((40, y + 36 + i * lh), l, font=f, fill=0)
    im.save(out)


if __name__ == '__main__':
    b = os.path.join(ROOT, 'build')
    which = sys.argv[1:] or ['sheet', 'compare']
    if 'sheet' in which: sheet(OURS, os.path.join(b, 'sheet.png'))
    if 'compare' in which: compare(os.path.join(b, 'compare.png'))
    if 'small' in which: compare(os.path.join(b, 'compare_small.png'), size=13)
    for w in which:
        if w.startswith('t:'): sheet(OURS, os.path.join(b, 'test.png'), 200, [w[2:]])
