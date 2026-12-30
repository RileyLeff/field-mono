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

Field Sans, Field Serif and a Gujarati are in here too. They're early drafts.

## Borrowed

The demo page shows a few lines from other people: the fast inverse square root from Quake III Arena (id Software, GPL), the start of enwik9 (Wikipedia), and Darwin's *On the Origin of Species*.

## Licence

Not picked yet. Until it is, please don't pass the font around.
