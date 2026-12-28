"""Camera raw: DNG files made here from a scene that is known, so what comes out can be held against it. Run by verify.py, which has the helpers.

What real cameras write was tried by hand with files from raw.pixls.us, next to LibRaw."""
if module("PIL") and module("numpy"):
    import struct
    import numpy as np
    from PIL import Image, ImageFilter

    def lossless_jpeg(dots, bits=16, ways=2):
        """The JPEG without loss that most cameras use: every dot as a step from its left neighbour of the same colour."""
        rows, wide = dots.shape[0], dots.shape[1] // ways
        a = dots.reshape(rows, wide, ways).astype(int)
        guess = np.zeros_like(a)
        guess[:, 1:], guess[1:, 0], guess[0, 0] = a[:, :-1], a[:-1, 0], 1 << (bits - 1)
        text = []
        for step in (a - guess).ravel().tolist():
            size = abs(step).bit_length()
            text.append(format(size, "05b") + (format(step if step > 0 else step + (1 << size) - 1, f"0{size}b") if size else ""))
        text = "".join(text)
        text += "1" * (-len(text) % 8)
        packed_dots = int(text, 2).to_bytes(len(text) // 8, "big").replace(b"\xff", b"\xff\0")
        codes = b"\xff\xc4" + struct.pack(">HB", 36, 0) + bytes([0, 0, 0, 0, 17] + [0] * 11) + bytes(range(17))
        frame = b"\xff\xc3" + struct.pack(">HBHHB", 8 + 3 * ways, bits, rows, wide, ways) + b"".join(bytes([i, 17, 0]) for i in range(ways))
        scan = b"\xff\xda" + struct.pack(">HB", 6 + 2 * ways, ways) + b"".join(bytes([i, 0]) for i in range(ways)) + bytes([1, 0, 0])
        return b"\xff\xd8" + codes + frame + scan + packed_dots + b"\xff\xd9"

    def folder(e, tags, at):
        """One directory of a TIFF, with what doesn't fit in it right behind."""
        sizes = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 7: 1, 10: 8}
        tags = sorted(tags)
        out, body, behind = struct.pack(e + "H", len(tags)), b"", at + 6 + 12 * len(tags)
        for tag, kind, v in tags:
            b = v if isinstance(v, bytes) else b"".join(struct.pack(e + "ii", round(x * 10000), 10000) for x in v) if kind in (5, 10) else struct.pack(e + ("H" if kind == 3 else "I") * len(v), *v)
            out += struct.pack(e + "HHI", tag, kind, len(b) // sizes[kind])
            if len(b) > 4:
                out += struct.pack(e + "I", behind + len(body))
                body += b + b"\0" * (-len(b) % 4)
            else:
                out += b.ljust(4, b"\0")
        return out + bytes(4) + body

    TO_SENSOR = [3.2404542, -1.5371385, -0.4985314, -0.969266, 1.8760108, 0.041556, 0.0556434, -0.2040259, 1.0572252]

    def negative(dots, mask, pack="plain", e="<", tile=None, small=None, turn=1):
        """A DNG. With a small picture inside it doesn't say what its colours are."""
        rows, wide = dots.shape
        black, white, bits, how = 512, 16383, 16, 1
        parts = [dots.astype(e + "u2").tobytes()]
        if pack == "twelve":
            q = dots >> 2
            a, b = q[:, ::2], q[:, 1::2]
            parts, bits, black, white = [np.dstack([a >> 4, (a & 15) << 4 | b >> 8, b & 255]).astype("u1").tobytes()], 12, 128, 4095
        elif pack == "jpeg":
            w, h = tile or (wide, rows)
            cut = [dots[y:y + h, x:x + w] for y in range(0, rows, h) for x in range(0, wide, w)]
            parts, how = [lossless_jpeg(np.pad(c, ((0, h - c.shape[0]), (0, w - c.shape[1])), "edge")) for c in cut], 7
        raw = [(256, 4, [wide]), (257, 4, [rows]), (258, 3, [bits]), (259, 3, [how]), (262, 3, [32803]), (277, 3, [1]), (33421, 3, [2, 2]), (33422, 1, bytes(mask)), (50714, 4, [black]), (50717, 4, [white])]
        named = [(271, 2, b"Test\0"), (272, 2, b"Camera\0"), (274, 3, [turn]), (50706, 1, b"\1\4\0\0")]
        colours = [(50721, 10, TO_SENSOR), (50728, 5, [1, 1, 1]), (50778, 3, [21])]

        def whole(at, inner):
            places, spot = [], at
            for p in parts:
                places.append(spot)
                spot += len(p) + -len(p) % 4
            sizes = [len(p) for p in parts]
            where = [(322, 4, [tile[0]]), (323, 4, [tile[1]]), (324, 4, places), (325, 4, sizes)] if tile else [(273, 4, places), (278, 4, [rows]), (279, 4, sizes)]
            if small is None:
                return folder(e, named + colours + raw + where + [(254, 4, [0])], 8)
            first = named + [(254, 4, [1]), (256, 4, [small.shape[1]]), (257, 4, [small.shape[0]]), (258, 3, [8, 8, 8]), (259, 3, [1]), (262, 3, [2]), (277, 3, [3]), (278, 4, [small.shape[0]]), (273, 4, [spot]), (279, 4, [small.size]), (330, 4, [inner])]
            a = folder(e, first, 8)
            return a + folder(e, raw + where + [(254, 4, [0])], 8 + len(a)) if inner else a
        inner = 8 + len(whole(0, 0)) if small is not None else 0
        head = whole(0, inner)
        head = whole(8 + len(head), inner)
        out = (b"MM\0*" if e == ">" else b"II*\0") + struct.pack(e + "I", 8) + head
        for p in parts:
            out += p + bytes(-len(p) % 4)
        return out + (small.tobytes() if small is not None else b"")

    y, x = np.mgrid[0:320, 0:480]
    scene = np.dstack([x / 479 * 200 + 30, 128 + 90 * np.sin(x / 40) * np.cos(y / 30), np.where((x // 60 + y // 50) % 2, 200, 60)]).astype(np.uint8)
    scene = np.asarray(Image.fromarray(scene).filter(ImageFilter.GaussianBlur(1.2)))
    light = np.where(scene / 255 <= 0.04045, scene / 255 / 12.92, ((scene / 255 + 0.055) / 1.055) ** 2.4)

    def seen(mask, light=light):
        """What a sensor sees of the scene: one colour per dot."""
        v = np.zeros(light.shape[:2])
        for i, c in enumerate(mask):
            v[i // 2::2, i % 2::2] = light[i // 2::2, i % 2::2, c]
        return np.round(512 + v * (16383 - 512)).astype(int)

    def as_print(up):
        """The scene with the usual curve of a print, which photos without an example get."""
        l = np.clip(light * up, 0, 1)
        s = np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)
        return (s * 0.6 + s * s * (3 - 2 * s) * 0.4) * 255

    def dots(path):
        return np.asarray(Image.open(path).convert("RGB")).astype(float)

    worst, bad = 0, []
    for name, mask, how in [("plain", (0, 1, 1, 2), {}), ("twelve", (1, 0, 2, 1), {"pack": "twelve"}), ("jpeg", (2, 1, 1, 0), {"pack": "jpeg", "e": ">"}), ("tiles", (1, 2, 0, 1), {"pack": "jpeg", "tile": (128, 96)})]:
        open(f"raw-{name}.dng", "wb").write(negative(seen(mask), mask, **how))
        if not make(f"raw-{name}.dng", f"raw-{name}.png") or dots(f"raw-{name}.png").shape != scene.shape:
            bad.append(name)
            continue
        ours = dots(f"raw-{name}.png")
        off = min(np.abs(ours - as_print(up)).mean() for up in np.arange(0.8, 2.5, 0.02))
        worst = max(worst, off)
    check("dng: the scene comes back, however the dots are packed", not bad and worst < 2, ", ".join(bad) or f"on average {worst:.1f} of 255 off")

    # A camera whose colours aren't named: they come from the small picture that it made itself.
    mixed = light @ np.array([[0.7, 0.2, 0.1], [0.25, 0.65, 0.1], [0.05, 0.3, 0.65]]).T * [0.5, 0.9, 0.6]
    small = np.asarray(Image.fromarray(scene).resize((160, 107), Image.BOX))
    open("raw-example.dng", "wb").write(negative(seen((0, 1, 1, 2), mixed), (0, 1, 1, 2), small=small))
    off = np.abs(dots("raw-example.png") - scene).mean() if make("raw-example.dng", "raw-example.png") else 999
    check("camera raw: colours learned from the camera's own small picture", off < 4, f"on average {off:.1f} of 255 off")

    open("raw-turned.dng", "wb").write(negative(seen((0, 1, 1, 2)), (0, 1, 1, 2), turn=6))
    check("camera raw: a photo taken upright", make("raw-turned.dng", "raw-turned.png") and np.abs(dots("raw-turned.png") - np.rot90(dots("raw-plain.png"), -1)).max() == 0)

    if shutil.which("dcraw"):
        with open("raw-theirs.ppm", "wb") as out:
            subprocess.run(["dcraw", "-c", "-w", "-W", "-o", "1", "-g", "2.4", "12.92", "raw-tiles.dng"], stdout=out)
        theirs = np.asarray(Image.open("raw-theirs.ppm")).astype(float)
        check("the scene is a DNG that dcraw reads too", theirs.shape == scene.shape and np.abs(theirs - scene).mean() < 2)
