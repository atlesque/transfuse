"""Sound in other containers and codes, against ffmpeg, SoX, TwoLAME and mpg123. Run by verify.py, which has the helpers."""
import base64
import ctypes
import zlib

if module("numpy"):
    import numpy as np

    def tune(name, rate, ways, bits=16, sec=3.2):
        """A gliding tone, a bell, a little noise and a silence."""
        n = int(rate * sec)
        t = np.arange(n) / rate
        dice = np.random.default_rng(1)
        rows = []
        for c in range(ways):
            f = 220 * (c + 1) * (1 + 0.3 * np.sin(2 * np.pi * 0.7 * t))
            x = 0.35 * np.sin(2 * np.pi * np.cumsum(f) / rate) + 0.12 * np.sin(2 * np.pi * 1310 * t) * np.sin(4 * np.pi * t) ** 2 + 0.02 * dice.standard_normal(n)
            x[int(1.5 * rate):int(1.6 * rate)] = 0
            rows.append(x)
        v = (np.clip(np.stack(rows, 1).reshape(-1), -1, 1) * (2 ** (bits - 1) - 1)).astype("<i4")
        w = wave.open(name, "wb")
        w.setnchannels(ways), w.setsampwidth(bits // 8), w.setframerate(rate)
        w.writeframes(v.view("u1").reshape(-1, 4)[:, :bits // 8].tobytes())
        w.close()

    def heard(path, *how):
        """The samples as numbers between -1 and 1, and what the file says about them."""
        said = json.loads(subprocess.run(["ffprobe", "-v", "error", *how, "-select_streams", "a", "-show_entries", "stream=sample_rate,channels", "-of", "json", path], capture_output=True, text=True).stdout)["streams"][0]
        x = np.frombuffer(ffmpeg(*how, "-i", path, "-map", "0:a", "-f", "f64le", "-"), "<f8")
        return x.reshape(-1, said["channels"]), (int(said["sample_rate"]), said["channels"])

    def near(a, b):
        """How far apart two sounds are: the largest difference in steps of 16 bits, and the noise in dB below the sound."""
        n = min(len(a), len(b))
        d = a[:n] - b[:n]
        return np.abs(d).max() * 32768, 10 * np.log10((b[:n] ** 2).mean() / max((d ** 2).mean(), 1e-20))

    def opened(path, reference, steps=1.01, loose=0, how=()):
        """Opens a file here and compares it with somebody else's reading of it."""
        if not make(path, f"opened-{path}.wav"):
            return
        a, said = heard(f"opened-{path}.wav")
        b, other = reference if isinstance(reference, tuple) else heard(reference, *how)
        far, quiet = near(a, b)
        check(f"{path} opens", said == other and abs(len(a) - len(b)) <= loose and far <= steps, f"{len(a)} of {len(b)} samples, {far:.1f} steps off, {quiet:.0f} dB")

    for name, rate, ways, bits in [("st.wav", 44100, 2, 16), ("one.wav", 44100, 1, 16), ("deep24.wav", 48000, 2, 24), ("six.wav", 48000, 6, 16), ("deep32.wav", 48000, 1, 32), ("low.wav", 8000, 1, 16), ("odd.wav", 22050, 1, 16)]:
        tune(name, rate, ways, bits)

    # Saving: every sample stays, except where the format has less room.
    for ext in ["w64", "rf64", "caf", "tta", "voc"]:
        for src in ["st.wav", "deep24.wav", "six.wav", "deep32.wav"]:
            if ext == "tta" and src == "deep32.wav":
                continue
            to = src.replace("wav", ext)
            if not make(src, to):
                continue
            # ffmpeg cuts a VOC into pieces that don't hold a whole number of samples from six channels.
            if (ext, src) != ("voc", "six.wav"):
                (a, said), (b, other) = heard(to), heard(src)
                far, _ = near(a, b)
                check(f"{src} -> {ext}", said == other and a.shape == b.shape and far <= (0.501 if ext == "voc" else 0), f"{far:.2f} steps off")
            opened(to, src, 0.501 if ext == "voc" else 0)
    if make("st.wav", "st.8svx"):
        (a, said), (b, other) = heard("st.8svx"), heard("st.wav")
        check("st.wav -> 8svx", said == other and len(a) == len(b) and near(a, b)[0] <= 257, "8 bits a sample")
        opened("st.8svx", "st.8svx")
    if make("low.wav", "low.gsm"):
        subprocess.run(["sox", "low.wav", "sox.gsm"], check=True)
        (a, _), (s, _), (b, _) = heard("low.gsm"), heard("sox.gsm"), heard("low.wav")
        ours, theirs = near(a, b)[1], near(s, b)[1]
        check("wav -> gsm", ours > theirs - 1, f"{ours:.1f} dB, SoX {theirs:.1f} dB")
        opened("low.gsm", "low.gsm", 0)
        opened("sox.gsm", "sox.gsm", 0)
    make("st.wav", "st.gsm")
    check("stereo -> gsm", heard("st.gsm")[1] == (8000, 1), "8000 Hz, one channel")

    # Opening what other programs wrote.
    made = lambda src, to, *how: (ffmpeg("-i", src, *how, "-y", to), to)[1]
    for src, to, how in [
        ("st.wav", "ima.wav", ["-c:a", "adpcm_ima_wav"]), ("one.wav", "ima1.wav", ["-c:a", "adpcm_ima_wav"]), ("st.wav", "ms.wav", ["-c:a", "adpcm_ms"]), ("one.wav", "ms1.wav", ["-c:a", "adpcm_ms"]),
        ("st.wav", "ulaw.wav", ["-c:a", "pcm_mulaw"]), ("st.wav", "alaw.wav", ["-c:a", "pcm_alaw"]), ("st.wav", "f32.wav", ["-c:a", "pcm_f32le"]), ("st.wav", "f64.wav", ["-c:a", "pcm_f64le"]), ("st.wav", "u8.wav", ["-c:a", "pcm_u8"]),
        ("low.wav", "gsm.wav", ["-c:a", "libgsm_ms"]), ("st.wav", "mp3.wav", ["-c:a", "libmp3lame", "-b:a", "192k"]), ("six.wav", "wide.rf64", ["-rf64", "always", "-f", "wav"]), ("deep24.wav", "ff.w64", []), ("st.wav", "u8.w64", ["-c:a", "pcm_u8"]),
        ("st.wav", "ulaw.aifc", ["-c:a", "pcm_mulaw", "-f", "aiff"]), ("st.wav", "f32.aifc", ["-c:a", "pcm_f32be", "-f", "aiff"]), ("st.wav", "f64.aifc", ["-c:a", "pcm_f64be", "-f", "aiff"]),
        ("st.wav", "ff.caf", []), ("deep24.wav", "be24.caf", ["-c:a", "pcm_s24be"]), ("st.wav", "f32.caf", ["-c:a", "pcm_f32le"]), ("st.wav", "alac.caf", ["-c:a", "alac"]), ("deep24.wav", "alac24.caf", ["-c:a", "alac"]), ("st.wav", "ulaw.caf", ["-c:a", "pcm_mulaw"]), ("st.wav", "ima4.caf", ["-c:a", "adpcm_ima_qt"]),
        ("st.wav", "alac.qta", ["-c:a", "alac", "-f", "mov"]),
        ("st.wav", "ff.tta", []), ("deep24.wav", "ff24.tta", []), ("six.wav", "ff6.tta", []), ("one.wav", "ff1.tta", []), ("one.wav", "ff8.tta", ["-c:a", "tta", "-sample_fmt", "u8"]),
        ("st.wav", "ff.voc", []), ("st.wav", "alaw.voc", ["-c:a", "pcm_alaw"]),
        ("st.wav", "ff.mp2", ["-c:a", "mp2", "-b:a", "256k"]), ("one.wav", "ff1.mp2", ["-c:a", "mp2", "-b:a", "64k"]), ("st.wav", "ff64.mp2", ["-c:a", "mp2", "-b:a", "64k"]), ("odd.wav", "ff22.mp2", ["-c:a", "mp2", "-b:a", "48k"]), ("deep24.wav", "ff48.mp2", ["-c:a", "mp2", "-b:a", "384k"]),
    ]:
        opened(made(src, to, *how), to, steps=2 if "aac" in to or "mp" in to[-4:] or "mp3" in to or "ima4" in to else 1.01, loose=2400 if "aac" in to or "mp" in to else 64 if "ima4" in to else 0, how=("-f", "wav") if to.endswith("rf64") else ())
    # ffmpeg can't write AAC into a CAF, so its frames are packed here, the way Apple does.
    adts, frames, at = ffmpeg("-i", "st.wav", "-c:a", "aac", "-b:a", "192k", "-f", "adts", "-"), [], 0
    while at < len(adts):
        size = (adts[at + 3] & 3) << 11 | adts[at + 4] << 3 | adts[at + 5] >> 5
        frames.append(adts[at + 7:at + size])
        at += size
    part = lambda name, body: name + struct.pack(">q", len(body)) + body
    note = lambda kind, body: bytes([kind, len(body)]) + body
    setup = note(3, b"\0\0\0" + note(4, b"\x40\x15" + bytes(11) + note(5, b"\x12\x10")) + note(6, b"\x02"))
    sizes = b"".join(bytes([len(f) >> 7 | 128, len(f) & 127]) for f in frames)
    long = len(heard("st.wav")[0])
    with open("aac.caf", "wb") as f:
        f.write(b"caff\0\1\0\0" + part(b"desc", struct.pack(">d4sIIIII", 44100, b"aac ", 0, 0, 1024, 2, 0)) + part(b"kuki", setup)
                + part(b"pakt", struct.pack(">qqii", len(frames), long, 1024, len(frames) * 1024 - long - 1024) + sizes) + part(b"data", bytes(4) + b"".join(frames)))
    ffmpeg("-i", "st.wav", "-c:a", "aac", "-b:a", "192k", "aac.m4a")
    # Noise bands are made up while decoding, so our own reading of the same frames is the measure; verify.py has that one judged.
    if make("aac.m4a", "aac-m4a.wav"):
        opened("aac.caf", "aac-m4a.wav", 0, 1024)
    # The old header can't say 44100 exactly; ffmpeg takes it at its word.
    opened(made("one.wav", "ff8.voc", "-c:a", "pcm_u8"), "one.wav", 257)
    subprocess.run(["sox", "st.wav", "-b", "8", "sox.8svx"], check=True)
    opened("sox.8svx", "sox.8svx")
    for mode, rate in [("joint", "128"), ("stereo", "160"), ("mono", "48")]:
        subprocess.run(["twolame", "--quiet", "-b", rate, *(["-m", mode] if mode != "mono" else ["-a"]), "st.wav", f"{mode}.mp2"], check=True, capture_output=True)
        opened(f"{mode}.mp2", f"{mode}.mp2", 2)

    # Nothing here writes layer I or Creative's own codes, so these are frames filled by dice: any bits are a sound.
    dice = np.random.default_rng(5)
    for name, mode, kilo in [("dice.mp1", 0, 12), ("dicej.mp1", 1, 10), ("dice1.mp1", 3, 6)]:
        rows = []
        for _ in range(60):
            size = kilo * 32 * 12000 // 44100 * 4
            bits, bound, ways = [], 8 if mode == 1 else 32, 1 if mode == 3 else 2
            put = lambda v, n: bits.extend((v >> (n - 1 - k)) & 1 for k in range(n))
            sizes = [[int(dice.integers(0, 5)) for _ in range(32)] for _ in range(ways)]
            for b in range(32):
                for c in range(ways if b < bound else 1):
                    put(sizes[c][b], 4)
                if ways == 2 and b >= bound:
                    sizes[1][b] = sizes[0][b]
            for b in range(32):
                for c in range(ways):
                    if sizes[c][b]:
                        put(int(dice.integers(12, 40)), 6)
            for _ in range(12):
                for b in range(32):
                    for c in range(ways if b < bound else 1):
                        if sizes[c][b]:
                            n = sizes[c][b] + 1
                            put(int(dice.integers(0, 2 ** n - 1)), n)
            body = np.packbits(np.array(bits, "u1")).tobytes()
            assert len(body) + 4 <= size
            rows.append(bytes([255, 0xFF, kilo << 4, mode << 6 | (1 << 4 if mode == 1 else 0)]) + body + bytes(size - 4 - len(body)))
        open(name, "wb").write(b"".join(rows))
        opened(name, name, 2)
    for code in [1, 2, 3]:
        body = bytes([128]) + dice.integers(0, 256, 9000, dtype="u1").tobytes()
        name = f"creative{code}.voc"
        open(name, "wb").write(b"Creative Voice File\x1a" + struct.pack("<HHH", 26, 0x10A, 0x1129) + b"\1" + struct.pack("<I", len(body) + 2)[:3] + bytes([131, code]) + body + b"\0")
        if make(name, name + ".wav"):
            (a, _), (b, _) = heard(name + ".wav"), heard(name)
            # ffmpeg is half as loud, so it hits the ceiling later.
            same = int(np.argmax(np.abs(a[:, 0]) > 0.99))
            check(f"{name} opens", a.shape == b.shape and same > 20 and np.abs(a[:same] - b[:same] * 2).max() == 0, f"the same for {same} samples")

    # Codes that are only opened. Without loss means every sample; the others may differ by how a decoder rounds.
    for src, to, how in [("st.wav", "a.wv", []), ("deep24.wav", "b.wv", ["-h"]), ("six.wav", "c.wv", ["-hh"]), ("one.wav", "d.wv", ["-f", "-x"]), ("st.wav", "hybrid.wv", ["-b256"]), ("deep32.wav", "e.wv", [])]:
        subprocess.run(["wavpack", "-q", "-y", *how, src, "-o", to], check=True, capture_output=True)
        opened(to, to if "hybrid" in to else src, 0)
    for src, to, how in [("st.wav", "f32.wv", ["-c:a", "wavpack", "-sample_fmt", "fltp"]), ("st.wav", "flac.oga", ["-c:a", "flac"]), ("deep24.wav", "deep.oga", ["-c:a", "flac"])]:
        opened(made(src, to, *how), src, 1.01 if "f32" in to else 0)
    # Nothing in the package archive writes Monkey's Audio, so this is a small file made with its own tools: 0.1 seconds of 500 Hz.
    ape = "eNoBpAJb/U1BQyCWD6I1NAAAABgAAAAEAAAALAAAACgCAAAAAAAAAAAAAHEJNqXn9cH00+kXB5ex9RHQBwAAACABACADAAABAAAAEAABAEAfAAB8AAAAUklGRmQGAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YUAGAAD2fzYkMiYAACfxf943XaWssWv9gTGt/yAeZAqNDeTUI9qIUSzgizpLSLZrcElD9KXc0HQxzYIlFstgY0U58S5Ke0I0gdXPSVC2wmwHDZ9yHBANwV7UTu8jJ0SsnnZiq/xWpfmJoZDq/vjQI2XsxDj0QYaoL5sVurXcVh4GZMIi4bNAXzeRrMDvQnOhZHmiG+kDyUm+1l9bHXtk9arC3yIF6+5SwjHolXzznRtaCCysEjdLFZVKGiEa3nHUOnVQDagzfRJc96+YH5QJ1pBLrZjqGMWfCvn0ocIdhBurRAWhODE9vPYE9Zdr0+GsP0W+5FzJcLWZRr+ZrUnZB+lTOCD570wFG+vvH3sWMp0RDUqDxJO0lX1+dp4HAKZA1OGRXWuR4Xxbg6ab5TDJL10ceiTUrjK3xjv8xb8PXPsv0cuhHiwqp6pMLbzVgtgF3XwhYBiu9ZD/vKW1mEk7OU0hzkx8Zz0WDW70ikJQz6niLZBi2FEgDrFJn0MDPOLk0FsD0CGgvruzLp/tJBJdqUhFff3CizF6G40Vtix9RlYoLxHL15KMJXnUITAi2BGaQZQTCLXYfb9pxA+t/M3G5IzeKoc45tIqGqlg67UtS33ehYARx/bBPEuKDtJHX4zCTh0OB7cjjPRZLwSNslPeS0KYbLtdSHiJuJaNio5WROspPJ1YeWASVBuBuMaTJPXCn/qUucVeU/nFlvQbI9mZirLhiTQbXJ0NUQAAAADJNx5C"
    open("small.ape", "wb").write(zlib.decompress(base64.b64decode(ape)))
    opened("small.ape", "small.ape", 0)
    a = heard("opened-small.ape.wav")[0][:, 0] * 32768
    check("Monkey's Audio gives the samples that went in", len(a) == 800 and np.abs(a - np.round(9000 * np.sin(2 * np.pi * 500 * np.arange(800) / 8000))).max() == 0, f"{len(a)} samples")

    def close(path, reference, least, most=2):
        """Opens a file whose decoders round in their own ways: so many dB must the difference lie below the sound."""
        if not make(path, f"opened-{path}.wav"):
            return
        a, said = heard(f"opened-{path}.wav")
        b, other = reference if isinstance(reference, tuple) else heard(reference)
        quiet = near(a, b)[1]
        check(f"{path} opens", said == other and abs(len(a) - len(b)) <= most and quiet >= least, f"{len(a)} of {len(b)} samples, {quiet:.0f} dB")

    for src, to, how in [("low.wav", "n.spx", ["--narrowband"]), ("odd.wav", "w.spx", ["--wideband", "--quality", "4"]), ("wide.wav", "v.spx", ["--wideband", "--vbr"]), ("both.wav", "s.spx", ["--wideband", "--stereo"]), ("high.wav", "u.spx", ["--ultra-wideband"])]:
        for name, rate, ways in [("wide.wav", 16000, 1), ("both.wav", 16000, 2), ("high.wav", 32000, 1)]:
            os.path.exists(name) or tune(name, rate, ways)
        subprocess.run(["speexenc", *how, src, to], check=True, capture_output=True)
        subprocess.run(["speexdec", to, f"dec-{to}.wav"], check=True, capture_output=True)
        close(to, f"dec-{to}.wav", 40)
    for src, to, how in [("low.wav", "x.amr", 0), ("low.wav", "y.amr", 4), ("low.wav", "z.amr", 7), ("wide.wav", "x.awb", 0), ("wide.wav", "y.awb", 4), ("wide.wav", "z.awb", 8)]:
        thin = to.endswith("amr")
        x, _ = heard(src)
        x = np.round(x[:, 0] * 32768).astype("<i2")
        n = 160 if thin else 320
        lib = ctypes.CDLL("libopencore-amrnb.so.0" if thin else "libvo-amrwbenc.so.0")
        start, code = (lib.Encoder_Interface_init, lib.Encoder_Interface_Encode) if thin else (lib.E_IF_init, lib.E_IF_encode)
        start.restype = ctypes.c_void_p
        state = ctypes.c_void_p(start(0))
        into, body = ctypes.create_string_buffer(500), b"#!AMR\n" if thin else b"#!AMR-WB\n"
        for i in range(0, len(x) - n + 1, n):
            size = code(state, how, x[i:i + n].tobytes(), into, 0)
            body += into.raw[:size]
        open(to, "wb").write(body)
        # The reference decoder counts in whole numbers, ours doesn't.
        lib = ctypes.CDLL("libopencore-amrnb.so.0" if thin else "libopencore-amrwb.so.0")
        start, code = (lib.Decoder_Interface_init, lib.Decoder_Interface_Decode) if thin else (lib.D_IF_init, lib.D_IF_decode)
        start.restype = ctypes.c_void_p
        state, out, at = ctypes.c_void_p(start()), b"", 6 if thin else 9
        sizes = [12, 13, 15, 17, 19, 20, 26, 31, 5] if thin else [17, 23, 32, 36, 40, 46, 50, 58, 60, 5]
        while at < len(body):
            code(state, body[at:at + 64].ljust(64, b"\0"), into := ctypes.create_string_buffer(n * 2), 0)
            out += into.raw[:n * 2]
            at += 1 + sizes[body[at] >> 3 & 15]
        close(to, (np.frombuffer(out, "<i2").reshape(-1, 1) / 32768, (8000 if thin else 16000, 1)), 18)
    # What isn't stored is filled with noise, and nobody's noise is the same. So only what is loud counts here.
    for src, to, how in [("deep24.wav", "a.ac3", ["-b:a", "448k"]), ("six.wav", "b.ac3", ["-b:a", "640k"]), ("deep32.wav", "c.ac3", ["-b:a", "192k"]), ("deep24.wav", "a.eac3", ["-b:a", "640k"]), ("six.wav", "b.eac3", ["-b:a", "1500k"])]:
        if make(made(src, to, "-c:a", to[2:], *how), f"opened-{to}.wav"):
            (a, said), (b, other) = heard(f"opened-{to}.wav"), heard(to)
            x, y = [np.fft.rfft(v[:len(v) // 2048 * 2048].reshape(-1, 2048, v.shape[1]) * np.hanning(2048)[:, None], axis=1) for v in (a, b)]
            loud = np.abs(y) > np.abs(y).max() / 30
            quiet = 10 * np.log10((np.abs(y[loud]) ** 2).mean() / (np.abs(x[loud] - y[loud]) ** 2).mean()) if x.shape == y.shape else 0
            check(f"{to} opens", said == other and len(a) == len(b) and quiet > 40, f"{len(a)} of {len(b)} samples, {quiet:.0f} dB")
    for src, to, how in [("st.wav", "a.wma", ["-c:a", "wmav2", "-b:a", "192k"]), ("one.wav", "b.wma", ["-c:a", "wmav2", "-b:a", "48k"]), ("odd.wav", "c.wma", ["-c:a", "wmav1", "-b:a", "32k"]), ("st.wav", "d.wma", ["-c:a", "wmav1", "-b:a", "128k"])]:
        close(made(src, to, *how), to, 60, 6000)

    # One-bit sound, made here: every sample is a step up or down, and the mistake goes along to the next.
    def steps(x):
        a = b = 0.0
        out = np.zeros(len(x), "u1")
        for i, v in enumerate(x.tolist()):
            y = 1.0 if b >= 0 else -1.0
            out[i] = y > 0
            a += v - y
            b += a - y
        return out
    n = 4096 * 8 * 20
    t = np.arange(n) / 2822400
    waves = [0.35 * np.sin(2 * np.pi * f * t) + 0.1 * np.sin(2 * np.pi * 7 * f * t) for f in (440, 1000)]
    bits = [steps(w) for w in waves]
    low = [np.packbits(b, bitorder="little").tobytes() for b in bits]
    data = b"".join(b[i:i + 4096] for i in range(0, len(low[0]), 4096) for b in low)
    open("a.dsf", "wb").write(b"DSD " + struct.pack("<QQQ", 28, 92 + len(data), 0) + b"fmt " + struct.pack("<QIIIIIIQII", 52, 1, 0, 2, 2, 2822400, 1, n, 4096, 0) + b"data" + struct.pack("<Q", 12 + len(data)) + data)
    big = lambda name, d: name + struct.pack(">Q", len(d)) + d + bytes(len(d) & 1)
    about = b"SND " + big(b"FS  ", struct.pack(">I", 2822400)) + big(b"CHNL", b"\0\2SLFTSRGT") + big(b"CMPR", b"DSD \x0enot compressed\0")
    body = b"DSD " + big(b"FVER", b"\1\5\0\0") + big(b"PROP", about) + big(b"DSD ", np.stack([np.packbits(b) for b in bits], 1).tobytes())
    open("a.dff", "wb").write(big(b"FRM8", body))
    for name in ["a.dsf", "a.dff"]:
        if make(name, name + ".wav"):
            a, said = heard(name + ".wav")
            worst = 0
            for c, f in enumerate((440, 1000)):
                x, t = a[500:-500, c], 2 * np.pi * f * np.arange(len(a) - 1000) / said[0]
                parts = np.stack([np.sin(t), np.cos(t), np.sin(7 * t), np.cos(7 * t)], 1)
                much = np.linalg.lstsq(parts, x, rcond=None)[0]
                worst = max(worst, abs(np.hypot(*much[:2]) - 0.35) * 10, abs(np.hypot(*much[2:]) - 0.1) * 10, np.abs(x - parts @ much).max())
            check(f"{name} gives back the tones", said == (88200, 2) and worst < 0.004, f"{worst:.4f} off")

    # Songs: the same one in every tracker's format, and in ours it may differ from libopenmpt no more than two players do.
    here = {"__name__": "songs"}
    exec(compile(open(os.path.join(checks, "songs.py"), encoding="utf-8").read(), "songs.py", "exec"), here)

    def colours(x):
        """How loud every band is, in dB, 9 times a second."""
        edges = np.unique(np.geomspace(20, 10000, 50).astype(int))
        parts = [np.abs(np.fft.rfft(x[i:i + 22050].sum(1) * 32768, 32768)) ** 2 for i in range(0, len(x) - 22050, 4900)]
        return np.stack([10 * np.log10(np.add.reduceat(p[:16384], edges) + 1e6) for p in parts])
    for kind, write in here["KINDS"].items():
        name = f"song.{kind}"
        open(name, "wb").write(write(16) if kind == "mid" else write())
        if kind == "mid" or not make(name, f"{kind}.wav"):
            continue
        subprocess.run(["openmpt123", "-q", "--force", "--render", "--no-float", "--samplerate", "44100", "--filter", "4", "--dither", "0", "--gain", "-6", "--output-type", "wav", name], check=True, capture_output=True)
        a, b = heard(f"{kind}.wav")[0], heard(f"{name}.wav")[0]
        n = min(len(a), len(b))
        x, y = colours(a[:n]), colours(b[:n])
        off = np.median(np.abs((x - x.mean(1, keepdims=True)) - (y - y.mean(1, keepdims=True))).mean(1))
        check(f"{name} is played", abs(len(a) - len(b)) < 0.2 * 44100 and off < 1.6, f"{len(a) / 44100:.1f} of {len(b) / 44100:.1f} seconds, {off:.1f} dB off")

    # MIDI has no sounds in it, so only the notes and when they come are compared.
    if make("song.mid", "mid.wav"):
        subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.5", "-r", "44100", "-F", "fluid.wav", "/usr/share/sounds/sf2/TimGM6mb.sf2", "song.mid"], check=True, capture_output=True)
        a, b = heard("mid.wav")[0].mean(1), heard("fluid.wav")[0].mean(1)

        def halves(x):
            """How strong each of the twelve notes is, four times a second."""
            f = np.fft.rfftfreq(16384, 1 / 44100)
            key, ok = np.round(12 * np.log2(np.maximum(f, 1) / 440)).astype(int), (f > 60) & (f < 2000)
            return np.array([np.bincount(key[ok] % 12, (np.abs(np.fft.rfft(x[i:i + 16384] * np.hanning(16384))) ** 2)[ok], 12) ** 0.5 for i in range(0, 7 * 44100, 11025)])
        x, y = halves(a), halves(b)
        same = np.median((x * y).sum(1) / np.sqrt((x ** 2).sum(1) * (y ** 2).sum(1)))
        rise = lambda z: np.diff(np.sqrt((z[:7 * 44100].reshape(-1, 441) ** 2).mean(1))).clip(0)
        p, q = rise(a), rise(b)
        late = max(range(-30, 31), key=lambda s: np.dot(p[max(0, s):len(p) + min(0, s)], q[max(0, -s):len(q) - max(0, s)]))
        check("song.mid is played", same > 0.85 and abs(late) <= 2, f"{same:.2f} the same notes as FluidSynth, {late * 10} ms apart")

    # Ringtones: the notes come back out of the sound.
    tone = "Entertainer:d=8,o=5,b=140:d,d#,e,4c6,e,4c6,e,2c.6,c6,d6,d#6,e6,c6,d6,4e6,b,4d6,2c6"
    open("a.rtttl", "w").write(tone)
    if make("a.rtttl", "ring.wav") and make("ring.wav", "back.rtttl"):
        def notes(text):
            """Each note as its key and its length in seconds."""
            _, set_, all_ = text.strip().split(":")
            base = dict(p.split("=") for p in set_.split(","))
            out = []
            for one in all_.split(","):
                long, key, dot, high = re.match(r"(\d*)([a-hp]#?)(\.?)(\d?)", one.replace(".", "") + "").groups()
                out.append((key, high or base["o"], round(240 / int(base["b"]) / int(long or base["d"]) * (1.5 if "." in one else 1), 1)))
            return out
        back = open("back.rtttl").read()
        check("a melody is heard back", notes(back) == notes(tone), back.strip()[:90])
        # And in somebody else's sound: a plain flute-like tone.
        parts, t = [], np.arange(int(44100 * 0.25)) / 44100
        for key in [0, 4, 7, 12]:
            parts.append(np.sin(2 * np.pi * 523.25 * 2 ** (key / 12) * t) * np.minimum(1, np.minimum(t, 0.25 - t) * 60) * 9000)
        w = wave.open("flute.wav", "wb")
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(44100)
        w.writeframes(np.concatenate(parts).astype("<i2").tobytes())
        w.close()
        if make("flute.wav", "flute.rtttl"):
            got = [n[:2] for n in notes(open("flute.rtttl").read())]
            check("a flute becomes a ringtone", got == [("c", "5"), ("e", "5"), ("g", "5"), ("c", "6")], str(got))
