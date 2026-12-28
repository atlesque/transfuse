#!/usr/bin/env python3
"""Runs the built `transfuse` program and judges its output with other people's decoders.

Needs ffmpeg and tiffcp (from libtiff). Usage: scripts/verify.py build/transfuse
"""
import csv, importlib.util, json, math, os, struct, re, shutil, subprocess, sys, tempfile, tomllib, wave, zipfile
import xml.dom.minidom

tool = os.path.abspath(sys.argv[1])
checks = os.path.join(os.path.dirname(os.path.abspath(__file__)), "checks")
work = tempfile.mkdtemp(prefix="transfuse-")
os.chdir(work)
failures = 0


def check(name, ok, detail=""):
    global failures
    failures += not ok
    print(("ok    " if ok else "FAIL  ") + name + (f"  {detail}" if detail else ""))


def run(*args):
    return subprocess.run([tool, *args], capture_output=True, text=True, encoding="utf-8")


def skip(name, why):
    print(f"skip    {name}  {why}")


def module(name):
    """Whether this library of somebody else is here to judge with."""
    if importlib.util.find_spec(name):
        return True
    skip(f"checks with {name}", "it isn't installed")
    return False


def office(name, src, to):
    """Lets LibreOffice turn a file into another kind, where it is installed."""
    if not shutil.which("soffice"):
        skip(f"{name} with LibreOffice", "it isn't installed")
        return False
    if to == "csv":
        to = "csv:Text - txt - csv (StarCalc):44,34,76"
    extra = ["--infilter=CSV:44,34,76,1,3/5"] if src.endswith(".csv") else []
    r = subprocess.run(["soffice", f"-env:UserInstallation=file://{work}/.office", "--headless", *extra, "--convert-to", to, src], capture_output=True, text=True)
    made = f"{os.path.splitext(src)[0]}.{to.split(':')[0]}"
    if not os.path.exists(made):
        check(f"{name} with LibreOffice", False, r.stderr.strip()[-300:])
        return False
    return True


def make(src, to):
    r = run(src, to)
    if r.returncode:
        check(f"{src} -> {to}", False, r.stderr.strip())
    return r.returncode == 0


def ffmpeg(*args):
    return subprocess.run(["ffmpeg", "-v", "error", *args], capture_output=True, check=True).stdout


