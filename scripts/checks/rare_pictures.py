"""Pictures that few programs still write, against ImageMagick, Pillow and ffmpeg. Run by verify.py, which has the helpers."""
magick = shutil.which("magick") or shutil.which("convert")

if magick and module("PIL") and module("numpy"):
    import numpy as np
    from PIL import Image

    def shown(path):
        return np.asarray(Image.open(path).convert("RGBA")).astype(int)

    ffmpeg("-y", "-f", "lavfi", "-i", "gradients=s=323x201:c0=red:c1=gold:c2=navy:n=3:seed=4:d=1,drawbox=60:50:90:70:white:fill", "-frames:v", "1", "-pix_fmt", "rgb24", "rare.png")
    rare = shown("rare.png")
    subprocess.run([magick, "rare.png", "-alpha", "set", "-channel", "A", "-evaluate", "set", "50%", "rare-half.png"], check=True)

    def by(program, path, *how):
        """Lets somebody else make a file. False where that program can't."""
        try:
            if program == "ffmpeg":
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "rare.png", *how, path], check=True, capture_output=True)
            elif program == "Pillow":
                Image.open("rare.png").convert(*how).save(path)
            else:
                subprocess.run([magick, *how, path], check=True, capture_output=True)
        except (subprocess.CalledProcessError, OSError, KeyError, ValueError) as e:
            skip(f"{path} made by {program}", "that program can't here")
            return False
        return os.path.exists(path)

    def sight(program, path, how=()):
        """What somebody else sees in a file."""
        if program == "Pillow":
            return shown(path)
        if program == "ffmpeg":
            ffmpeg("-y", *how, "-i", path, "-pix_fmt", "rgba", "sight.png")
        else:
            subprocess.run([magick, *how, path, "-depth", "8", "PNG32:sight.png"], check=True, capture_output=True)
        return shown("sight.png")

    P, plain, few, two, gray = "rare.png", ["rare.png"], ["rare.png", "-colors", "60"], ["rare.png", "-monochrome"], ["rare.png", "-colorspace", "gray"]
    # Each file: who makes it and how, who judges it, and how many steps of 255 a dot may be off.
    for path, maker, how, judge, most in [
        ("runs.ras", "magick", plain, "magick", 0), ("plain.sun", "magick", [*plain, "-compress", "none"], "magick", 0), ("few.sun", "magick", [*few, "-type", "palette"], "magick", 0),
        ("two.sun", "magick", two, "magick", 0), ("gray.sun", "magick", gray, "magick", 0), ("ff.sun", "ffmpeg", ["-c:v", "sunrast"], "ffmpeg", 0),
        ("deep.dpx", "magick", [*plain, "-depth", "16"], "magick", 1), ("eight.dpx", "magick", [*plain, "-depth", "8"], "magick", 0), ("ten.dpx", "ffmpeg", ["-c:v", "dpx", "-pix_fmt", "gbrp10be"], "ffmpeg", 1),
        ("film.cin", "magick", [*plain, "-depth", "10"], "magick", 2), ("term.sixel", "magick", plain, "magick", 0),
        ("screen.xwd", "magick", plain, "magick", 0), ("few.xwd", "magick", few, "magick", 1), ("two.xwd", "magick", two, "magick", 0), ("high.xwd", "ffmpeg", ["-c:v", "xwd", "-pix_fmt", "rgb565le"], "ffmpeg", 1),
        ("mac.pict", "magick", plain, "magick", 0), ("few.pict", "magick", few, "magick", 1), ("two.pict", "magick", two, "magick", 0), ("photo.pict", "magick", [*plain, "-quality", "90", "-compress", "jpeg"], "magick", 3),
        ("net.jng", "magick", [*plain, "-quality", "95"], "magick", 3), ("half.jng", "magick", ["rare-half.png", "-quality", "95"], "magick", 3),
        ("own.miff", "magick", plain, "magick", 0), ("zip.miff", "magick", [*plain, "-compress", "zip"], "magick", 0), ("bzip.miff", "magick", [*plain, "-compress", "bzip"], "magick", 0),
        ("runs.miff", "magick", [*plain, "-compress", "rle"], "magick", 0), ("few.miff", "magick", few, "magick", 0), ("gray.miff", "magick", gray, "magick", 0), ("half.miff", "magick", ["rare-half.png"], "magick", 0),
        ("moon.vicar", "magick", gray, "magick", 0), ("lab.viff", "magick", plain, "magick", 0), ("few.viff", "magick", few, "magick", 0), ("gray.viff", "magick", gray, "magick", 0),
        ("lab.vips", "magick", plain, "magick", 0), ("office.cals", "magick", two, "magick", 0), ("lab.avs", "magick", plain, "magick", 0), ("dune.aai", "magick", plain, "magick", 0), ("ray.mtv", "magick", plain, "magick", 0),
        ("radio.hrz", "magick", [*plain, "-resize", "256x240!"], "magick", 3), ("logo.otb", "magick", ["rare.png", "-resize", "72x28!", "-monochrome"], "magick", 0), ("large.otb", "magick", two, "magick", 0),
        ("robot.rgf", "magick", ["rare.png", "-resize", "178x128!", "-monochrome"], "magick", 0), ("alias.pix", "ffmpeg", ["-c:v", "alias_pix"], "ffmpeg", 0),
        ("scan.jls", "ffmpeg", ["-c:v", "jpegls", "-f", "image2", "-pix_fmt", "rgb24"], "ffmpeg", 0), ("deep.jls", "ffmpeg", ["-c:v", "jpegls", "-f", "image2", "-pix_fmt", "gray16le"], "ffmpeg", 1),
        ("paint.msp", "Pillow", ["1"], "Pillow", 0), ("disc.pcd", "magick", ["rare.png", "-resize", "768x512!"], None, 0), ("three-d.mpo", "Pillow", ["RGB"], "Pillow", 3), ("board.vst", "magick", plain, "magick", 0),
    ]:
        if not by(maker, path, *how) or not make(path, f"{path}.png"):
            continue
        ours = shown(f"{path}.png")
        if judge:
            theirs = sight(judge, path, ["-c:v", "alias_pix", "-f", "image2"] if path.endswith(".pix") else ())
            off = int(np.abs(ours - theirs).max()) if ours.shape == theirs.shape else 999
            check(f"{path} opens", off <= most, f"at most {off} of 255 off")
        else:
            # ImageMagick writes the light darker than the disc asks for, so only the picture as a whole can be compared.
            want = np.asarray(Image.open("rare.png").convert("L").resize((768, 512))).astype(float).ravel()
            like = np.corrcoef(np.asarray(Image.open(f"{path}.png").convert("L")).astype(float).ravel(), want)[0, 1]
            check(f"{path} opens", ours.shape == (512, 768, 4) and like > 0.95, f"{like:.3f} alike")

    # A ZX Spectrum screen and a MacPaint page are simple enough to make here.
    dice = np.random.default_rng(3)
    screen = dice.integers(0, 256, 6912).astype(np.uint8)
    open("game.scr", "wb").write(screen.tobytes())
    if make("game.scr", "game.png"):
        subprocess.run([magick, "game.scr", "-depth", "8", "PNG32:sight.png"], check=True, capture_output=True)
        a, b = shown("game.png"), shown("sight.png")
        check("game.scr opens", a.shape == b.shape and np.abs(a - b).max() <= 60 and ((a > 0) == (b > 0)).all(), "the same dots; how bright differs by taste")
    page = np.asarray(Image.open("rare.png").convert("L").resize((576, 720)).convert("1"))
    rows = b"".join(b"\x47" + r.tobytes() for r in np.packbits(~page, axis=1))
    open("page.mac", "wb").write(bytes(512) + rows)
    if make("page.mac", "page.png"):
        check("page.mac opens", ((shown("page.png")[..., 0] > 0) == page).all())

    # --- Ours, opened by others ---
    for ext, judges in [("ras", ["magick", "ffmpeg"]), ("dpx", ["magick", "ffmpeg"]), ("six", ["magick"])]:
        if make("rare.png", f"ours.{ext}"):
            for judge in judges:
                seen = sight(judge, ("sixel:" if ext == "six" else "") + f"ours.{ext}")
                far = np.abs(seen[..., :3] - rare[..., :3])
                check(f"png -> {ext}, as {judge} reads it", seen.shape == rare.shape and (far.mean() < 3 if ext == "six" else far.max() == 0), f"{far.mean():.2f} of 255 off")
