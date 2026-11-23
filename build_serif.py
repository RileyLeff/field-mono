"""Build Field Serif into build/FieldSerif-<Style>.otf."""
from fieldtype import serif
from build_sans import build

if __name__ == '__main__':
    for style in serif.WEIGHTS:
        print(build(style, 'Field Serif', design=serif)); print(build(style, 'Field Serif', italic=True, design=serif))
