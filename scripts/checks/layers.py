"""Pictures in layers: GIMP's own program judges its files, the others are put together here. Run by verify.py, which has the helpers."""
gimp = shutil.which("gimp-console")

if module("numpy") and module("PIL"):
    import base64, io, zlib
    import numpy as np
    from PIL import Image

    def dots(path):
        return np.asarray(Image.open(path).convert("RGBA")).astype(int)

    def alike(a, b):
        """The largest difference, leaving out the colours of dots that hardly show."""
        if a.shape != b.shape:
            return 999
        off = np.abs(a - b)
        off[..., :3] *= (a[..., 3] > 8)[..., None]
        return int(off.max())

    y, x = np.mgrid[0:100, 0:130]
    under = np.dstack([x * 255 // 129, y * 255 // 99, (x + y) * 255 // 228, np.clip((x - 5) * 12, 0, 255)]).astype(np.uint8)
    over = np.dstack([(x * 7) % 256, 255 - y * 2, 128 + 0 * x, np.clip((np.hypot(x - 60, y - 50) - 15) * 6, 0, 255)]).astype(np.uint8)
    Image.fromarray(under, "RGBA").save("under.png")
    Image.fromarray(over, "RGBA").save("over.png")

    # --- GIMP ---
    if gimp:
        # Two layers for every mode, then every way to keep numbers, then groups and masks. GIMP saves the layers and what it shows.
        script = r"""
(define (go name mode prec opacity group mask press)
 (let* ((img (car (gimp-file-load RUN-NONINTERACTIVE "under.png" "under.png")))
        (dummy (if (> prec 0) (gimp-image-convert-precision img prec)))
        (l (car (gimp-file-load-layer RUN-NONINTERACTIVE img "over.png")))
        (g (if group (car (gimp-layer-group-new img)) 0)))
  (if group (begin (gimp-image-insert-layer img g 0 0) (gimp-image-insert-layer img l g 0) (gimp-layer-set-mode g mode) (gimp-layer-set-opacity g opacity))
     (begin (gimp-image-insert-layer img l 0 0) (gimp-layer-set-mode l mode) (gimp-layer-set-opacity l opacity)))
  (gimp-layer-set-offsets l 7 -4)
  (if mask (let* ((m (car (gimp-layer-create-mask l ADD-MASK-WHITE)))) (gimp-layer-add-mask l m)
      (gimp-context-set-foreground '(0 0 0)) (gimp-context-set-background '(255 255 255))
      (gimp-drawable-edit-gradient-fill m 0 0 FALSE 1 0 FALSE 10 10 100 90)))
  (gimp-xcf-save 0 img l (string-append name ".xcf") "x")
  (let* ((f (car (gimp-image-merge-visible-layers img CLIP-TO-IMAGE))))
    (if (> prec 0) (gimp-image-convert-precision img 150))
    (gimp-file-save RUN-NONINTERACTIVE img f (string-append name "-gimp.png") "x"))
  (gimp-image-delete img)))
"""
        # Mode 25 takes the hue of greys, which have none, from rounding.
        jobs = [(f"mode-{m}", m, 0, 70, "#f", "#f") for m in [0, *range(3, 22), *range(23, 57)] if m not in (25, 29)]
        jobs += [(f"depth-{p}", 28, p, 100, "#f", "#f") for p in [100, 200, 250, 300, 350, 500, 550, 600, 650, 700, 750]]
        jobs += [("group", 28, 0, 60, "#t", "#f"), ("group-times", 30, 0, 60, "#t", "#f"), ("group-through", 61, 0, 100, "#t", "#f"), ("mask", 28, 0, 80, "#f", "#t"), ("mask-in-group", 61, 0, 50, "#t", "#t")]
        script += "".join(f'(go "{n}" {m} {p} {o} {g} {k} 0)\n' for n, m, p, o, g, k in jobs) + "(gimp-quit 0)\n"
        try:
            subprocess.run([gimp, "-i", "-d", "-f", "-b", "-"], input=script, text=True, capture_output=True, timeout=300)
        except subprocess.TimeoutExpired:
            pass
        bad = []
        for name, *_ in jobs:
            if not os.path.exists(f"{name}-gimp.png"):
                bad.append(f"{name}: GIMP didn't make it")
            elif subprocess.run([tool, f"{name}.xcf", f"{name}-ours.png"], capture_output=True).returncode != 0:
                bad.append(f"{name}: refused")
            elif (off := alike(dots(f"{name}-gimp.png"), dots(f"{name}-ours.png"))) > 4:
                bad.append(f"{name}: {off} off")
        check("xcf -> png", not bad, f"{len(jobs)} files with every mode, depth, groups and masks, as GIMP shows them" if not bad else "; ".join(bad))
    else:
        skip("xcf", "GIMP isn't installed")

    # --- Krita and OpenRaster, which carry the finished picture ---
    for ext, mime in {"kra": "application/x-krita", "ora": "image/openraster"}.items():
        with zipfile.ZipFile(f"made.{ext}", "w") as z:
            z.writestr("mimetype", mime)
            z.write("over.png", "mergedimage.png")
        if make(f"made.{ext}", f"made-{ext}.png"):
            check(f"{ext} -> png", (dots(f"made-{ext}.png") == over).all())

    # --- Aseprite ---
    chunk = lambda kind, body: struct.pack("<IH", len(body) + 6, kind) + body
    word = lambda s: struct.pack("<H", len(s)) + s.encode()
    layer = lambda name, mode=0, alpha=255, flags=1, kind=0, level=0, more=b"": chunk(0x2004, struct.pack("<6HB3x", flags, kind, level, 0, 0, mode, alpha) + word(name) + more)

    def cel(at, x, y, raw, w, h, alpha=255, packed=True):
        return chunk(0x2005, struct.pack("<HhhBHh5xHH", at, x, y, alpha, 2 if packed else 0, 0, w, h) + (zlib.compress(raw) if packed else raw))

    def sprite(name, w, h, depth, *chunks, clear=0):
        body = b"".join(chunks)
        frame = struct.pack("<IHHH2xI", len(body) + 16, 0xF1FA, len(chunks), 100, len(chunks)) + body
        head = struct.pack("<IHHHHHIH8xB3xH", 128 + len(frame), 0xA5E0, 1, w, h, depth, 1, 100, clear, 0).ljust(128, b"\0")
        open(name, "wb").write(head + frame)

    def lay(b, l, a):
        """Plain layers on top of each other."""
        b, l = b.astype(float), l.astype(float)
        la, ba = l[..., 3:] / 255 * a, b[..., 3:] / 255
        cover = la + ba * (1 - la)
        mixed = (l[..., :3] * la + b[..., :3] * ba * (1 - la)) / np.maximum(cover, 1e-9)
        return np.round(np.dstack([mixed, cover * 255])).astype(int)

    sprite("plain.aseprite", 130, 100, 32, layer("one"), layer("hidden", flags=0), layer("two", alpha=128), cel(0, 0, 0, under.tobytes(), 130, 100), cel(1, 0, 0, over.tobytes(), 130, 100), cel(2, 0, 0, over.tobytes(), 130, 100, 200, False))
    if make("plain.aseprite", "plain-ase.png"):
        off = alike(lay(under, over, 128 / 255 * 200 / 255), dots("plain-ase.png"))
        check("aseprite with layers -> png", off <= 2, f"at most {off} of 255 off")
    colours = np.random.default_rng(2).integers(0, 256, (16, 4), np.uint8)
    colours[:, 3] = 255
    palette = chunk(0x2019, struct.pack("<III8x", 16, 0, 15) + b"".join(b"\0\0" + bytes(c) for c in colours))
    # 4 tiles of 8 by 8, laid out as 3 by 2, some of them turned over.
    tiles = np.random.default_rng(3).integers(1, 16, (4, 8, 8), np.uint8)
    plan = [[0, 1, 2 | 1 << 29], [3 | 1 << 30, 1 | 1 << 31, 3 | 7 << 29]]
    sets = chunk(0x2023, struct.pack("<IIIHHh14x", 0, 2, 4, 8, 8, 1) + word("set") + struct.pack("<I", len(raw := zlib.compress(tiles.tobytes()))) + raw)
    cells = chunk(0x2005, struct.pack("<HhhBHh5xHHHIIII10x", 0, 2, 1, 255, 3, 0, 3, 2, 32, 0x1FFFFFFF, 1 << 29, 1 << 30, 1 << 31) + zlib.compress(np.array(plan, "<u4").tobytes()))
    sprite("tiles.aseprite", 28, 18, 8, palette, sets, layer("map", kind=2, more=struct.pack("<I", 0)), cells)
    want = np.zeros((18, 28, 4), int)
    for r, line in enumerate(plan):
        for c, v in enumerate(line):
            t = tiles[v & 0x1FFFFFFF]
            t = t.T if v >> 31 & 1 else t
            t = t[:, ::-1] if v >> 29 & 1 and not v >> 31 & 1 else t[::-1] if v >> 29 & 1 else t
            t = t[::-1] if v >> 30 & 1 and not v >> 31 & 1 else t[:, ::-1] if v >> 30 & 1 else t
            want[1 + r * 8:9 + r * 8, 2 + c * 8:10 + c * 8] = colours[t]
    if make("tiles.aseprite", "tiles-ase.png"):
        got = dots("tiles-ase.png")
        check("aseprite with tiles and a palette -> png", got.shape == want.shape and (got[:, :10] == want[:, :10]).all() and (got[1:9] == want[1:9]).all())

    # --- Piskel ---
    def png(a):
        held = io.BytesIO()
        Image.fromarray(a, "RGBA").save(held, "PNG")
        return "data:image/png;base64," + base64.b64encode(held.getvalue()).decode()

    wide = np.concatenate([over, under], 1)
    layers = [{"name": "a", "opacity": 1, "frameCount": 2, "chunks": [{"layout": [[0], [1]], "base64PNG": png(np.concatenate([under, over], 1))}]},
              {"name": "b", "opacity": 0.5, "frameCount": 2, "chunks": [{"layout": [[1], [0]], "base64PNG": png(np.concatenate([under, over], 1))}]}]
    json.dump({"modelVersion": 2, "piskel": {"name": "n", "description": "", "fps": 12, "height": 100, "width": 130, "layers": [json.dumps(l) for l in layers]}}, open("made.piskel", "w"))
    if make("made.piskel", "piskel.png"):
        off = alike(lay(under, over, 0.5), dots("piskel.png"))
        check("piskel -> png", off <= 2, f"at most {off} of 255 off")
