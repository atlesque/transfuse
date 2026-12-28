"""JPEG 2000, against OpenJPEG. Run by verify.py, which has the helpers."""
packer, opener = shutil.which("opj_compress"), shutil.which("opj_decompress")

if packer and opener and module("PIL") and module("numpy"):
    import numpy as np
    from PIL import Image

    def dots(path, mode="RGBA"):
        return np.asarray(Image.open(path).convert(mode)).astype(int)

    def packed(out, source, *args):
        subprocess.run([packer, "-i", source, "-o", out, *args], check=True, capture_output=True)
        return out

    # A picture with soft and hard edges, noise and an odd size, so that every tile is another shape.
    y, x = np.mgrid[0:213, 0:301]
    r = np.random.default_rng(3)
    scene = np.dstack([x * 255 // 300, (np.sin(x / 9) * np.cos(y / 7) * 127 + 128), np.where((x // 20 + y // 16) % 2, 220, 30)]).astype(float)
    scene[60:120, 200:280] = r.integers(0, 256, (60, 80, 3))
    scene = scene.astype(np.uint8)
    Image.fromarray(scene).save("wave.png")
    Image.fromarray(scene[..., 1]).save("wave-gray.png")
    Image.fromarray(np.dstack([scene, (x + y) % 256]).astype(np.uint8), "RGBA").save("wave-soft.png")

    ways = {"plain": [], "tiles": ["-t", "100,90"], "offsets": ["-d", "13,7", "-T", "5,3", "-t", "128,64"], "layers": ["-r", "40,10,1"], "small-blocks": ["-b", "8,32", "-n", "3"], "one-level": ["-n", "1"],
            "marks": ["-SOP", "-EPH"], "parts": ["-TP", "R", "-t", "150,150"], "steps": ["-c", "[64,64],[32,32]", "-p", "RPCL"], "raw-passes": ["-M", "1"], "all-switches": ["-M", "63"], "lifted": ["-ROI", "c=0,U=5"]}
    ways |= {way.lower(): ["-p", way, "-t", "140,140", "-r", "9,3,1"] for way in ["LRCP", "RLCP", "RPCL", "PCRL", "CPRL"]}
    bad = []
    for name, args in ways.items():
        packed(f"wave-{name}.jp2", "wave.png", *args)
        # OpenJPEG packs a tile that is one dot wide with a small loss, so it says itself what is in the file.
        subprocess.run([opener, "-i", f"wave-{name}.jp2", "-o", f"theirs-{name}.png"], check=True, capture_output=True)
        if not make(f"wave-{name}.jp2", f"wave-{name}.png") or not np.array_equal(dots(f"wave-{name}.png"), dots(f"theirs-{name}.png")):
            bad.append(name)
    check("jp2 without loss, however it is cut up", not bad, f"{len(ways)} ways, all dots the same" if not bad else ", ".join(bad))

    worst = 0
    for name, args in {"lossy": ["-I", "-r", "20"], "lossy-tiles": ["-I", "-r", "30,8", "-t", "120,120"], "lossy-whole": ["-r", "15"], "lossy-quality": ["-I", "-q", "30,38"]}.items():
        packed(f"wave-{name}.j2k", "wave.png", *args)
        subprocess.run([opener, "-i", f"wave-{name}.j2k", "-o", f"theirs-{name}.png"], check=True, capture_output=True)
        worst = max(worst, np.abs(dots(f"wave-{name}.png") - dots(f"theirs-{name}.png")).max() if make(f"wave-{name}.j2k", f"wave-{name}.png") else 999)
    check("j2k with loss, as OpenJPEG opens it", worst <= 2, f"at most {worst} of 255 off")

    packed("wave-gray.jp2", "wave-gray.png")
    packed("wave-soft.jp2", "wave-soft.png")
    check("jp2 in gray", make("wave-gray.jp2", "wave-gray-ours.png") and np.array_equal(dots("wave-gray-ours.png")[..., 0], dots("wave-gray.png")[..., 0]))
    check("jp2 with see-through parts", make("wave-soft.jp2", "wave-soft-ours.png") and np.array_equal(dots("wave-soft-ours.png"), dots("wave-soft.png")))
    # Brightness and thinner colours, 12 bits each.
    thin = np.full((106, 150), 2048, "<u2").tobytes()
    open("deep.rawl", "wb").write((scene[:212, :300, 1].astype("<u2") * 16).tobytes() + thin + thin)
    packed("deep.j2k", "deep.rawl", "-F", "300,212,3,12,u@1x1:2x2:2x2")
    check("j2k of 12 bits with thinner colours", make("deep.j2k", "deep.png") and np.abs(dots("deep.png")[..., 0] - scene[:212, :300, 1]).max() <= 1)
