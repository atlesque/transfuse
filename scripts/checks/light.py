"""OpenEXR, against the library of its makers. Run by verify.py, which has the helpers."""
if module("OpenEXR") and module("numpy") and module("PIL"):
    import numpy as np
    import OpenEXR
    from PIL import Image

    y, x = np.mgrid[0:150, 0:211]
    # Colours for the screen, turned into light, with a little noise so that nothing packs too well.
    photo = np.dstack([x * 255 // 210, y * 255 // 149, 128 + 100 * np.sin(x / 9) * np.cos(y / 7)]).astype(float)
    photo = np.clip(photo + np.random.default_rng(4).normal(0, 3, photo.shape), 0, 255)
    light = np.where(photo / 255 <= 0.04045, photo / 255 / 12.92, ((photo / 255 + 0.055) / 1.055) ** 2.4)
    cover = np.clip((np.hypot(x - 100, y - 75) - 20) / 15, 0, 1)

    def shown(v):
        """Light as numbers for the screen."""
        v = np.clip(v, 0, 1)
        return np.round(np.where(v <= 0.0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - 0.055) * 255).astype(int)

    def compare(name, path, want, most=1, covers=None):
        if not make(path, path + ".png"):
            return
        got = np.asarray(Image.open(path + ".png").convert("RGBA")).astype(int)
        if got.shape[:2] != want.shape[:2]:
            return check(name, False, f"{got.shape} {want.shape}")
        off = np.abs(got[..., :3] - want)
        if covers is not None:
            off = off * (covers > 0.05)[..., None]
            most = max(most, 1)
            off = np.maximum(off, np.abs(got[..., 3:] - np.round(covers * 255)[..., None]))
        check(name, off.max() <= most, f"at most {int(off.max())} of 255 off")

    ways = {"nothing": OpenEXR.NO_COMPRESSION, "RLE": OpenEXR.RLE_COMPRESSION, "ZIPS": OpenEXR.ZIPS_COMPRESSION, "ZIP": OpenEXR.ZIP_COMPRESSION, "PIZ": OpenEXR.PIZ_COMPRESSION, "PXR24": OpenEXR.PXR24_COMPRESSION, "B44": OpenEXR.B44_COMPRESSION, "B44A": OpenEXR.B44A_COMPRESSION}
    for name, way in ways.items():
        for kind in ["half", "float"]:
            numbers = np.float16 if kind == "half" else np.float32
            path = f"{name}-{kind}.exr"
            seen = np.dstack([light * cover[..., None], cover]).astype(numbers)
            OpenEXR.File({"compression": way, "type": OpenEXR.scanlineimage}, {"RGBA": seen}).write(path)
            with OpenEXR.File(path) as f:
                back = f.channels()["RGBA"].pixels.astype(float)
            compare(f"exr with {name}, {kind} -> png", path, shown(back[..., :3] / np.maximum(back[..., 3:], 1e-9)), 1, back[..., 3])
    grey = light[..., 1].astype(np.float32)
    OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage}, {"Y": grey}).write("grey.exr")
    compare("exr in greys -> png", "grey.exr", np.repeat(shown(grey)[..., None], 3, 2))
    named = {f"left.{c}": light[..., i].astype(np.float16) for i, c in enumerate("RGB")} | {"depth.Z": grey}
    OpenEXR.File({"compression": OpenEXR.PIZ_COMPRESSION, "type": OpenEXR.scanlineimage}, named).write("named.exr")
    compare("exr with named layers -> png", "named.exr", shown(light.astype(np.float16)))
    parts = [OpenEXR.Part({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage}, {"RGB": (light if i == 0 else light[::-1]).astype(np.float16)}, name=f"p{i}") for i in range(2)]
    OpenEXR.File(parts).write("parts.exr")
    compare("exr in several parts -> png", "parts.exr", shown(light.astype(np.float16)))
    OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage, "dataWindow": (np.array([10, 20], np.int32), np.array([220, 169], np.int32)), "displayWindow": (np.array([0, 0], np.int32), np.array([199, 179], np.int32))}, {"RGB": light.astype(np.float16)}).write("window.exr")
    frame = np.zeros((180, 200, 3), int)
    frame[20:170, 10:] = shown(light.astype(np.float16))[:, :190]
    compare("exr with a smaller window -> png", "window.exr", frame)
    if shutil.which("exrmaketiled"):
        for name in ["ZIP", "PIZ", "B44"]:
            subprocess.run(["exrmaketiled", "-m", "-t", "64", "48", f"{name}-half.exr", f"tiled-{name}.exr"], check=True)
            with OpenEXR.File(f"{name}-half.exr") as f:
                back = f.channels()["RGBA"].pixels.astype(float)
            compare(f"exr in tiles, {name} -> png", f"tiled-{name}.exr", shown(back[..., :3] / np.maximum(back[..., 3:], 1e-9)), 1 if name != "B44" else 40, back[..., 3])
    OpenEXR.File({"compression": OpenEXR.DWAA_COMPRESSION, "type": OpenEXR.scanlineimage}, {"RGB": light.astype(np.float16)}).write("dwa.exr")
    r = subprocess.run([tool, "dwa.exr", "dwa.png"], capture_output=True, text=True)
    check("exr with DWA is refused, and says so", r.returncode != 0 and "DWA" in r.stderr)
