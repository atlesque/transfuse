"""Subtitles, against ffmpeg, pycaption and pysubs2. Run by verify.py, which has the helpers."""
srt = "1\n00:00:01,000 --> 00:00:02,400\nHello <i>you</i>\nand me\n\n2\n00:00:03,000 --> 00:00:04,000\nCafé, 5 > 3 & more\n\n3\n01:00:05,500 --> 01:00:06,000\nLate <b>bold</b>\n"
open("s.srt", "w", encoding="utf-8").write(srt)
plain = lambda t: re.sub(r"\s+", " ", re.sub(r"<[^>]*>|\{[^}]*\}", "", t).replace("&amp;", "&").replace("&gt;", ">").replace("&lt;", "<")).strip()


def cues_of(path):
    """Start in thousandths and bare words of an SRT."""
    out = []
    for part in re.split(r"\n\n+(?=\d+\n)", open(path, encoding="utf-8").read().strip()):
        lines = part.split("\n")
        h, m, s = lines[1].split(" --> ")[0].replace(",", ".").split(":")
        words = plain("\n".join(lines[2:]))
        if words:
            out.append((round((int(h) * 3600 + int(m) * 60 + float(s)) * 1000), words))
    return out


def near(a, b, step):
    return len(a) == len(b) and all(abs(x[0] - y[0]) <= step and x[1] == y[1] for x, y in zip(a, b))


truth = cues_of("s.srt")
# How exactly each kind can say when.
kinds = {"vtt": 0, "ass": 10, "ssa": 10, "sub": 45, "mpl": 100, "lrc": 10, "sbv": 0, "smi": 1, "ttml": 1, "scc": 150}
for ext, step in kinds.items():
    if make("s.srt", f"s.{ext}") and make(f"s.{ext}", f"s-{ext}.srt"):
        got = cues_of(f"s-{ext}.srt")
        check(f"srt -> {ext} -> srt", near(got, truth, step), "" if near(got, truth, step) else repr(got))
    # ffmpeg doesn't know SBV, reads no TTML, and doesn't time every code of SCC.
    if ext in ("sbv", "ttml", "scc"):
        continue
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"s.{ext}", f"ff-{ext}.srt"], capture_output=True, text=True)
    if not os.path.exists(f"ff-{ext}.srt"):
        check(f"ffmpeg reads our {ext}", False, r.stderr[-300:])
        continue
    got = cues_of(f"ff-{ext}.srt")
    check(f"ffmpeg reads our {ext}", near(got, truth, step), "" if near(got, truth, step) else repr(got))
# Both of these are called .sub, and are told apart by what is inside.
for name in ["subviewer", "mpsub"]:
    shutil.copy("s.srt", f"{name}.srt")
    if make(f"{name}.srt", name) and make(f"{name}.sub", f"{name}-back.srt"):
        got = cues_of(f"{name}-back.srt")
        check(f"srt -> {name} -> srt", near(got, truth, 10), "" if near(got, truth, 10) else repr(got))
        # ffmpeg only reads whole seconds of MPsub, which allows any number.
        if name == "mpsub":
            open("whole.srt", "w").write("1\n00:00:01,000 --> 00:00:03,000\nOne\n\n2\n00:00:07,000 --> 00:00:09,000\nTwo\n")
            if not make("whole.srt", "mpsub"):
                continue
            os.replace("whole.sub", "mpsub.sub")
        ffmpeg("-i", f"{name}.sub", f"ff-{name}.srt")
        got = cues_of(f"ff-{name}.srt")
        check(f"ffmpeg reads our {name}", near(got, cues_of("whole.srt") if name == "mpsub" else truth, 10), repr(got))
for ext in ["vtt", "ass", "ttml", "lrc"]:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "s.srt", f"theirs.{ext}"], check=True)
    if make(f"theirs.{ext}", f"theirs-{ext}.srt"):
        got = cues_of(f"theirs-{ext}.srt")
        want = truth
        if ext == "lrc":  # A line of a song has no line ends, so ffmpeg writes two at the same time.
            got = [(a, b.replace(" / ", " ")) for a, b in got]
        check(f"{ext} by ffmpeg -> srt", near(got, want, 10), "" if near(got, want, 10) else repr(got))
if module("pycaption"):
    import pycaption, warnings
    warnings.simplefilter("ignore")
    small = "1\n00:00:01,000 --> 00:00:02,400\nHello you\n\n2\n00:00:05,000 --> 00:00:07,000\nTwo\nlines\n"
    open("p.srt", "w").write(small)
    both = pycaption.SRTReader().read(small)
    for ext, reader, writer, step in [("scc", pycaption.SCCReader, pycaption.SCCWriter, 150), ("smi", pycaption.SAMIReader, pycaption.SAMIWriter, 1), ("ttml", pycaption.DFXPReader, pycaption.DFXPWriter, 1)]:
        open(f"py.{ext}", "w").write(writer().write(both))
        if make(f"py.{ext}", f"py-{ext}.srt"):
            check(f"{ext} by pycaption -> srt", near(cues_of(f"py-{ext}.srt"), cues_of("p.srt"), step), repr(cues_of(f"py-{ext}.srt")))
        if make("p.srt", f"p.{ext}"):
            got = reader().read(open(f"p.{ext}").read())
            got = [(round(c.start / 1000), plain(c.get_text())) for c in got.get_captions(got.get_languages()[0])]
            check(f"pycaption reads our {ext}", near(got, cues_of("p.srt"), step), repr(got))
if module("pysubs2"):
    import pysubs2
    theirs = pysubs2.load("s.srt")
    theirs.save("theirs.sub", fps=25)
    if make("theirs.sub", "theirs-sub.srt"):
        check("sub by pysubs2 -> srt", near(cues_of("theirs-sub.srt"), truth, 45), repr(cues_of("theirs-sub.srt"))[:200])
    for ext in ["ass", "ssa", "sub"]:
        got = [(e.start, plain(e.plaintext)) for e in pysubs2.load(f"s.{ext}")]
        check(f"pysubs2 reads our {ext}", near(got, truth, 45), "" if near(got, truth, 45) else repr(got))
if make("s.srt", "s.txt"):
    check("srt -> txt", "Hello you" in open("s.txt").read() and "-->" not in open("s.txt").read())
