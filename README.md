# Field Mono

A monospace font for code. Five weights from Light to Bold, each with an italic, and 1,029 characters.

![Some of the characters in Field Mono](docs/field-mono.png)

This is v0.1. It isn't finished, and letters will still change.

## Build it

The font is drawn in Python, one short function per letter. You need [uv](https://docs.astral.sh/uv/).

```bash
PYTHONPATH=. uv run python build_mono.py
```

The fonts land in `build/field-mono/`:

- `ttf/` has one file per style. Install these.
- `variable/` has every weight in one file, upright and italic.
- `web/` has the same fonts as woff2.

Check them after a change:

```bash
PYTHONPATH=. uv run python tools/check_mono.py
```

## Where things are

- `fieldtype/fieldmono.py`: the letters and digits. Signs and symbols are in the two files next to it.
- `fieldtype/clean.py`: turns strokes into outlines.
- `tools/pitch.html`: the demo page. `tools/pitch.py` puts it together with the font.
- `tools/cards.py`: the trading cards.

## Licence

Free to use, at work too.

- The font and the drawings it's built from (`fieldtype/fieldmono*.py`) are under the [SIL Open Font License](OFL.txt). Use it, change it, share it. Just don't sell the font on its own.
- The rest of the code is [MIT](LICENSE).

The demo page also quotes a few things that aren't mine, and those keep their own terms:

- the fast inverse square root, adapted from Quake III Arena (id Software, GPL 2 or later)
- the start of enwik9, which is Wikipedia (CC BY-SA)
- Darwin's *On the Origin of Species*, which is in the public domain
