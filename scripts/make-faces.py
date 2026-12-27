#!/usr/bin/env python3
"""Makes core/faces.blood: the letters that go into a PDF, cut out of Liberation and DejaVu.

Needs fonttools and brotli, and the fonts themselves (fonts-liberation and fonts-dejavu-core on Debian).
"""
import base64, io, sys
from fontTools import subset
from fontTools.ttLib import TTFont

LIBERATION = "/usr/share/fonts/truetype/liberation/Liberation%s.ttf"
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def span(*ends):
    return [c for a, b in ends for c in range(a, b + 1)]


# Latin, Greek and Cyrillic with their marks, punctuation, money, arrows, sums and lines.
LETTERS = span((0x20, 0x7E), (0xA0, 0x52F), (0x1D00, 0x23FF), (0x2500, 0x25FF), (0x2C60, 0x2C7F), (0xA720, 0xA7FF), (0xFB01, 0xFB02), (0xFFFD, 0xFFFD))
# What Liberation lacks: Armenian, Georgian, signs and faces.
SIGNS = span((0x180, 0x36F), (0x370, 0x58F), (0x10A0, 0x10FF), (0x1E00, 0x2BFF), (0x2C60, 0x2C7F), (0x1F000, 0x1F9FF))


def cut(path, letters, name):
    f = TTFont(path, recalcTimestamp=False)
    want = [c for c in letters if c in f.getBestCmap()]
    o = subset.Options()
    o.hinting, o.layout_features, o.notdef_outline, o.glyph_names, o.name_IDs = False, [], True, False, []
    o.drop_tables += ["FFTM", "GDEF", "GPOS", "GSUB", "OS/2", "name", "post", "kern", "MATH"]
    s = subset.Subsetter(o)
    s.populate(unicodes=want)
    s.subset(f)
    f.flavor = "woff2"
    b = io.BytesIO()
    f.save(b)
    print(name, len(want), "letters,", len(b.getvalue()), "bytes", file=sys.stderr)
    return set(want), f'const FACE_{name}: str = "{base64.b64encode(b.getvalue()).decode()}"\n'


out = ["/// The letters for PDFs, as WOFF2 in base64: parts of Liberation Sans, Liberation Mono and DejaVu Sans.\n/// Made by scripts/make-faces.py. THIRD-PARTY.md has their licences.\nnamespace transfuse\n\n"]
have = None
for face, name in (("Sans-Regular", "PLAIN"), ("Sans-Bold", "BOLD"), ("Sans-Italic", "SLANT"), ("Sans-BoldItalic", "BOTH"), ("Mono-Regular", "CODE")):
    got, line = cut(LIBERATION % face, LETTERS, name)
    have = got if have is None else have & got
    out.append(line)
out.append(cut(DEJAVU, [c for c in SIGNS if c not in have], "SIGNS")[1])
open("core/faces.blood", "w").write("".join(out))
