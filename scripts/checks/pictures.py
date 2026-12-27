"""Pictures of the less common kinds, against ImageMagick, Pillow, OpenCV and Astropy. Run by verify.py, which has the helpers."""
magick = shutil.which("magick") or shutil.which("convert")

if magick and module("PIL") and module("numpy"):
    import numpy as np
    from PIL import Image

    def grid(path, mode="RGB"):
        return np.asarray(Image.open(path).convert(mode)).astype(int)

    def near(name, a, b, most=0):
        """Whether two pictures are the same, up to `most` steps of 255 anywhere."""
        if a.shape != b.shape:
            return check(name, False, f"{a.shape} {b.shape}")
        off = int(np.abs(a - b).max())
        check(name, off <= most, f"at most {off} of 255 off")

    def theirs(path, *more):
        """What ImageMagick sees in a file."""
        r = subprocess.run([magick, path, *more, "-depth", "8", "PNG32:theirs.png"], capture_output=True, text=True)
        return grid("theirs.png", "RGBA") if r.returncode == 0 else np.zeros((1, 1, 4), int) + (print(r.stderr[:200]) or 0)

    def by_magick(out, *args):
        subprocess.run([magick, "photo.png", *args, out], check=True, capture_output=True)
        return out

    def ours(name, path, want=None, most=0, mode="RGB"):
        """Opens a file of others and compares it with what they see in it themselves."""
        if make(path, path + "-ours.png"):
            near(name, grid(path + "-ours.png", mode), grid("photo.png", mode) if want is None else want, most)

    if not os.path.exists("photo.png"):
        ffmpeg("-f", "lavfi", "-i", "gradients=s=320x200:c0=red:c1=gold:c2=navy:n=3:seed=4:d=1,drawbox=60:50:90:70:white:fill", "-frames:v", "1", "-pix_fmt", "rgb24", "photo.png")
    photo = grid("photo.png")
    # Something to look through: a round hole with a soft edge.
    y, x = np.mgrid[0:100, 0:150]
    soft = np.dstack([x * 255 // 149, y * 255 // 99, 128 + 0 * x, np.clip((np.hypot(x - 75, y - 50) - 20) * 8, 0, 255)]).astype(np.uint8)
    Image.fromarray(soft, "RGBA").save("soft.png")
    white = (soft[..., :3].astype(float) * soft[..., 3:] + 255.0 * (255 - soft[..., 3:].astype(float))) / 255

    # --- Ours, opened by others ---
    for ext in ["pcx", "sgi", "fits"]:
        if make("photo.png", f"ours.{ext}"):
            near(f"png -> {ext}, as ImageMagick reads it", theirs(f"ours.{ext}")[..., :3], photo)
    for ext in ["pcx", "sgi"]:
        if os.path.exists(f"ours.{ext}"):
            near(f"png -> {ext}, as Pillow reads it", grid(f"ours.{ext}"), photo)
    if make("photo.png", "ours.pfm"):
        near("png -> pfm, as ImageMagick reads it", theirs("ours.pfm")[..., :3], photo)
    if make("soft.png", "soft.sgi"):
        near("see-through png -> sgi", grid("soft.sgi", "RGBA"), soft.astype(int))
    if make("soft.png", "soft.pcx"):
        near("see-through png -> pcx, on white", grid("soft.pcx"), np.round(white).astype(int), 1)
    if make("soft.png", "soft.ff"):
        raw = open("soft.ff", "rb").read()
        near("png -> farbfeld", np.frombuffer(raw[16:], ">u2").reshape(100, 150, 4).astype(int) // 257, soft.astype(int))
        check("farbfeld starts as it should", raw[:16] == b"farbfeld" + struct.pack(">II", 150, 100))
    for ext in ["xbm", "wbmp"]:
        if make("photo.png", f"ours.{ext}"):
            seen = theirs(f"ours.{ext}")[..., :3]
            grey = photo @ [0.299, 0.587, 0.114]
            blocks = lambda a: a[:200, :320].reshape(10, 20, 16, 20).mean((1, 3))
            check(f"png -> {ext}, black and white", set(np.unique(seen)) <= {0, 255} and np.abs(blocks(seen[..., 0].astype(float)) - blocks(grey)).max() < 8, f"{np.abs(blocks(seen[..., 0].astype(float)) - blocks(grey)).max():.1f} off on average over 20 by 20 dots")
    subprocess.run([magick, "photo.png", "+dither", "-colors", "60", "few.png"], check=True)
    if make("few.png", "ours.xpm"):
        near("png -> xpm, 60 colours", theirs("ours.xpm")[..., :3], grid("few.png"))
        near("the same, as Pillow reads it", grid("ours.xpm"), grid("few.png"))
    if make("photo.png", "many.xpm"):
        off = np.abs(theirs("many.xpm")[..., :3] - photo)
        check("png -> xpm, many colours", off.mean() < 3, f"{off.mean():.2f} off on average")
    for ext in ["cur", "ani", "xcur"]:
        make("soft.png", f"ours.{ext}")
    if os.path.exists("ours.cur"):
        check("png -> cur, as Pillow reads it", Image.open("ours.cur").format == "CUR")
        seen = theirs("ours.cur[2]")
        check("png -> cur, the largest of it", seen.shape == (64, 64, 4) and seen[32, 32, 3] < 60 and seen[32, 2, 3] == 255 and seen[2, 32, 3] == 0, f"{seen.shape}, open in the middle and above")
    if os.path.exists("ours.ani"):
        raw = open("ours.ani", "rb").read()
        at = raw.index(b"icon") + 8
        check("png -> ani", struct.unpack("<I", raw[4:8])[0] == len(raw) - 8 and raw[at:at + struct.unpack("<I", raw[at - 4:at])[0]].rstrip(b"\0") == open("ours.cur", "rb").read().rstrip(b"\0"), "sizes add up and it holds the pointer")
    if shutil.which("xcursorgen"):
        Image.fromarray(soft[:64, :64], "RGBA").save("tip.png")
        open("tip.txt", "w").write("64 3 4 tip.png\n")
        subprocess.run(["xcursorgen", "tip.txt", "theirs.xcur"], check=True)
        tip = soft[:64, :64].astype(int)
        if make("theirs.xcur", "tip-ours.png"):
            seen = grid("tip-ours.png", "RGBA")
            near("xcur by xcursorgen -> png", seen * (seen[..., 3:] > 0) * (tip[..., 3:] > 127), tip * (tip[..., 3:] > 127), 2)
        if make("tip.png", "tip.xcur") and make("tip.xcur", "tip-again.png"):
            seen = grid("tip-again.png", "RGBA")
            near("png -> xcur -> png", seen * (tip[..., 3:] > 127), tip * (tip[..., 3:] > 127), 2)
    if module("cv2"):
        import cv2
        os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
        light = np.where(photo / 255 <= 0.04045, photo / 255 / 12.92, ((photo / 255 + 0.055) / 1.055) ** 2.4)
        if make("photo.png", "ours.hdr"):
            seen = cv2.imread("ours.hdr", cv2.IMREAD_UNCHANGED)[..., ::-1]
            check("png -> hdr, as OpenCV reads it", np.abs(seen - light).max() < 0.004, f"light at most {np.abs(seen - light).max():.4f} off")
        cv2.imwrite("theirs.hdr", light[..., ::-1].astype(np.float32))
        back = cv2.imread("theirs.hdr", cv2.IMREAD_UNCHANGED)[..., ::-1].astype(float)
        screen = np.where(back <= 0.0031308, back * 12.92, 1.055 * np.maximum(back, 1e-9) ** (1 / 2.4) - 0.055)
        ours("hdr by OpenCV -> png", "theirs.hdr", np.round(np.clip(screen, 0, 1) * 255).astype(int), 1)
        cv2.imwrite("small.hdr", light[:5, :5, ::-1].astype(np.float32))
        ours("hdr too small to pack -> png", "small.hdr", photo[:5, :5], 6)
        cv2.imwrite("theirs.pfm", (photo[..., ::-1] / 255).astype(np.float32))
        ours("pfm by OpenCV -> png", "theirs.pfm")
    if module("astropy"):
        from astropy.io import fits
        if os.path.exists("ours.fits"):
            with fits.open("ours.fits") as f:
                f.verify("exception")
                near("png -> fits, as Astropy reads it", np.moveaxis(f[0].data, 0, -1)[::-1].astype(int), photo)
        sky = np.random.default_rng(3).normal(1000, 20, (80, 120))
        sky[30:50, 40:80] += 4000
        for kind in ["i2", "i4", "f4", "f8", "u2"]:
            hdus = [fits.PrimaryHDU(), fits.ImageHDU(sky.astype(kind))] if kind == "f4" else [fits.PrimaryHDU(sky.astype(kind))]
            fits.HDUList(hdus).writeto(f"sky-{kind}.fits", overwrite=True)
            if make(f"sky-{kind}.fits", f"sky-{kind}.png"):
                seen = grid(f"sky-{kind}.png")[..., 0]
                check(f"fits with {kind} -> png", seen.shape == (80, 120) and seen[35:45, 45:75].min() > 230 and seen[:20].max() < 60, "the star is up, the sky is dark")

    # --- Others', opened by us ---
    ours("pcx by ImageMagick -> png", by_magick("theirs.pcx"))
    for name, args in {"256 colours": ["-colors", "200", "-type", "Palette"], "grey": ["-colorspace", "Gray"], "two": ["-monochrome"]}.items():
        ours(f"pcx, {name} -> png", by_magick(f"{name[:3]}.pcx", *args), grid(f"{name[:3]}.pcx"))
    if module("PIL"):
        Image.open("photo.png").quantize(16).save("p16.pcx")
        ours("pcx by Pillow -> png", "p16.pcx", grid("p16.pcx"))
        Image.open("photo.png").convert("1").save("bits.pcx")
        ours("pcx, black and white by Pillow -> png", "bits.pcx", grid("bits.pcx"))
        Image.open("photo.png").convert("1").save("theirs.xbm")
        ours("xbm by Pillow -> png", "theirs.xbm", theirs("theirs.xbm")[..., :3])
        Image.open("photo.png").save("plain.sgi")
        ours("sgi by Pillow -> png", "plain.sgi")
    ours("dcx -> png", by_magick("theirs.dcx"))
    for name, args in {"packed": ["-compress", "RLE"], "deep": ["-depth", "16", "-compress", "None"], "deep and packed": ["-depth", "16", "-compress", "RLE"], "grey": ["-colorspace", "Gray"]}.items():
        ours(f"sgi, {name} -> png", by_magick(f"{name.replace(' ', '')}.sgi", *args), theirs(f"{name.replace(' ', '')}.sgi")[..., :3])
    ours("xbm by ImageMagick -> png", by_magick("im.xbm"), theirs("im.xbm")[..., :3])
    ours("wbmp by ImageMagick -> png", by_magick("im.wbmp"), theirs("im.wbmp")[..., :3])
    ours("xpm by ImageMagick -> png", by_magick("im.xpm", "-colors", "300"), theirs("im.xpm")[..., :3])
    open("names.xpm", "w").write('/* XPM */\nstatic char * x[] = {\n"4 1 4 1",\n"a c Medium Sea Green m white",\n"b\tc gray50",\n"c m black c #F80",\n"d c None",\n"abcd"};\n')
    ours("xpm with names for its colours -> png", "names.xpm", theirs("names.xpm"), 1, "RGBA")
    ours("pfm by ImageMagick -> png", by_magick("im.pfm"))
    ours("phm by ImageMagick -> png", by_magick("im.phm"), most=1) if "PHM" in subprocess.run([magick, "-list", "format"], capture_output=True, text=True).stdout else skip("phm", "this ImageMagick doesn't have it")
    ours("fits by ImageMagick -> png", by_magick("im.fits"))
    ours("cur by ImageMagick -> png", by_magick("im.cur", "-resize", "64x64"), theirs("im.cur")[..., :3])

    # --- Textures ---
    def texture(name, code, blocks, dx=0):
        """A DDS of 128 by 128 out of bare blocks."""
        head = struct.pack("<4s7I44x2I4s5I4I4x", b"DDS ", 124, 0x81007, 128, 128, len(blocks), 0, 0, 32, 4, code, 0, 0, 0, 0, 0, 0x1000, 0, 0, 0)
        open(name, "wb").write(head + (struct.pack("<5I", dx, 3, 0, 1, 0) if dx else b"") + blocks)
        return name
    chance = np.random.default_rng(5)
    for name, code, size, dx, mode in [("BC1", b"DXT1", 8, 0, "RGBA"), ("BC2", b"DXT3", 16, 0, "RGBA"), ("BC3", b"DXT5", 16, 0, "RGBA"), ("BC4", b"ATI1", 8, 0, "L"), ("BC5", b"ATI2", 16, 0, "RGB"), ("BC7", b"DX10", 16, 98, "RGBA")]:
        blocks = chance.integers(0, 256, 1024 * size, np.uint8).reshape(1024, size)
        if name == "BC7":
            # All eight ways as often.
            blocks[:, 0] = np.where(np.arange(1024) % 8 == 7, 128, (blocks[:, 0] << 1 | 1) << (np.arange(1024) % 8).astype(np.uint8))
        path = texture(f"{name}.dds", code, blocks.tobytes(), dx)
        want = np.asarray(Image.open(path).convert(mode)).astype(int)
        if make(path, f"{name}.png"):
            seen = grid(f"{name}.png", mode)
            near(f"dds, 1024 random blocks of {name}, as Pillow reads it", seen, want, 1 if name != "BC7" else 0)
    for name, args in {"dxt1": ["-define", "dds:compression=dxt1"], "plain": ["-define", "dds:compression=none"], "dxt5": ["-define", "dds:compression=dxt5"]}.items():
        subprocess.run([magick, "soft.png" if name == "dxt5" else "photo.png", *args, f"{name}.dds"], check=True)
        ours(f"dds by ImageMagick, {name} -> png", f"{name}.dds", grid(f"{name}.dds", "RGBA"), 1, "RGBA")
    if make("photo.png", "ours.dds") and make("soft.png", "soft-ours.dds"):
        rms = lambda a, b: float(np.sqrt(((a - b) ** 2).mean()))
        one, best = rms(grid("ours.dds"), photo), rms(grid("dxt1.dds"), photo)
        check("png -> dds, DXT1", Image.open("ours.dds").pixel_format == "DXT1" and one < best * 1.1 + 0.2, f"{one:.2f} off, ImageMagick {best:.2f}")
        seen, theirs5 = grid("soft-ours.dds", "RGBA"), grid("dxt5.dds", "RGBA")
        check("png -> dds, DXT5 with a soft edge", Image.open("soft-ours.dds").pixel_format == "DXT5" and rms(seen, soft) < rms(theirs5, soft) * 1.1 + 0.2, f"{rms(seen, soft):.2f} off, ImageMagick {rms(theirs5, soft):.2f}")
        hard = soft.copy()
        hard[..., 3] = np.where(soft[..., 3] > 127, 255, 0)
        Image.fromarray(hard, "RGBA").save("hard.png")
        if make("hard.png", "hard.dds"):
            seen = grid("hard.dds", "RGBA")
            check("png -> dds, DXT1 with a hole", (seen[..., 3] == hard[..., 3]).all() and np.abs(seen - hard)[hard[..., 3] > 0].mean() < 4)
