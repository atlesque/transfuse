"""The drawings of Windows, written here record by record and shown by LibreOffice. Run by verify.py, which has the helpers."""
office = shutil.which("soffice")

if module("numpy") and module("PIL"):
    import numpy as np
    from PIL import Image

    class Emf:
        """600 by 400 dots."""

        def __init__(self):
            self.records = []

        def add(self, kind, fmt="", *values, more=b""):
            body = struct.pack("<" + fmt, *values) + more
            self.records.append(struct.pack("<II", kind, len(body) + 8 + -len(body) % 4) + body + b"\0" * (-len(body) % 4))

        def brush(self, i, colour, style=0, hatch=0):
            self.add(39, "4I", i, style, colour, hatch)
            self.add(37, "I", i)

        def pen(self, i, colour, width=1, style=0):
            self.add(38, "2I2iI", i, style, width, 0, colour)
            self.add(37, "I", i)

        def points(self, kind, pts):
            self.add(kind, "4iI", 0, 0, 0, 0, len(pts), more=b"".join(struct.pack("<2h", *p) for p in pts))

        def text(self, x, y, s, dx=None):
            raw = s.encode("utf-16-le")
            raw += b"\0" * (-len(raw) % 4)
            self.add(84, "4iIff2iIII4iI", 0, 0, 0, 0, 1, 1.0, 1.0, x, y, len(s), 76, 0, 0, 0, 0, 0, 76 + len(raw) if dx else 0, more=raw + (struct.pack(f"<{len(s)}I", *[dx] * len(s)) if dx else b""))

        def font(self, i, high, name="Liberation Sans", weight=400, turn=0, slant=0):
            self.add(82, "I5i8B", i, -high, 0, turn, turn, weight, slant, 0, 0, 0, 0, 0, 0, 0, more=name.encode("utf-16-le").ljust(64, b"\0") + bytes(228))
            self.add(37, "I", i)

        def save(self, path):
            self.add(14, "3I", 0, 16, 20)
            body = b"".join(self.records)
            # 600 by 400 dots of a screen with 1920 by 1080 dots on 508 by 285.75 millimetres.
            head = struct.pack("<II4i4iIIIIHHIII2i2i", 1, 88, 0, 0, 599, 399, 0, 0, 15875, 10583, 0x464D4520, 0x10000, 88 + len(body), len(self.records) + 1, 40, 0, 0, 0, 0, 1920, 1080, 508, 286)
            open(path, "wb").write(head + body)

    e = Emf()
    e.add(18, "I", 1)
    e.pen(1, 0x802040, 5)
    e.brush(2, 0x20C0F0)
    e.add(43, "4i", 20, 20, 140, 100)
    e.brush(3, 0x40A030)
    e.add(44, "4i2i", 160, 20, 280, 100, 40, 30)
    e.add(42, "4i", 300, 20, 420, 100)
    e.brush(4, 0xC04020)
    e.add(47, "4i2i2i", 440, 20, 560, 120, 560, 70, 500, 0)
    e.add(46, "4i2i2i", 20, 120, 120, 200, 0, 160, 120, 120)
    e.add(45, "4i2i2i", 140, 120, 240, 200, 240, 160, 140, 160)
    e.points(86, [(260, 200), (300, 120), (340, 200), (250, 150), (350, 150)])
    e.pen(5, 0x000000, 3)
    e.points(85, [(370, 200), (400, 100), (440, 260), (480, 130)])
    e.add(27, "2i", 490, 130)
    e.add(54, "2i", 580, 130)
    e.points(88, [(590, 170), (500, 170), (580, 200)])
    # A path that cuts, with stripes behind it.
    e.add(33)
    e.add(59)
    e.add(42, "4i", 20, 220, 160, 320)
    e.add(60)
    e.add(67, "I", 1)
    e.add(37, "I", 0x80000008)
    e.brush(6, 0x3030E0)
    for i in range(0, 160, 20):
        e.add(43, "4i", 20 + i, 210, 30 + i, 330)
    e.add(34, "i", -1)
    # A picture, stretched, and one made of a mask and a xor.
    y, x = np.mgrid[0:20, 0:32]
    dots = np.dstack([x * 8, y * 12, 200 - x * 3]).astype(np.uint8)
    dib = struct.pack("<IiiHHIIiiII", 40, 32, 20, 1, 24, 0, 0, 0, 0, 0, 0)
    e.add(81, "4i6iIIIIIIii", 0, 0, 0, 0, 180, 220, 0, 0, 32, 20, 80, 40, 120, 32 * 20 * 3, 0, 0xCC0020, 128, 80, more=dib + dots[::-1].tobytes())
    # A world of its own, turned.
    e.add(33)
    e.add(35, "6f", 0.866, 0.5, -0.5, 0.866, 520, 220)
    e.brush(7, 0x808000)
    e.add(37, "I", 0x80000008)
    e.add(43, "4i", 0, 0, 60, 60)
    e.add(34, "i", -1)
    e.add(24, "I", 0x202020)
    e.font(8, 32)
    e.add(22, "I", 24)
    e.text(20, 370, "Baseline")
    e.font(9, 24, weight=700)
    e.add(22, "I", 6)
    e.text(300, 330, "Centred on top")
    e.font(10, 20, "Liberation Mono", turn=300)
    e.add(22, "I", 24)
    e.text(460, 380, "Turned")
    e.save("own.emf")

    # Colours that run into each other, which LibreOffice leaves out.
    shade = Emf()
    corner = lambda x, y, r, g, b: struct.pack("<2i4H", x, y, r << 8, g << 8, b << 8, 0)
    shade.add(118, "4iIII", 0, 0, 0, 0, 2, 1, 0, more=corner(330, 220, 255, 0, 0) + corner(450, 300, 0, 0, 255) + struct.pack("<II", 0, 1))
    shade.save("shade.emf")
    if make("shade.emf", "shade.png"):
        seen = np.asarray(Image.open("shade.png").convert("RGB").resize((600, 400), Image.BOX)).astype(int)
        line = seen[260, 330:450]
        check("emf with running colours -> png", np.abs(line[:, 0] - np.linspace(255, 0, 120)).max() < 6 and np.abs(line[:, 2] - np.linspace(0, 255, 120)).max() < 6 and seen[210, 390].min() == 255)

    class Wmf:
        def __init__(self):
            self.records = []

        def add(self, kind, fmt="", *values, more=b""):
            body = struct.pack("<" + fmt, *values) + more
            body += b"\0" * (len(body) % 2)
            self.records.append(struct.pack("<IH", len(body) // 2 + 3, kind) + body)

        def save(self, path):
            self.add(0)
            body = b"".join(self.records)
            head = struct.pack("<IH4hHI", 0x9AC6CDD7, 0, 0, 0, 6000, 4000, 960, 0)
            check_ = 0
            for i in range(0, 20, 2):
                check_ ^= struct.unpack_from("<H", head, i)[0]
            open(path, "wb").write(head + struct.pack("<H", check_) + struct.pack("<HHHIHIH", 1, 9, 0x300, 9 + len(body) // 2, 20, max(map(len, self.records)) // 2, 0) + body)

    w = Wmf()
    w.add(0x0103, "h", 8)
    w.add(0x020B, "2h", 0, 0)
    w.add(0x020C, "2h", 4000, 6000)
    w.add(0x0102, "h", 1)
    w.add(0x02FA, "HhhI", 0, 50, 0, 0x204080)
    w.add(0x02FC, "HIH", 0, 0x40C0F0, 0)
    w.add(0x02FC, "HIH", 0, 0x309030, 0)
    w.add(0x012D, "H", 0)
    w.add(0x012D, "H", 1)
    w.add(0x041B, "4h", 1000, 1400, 200, 200)
    w.add(0x0418, "4h", 1000, 2800, 200, 1600)
    w.add(0x061C, "6h", 300, 400, 1000, 4200, 200, 3000)
    w.add(0x012D, "H", 2)
    w.add(0x081A, "8h", 0, 5000, 700, 5600, 1200, 5600, 200, 4400)
    w.add(0x0324, "h", 3, more=struct.pack("<6h", 200, 2000, 1400, 2000, 800, 1200))
    w.add(0x0325, "h", 4, more=struct.pack("<8h", 1600, 2000, 2000, 1200, 2400, 2000, 2800, 1200))
    w.add(0x0538, "3h", 2, 4, 4, more=struct.pack("<16h", 3000, 1200, 4200, 1200, 4200, 2000, 3000, 2000, 3300, 1400, 3900, 1400, 3900, 1800, 3300, 1800))
    w.add(0x0214, "2h", 1300, 4500)
    w.add(0x0213, "2h", 1900, 5600)
    w.add(0x0F43, "IH8h", 0xCC0020, 0, 20, 32, 0, 0, 1000, 1600, 2300, 200, more=dib + dots[::-1].tobytes())
    w.add(0x02FB, "5h8B", -400, 0, 0, 0, 400, 0, 0, 0, 0, 0, 0, 0, 0, more=b"Liberation Sans\0")
    w.add(0x012D, "H", 3)
    w.add(0x0209, "I", 0x800000)
    w.add(0x012E, "H", 24)
    w.add(0x0521, "H", 10, more="Hällo WMF!".encode("cp1252") + struct.pack("<2h", 2900, 2200))
    w.add(0x0A32, "4h", 3500, 2200, 6, 0, more=b"Spaced" + struct.pack("<6h", *[400] * 6))
    w.save("own.wmf")

    def soft(a, n=12):
        """Seen from afar, so that edges and the shapes of single letters don't count."""
        h, w_ = a.shape[0] // n * n, a.shape[1] // n * n
        return a[:h, :w_].reshape(h // n, n, w_ // n, n, -1).mean((1, 3))

    for ext in ["emf", "wmf"]:
        if not make(f"own.{ext}", f"own-{ext}.png"):
            continue
        ours = Image.open(f"own-{ext}.png").convert("RGB")
        check(f"{ext} -> png, the size", abs(ours.width / ours.height - 1.5) < 0.01, f"{ours.size}")
        if office:
            os.makedirs("shown", exist_ok=True)
            subprocess.run([office, "--headless", "--convert-to", "png", "--outdir", "shown", f"own.{ext}"], capture_output=True, timeout=180)
            theirs = Image.new("RGBA", Image.open(f"shown/own.png").size, "white")
            seen = Image.open("shown/own.png").convert("RGBA")
            theirs.alpha_composite(seen)
            # LibreOffice puts the drawing in the middle of a page. Both are cut to what was drawn.
            both = []
            for one in [ours, theirs.convert("RGB")]:
                ink = np.argwhere(np.asarray(one).min(-1) < 200)
                both.append(one.crop((ink[:, 1].min(), ink[:, 0].min(), ink[:, 1].max() + 1, ink[:, 0].max() + 1)).resize((600, 400), Image.LANCZOS))
            a, b = (np.asarray(one).astype(float) for one in both)
            off = np.abs(soft(a) - soft(b)).max(-1)
            check(f"{ext} -> png, as LibreOffice shows it", (off > 80).mean() < 0.03, f"{(off > 80).mean() * 100:.2f}% of the sheet looks different")
        else:
            skip(f"{ext} next to LibreOffice", "it isn't installed")
