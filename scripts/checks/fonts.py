"""Fonts, against fontTools, FreeType and HarfBuzz. Run by verify.py, which has the helpers."""
import glob


def first_of(*patterns):
    for p in patterns:
        found = sorted(glob.glob(p))
        if found:
            return found[0]


if module("fontTools") and module("freetype"):
    import freetype
    from fontTools.pens.areaPen import AreaPen
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.ttLib import TTFont

    def look(path, sign, size=96):
        """How FreeType draws one sign, as a dictionary of grey values by place."""
        face = freetype.Face(path)
        face.set_pixel_sizes(0, size)
        face.load_char(sign, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
        g = face.glyph
        # The buffer is copied each time it is asked for.
        grey, pitch = g.bitmap.buffer, g.bitmap.pitch
        return {(x + g.bitmap_left, g.bitmap_top - y): v for y in range(g.bitmap.rows) for x in range(g.bitmap.width) if (v := grey[y * pitch + x])}, g.linearHoriAdvance

    def alike(name, one, two):
        """Same letters, widths and shapes, up to what other curves and rounding cost."""
        a, b = TTFont(one, fontNumber=0), TTFont(two)
        said = []
        if a.flavor:
            # FreeType may be built without Brotli.
            a.flavor = None
            one = "flat.ttf"
            a.save(one)
        if a.getBestCmap().keys() != b.getBestCmap().keys() or len(a.getGlyphOrder()) != len(b.getGlyphOrder()):
            said.append("other letters")
        slack = 2 + a["head"].unitsPerEm / 500
        x, y = a.getGlyphSet(), b.getGlyphSet()
        step = max(1, len(a.getGlyphOrder()) // 500)
        for m, n in list(zip(a.getGlyphOrder(), b.getGlyphOrder()))[::step]:
            p, q, s, t = BoundsPen(x), BoundsPen(y), AreaPen(x), AreaPen(y)
            x[m].draw(p), y[n].draw(q), x[m].draw(s), y[n].draw(t)
            box = p.bounds or (0, 0, 0, 0)
            edge = 2 * (box[2] - box[0] + box[3] - box[1])
            if x[m].width != y[n].width or any(abs(i - j) > slack for i, j in zip(box, q.bounds or (0, 0, 0, 0))) or abs(abs(s.value) - abs(t.value)) > 20 + edge * slack:
                said.append(f"{m}: {p.bounds} {q.bounds}, {s.value} {t.value}")
        cmap = a.getBestCmap()
        for sign in [c for c in "Aagé&@8" if ord(c) in cmap]:
            (p, w), (q, v) = look(one, sign), look(two, sign)
            off = sum(abs(p.get(k, 0) - q.get(k, 0)) for k in p.keys() | q.keys()) / max(1, sum(p.values()))
            if off > 0.03 or w != v:
                said.append(f"{sign} looks different: {off:.3f}")
        check(name, not said, "; ".join(said[:3]))

    def sound(name, path):
        """Whether the tables add up."""
        f = TTFont(path, checkChecksums=2)
        for tag in f.keys():
            if tag != "GlyphOrder":
                f[tag]
        kinds = {"ttf": "\0\1\0\0", "otf": "OTTO"}
        end = path.rsplit(".", 1)[1]
        check(name, f.sfntVersion == kinds.get(end, f.sfntVersion) and f.flavor == (end if end.startswith("woff") else None), repr((f.sfntVersion, f.flavor)))

    def exact(name, one, two):
        a, b = TTFont(one, fontNumber=0), TTFont(two)
        said = [t for t in a.keys() if t not in ("GlyphOrder", "head", "loca", "glyf", "DSIG") and (t not in b or a.getTableData(t) != b.getTableData(t))]
        if "glyf" in a:
            for n in a.getGlyphOrder():
                p, q = a["glyf"][n], b["glyf"][n]
                p.expand(a["glyf"]), q.expand(b["glyf"])
                if p != q or (p.numberOfContours and (p.xMin, p.yMin, p.xMax, p.yMax) != (q.xMin, q.yMin, q.xMax, q.yMax)):
                    said.append(n)
        check(name, not said, repr(said[:5]))

    quad = first_of("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/*/*.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf")
    cubic = first_of("/usr/share/fonts/opentype/inter/Inter-Bold.otf", "/usr/share/fonts/opentype/*/*.otf", "/System/Library/Fonts/Supplemental/*.otf")
    for src, kind, other in [(quad, "ttf", "otf"), (cubic, "otf", "ttf")]:
        if not src:
            skip(f"a font of kind {kind}", "there is none here")
            continue
        shutil.copy(src, f"f.{kind}")
        for to in ["woff", "woff2", other]:
            if not make(f"f.{kind}", f"f-{kind}.{to}"):
                continue
            sound(f"{kind} -> {to} adds up", f"f-{kind}.{to}")
            if to == other:
                alike(f"{kind} -> {to} looks the same", f"f.{kind}", f"f-{kind}.{to}")
            else:
                exact(f"{kind} -> {to} keeps every table", f"f.{kind}", f"f-{kind}.{to}")
                if make(f"f-{kind}.{to}", f"back-{to}.{kind}"):
                    exact(f"{kind} -> {to} -> {kind}", f"f.{kind}", f"back-{to}.{kind}")
                f = TTFont(f"f.{kind}")
                f.flavor = to
                f.save(f"theirs-{kind}.{to}")
                ours, theirs = os.path.getsize(f"f-{kind}.{to}"), os.path.getsize(f"theirs-{kind}.{to}")
                check(f"our {to} of a {kind} is about as small", ours < theirs * 1.12, f"{ours} against {theirs} bytes")
                if make(f"theirs-{kind}.{to}", f"read-{to}.{kind}"):
                    exact(f"{to} by fontTools -> {kind}", f"theirs-{kind}.{to}", f"read-{to}.{kind}")
    # Letters far apart in number, parts that are shared, and a weight that can change.
    many = first_of("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    if many:
        shutil.copy(many, "many.ttc")
        if make("many.ttc", "many.ttf"):
            alike("a collection of 65,535 signs -> ttf", "many.ttc", "many.ttf")
    webs = os.path.join(os.path.dirname(checks), "..", "web", "host", "fonts", "plus-jakarta-sans-latin-wght-normal.woff2")
    if os.path.exists(webs):
        shutil.copy(webs, "web.woff2")
        if make("web.woff2", "web.ttf"):
            exact("a woff2 from the web -> ttf", "web.woff2", "web.ttf")
            sound("and it adds up", "web.ttf")
        if make("web.woff2", "web.otf"):
            alike("the same -> otf, at its normal weight", "web.woff2", "web.otf")
    if cubic and module("uharfbuzz"):
        import uharfbuzz as hb

        def set_out(path):
            face = hb.Face(hb.Blob.from_file_path(path))
            buf = hb.Buffer()
            buf.add_str("AVATAR office 1/2 é")
            buf.guess_segment_properties()
            hb.shape(hb.Font(face), buf, {})
            return [(g.codepoint, p.x_advance) for g, p in zip(buf.glyph_infos, buf.glyph_positions)]

        check("kerning and ligatures stay", set_out("f.otf") == set_out("f-otf.ttf"), repr(set_out("f-otf.ttf"))[:100])

    # PostScript fonts of before, and the fonts of early Macs.
    from fontTools import agl, t1Lib

    def as_program(name, path):
        """The letters of a Type 1 font against those that fontTools finds in it."""
        old = t1Lib.T1Font(path)
        old.encoding = "latin1"
        old.parse()
        mine = TTFont("type1.otf")
        x, y, cmap, said, seen = old.getGlyphSet(), mine.getGlyphSet(), mine.getBestCmap(), [], 0
        for g in x.keys():
            sign = agl.toUnicode(g)
            if len(sign) != 1 or "." in g:
                continue
            if ord(sign) not in cmap:
                said.append(f"{g} is missing")
                continue
            seen += 1
            h = cmap[ord(sign)]
            p, q, s, t = BoundsPen(x), BoundsPen(y), AreaPen(x), AreaPen(y)
            x[g].draw(p), y[h].draw(q), x[g].draw(s), y[h].draw(t)
            box = zip(p.bounds or (0,) * 4, q.bounds or (0,) * 4)
            if abs(x[g].width - y[h].width) > 1 or any(abs(i - j) > 1.5 for i, j in box) or abs(s.value - t.value) > max(60, abs(s.value) * 0.01):
                said.append(f"{g}: {p.bounds} {q.bounds}")
        check(name, seen > 100 and not said, f"{seen} letters; {said[:3]}")

    old = first_of("/usr/share/fonts/type1/urw-base35/NimbusSans-Bold.pfb", "/usr/share/fonts/type1/*/*.pfb", "/usr/share/fonts/X11/Type1/*.pfb")
    if not old:
        skip("PostScript fonts", "there is none here")
    else:
        shutil.copy(old, "type1.pfb")
        if make("type1.pfb", "type1.otf"):
            sound("pfb -> otf adds up", "type1.otf")
            as_program("pfb -> otf has the same letters", "type1.pfb")
            (p, w), (q, v) = look("type1.pfb", "R"), look("type1.otf", "R")
            off = sum(abs(p.get(k, 0) - q.get(k, 0)) for k in p.keys() | q.keys()) / max(1, sum(p.values()))
            check("and draws the same", off < 0.03, f"{off:.3f}")
        # The same in letters and figures only.
        program = t1Lib.read(old)[0]
        with open("type1b.pfa", "wb") as f:
            for locked, part in t1Lib.findEncryptedChunks(program):
                f.write(b"".join(part[i:i + 32].hex().encode() + b"\n" for i in range(0, len(part), 32)) if locked else part)
        if make("type1b.pfa", "type1b.otf"):
            check("pfa gives the same font as pfb", open("type1b.otf", "rb").read() == open("type1.otf", "rb").read())
    if quad:
        font = open(quad, "rb").read()
        body = struct.pack(">I", len(font)) + font
        rows = struct.pack(">H", 0) + b"sfnt" + struct.pack(">HH", 0, 10) + struct.pack(">HHBBHI", 128, 0xffff, 0, 0, 0, 0)
        map_ = bytes(24) + struct.pack(">HH", 28, 28 + len(rows)) + rows
        with open("mac.dfont", "wb") as f:
            f.write(struct.pack(">IIII", 256, 256 + len(body), len(body), len(map_)).ljust(256, b"\0") + body + map_)
        check("fontTools takes our suitcase", len(TTFont("mac.dfont", res_name_or_index=1).getGlyphOrder()) > 0)
        if make("mac.dfont", "mac.ttf"):
            exact("dfont -> ttf", quad, "mac.ttf")
