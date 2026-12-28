"""JPEG XR, against the programs of jxrlib. Run by verify.py, which has the helpers."""
packer, opener = shutil.which("JxrEncApp"), shutil.which("JxrDecApp")

if packer and opener and module("PIL") and module("numpy"):
    import numpy as np
    from PIL import Image

    def ripple(out, source, *args):
        subprocess.run([packer, "-i", source, "-o", out, *args], check=True, capture_output=True)
        return out

    def seen(path, mode="RGB"):
        return np.asarray(Image.open(path).convert(mode)).astype(int)

    # A picture with soft and hard edges, noise and an odd size.
    y, x = np.mgrid[0:213, 0:301]
    r = np.random.default_rng(4)
    scene = np.dstack([x * 255 // 300, np.sin(x / 9) * np.cos(y / 7) * 127 + 128, np.where((x // 20 + y // 16) % 2, 220, 30)]).astype(float)
    scene[60:120, 200:280] = r.integers(0, 256, (60, 80, 3))
    scene = scene.astype(np.uint8)
    Image.fromarray(scene).save("ripple.bmp")
    Image.fromarray(scene[..., 1]).save("ripple-gray.bmp")

    ways = {"lossless": ["-q", "1"], "strong": ["-q", "0.1"], "steps": ["-q", "40"], "coarse": ["-q", "120"], "plain-edges": ["-q", "30", "-l", "0"], "soft-edges": ["-q", "30", "-l", "2"], "half-colour": ["-q", "30", "-d", "2"],
            "quarter-colour": ["-q", "30", "-d", "1"], "no-colour": ["-q", "30", "-d", "0"], "tiles": ["-q", "20", "-V", "6", "6", "-H", "5"], "by-place": ["-q", "20", "-f"], "trimmed": ["-q", "8", "-F", "3"],
            "no-fine-bits": ["-q", "8", "-s", "1"], "no-details": ["-q", "8", "-s", "2"], "only-blocks": ["-q", "8", "-s", "3"]}
    bad = []
    for name, args in ways.items():
        for source, colour in (("ripple", "0"), ("ripple-gray", "2")):
            if source == "ripple-gray" and "-d" in args:
                continue
            f = f"{source}-{name}.jxr"
            try:
                ripple(f, source + ".bmp", "-c", colour, *args)
                subprocess.run([opener, "-i", f, "-o", "ripple-back.bmp", "-c", colour], check=True, capture_output=True)
                assert make(f, f"{source}-{name}.png"), "refused"
                got, want = seen(f"{source}-{name}.png"), seen("ripple-back.bmp")
                if got.shape != want.shape or (got != want).any():
                    bad.append(f"{f} differs by {np.abs(got - want).max() if got.shape == want.shape else 'size'}")
            except Exception as e:
                bad.append(f"{f}: {str(e)[:120]}")
    check("jpeg xr: strengths, edges, colours, tiles and orders are the dots that jxrlib gives", not bad, "; ".join(bad))

    # Numbers of 16 and 32 bits: whole, fixed, half and real ones, with and without a see-through layer. The colours have to come back.
    def numbers(path, a, kind):
        h, w, n = a.shape
        b = a.tobytes()
        tags = [(256, 4, [w]), (257, 4, [h]), (258, 3, [a.itemsize * 8] * n), (259, 3, [1]), (262, 3, [2]), (273, 4, [600]), (277, 3, [n]), (278, 4, [h]), (279, 4, [len(b)]),
                (282, 5, [96, 1]), (283, 5, [96, 1]), (284, 3, [1]), (296, 3, [2])] + ([(338, 3, [2])] if n == 4 else []) + [(339, 3, [kind] * n)]
        head, body, at = struct.pack("<H", len(tags)), b"", 14 + 12 * len(tags)
        for tag, size, values in tags:
            v = struct.pack("<" + ("H" if size == 3 else "I") * len(values), *values)
            head += struct.pack("<HHI", tag, size, len(values) // (2 if size == 5 else 1))
            if len(v) > 4:
                head += struct.pack("<I", at + len(body))
                body += v
            else:
                head += v.ljust(4, b"\0")
        open(path, "wb").write((b"II*\0\x08\0\0\0" + head + bytes(4) + body).ljust(600, b"\0") + b)

    part = scene / 255
    light = np.where(part <= 0.04045, part / 12.92, ((part + 0.055) / 1.055) ** 2.4)
    veil = (x + y) % 256
    def veiled(a, v):
        return np.dstack([a, np.asarray(v).astype(a.dtype)])
    deep = {"whole": ("10", scene.astype("u2") * 257, 1), "fixed": ("11", np.round(light * 8192).astype("i2"), 2), "half": ("12", light.astype("f2"), 3), "wide-fixed": ("14", np.round(light * 2**24).astype("i4"), 2),
            "whole-veil": ("23", veiled(scene.astype("u2") * 257, veil * 257), 1), "half-veil": ("25", veiled(light.astype("f2"), veil / 255), 3), "real-veil": ("28", veiled(light.astype("f4"), veil / 255), 3)}
    bad = []
    for name, (colour, a, kind) in deep.items():
        numbers("ripple-deep.tif", a, kind)
        try:
            assert make(ripple(f"ripple-{name}.jxr", "ripple-deep.tif", "-c", colour, "-q", "1"), f"ripple-{name}.png"), "refused"
            got = seen(f"ripple-{name}.png", "RGBA")
            want = veiled(scene, veil if "veil" in name else np.full(veil.shape, 255)).astype(int)
            if got.shape != want.shape or np.abs(got - want).max() > 1:
                bad.append(f"{name} differs by {np.abs(got - want).max() if got.shape == want.shape else 'size'}")
        except Exception as e:
            bad.append(f"{name}: {str(e)[:120]}")
    check("jpeg xr: whole, fixed, half and real numbers, see-through or not, give the colours back", not bad, "; ".join(bad))
else:
    skip("jpeg xr", "JxrEncApp or JxrDecApp not installed")
