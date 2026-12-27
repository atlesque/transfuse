#!/usr/bin/env python3
"""Makes core/letter_names.blood: what PDFs and fonts call their letters, from Adobe's list. Needs fonttools."""
from fontTools import agl

names = {n: c for n, c in agl.AGL2UV.items() if not n.startswith("SF")}
# TeX and others use names of their own for these.
names |= {"ff": 0xFB00, "ffi": 0xFB03, "ffl": 0xFB04, "fi": 0xFB01, "fl": 0xFB02, "nbspace": 0xA0, "sfthyphen": 0xAD, "visiblespace": 0x2423, "dotlessj": 0x237}
out = " ".join(f"{n} {c:x}" for n, c in sorted(names.items()) if len(n) > 1)
open("core/letter_names.blood", "w").write(f'/// What PDFs call their letters: names from the Adobe Glyph List with their numbers in Unicode.\n/// Made by scripts/make-letter-names.py. THIRD-PARTY.md has its licence.\nnamespace transfuse\n\nconst LETTER_NAMES: str = "{out}"\n')
print(len(names), len(out))
