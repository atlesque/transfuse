"""DICOM, against pydicom and the files that come with it. Run by verify.py, which has the helpers."""
if module("pydicom") and module("numpy") and module("PIL"):
    import glob, io, warnings
    import numpy as np
    import pydicom
    from PIL import Image
    from pydicom.pixels import apply_color_lut
    from pydicom.multival import MultiValue
    warnings.filterwarnings("ignore")

    def expected(ds):
        """The first picture of a scan as 0 to 255, worked out from the numbers that pydicom reads."""
        a = ds.pixel_array
        if int(ds.get("NumberOfFrames", 1) or 1) > 1:
            a = a[0]
        look = ds.PhotometricInterpretation
        if look.startswith("PALETTE"):
            a = apply_color_lut(a, ds)
        if a.ndim == 3:
            return (a >> (a.dtype.itemsize * 8 - 8)).astype(int)
        a = a.astype(float) * float(ds.get("RescaleSlope", 1) or 1) + float(ds.get("RescaleIntercept", 0) or 0)
        one = lambda v: float(v[0] if isinstance(v, MultiValue) else v)
        if ds.get("WindowCenter") is not None and ds.get("WindowWidth") is not None:
            low, wide = one(ds.WindowCenter) - 0.5 - (one(ds.WindowWidth) - 1) / 2, one(ds.WindowWidth) - 1
        elif ds.BitsStored == 8 and not ds.PixelRepresentation:
            low, wide = 0, 255
        else:
            low, wide = a.min(), max(a.max() - a.min(), 1e-9)
        a = np.clip((a - low) / wide, 0, 1) * 255
        return np.repeat((255 - a if look == "MONOCHROME1" else a)[..., None], 3, 2)

    folder = os.path.join(os.path.dirname(pydicom.__file__), "data", "test_files")
    seen, bad, later, unjudged = 0, [], 0, []
    for path in sorted(glob.glob(os.path.join(folder, "*.dcm"))):
        name = os.path.basename(path)
        try:
            ds = pydicom.dcmread(path, force=True)
            if "PixelData" not in ds:
                continue
            way = str(ds.file_meta.TransferSyntaxUID)
        except Exception:
            continue
        r = subprocess.run([tool, path, name + ".png"], capture_output=True, text=True)
        if way.startswith("1.2.840.10008.1.2.4.9"):
            # JPEG 2000 is refused for now, and has to say so.
            later += "packs its picture" in r.stderr
            continue
        try:
            want = expected(ds)
        except Exception:
            unjudged.append(name)
            continue
        if r.returncode != 0:
            bad.append(f"{name}: {r.stderr.strip()[:80]}")
            continue
        got = np.asarray(Image.open(name + ".png").convert("RGB")).astype(float)
        off = np.abs(got - want).max() if got.shape == want.shape else 999
        seen += off <= 3.5
        if off > 3.5:
            bad.append(f"{name}: {off:.0f} off")
    check("dcm -> png, the files of pydicom", seen >= 40 and not bad, f"{seen} the same, {later} with JPEG 2000 refused, {len(unjudged)} that pydicom can't read itself" + "".join("\n        " + b for b in bad))
