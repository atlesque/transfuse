"""AVIF, against the programs of libavif and libaom. Run by verify.py, which has the helpers."""
packer, opener = shutil.which("avifenc"), shutil.which("avifdec")

if packer and opener and module("PIL") and module("numpy"):
    import concurrent.futures
    import numpy as np
    from PIL import Image, ImageDraw

    y, x = np.mgrid[0:213, 0:301]
    r = np.random.default_rng(6)
    scene = np.dstack([x * 255 // 300, np.sin(x / 9) * np.cos(y / 7) * 127 + 128, 200 - y * 2 // 3]).astype(float)
    scene[60:120, 200:280] = np.clip(scene[60:120, 200:280] + r.normal(0, 25, (60, 80, 1)), 0, 255)
    scene = scene.astype(np.uint8)
    Image.fromarray(scene).save("still.png")
    Image.fromarray(np.dstack([scene, (x + y) // 2]).astype(np.uint8)).save("still-veil.png")
    Image.fromarray(np.tile(scene, (3, 4, 1))).save("still-large.png")
    Image.fromarray(scene[:192, :256]).save("still-tiles.png")
    Image.fromarray(scene[:1, :1]).save("still-dot.png")
    Image.fromarray(scene[:200, :3]).save("still-thin.png")
    page = Image.new("RGB", (400, 300), "white")
    pen = ImageDraw.Draw(page)
    for k in range(0, 300, 12):
        pen.text((4, k), "The quick brown fox jumps over the lazy dog " * 3, fill=[(0, 0, 0), (190, 0, 0), (0, 0, 190)][k // 12 % 3])
    page.save("still-page.png")

    ways = {}
    for colours in ("444", "422", "420", "400"):
        for depth in ("8", "10", "12"):
            ways[f"{colours}-{depth}"] = ["still.png", "-y", colours, "-d", depth, "-q", "70"]
    for quality in ("5", "40", "95"):
        ways["quality-" + quality] = ["still.png", "-q", quality]
        ways["half-quality-" + quality] = ["still.png", "-q", quality, "-y", "420", "-s", "3"]
    for name in ("veil", "large", "dot", "thin", "page"):
        ways[name] = [f"still-{name}.png", "-q", "60"]
    ways |= {"exact": ["still.png", "-l"], "exact-page": ["still-page.png", "-l"], "exact-veil": ["still-veil.png", "-l"], "soaked": ["still-veil.png", "-p", "-q", "90"], "tiles": ["still-large.png", "--tilerowslog2", "1", "--tilecolslog2", "2", "-q", "50"],
             "grid": ["still-tiles.png", "-g", "2x2", "-q", "60"], "narrow": ["still.png", "-r", "limited", "-q", "80"], "television": ["still.png", "--cicp", "1/13/1", "-q", "80"], "wide-colours": ["still.png", "--cicp", "1/13/9", "-q", "80"],
             "green-and-orange": ["still.png", "--cicp", "1/13/8", "-q", "80"], "weighed": ["still.png", "-q", "40", "-a", "enable-qm=1"], "uneven": ["still.png", "-q", "40", "-a", "aq-mode=1", "-a", "deltaq-mode=3"], "seams": ["still.png", "-q", "30", "-a", "delta-lf-mode=1", "-a", "deltaq-mode=2"],
             "screen": ["still-page.png", "-q", "80", "-s", "2", "-a", "tune-content=screen"], "copies": ["still-page.png", "-q", "90", "-s", "1", "-a", "tune-content=screen", "-a", "enable-intrabc=1"], "small-squares": ["still-large.png", "-q", "50", "-a", "sb-size=64"], "big-squares": ["still-large.png", "-q", "50", "-a", "sb-size=128"],
             "slow": ["still.png", "-q", "50", "-s", "1"], "quick": ["still.png", "-q", "50", "-s", "10"], "not-learning": ["still.png", "-q", "60", "-a", "cdf-update-mode=0"]}
    for k in (1, 7, 10, 16):
        ways[f"grain-{k}"] = ["still.png", "-q", "50", "-a", f"film-grain-test={k}"]
    for coder in ("svt", "rav1e"):
        ways[coder] = ["still-large.png", "-c", coder, "-y", "420", "-q", "60", "-s", "8"]

    def one(item):
        name, (source, *args) = item
        f = f"still-{name}.avif"
        try:
            made = subprocess.run([packer, *args, source, f], capture_output=True, text=True)
            if made.returncode:
                return None if "-c" in args and "odec" in made.stderr + made.stdout else f"{f}: {made.stderr[-120:]}"
            subprocess.run([opener, "-d", "8", f, f"still-{name}-theirs.png"], check=True, capture_output=True)
            if not make(f, f"still-{name}-ours.png"):
                return f"{f}: refused"
            want, got = (np.asarray(Image.open(f"still-{name}-{who}.png").convert("RGBA")).astype(int) for who in ("theirs", "ours"))
            if got.shape != want.shape:
                return f"{f}: size"
            off = np.abs(got - want)
            # Dots that can hardly be seen have hardly a colour.
            off[..., :3] *= want[..., 3:] > (30 if "-p" in args else 0)
            # Half size colours are stretched, which nobody does in exactly the same way at the edges.
            most = 1 if "-l" in args else 9 if "-p" in args else 4
            if any(w in args for w in ("420", "422")):
                off = np.sort(off.max(2), axis=None)[:-max(1, off.size // 400)]
            return f"{f} differs by {off.max()}" if off.max() > most else None
        except Exception as e:
            return f"{f}: {str(e)[:120]}"

    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        wrong = [w for w in pool.map(one, ways.items()) if w]
    check(f"{len(ways)} AVIF pictures look the same as with avifdec", not wrong, "; ".join(wrong[:6]))
else:
    skip("AVIF pictures", "avifenc and avifdec aren't installed")
