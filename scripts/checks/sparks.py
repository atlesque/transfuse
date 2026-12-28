"""JPEG XL, against the programs of libjxl. Run by verify.py, which has the helpers."""
packer, opener = shutil.which("cjxl"), shutil.which("djxl")

if packer and opener and module("PIL") and module("numpy"):
    import concurrent.futures
    import numpy as np
    from PIL import Image

    y, x = np.mgrid[0:213, 0:301]
    r = np.random.default_rng(5)
    scene = np.dstack([x * 255 // 300, np.sin(x / 9) * np.cos(y / 7) * 127 + 128, np.where((x // 20 + y // 16) % 2, 220, 30)]).astype(float)
    scene[60:120, 200:280] = r.integers(0, 256, (60, 80, 3))
    scene = scene.astype(np.uint8)
    Image.fromarray(scene).save("spark.png")
    Image.fromarray(scene[..., 1]).save("spark-gray.png")
    Image.fromarray(np.dstack([scene, (x + y) % 256]).astype(np.uint8)).save("spark-veil.png")
    Image.fromarray(np.where(x % 60 < 30, scene[..., 1].astype("u2") * 257, x * 200).astype("u2")).save("spark-deep.png")
    Image.fromarray(scene).quantize(40).save("spark-few.png")
    Image.fromarray(np.tile(scene, (5, 8, 1))).save("spark-large.png")
    Image.fromarray(scene).save("spark-half.jpg", quality=80, subsampling=2)
    Image.fromarray(scene).save("spark-full.jpg", quality=80, subsampling=0)
    Image.fromarray(scene[:1, :1]).save("spark-dot.png")
    Image.fromarray(scene[:200, :3]).save("spark-thin.png")

    ways = {}
    for effort in (1, 3, 4, 5, 7, 9):
        ways[f"exact-{effort}"] = ["spark.png", "-d", "0", "-e", str(effort)]
        ways[f"waves-{effort}"] = ["spark.png", "-d", "1", "-e", str(effort)]
    for strength in ("0.2", "4", "12"):
        ways["strength-" + strength] = ["spark.png", "-d", strength]
    for name in ("gray", "veil", "deep", "few", "dot", "thin"):
        ways[name] = [f"spark-{name}.png", "-d", "0"]
        ways[name + "-waves"] = [f"spark-{name}.png", "-d", "2"]
        ways[name + "-halves"] = [f"spark-{name}.png", "-d", "1.5", "-m", "1"]
    ways |= {"steps": ["spark.png", "-d", "2", "-p"], "small-first": ["spark.png", "-d", "2", "--progressive_dc=2"], "quarter": ["spark-veil.png", "-d", "2", "--resampling=4"], "eighth": ["spark.png", "-d", "2", "--resampling=8"],
             "not-smoothed": ["spark.png", "-d", "2", "--epf=0", "--gaborish=0"], "smoothed": ["spark.png", "-d", "2", "--epf=3"], "large": ["spark-large.png", "-d", "2"], "large-exact": ["spark-large.png", "-d", "0", "-e", "3"],
             "middle-first": ["spark-large.png", "-d", "3", "--group_order=1", "-e", "4"], "from-jpeg": ["spark-half.jpg"], "from-full-jpeg": ["spark-full.jpg"], "halves": ["spark.png", "-d", "0", "-R", "1"], "small-tiles": ["spark.png", "-d", "0", "-g", "0"]}

    def one(item):
        name, (source, *args) = item
        f = f"spark-{name}.jxl"
        try:
            subprocess.run([packer, source, f, *args], check=True, capture_output=True)
            subprocess.run([opener, f, f"spark-{name}.npy", "--color_space=RGB_D65_SRG_Rel_SRG"], check=True, capture_output=True)
            if not make(f, f"spark-{name}-ours.png"):
                return f"{f}: refused"
            want = np.load(f"spark-{name}.npy")[0].astype(float) * 255
            got = np.asarray(Image.open(f"spark-{name}-ours.png").convert("RGBA")).astype(float)
            if want.shape[2] < 3:
                want = np.dstack([want[..., :1]] * 3 + [want[..., 1:]])
            if want.shape[2] == 3:
                want = np.dstack([want, np.full(want.shape[:2], 255)])
            if got.shape != want.shape:
                return f"{f}: size"
            off = np.abs(got - want.clip(0, 255))
            off[..., :3] *= want[..., 3:] > 4
            return f"{f} differs by {off.max():.1f}" if off.max() > 1.6 else None
        except Exception as e:
            return f"{f}: {str(e)[:120]}"

    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        bad = [b for b in pool.map(one, ways.items()) if b]
    check(f"jpeg xl: {len(ways)} files of all strengths, sizes and orders are the dots that djxl gives", not bad, "; ".join(bad))
else:
    skip("jpeg xl", "cjxl or djxl not installed")