def pixels(path):
    return ffmpeg("-i", path, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-")


def psnr(a, b):
    if len(a) != len(b):
        return 0.0
    error = sum((x - y) ** 2 for x, y in zip(a, b)) / len(a)
    return 99.0 if error == 0 else 10 * math.log10(255 ** 2 / error)


# A smooth picture with hard edges, made by ffmpeg.
ffmpeg("-f", "lavfi", "-i", "gradients=s=320x200:c0=red:c1=gold:c2=navy:n=3:seed=4:d=1,drawbox=60:50:90:70:white:fill",
       "-frames:v", "1", "-pix_fmt", "rgb24", "photo.png")
original = pixels("photo.png")
for to, least in [("webp", 99), ("bmp", 99), ("qoi", 99), ("ppm", 99), ("tiff", 99), ("tga", 99), ("jpg", 32), ("gif", 28)]:
    if make("photo.png", f"out.{to}"):
        score = psnr(original, pixels(f"out.{to}"))
        check(f"png -> {to}", score >= least, f"{score:.1f} dB")
for source in ["webp", "bmp", "qoi", "ppm", "tiff", "tga"]:
    if make(f"out.{source}", f"from-{source}.png"):
        check(f"{source} -> png", pixels(f"from-{source}.png") == original, "same pixels")
for source, least in [("jpg", 32), ("gif", 28)]:
    if make(f"out.{source}", f"from-{source}.png"):
        score = psnr(original, pixels(f"from-{source}.png"))
        check(f"{source} -> png", score >= least, f"{score:.1f} dB")
# TIFF comes in many shapes. Other programs make them; the pixels must survive.
def tiffcp(name, *args):
    subprocess.run(["tiffcp", *args, name], check=True, capture_output=True)


def same(name, want, least=99, note=""):
    if make(name, name + ".png"):
        score = psnr(want, pixels(name + ".png"))
        check(f"{name} -> png", score >= least, note or f"{score:.1f} dB")


for packing in ["raw", "packbits", "lzw", "deflate"]:
    ffmpeg("-i", "photo.png", "-compression_algo", packing, f"{packing}.tif")
    same(f"{packing}.tif", original)
for name, args in {
    "steps.tif": ["-c", "lzw:2"], "tiles.tif": ["-t", "-w", "64", "-l", "48", "-c", "zip:2"], "planes.tif": ["-p", "separate", "-c", "lzw"],
    "big-end.tif": ["-B", "-c", "zip"], "rows.tif": ["-r", "7", "-c", "packbits"],
}.items():
    tiffcp(name, *args, "raw.tif")
    same(name, original)
tiffcp("jpeg.tif", "-c", "jpeg:95", "-r", "16", "raw.tif")
same("jpeg.tif", original, 30)
for name, kind in {"deep.tif": "rgb48le", "gray.tif": "gray", "alpha.tif": "rgba"}.items():
    ffmpeg("-i", "photo.png", "-pix_fmt", kind, name)
    same(name, ffmpeg("-i", name, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"), 50)
# A fax page: noise in blocks of every width, which uses runs of every length.
rows = []
for y in range(400):
    line, x, dark = bytearray(), 0, False
    while x < 3000:
        length = (x * 7 + y // 3 * 131 + y % 3) % (3000 if y % 40 == 0 else 90 if y % 5 else 700)
        line += (b"\0" if dark else b"\xff") * length
        x, dark = x + max(length, 1), not dark
    rows.append(bytes(line[:3000]).ljust(3000, b"\xff"))
fax = b"".join(bytes(sum((rows[y][x + k] == 0) << (7 - k) for k in range(8)) for x in range(0, 3000, 8)) for y in range(400))
open("page.pbm", "wb").write(b"P4\n3000 400\n" + fax)
ffmpeg("-i", "page.pbm", "-pix_fmt", "monob", "-compression_algo", "raw", "page.tif")
tiffcp("fax.tif", "-c", "g4", "page.tif")
same("fax.tif", pixels("page.tif"), note="same dots")
# A phone photo that lies on its side, with a note saying so.
exif = b"\xff\xe1\x00\x22Exif\0\0MM\0*\0\0\0\x08\0\x01\x01\x12\0\x03\0\0\0\x01\0\x06\0\0\0\0\0\0"
flat = open("out.jpg", "rb").read()
open("phone.jpg", "wb").write(flat[:2] + exif + flat[2:])
if make("phone.jpg", "phone.png"):
    turned = ffmpeg("-noautorotate", "-i", "phone.jpg", "-vf", "transpose=clock", "-f", "rawvideo", "-pix_fmt", "rgb24", "-")
    check("jpg with a turn -> png", psnr(turned, pixels("phone.png")) > 30, f"{psnr(turned, pixels('phone.png')):.1f} dB")
# HEIC: ffmpeg makes the HEVC picture, and this wraps it the way phones do.
def box(name, *parts):
    body = b"".join(parts)
    return struct.pack(">I", len(body) + 8) + name + body


def heic(name, size, tiles, turn=0, across=1):
    """`tiles` are HEVC streams that make up one picture, `size` is what remains visible, `turn` counts quarter turns to the left."""
    nals = [[n.rstrip(b"\0") for n in t.split(b"\0\0\1")[1:]] for t in tiles]
    kind = lambda n: n[0] >> 1 & 63
    heads = [n for n in nals[0] if kind(n) in (32, 33, 34)]
    hvcc = box(b"hvcC", b"\1" + bytes(20) + b"\3", bytes([len(heads)]), *(bytes([kind(n)]) + struct.pack(">HH", 1, len(n)) + n for n in heads))
    datas = [b"".join(struct.pack(">I", len(n)) + n for n in t if kind(n) < 32) for t in nals]
    grid = len(tiles) > 1
    kinds = [b"hvc1"] * len(tiles) + [b"grid"] * grid
    if grid:
        datas.append(struct.pack(">4BHH", 0, 0, len(tiles) // across - 1, across - 1, *size))
    count, main = len(kinds), len(kinds)
    infe = [box(b"infe", struct.pack(">IHH", 2 << 24, i + 1, 0), k, b"\0") for i, k in enumerate(kinds)]
    turned = box(b"irot", bytes([turn]))
    ipma = b"".join(struct.pack(">H", i + 1) + (b"\1\2" if i + 1 == main and grid else b"\2\1\2" if i + 1 == main else b"\1\1") for i in range(count))
    links = [box(b"iref", bytes(4), box(b"dimg", struct.pack(">HH", main, len(tiles)), *(struct.pack(">H", i + 1) for i in range(len(tiles)))))] if grid else []

    def meta(start):
        rows, at = b"", start
        for i, d in enumerate(datas):
            rows += struct.pack(">HHHII", i + 1, 0, 1, at, len(d))
            at += len(d)
        return box(b"meta", bytes(4), box(b"pitm", bytes(4), struct.pack(">H", main)), box(b"iinf", bytes(4), struct.pack(">H", count), *infe),
                   box(b"iloc", bytes(4), b"\x44\0", struct.pack(">H", count), rows), *links,
                   box(b"iprp", box(b"ipco", hvcc, turned), box(b"ipma", bytes(4), struct.pack(">I", count), ipma)))

    top = box(b"ftyp", b"heic", bytes(4), b"mif1heic")
    open(name, "wb").write(top + meta(len(top) + len(meta(0)) + 8) + box(b"mdat", *datas))


def hevc(kind, options="qp=12", crop="null"):
    return ffmpeg("-i", "photo.png", "-vf", crop, "-pix_fmt", kind, "-c:v", "libx265", "-x265-params", "log-level=none:" + options, "-f", "hevc", "-")


for kind, options, least in [("yuv420p", "qp=12", 34), ("yuv420p10le", "qp=12:ctu=32:tskip=1", 34), ("yuv422p", "qp=12:rect=1:tu-intra-depth=4", 34),
                             ("yuv444p", "qp=8:scaling-list=default", 38), ("yuv444p12le", "lossless=1", 45)]:
    heic(f"{kind}.heic", (320, 200), [hevc(kind, options)])
    same(f"{kind}.heic", original, least)
heic("grid.heic", (320, 200), [hevc("yuv420p", crop=f"pad=320:208,crop=160:104:{x}:{y}") for y in (0, 104) for x in (0, 160)], across=2)
same("grid.heic", original, 34, "four tiles")
heic("turned.heic", (320, 200), [hevc("yuv420p")], turn=3)
if make("turned.heic", "turned.png"):
    want = ffmpeg("-i", "photo.png", "-vf", "transpose=clock", "-f", "rawvideo", "-pix_fmt", "rgb24", "-")
    check("heic with a turn -> png", psnr(want, pixels("turned.png")) > 34, f"{psnr(want, pixels('turned.png')):.1f} dB")
# Our own HEIC. ffmpeg judges a picture of one tile; larger ones are cut up, so there it judges each tile.
def pieces(path):
    """The pictures inside a HEIC, each as a plain HEVC stream."""
    d = open(path, "rb").read()
    at = d.index(b"hvcC") + 4 + 22
    heads = b""
    for _ in range(d[at]):
        n = struct.unpack(">H", d[at + 4:at + 6])[0]
        heads += b"\0\0\0\1" + d[at + 6:at + 6 + n]
        at += 5 + n
    at, out = d.index(b"mdat") + 4, []
    while at < len(d):
        n = struct.unpack(">I", d[at:at + 4])[0]
        out.append(heads + b"\0\0\0\1" + d[at + 4:at + 4 + n])
        at += 4 + n
    return out


def tile(stream):
    open("tile.hevc", "wb").write(stream)
    return ffmpeg("-f", "hevc", "-i", "tile.hevc", "-f", "rawvideo", "-pix_fmt", "yuvj420p", "-")


sizes = []
for word, least in [("small", 33), ("good", 36), ("best", 40)]:
    r = run("photo.png", f"{word}.heic", word)
    if r.returncode:
        check(f"png -> heic ({word})", False, r.stderr.strip())
        continue
    sizes.append(os.path.getsize(f"{word}.heic"))
    [stream] = pieces(f"{word}.heic")
    luma = tile(stream)
    want = ffmpeg("-i", "photo.png", "-vf", "pad=320:256,format=yuvj420p", "-f", "rawvideo", "-")
    score = psnr(want[:320 * 200], luma[:320 * 200])
    check(f"png -> heic ({word})", score >= least, f"{score:.1f} dB, {sizes[-1]} bytes")
check("heic grows with quality", sizes == sorted(set(sizes)) and len(sizes) == 3)
ffmpeg("-i", "photo.png", "-vf", "scale=1100:600", "-frames:v", "1", "wide.png")
if make("wide.png", "wide.heic"):
    check("a large heic", len(pieces("wide.heic")) == 6 and all(len(tile(t)) == 512 * 512 * 3 // 2 for t in pieces("wide.heic")), "six tiles")
    same("wide.heic", pixels("wide.png"), 33)
if make("photo.png", "photo.ico"):
    d = open("photo.ico", "rb").read()
    check("png -> ico", [d[6 + 16 * i] for i in range(d[4])] == [16, 32, 48, 0] and pixels("photo.ico") != b"", "16, 32, 48 and 256 pixels")
    check("ico -> png", make("photo.ico", "icon.png"))
if make("out.jpg", "page.pdf"):
    d = open("page.pdf", "rb").read()
    at = int(re.search(rb"startxref\n(\d+)", d)[1])
    offsets = [int(x) for x in re.findall(rb"(\d{10}) 00000 n", d)]
    check("jpg -> pdf", flat in d and d[at:at + 4] == b"xref" and all(d[o:].startswith(b"%d 0 obj" % (i + 1)) for i, o in enumerate(offsets)), "the same JPEG inside")
open("mark.svg", "w").write("<svg xmlns='http://www.w3.org/2000/svg' width='40' height='20'><rect width='20' height='20' fill='#ff0000'/><rect x='20' width='20' height='20' fill='#0000ff'/></svg>")
if make("mark.svg", "mark.png"):
    p = pixels("mark.png")
    left, right = p[(10 * 40 + 5) * 3:][:3], p[(10 * 40 + 35) * 3:][:3]
    check("svg -> png", len(p) == 2400 and left == b"\xff\0\0" and right == b"\0\0\xff")

with wave.open("tone.wav", "wb") as w:
    w.setnchannels(2), w.setsampwidth(2), w.setframerate(44100)
    w.writeframes(b"".join(struct.pack("<hh", int(12000 * math.sin(i / 20)), int(9000 * math.sin(i / 31))) for i in range(44100)))
sound = lambda path: ffmpeg("-i", path, "-f", "s16le", "-")
if make("tone.wav", "tone.flac"):
    check("wav -> flac", sound("tone.flac") == sound("tone.wav"), "same samples")
if make("tone.flac", "again.wav"):
    check("flac -> wav", sound("again.wav") == sound("tone.wav"), "same samples")

def furthest(a, b):
    x, y = memoryview(a).cast("h"), memoryview(b).cast("h")
    return max(abs(p - q) for p, q in zip(x, y)) if len(x) == len(y) else 1 << 16


for name, args in {"cbr": ["-b:a", "128k"], "vbr": ["-q:a", "2"], "joint": ["-b:a", "64k", "-joint_stereo", "1"], "mono": ["-ac", "1", "-b:a", "48k"], "low": ["-ar", "22050", "-b:a", "40k"], "phone": ["-ar", "8000", "-ac", "1", "-b:a", "16k"]}.items():
    ffmpeg("-i", "tone.wav", *args, f"{name}.mp3")
    if make(f"{name}.mp3", f"{name}.wav"):
        off = furthest(sound(f"{name}.wav"), sound(f"{name}.mp3"))
        check(f"mp3 ({name}) -> wav", off <= 1, f"at most {off} of 32768 off")

def closeness(a, b):
    """How far the noise lies below the sound, in dB."""
    x, y = memoryview(a).cast("h"), memoryview(b).cast("h")
    if len(x) != len(y):
        return 0.0
    return 10 * math.log10(sum(p * p for p in x) / max(sum((p - q) ** 2 for p, q in zip(x, y)), 1))


for word, speed in [("small", 128), ("good", 192), ("best", 320)]:
    r = run("tone.wav", f"our-{word}.mp3", word)
    if r.returncode:
        check(f"wav -> mp3 ({word})", False, r.stderr.strip())
        continue
    near = closeness(sound("tone.wav"), sound(f"our-{word}.mp3"))
    kbps = os.path.getsize(f"our-{word}.mp3") * 8 / 1000
    check(f"wav -> mp3 ({word})", near > 30 and speed <= kbps < speed * 1.12, f"noise {near:.0f} dB down, same length, {kbps:.0f} kbit/s")
# M4A, OGG and Opus, from other programs and our own.
def untailed(theirs, size, step):
    """Older versions of ffmpeg leave the padding at the end of AAC, less than two blocks. Returns the sound without it, and how much there was."""
    tail = (len(theirs) - size) // step
    return (theirs[:size], tail) if 0 < tail < 2048 else (theirs, 0)


for name, ext, args in [("aac", "m4a", ["-c:a", "aac", "-aac_pns", "0", "-b:a", "128k"]), ("aac-mono", "m4a", ["-ac", "1", "-c:a", "aac", "-aac_pns", "0", "-b:a", "64k"]), ("aac-low", "m4a", ["-ar", "22050", "-c:a", "aac", "-aac_pns", "0", "-b:a", "48k"]), ("alac", "m4a", ["-c:a", "alac"]), ("alac-24", "m4a", ["-c:a", "alac", "-sample_fmt", "s32p"]), ("vorbis", "ogg", ["-c:a", "vorbis", "-strict", "-2"]), ("vorbis-low", "ogg", ["-ar", "22050", "-c:a", "vorbis", "-strict", "-2"])]:
    ffmpeg("-i", "tone.wav", *args, f"in-{name}.{ext}")
    if make(f"in-{name}.{ext}", f"in-{name}.wav"):
        # ffmpeg's faster Vorbis code strays from the standard on some processors.
        ours, step = sound(f"in-{name}.wav"), 2 if name == "aac-mono" else 4
        theirs, tail = untailed(ffmpeg("-cpuflags", "0", "-i", f"in-{name}.{ext}", "-f", "s16le", "-"), len(ours), step)
        off = furthest(ours, theirs)
        # Our side has to be exactly one second, whatever ffmpeg makes of it.
        right = ext == "ogg" or len(ours) == (22050 if name == "aac-low" else 44100) * step
        check(f"{ext} ({name}) -> wav", right and off <= (0 if name == "alac" else 2), f"at most {off} of 32768 off, {len(ours) // step} samples" + (f", ffmpeg {tail} more" if tail else ""))
for ext in ("m4a", "ogg", "opus"):
    for word in ("small", "good", "best"):
        r = run("tone.wav", f"our-{word}.{ext}", word)
        if r.returncode:
            check(f"wav -> {ext} ({word})", False, r.stderr.strip())
            continue
        whole = ffmpeg("-i", "tone.wav", "-ar", "48000", "-f", "s16le", "-") if ext == "opus" else sound("tone.wav")
        heard, tail = untailed(sound(f"our-{word}.{ext}"), len(whole), 4)
        near = closeness(whole, heard)
        back = make(f"our-{word}.{ext}", f"our-{word}-{ext}.wav") and len(sound(f"our-{word}-{ext}.wav")) == len(whole)
        check(f"wav -> {ext} ({word})", back and near > 25 and (tail == 0 or ext == "m4a"), f"noise {near:.0f} dB down, {f'{tail} samples of padding' if tail else 'same length'}, {os.path.getsize(f'our-{word}.{ext}') * 8 / 1000:.0f} kbit/s")

# Opus from the official encoder: speech, music and both on top of each other, in short and long packets.
if "libopus" in subprocess.run(["ffmpeg", "-v", "error", "-encoders"], capture_output=True, text=True).stdout:
    for name, args in [("music", ["-b:a", "128k"]), ("speech", ["-ac", "1", "-application", "voip", "-b:a", "12k", "-frame_duration", "60"]), ("both", ["-ac", "1", "-application", "voip", "-b:a", "28k"]), ("quick", ["-application", "lowdelay", "-b:a", "96k", "-frame_duration", "5"])]:
        ffmpeg("-i", "tone.wav", "-c:a", "libopus", *args, f"in-{name}.opus")
        if make(f"in-{name}.opus", f"in-{name}.wav"):
            ours, theirs = sound(f"in-{name}.wav"), ffmpeg("-c:a", "libopus", "-i", f"in-{name}.opus", "-f", "s16le", "-")
            off = furthest(ours, theirs)
            check(f"opus ({name}) -> wav", len(ours) == len(theirs) and off <= 2, f"at most {off} of 32768 off")
# HE-AAC, which only Apple's encoder makes here.
if shutil.which("afconvert"):
    for name, args in [("he", ["-d", "aach", "-b", "64000"]), ("he-v2", ["-d", "aacp", "-b", "32000"])]:
        subprocess.run(["afconvert", "-f", "m4af", *args, "tone.wav", f"in-{name}.m4a"], check=True)
        subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16", f"in-{name}.m4a", f"apple-{name}.wav"], check=True)
        if make(f"in-{name}.m4a", f"in-{name}.wav"):
            off = furthest(sound(f"in-{name}.wav"), sound(f"apple-{name}.wav"))
            check(f"m4a ({name}) -> wav", off <= 3, f"at most {off} of 32768 off from Apple's decoder")

# Titles and covers go along.
words = {"title": "Één liedje, 日本 🎵", "artist": "Zoë & Co", "album": "Plain", "genre": "Rock", "date": "2020-05-03", "comment": "Hello"}
ffmpeg("-i", "photo.png", "cover.jpg")
ffmpeg("-i", "tone.wav", "-i", "cover.jpg", "-map", "0", "-map", "1", "-c:v", "copy", "-disposition:v", "attached_pic", *(x for k, v in words.items() for x in ("-metadata", f"{k}={v}")), "song.flac")


def told(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags:stream_tags", "-of", "json", path], capture_output=True, check=True).stdout
    found = json.loads(out)
    return {k.lower(): v for k, v in {**found["streams"][0].get("tags", {}), **found["format"].get("tags", {})}.items()}


def cover(path):
    return ffmpeg("-i", path, "-map", "0:v", "-c", "copy", "-f", "image2pipe", "-")


for a, b in [("song.flac", "song.mp3"), ("song.flac", "song.wav"), ("song.flac", "song.aiff"), ("song.mp3", "from-mp3.flac"), ("song.wav", "from-wav.flac"), ("song.aiff", "from-aiff.mp3"), ("song.flac", "song.m4a"), ("song.flac", "song.ogg"), ("song.m4a", "from-m4a.ogg"), ("song.ogg", "from-ogg.m4a"), ("song.flac", "song.opus"), ("song.opus", "from-opus.mp3")]:
    if make(a, b):
        got = told(b)
        check(f"{a} -> {b} keeps the title and cover", {k: got.get(k) for k in words} == words and cover(b) == open("cover.jpg", "rb").read())
check("refuses an unknown quality", run("tone.wav", "odd.mp3", "great").returncode == 1)
if make("tone.wav", "tone.aiff"):
    check("wav -> aiff", sound("tone.aiff") == sound("tone.wav"), "same samples")
ffmpeg("-i", "tone.wav", "-c:a", "pcm_s24be", "deep.aiff")
if make("deep.aiff", "deep.flac"):
    check("aiff -> flac", ffmpeg("-i", "deep.flac", "-f", "s24le", "-") == ffmpeg("-i", "deep.aiff", "-f", "s24le", "-"), "same samples")

table = [["name", "age", "note"], ["Janssens, An", "41", 'says "hi"'], ["José", "29", ""], ["Li", "35", "007"]]
with open("people.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows(table)
if make("people.csv", "people.json"):
    rows = json.load(open("people.json", encoding="utf-8"))
    check("csv -> json", rows[0] == {"name": "Janssens, An", "age": 41, "note": 'says "hi"'} and rows[2]["note"] == "007", json.dumps(rows[2]))
if make("people.json", "back.csv"):
    check("json -> csv", list(csv.reader(open("back.csv", newline="", encoding="utf-8"))) == table)
if make("people.csv", "people.toml"):
    tomllib.load(open("people.toml", "rb"))
    check("csv -> toml", True, "parses")
if make("people.csv", "people.xlsx"):
    z = zipfile.ZipFile("people.xlsx")
    sheet = z.read("xl/worksheets/sheet1.xml").decode()
    check("csv -> xlsx", z.testzip() is None and '<c r="B2"><v>41</v></c>' in sheet and "Janssens, An" in sheet)
if make("people.xlsx", "sheet.csv"):
    check("xlsx -> csv", list(csv.reader(open("sheet.csv", newline="", encoding="utf-8"))) == table)


def zipped(name, parts):
    with zipfile.ZipFile(name, "w", zipfile.ZIP_DEFLATED) as z:
        for path, body in parts.items():
            z.writestr(path, '<?xml version="1.0"?>' + body)


zipped("excel.xlsx", {
    "xl/workbook.xml": '<workbook xmlns:r="r"><sheets><sheet name="A" sheetId="1" r:id="rId7"/></sheets></workbook>',
    "xl/_rels/workbook.xml.rels": '<Relationships><Relationship Id="rId7" Target="worksheets/first.xml"/></Relationships>',
    "xl/sharedStrings.xml": "<sst><si><t>when</t></si><si><r><t>A &amp; </t></r><r><t>B</t></r></si></sst>",
    "xl/styles.xml": '<styleSheet><numFmts><numFmt numFmtId="170" formatCode="dd/mm/yyyy"/></numFmts><cellXfs><xf numFmtId="0"/><xf numFmtId="170"/></cellXfs></styleSheet>',
    "xl/worksheets/first.xml": '<worksheet><sheetData><row r="1"><c r="A1" t="s"><v>0</v></c><c r="C1" t="s"><v>1</v></c></row>'
                               '<row r="4"><c r="A4" s="1"><v>46379</v></c><c r="C4"><v>0.30000000000000004</v></c></row></sheetData></worksheet>',
})
if make("excel.xlsx", "excel.csv"):
    got = open("excel.csv").read()
    check("xlsx with dates -> csv", got == "when,column 2,A & B\n2026-12-23,,0.3\n", repr(got))
zipped("letter.docx", {
    "word/document.xml": '<w:document xmlns:w="w" xmlns:r="r"><w:body><w:p><w:pPr><w:pStyle w:val="Kop1"/></w:pPr><w:r><w:t>Hello</w:t></w:r></w:p>'
                         '<w:p><w:r><w:t xml:space="preserve">Some </w:t></w:r><w:r><w:rPr><w:b/></w:rPr><w:t xml:space="preserve">bold </w:t></w:r><w:r><w:t>text &amp; a </w:t></w:r>'
                         '<w:hyperlink r:id="rId1"><w:r><w:t>link</w:t></w:r></w:hyperlink></w:p>'
                         '<w:p><w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="2"/></w:numPr></w:pPr><w:r><w:t>one</w:t></w:r></w:p>'
                         '<w:tbl><w:tr><w:tc><w:p><w:r><w:t>a</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>b</w:t></w:r></w:p></w:tc></w:tr></w:tbl></w:body></w:document>',
    "word/styles.xml": '<w:styles xmlns:w="w"><w:style w:styleId="Kop1"><w:name w:val="heading 1"/></w:style></w:styles>',
    "word/_rels/document.xml.rels": '<Relationships><Relationship Id="rId1" Target="https://example.com"/></Relationships>',
    "word/numbering.xml": '<w:numbering xmlns:w="w"><w:abstractNum w:abstractNumId="5"><w:lvl w:ilvl="0"><w:numFmt w:val="decimal"/></w:lvl></w:abstractNum><w:num w:numId="2"><w:abstractNumId w:val="5"/></w:num></w:numbering>',
})
if make("letter.docx", "letter.md"):
    got = open("letter.md").read()
    check("docx -> md", got == "# Hello\n\nSome **bold** text & a [link](https://example.com)\n\n1. one\n\n| a | b |\n| --- | --- |\n", repr(got))
open("report.md", "w").write("# Report\n\nSome **bold** & a [link](https://e.com/?a=1&b=2).\n\n1. one\n1. two\n   - inner\n\n| a | b |\n| --- | --- |\n| 1 | café |\n")
if make("report.md", "report.docx") and make("report.docx", "report-back.md"):
    z = zipfile.ZipFile("report.docx")
    check("docx is well formed", z.testzip() is None and all(xml.dom.minidom.parseString(z.read(n)) for n in z.namelist()))
    named = set(re.findall(r'PartName="/([^"]+)"', z.read("[Content_Types].xml").decode()))
    check("  names all its parts", named == {n for n in z.namelist() if n.endswith(".xml") and n != "[Content_Types].xml"})
    check("md -> docx -> md", open("report-back.md").read() == open("report.md").read(), repr(open("report-back.md").read()))
    if shutil.which("textutil"):
        page = subprocess.run(["textutil", "-convert", "html", "-stdout", "report.docx"], capture_output=True, text=True).stdout
        # textutil never shows the links of a Word file, so those aren't checked here.
        check("  opens in macOS", "<b>bold</b>" in page and ">one</li>" in page and "<table" in page and "café" in page)
settings = {"title": "Transfuse", "owner": {"name": "An", "ports": [80, 443], "live": True, "ratio": 0.5}}
json.dump(settings, open("settings.json", "w"))
if make("settings.json", "settings.toml"):
    check("json -> toml", tomllib.load(open("settings.toml", "rb")) == settings)
if make("settings.json", "settings.yaml") and make("settings.yaml", "round.json"):
    check("json -> yaml -> json", json.load(open("round.json")) == settings)

open("notes.md", "w").write("# Notes\n\nSome **bold** text.\n\n<script>alert(1)</script>\n")
if make("notes.md", "notes.html"):
    page = open("notes.html").read()
    check("md -> html", "<strong>bold</strong>" in page and "<script>" not in page, "scripts are left out")

if make("notes.html", "again.md"):
    got = open("again.md").read()
    check("html -> md", got == "# Notes\n\nSome **bold** text.\n\n\\<script>alert(1)\\</script>\n" or got.startswith("# Notes\n\nSome **bold** text."), repr(got))
if make("notes.md", "notes.txt"):
    check("md -> txt", open("notes.txt").read().startswith("Notes\n"), repr(open("notes.txt").read()))

# Kinds that ffmpeg makes or opens as well.
for name, fmt in [("n.pgm", "gray"), ("n.pbm", "monob"), ("n.pam", "rgba"), ("deep.ppm", "rgb48be")]:
    ffmpeg("-i", "photo.png", "-pix_fmt", fmt, "-frames:v", "1", "-update", "1", name)
    if make(name, name + ".png"):
        # ffmpeg's 16-bit file is not an exact multiple of the 8-bit one, so there one step is rounding.
        off = max(abs(a - b) for a, b in zip(pixels(name + ".png"), pixels(name)))
        check(f"{name} -> png", off <= (name == "deep.ppm"), f"off by {off}")
if make("photo.png", "icon.icns"):
    data = open("icon.icns", "rb").read()
    check("png -> icns", data[:4] == b"icns" and struct.unpack(">I", data[4:8])[0] == len(data))
    if shutil.which("sips"):
        check("  opens in macOS", "pixelWidth: 512" in subprocess.run(["sips", "-g", "pixelWidth", "icon.icns"], capture_output=True, text=True).stdout)
if shutil.which("sips"):
    subprocess.run(["sips", "-s", "format", "psd", "photo.png", "--out", "photo.psd"], capture_output=True, check=True)
    if make("photo.psd", "from-psd.png"):
        score = psnr(original, pixels("from-psd.png"))
        check("psd -> png", score >= 45, f"{score:.1f} dB")
ffmpeg("-f", "lavfi", "-i", "sine=440:d=2,volume=4", "-ac", "2", "-ar", "44100", "plain.wav")
samples = lambda path: struct.unpack("<176400h", ffmpeg("-i", path, "-f", "s16le", "-"))
if make("plain.wav", "plain.au"):
    check("wav -> au", samples("plain.au") == samples("plain.wav"), "same samples")
if make("plain.wav", "plain.qoa") and make("plain.qoa", "back.wav"):
    check("wav -> qoa -> wav", max(abs(a - b) for a, b in zip(samples("back.wav"), samples("plain.wav"))) < 200)
    # Older versions of ffmpeg, such as Ubuntu's, don't know QOA.
    if b" qoa " in ffmpeg("-decoders"):
        check("  as ffmpeg reads it", samples("back.wav") == samples("plain.qoa"), "same samples")
    else:
        print("skip    as ffmpeg reads it  this ffmpeg has no QOA")
rows = [{"name": "Li", "n": 1.5, "ok": True}, {"name": " two  spaces", "n": -3, "ok": False}]
json.dump(rows, open("rows.json", "w"))
for to in ["ods", "jsonl"]:
    if make("rows.json", f"rows.{to}") and make(f"rows.{to}", f"rows-{to}.json"):
        check(f"json -> {to} -> json", json.load(open(f"rows-{to}.json")) == rows)
z = zipfile.ZipFile("rows.ods")
first = z.infolist()[0]
check("ods is well formed", first.filename == "mimetype" and first.compress_type == 0 and z.testzip() is None
      and all(xml.dom.minidom.parseString(z.read(n)) for n in z.namelist() if n.endswith(".xml")))
if shutil.which("textutil"):
    open("page.html", "w").write("<p>One <b>bold</b> caf&eacute; &#26085;</p><ul><li>a</li><li>b</li></ul><table><tr><td>1</td><td>2</td></tr></table>")
    for to in ["rtf", "odt"]:
        subprocess.run(["textutil", "-convert", to, "page.html", "-output", f"page.{to}"], check=True)
        if make(f"page.{to}", f"page-{to}.md"):
            got = open(f"page-{to}.md").read()
            check(f"{to} from macOS -> md", got.startswith("One **bold** café 日\n\n- a\n- b\n") and "| 1 | 2 |" in got, repr(got))

before = open("out.jpg", "rb").read()
check("never replaces a file", run("photo.png", "out.jpg").returncode == 1 and open("out.jpg", "rb").read() == before)
check("refuses a missing file", run("nope.png", "jpg").returncode == 1)
check("refuses an impossible pair", run("notes.md", "x.png").returncode == 1 and not os.path.exists("x.png"), run("notes.md", "x.png").stderr.strip())
open("broken.png", "wb").write(open("photo.png", "rb").read()[:400])
check("refuses a broken file", run("broken.png", "b.jpg").returncode == 1, run("broken.png", "b.jpg").stderr.strip())
# Documents in every form come back with the same words, and hold only valid XML.
for ext in ["odt", "rtf", "epub", "pptx", "odp"]:
    if not (make("report.md", f"report.{ext}") and make(f"report.{ext}", f"report-{ext}.md")):
        continue
    # Slides repeat their title, and web pages count their lists out.
    words = lambda t: re.sub(r"[#\s\\]", "", re.sub(r"(?m)^\d+\. ", "1. ", t)).replace("Report", "")
    got, want = words(open(f"report-{ext}.md").read()), words(open("report.md").read())
    check(f"md -> {ext} -> md", got == want, "" if got == want else repr(got))
    if ext == "rtf":
        continue
    z = zipfile.ZipFile(f"report.{ext}")
    parts = [n for n in z.namelist() if n.endswith(("ml", ".rels", ".opf", ".ncx"))]
    check(f"{ext} is well formed", z.testzip() is None and all(xml.dom.minidom.parseString(z.read(n)) for n in parts))
    if ext != "pptx":
        first = z.infolist()[0]
        check(f"{ext} says what it is first", first.filename == "mimetype" and first.compress_type == 0 and not first.extra)
if shutil.which("textutil"):
    for ext in ["odt", "rtf"]:
        got = subprocess.run(["textutil", "-convert", "txt", "-stdout", f"report.{ext}"], capture_output=True, text=True).stdout
        check(f"textutil reads our {ext}", re.sub(r"\W", "", got).startswith("ReportSomeboldalink") and "café" in got, repr(got))

for part in sorted(os.listdir(checks)):
    if part.endswith(".py"):
        exec(compile(open(os.path.join(checks, part), encoding="utf-8").read(), part, "exec"))

print(f"\n{failures} failed" if failures else "\nAll good")
sys.exit(failures > 0)
