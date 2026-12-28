"""Sound of laboratories, consoles and early computers, against SoX and ffmpeg. Run by verify.py, which has the helpers."""
if module("numpy") and shutil.which("sox"):
    import numpy as np

    def rare_tune(name, rate, ways, sec=2.0):
        t = np.arange(int(rate * sec)) / rate
        rows = [0.4 * np.sin(2 * np.pi * 300 * (c + 1) * t * (1 + 0.2 * t)) + 0.1 * np.sin(2 * np.pi * 2100 * t) * np.sin(9 * t) for c in range(ways)]
        w = wave.open(name, "wb")
        w.setnchannels(ways), w.setsampwidth(2), w.setframerate(rate)
        w.writeframes((np.stack(rows, 1) * 32767).astype("<i2").tobytes())
        w.close()

    def ears(path, *how):
        said = json.loads(subprocess.run(["ffprobe", "-v", "error", *how, "-select_streams", "a", "-show_entries", "stream=sample_rate,channels", "-of", "json", path], capture_output=True, text=True).stdout)["streams"][0]
        return np.frombuffer(ffmpeg(*how, "-i", path, "-f", "s16le", "-"), "<i2").reshape(-1, said["channels"]).astype(int), int(said["sample_rate"])

    def listen(path, reference, most=0, loose=0, how=()):
        """Opens a file here, and compares it with how somebody else hears it."""
        if make(path, f"rare-{path}.wav"):
            (a, pace), (b, other) = ears(f"rare-{path}.wav"), ears(reference, *how)
            n = min(len(a), len(b))
            same = a.shape[1] == b.shape[1] and pace == other and abs(len(a) - len(b)) <= loose and n > 0
            off = int(np.abs(a[:n] - b[:n]).max()) if same else -1
            check(f"{path} opens", same and off <= most, f"{len(a)} of {len(b)} samples, at most {off} of 65536 off")

    rare_tune("two.wav", 32000, 2), rare_tune("mono.wav", 22050, 1), rare_tune("voice.wav", 16000, 1), rare_tune("block.wav", 48000, 1)
    for path, *how in [
        ["a.sph"], ["law.sph", "-e", "mu-law"], ["big.sph", "-B"], ["a.sf"], ["float.sf", "-e", "float", "-b", "32"], ["big.sf", "-B"], ["a.avr"], ["byte.avr", "-b", "8"],
        ["a.paf", "-t", "paf"], ["low.paf", "-t", "fap"], ["byte.paf", "-t", "paf", "-b", "8"], ["a.pvf", "-t", "pvf"], ["long.pvf", "-t", "pvf", "-b", "32"], ["a.sox"], ["big.sox", "-B"],
    ]:
        r = subprocess.run(["sox", "-D", "two.wav", *how, path], capture_output=True, text=True)
        if r.returncode:
            skip(f"{path} by SoX", r.stderr.strip()[-90:])
            continue
        kind = [] if how[:1] != ["-t"] else how[:2]
        subprocess.run(["sox", "-D", *kind, path, "-b", "16", f"{path}.sox.wav"], check=True)
        listen(path, f"{path}.sox.wav", 1)
    subprocess.run(["sox", "-D", "mono.wav", "a.hcom"], check=True, capture_output=True)
    subprocess.run(["sox", "-D", "a.hcom", "-b", "16", "hcom.wav"], check=True, capture_output=True)
    listen("a.hcom", "hcom.wav", 0)

    for path, src, *how in [
        ["a.adx", "two.wav"], ["mono.adx", "mono.wav"], ["a.ast", "two.wav"], ["a.aud", "mono.wav", "-f", "wsaud"], ["two.aud", "two.wav", "-f", "wsaud"],
        ["a.g722", "voice.wav"], ["a.dfpwm", "block.wav"], ["ff.sf", "two.wav", "-f", "ircam"], ["ff.sox", "two.wav"],
    ]:
        ffmpeg("-y", "-i", src, *how, path)
        listen(path, path, 0, 64 if path.endswith("adx") else 0, ["-f", "wsaud"] if path.endswith(".aud") else [])

    # Nobody here writes the next kinds, so they are packed here, and ffmpeg says how they should sound.
    def nibbles(v):
        return bytes((a & 15) << 4 | (b & 15) for a, b in zip(v[::2], v[1::2]))

    past = []

    def squeeze(x, pairs, each, shifts, rebuild):
        """The best of all ways to pack each piece. `rebuild` is what a player makes of a step."""
        out, s1, s2 = [], 0, 0
        past[:] = [(0, 0)]
        for at in range(0, len(x) - each + 1, each):
            best = None
            for k, pair in enumerate(pairs):
                for shift in shifts:
                    p1, p2, off, codes = s1, s2, 0, []
                    for want in x[at:at + each]:
                        guess = rebuild(0, shift, pair, p1, p2)
                        c = max(-8, min(7, round((int(want) - guess) / max(rebuild(1, shift, (0, 0), 0, 0), 1))))
                        v = max(-32768, min(32767, rebuild(c, shift, pair, p1, p2)))
                        off += (v - int(want)) ** 2
                        p1, p2 = v, p1
                        codes.append(c)
                        if best and off >= best[0]:
                            break
                    else:
                        best = (off, k, shift, codes, p1, p2)
            _, k, shift, codes, s1, s2 = best
            out.append((k, shift, codes))
            past.append((s1, s2))
        return out

    voice = np.frombuffer(wave.open("mono.wav").readframes(9999999), "<i2")[:28 * 200]
    sony = [(0, 0), (60, 0), (115, -52), (98, -55), (122, -60)]
    packed = squeeze(voice, sony, 28, [4, 5, 6, 7, 8], lambda c, s, p, a, b: (c << 12 >> s) + int((p[0] * a + p[1] * b) / 64))
    body = b"".join(bytes([k << 4 | s, 0]) + bytes((b & 15) << 4 | (a & 15) for a, b in zip(c[::2], c[1::2])) for k, s, c in packed)
    open("a.vag", "wb").write(b"VAGp" + struct.pack(">IIIIIII", 32, 0, len(body), 22050, 0, 0, 0) + b"tune".ljust(16, b"\0") + body)
    listen("a.vag", "a.vag")

    # ffmpeg leaves out the half that a console adds before it rounds, so these forget such small steps soon.
    keys = [(0, 0), (1500, 0), (3000, -1400), (2600, -1100), (2200, -700), (1800, -400), (1024, 0), (2800, -1300)]
    dsp = squeeze(voice[:14 * 400], keys, 14, [2, 4, 5, 6, 7, 8], lambda c, s, p, a, b: ((c << s << 11) + 1024 + p[0] * a + p[1] * b) >> 11)
    one = b"".join(bytes([k << 4 | s]) + nibbles(c) for k, s, c in dsp)
    flat = [v for p in keys for v in p]
    # Two channels in three blocks, the last one shorter.
    size, each, count = 1024, 1792, 14 * 400
    blocks = [one[i:i + size] for i in range(0, len(one), size)]
    last, wide = len(blocks[-1]), (len(blocks[-1]) + 31) // 32 * 32
    data = b"".join(b.ljust(wide if b is blocks[-1] else size, b"\0") * 2 for b in blocks)
    # What the two samples before each block were, for each channel.
    before = lambda e, tag: tag + struct.pack(e + "I", 8 + len(blocks) * 8) + b"".join(struct.pack(e + "hh", *past[i * size // 8]) * 2 for i in range(len(blocks)))
    left = count - each * (len(blocks) - 1)
    numbers = (len(blocks), size, each, last, left, wide)
    sound = struct.pack(">16h", *flat)
    h1 = struct.pack(">BBBBHHIIIIIIIIIII", 2, 0, 2, 0, 22050, 0, 0, count, 0, *numbers, 0, 0)
    base = 24
    at3 = base + len(h1) + 12
    info = [at3 + 4 + 16 + i * (8 + 48) for i in range(2)]
    h3 = bytes([2, 0, 0, 0]) + b"".join(struct.pack(">II", 0x01000000, p) for p in info) + b"".join(struct.pack(">II", 0x01000000, p + 8) + sound + bytes(16) for p in info)
    head = struct.pack(">IIIIII", 0x01000000, base, 0x01000000, base + len(h1), 0x01000000, at3) + h1 + bytes(12) + h3
    head = head.ljust((len(head) + 8 + 31) // 32 * 32 - 8, b"\0")
    seek = before(">", b"ADPC")
    start = 64 + 8 + len(head) + len(seek) + 32
    head = head[:base + 16] + struct.pack(">I", start) + head[base + 20:]
    whole = b"HEAD" + struct.pack(">I", len(head) + 8) + head + seek + b"DATA" + struct.pack(">II", len(data) + 32, 24) + bytes(20) + data
    open("a.brstm", "wb").write((b"RSTM" + struct.pack(">HBBIHHIIIIII", 0xFEFF, 1, 0, 64 + len(whole), 64, 2, 64, len(head) + 8, 64 + len(head) + 8, len(seek), 64 + len(head) + 8 + len(seek), len(data) + 32)).ljust(64, b"\0") + whole)
    listen("a.brstm", "a.brstm", 12)
    for name, sign, e in [("a.bcstm", b"CSTM", "<"), ("a.bfstm", b"FSTM", ">")]:
        ref = lambda kind, off: struct.pack(e + "HHI", kind, 0, off)
        stream = struct.pack(e + "BBBBIIIIIIIIIII", 2, 0, 2, 0, 22050, 0, count, *numbers, 0, 0) + ref(0x1F00, 24)
        table = struct.pack(e + "I", 2) + ref(0x4102, 20) + ref(0x4102, 28) + ref(0x0300, 16) + ref(0x0300, 8 + 46) + struct.pack(e + "16h", *flat) + bytes(14) + struct.pack(e + "16h", *flat) + bytes(14)
        body = ref(0x4100, 24) + ref(0, 0xFFFFFFFF) + ref(0x0101, 24 + len(stream)) + stream + table
        body = body.ljust((len(body) + 8 + 31) // 32 * 32 - 8, b"\0")
        seek = before(e, b"SEEK")
        d1, d2 = 64, 64 + len(body) + 8 + len(seek)
        whole = b"INFO" + struct.pack(e + "I", len(body) + 8) + body + seek + b"DATA" + struct.pack(e + "I", len(data) + 32) + bytes(24) + data
        top = sign + struct.pack(e + "HHIIHH", 0xFEFF, 64, 0x02000000, 64 + len(whole), 2, 0) + struct.pack(e + "HHII", 0x4000, 0, d1, len(body) + 8) + struct.pack(e + "HHII", 0x4002, 0, d2, len(data) + 32)
        open(name, "wb").write(top.ljust(64, b"\0") + whole)
        listen(name, name, 12)

    # --- Ours, opened by others ---
    if make("two.wav", "ours.sph"):
        subprocess.run(["sox", "-D", "ours.sph", "-b", "16", "back.wav"], check=True)
        check("wav -> sph, as SoX reads it", ears("back.wav")[0].tolist() == ears("two.wav")[0].tolist())
        check("wav -> sph, as ffmpeg reads it", ears("ours.sph")[0].tolist() == ears("two.wav")[0].tolist())
