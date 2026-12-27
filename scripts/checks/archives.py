"""Archives, against the programs that make and open them. Run by verify.py, which has the helpers."""
import array, bz2, gzip, io, lzma, random, stat, tarfile, time, unicodedata

dice = random.Random(5)
said = "Le café de la gare, 12.50 €; the quick brown fox jumps over the lazy dog again and again. ".split()
wave_ = array.array("h", [int(9000 * math.sin(i / 23) + 4000 * math.sin(i / 7.1) + dice.randrange(200)) for i in range(120000)])
photo_ = bytes(max(0, min(255, int(128 + 90 * math.sin(x / 40 + y / 25) + 20 * c + dice.randrange(6)))) for y in range(200) for x in range(300) for c in range(3))
stuff = {
    "read me.txt": " ".join(dice.choice(said) for _ in range(60000)).encode(),
    "docs/日本 é.txt": b"kort\n",
    "docs/empty": b"",
    "docs/" + "deep/" * 20 + "a rather long name for a file.txt": b"x" * 5000,
    "bin/program": open(tool, "rb").read(1200000)[500000:],
    "sound.wav": b"RIFF" + struct.pack("<I", len(wave_) * 2 + 36) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 2, 44100, 176400, 4, 16) + b"data" + struct.pack("<I", len(wave_) * 2) + wave_.tobytes(),
    "photo.bmp": b"BM" + struct.pack("<IIIIiiHHIIiiII", len(photo_) + 54, 0, 54, 40, 300, -200, 1, 24, 0, len(photo_), 0, 0, 0, 0) + photo_,
    "noise": dice.randbytes(80000),
    "zeros": bytes(300000),
}
when = 1773565200
for name, body in stuff.items():
    path = os.path.join("in", name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "wb").write(body)
os.symlink("read me.txt", "in/link")
os.chmod("in/bin/program", 0o755)
for root, dirs, names in os.walk("in"):
    for n in names + dirs:
        os.utime(os.path.join(root, n), (when, when), follow_symlinks=False)


def holds(name, path, link=True, times=True, want=stuff):
    """Turns an archive into a tar and compares that with what went in."""
    out = path.replace("/", "-") + ".tar"
    if not make(path, out):
        return
    t = tarfile.open(out)
    got = {os.path.normpath(m.name): t.extractfile(m).read() for m in t if m.isfile()}
    wrong = [n for n in sorted(set(got) | set(want)) if got.get(n) != want.get(n)]
    late = [m.name for m in t if m.isfile() and abs(m.mtime - when) > 1] if times else []
    links = [(os.path.normpath(m.name), m.linkname) for m in t if m.issym()]
    check(name, not wrong and not late and (not link or links == [("link", "read me.txt")]), "" if not wrong and not late else f"{wrong[:3]} {late[:3]}" if wrong or late else repr(links))
    os.remove(out)


def pack(name, command, out, **how):
    """Runs a program in the folder with the files. OUT stands for the archive."""
    if not shutil.which(command[0]):
        return skip(name, f"{os.path.basename(command[0])} isn't installed")
    r = subprocess.run([os.path.abspath(out) if c == "OUT" else c for c in command], cwd="in", capture_output=True, text=True, errors="replace")
    if r.returncode:
        return check(name, False, (r.stderr + r.stdout)[-300:])
    holds(name, out, **how)


# --- 7-Zip ---
z = ["7z", "a", "-bso0", "-snl", "-ssc"]
for name, flags in {
    "lzma2": [], "lzma": ["-m0=lzma"], "lzma, small and odd": ["-m0=lzma:lc=1:lp=2:pb=1:d=64k:fb=8"], "ppmd": ["-m0=ppmd"], "ppmd with little memory": ["-m0=ppmd:o32:mem=64k"],
    "bzip2": ["-m0=bzip2"], "deflate": ["-m0=deflate"], "copy": ["-mx0"], "bcj2": ["-m0=bcj2", "-m1=lzma:d1m", "-m2=lzma:d64k", "-m3=lzma:d64k", "-mb0:1", "-mb0s1:2", "-mb0s2:3"],
    "bcj": ["-mf=bcj"], "delta": ["-m0=delta:4", "-m1=lzma2"], "arm": ["-mf=arm"], "thumb": ["-mf=armt"], "arm64": ["-mf=arm64"], "ppc": ["-mf=ppc"], "sparc": ["-mf=sparc"],
    "each file by itself": ["-ms=off"], "a plain list": ["-mhc=off"],
}.items():
    if name == "arm64" and shutil.which("7z") and "ARM64" not in subprocess.run(["7z", "i"], capture_output=True, text=True).stdout:
        skip("7z (arm64)", "this 7-Zip is older than that filter")
        continue
    pack(f"7z ({name})", [*z, *flags, "OUT", "."], f"s-{re.sub('[^a-z0-9]', '', name)}.7z")
if shutil.which("7z"):
    subprocess.run([*z, "-psecret", os.path.abspath("locked.7z"), "read me.txt"], cwd="in", check=True)
    check("7z with a password is refused", "password" in run("locked.7z", "locked.tar").stderr, run("locked.7z", "locked.tar").stderr.strip())

# --- RAR. Only versions before 7 can write the older format, and RAR4 names one. ---
quiet = ["-idq", "-r", "-ol", "-cfg-"]
old = os.environ.get("RAR4", "rar4")
for name, flags in {"": [], "solid": ["-s", "-m5"], "stored": ["-m0"], "small dictionary": ["-md128k", "-s"], "other sums": ["-htb"]}.items():
    pack(f"rar 5 ({name or 'normal'})", ["rar", "a", "-m3", *quiet, *flags, "OUT", "."], f"r5{name[:3]}.rar")
for name, flags in {"": [], "solid": ["-s", "-m5"], "stored": ["-m0"], "text": ["-mct", "-m5"], "solid text": ["-mc16:8t+", "-s", "-m5"], "sound": ["-mc2a+", "-mct-"], "colours": ["-mcc+", "-mct-"], "steps": ["-mc4d+", "-mct-"], "programs": ["-mce+", "-mct-"], "small dictionary": ["-md64k", "-s"]}.items():
    pack(f"rar 4 ({name or 'normal'})", [old, "a", "-ma4", "-m3", *quiet, *flags, "OUT", "."], f"r4{name.replace(' ', '')}.rar")
if shutil.which("rar"):
    subprocess.run(["rar", "a", "-idq", "-psecret", os.path.abspath("locked.rar"), "read me.txt"], cwd="in", check=True)
    check("rar with a password is refused", "password" in run("locked.rar", "locked.tar").stderr, run("locked.rar", "locked.tar").stderr.strip())

# --- LHA. Its names know no Unicode, so those files stay out. ---
plain = {n: b for n, b in stuff.items() if n.isascii()}
if shutil.which("java") and os.path.exists("/usr/share/java/jlha.jar"):
    open("Pack.java", "w").write("""import java.io.*; import java.nio.file.*; import java.util.*; import jp.gr.java_conf.dangan.util.lha.*;
    class Pack { public static void main(String[] a) throws Exception {
        LhaOutputStream o = new LhaOutputStream(new FileOutputStream(a[0]));
        for (int i = 3; i < a.length; i++) {
            LhaHeader h = new LhaHeader(a[i], new Date(Long.parseLong("%d") * 1000));
            byte[] b = Files.readAllBytes(Paths.get("in", a[i]));
            h.setCompressMethod(b.length == 0 ? "-lh0-" : a[1]); h.setHeaderLevel(Integer.parseInt(a[2])); h.setOriginalSize(b.length);
            o.putNextEntry(h); o.write(b); o.closeEntry();
        }
        o.close();
    } }""" % when)
    subprocess.run(["javac", "-cp", "/usr/share/java/jlha.jar", "Pack.java"], check=True, capture_output=True)
    for n, way in enumerate(["lh0", "lh1", "lh4", "lh5", "lh6", "lh7", "lzs", "lz4", "lz5"]):
        level = n % 3
        r = subprocess.run(["java", "-Duser.timezone=UTC", "-cp", "/usr/share/java/jlha.jar:.", "Pack", f"l-{way}.lzh", f"-{way}-", str(level), *(n for n in plain if level or len(n) < 100)], capture_output=True, text=True)
        if r.returncode:
            check(f"lha ({way})", False, r.stderr[-300:])
        else:
            holds(f"lha ({way}, header {level})", f"l-{way}.lzh", link=False, want={n: b for n, b in plain.items() if level or len(n) < 100})
else:
    skip("lha", "jlha isn't installed")

# --- ZIP ---
pack("zip (Info-ZIP)", ["zip", "-qry", "OUT", "."], "z.zip")
for way in ["Copy", "Deflate", "BZip2", "LZMA"]:
    pack(f"zip ({way} by 7-Zip)", ["7z", "a", "-bso0", "-snl", "-tzip", f"-mm={way}", "OUT", "."], f"z{way}.zip")
pack("zip (bsdtar, written in one go)", ["bsdtar", "--format", "zip", "-cf", "OUT", "."], "zb.zip")
with zipfile.ZipFile("old.zip", "w") as f:
    f.writestr(zipfile.ZipInfo("a.txt"), b"A")
raw = open("old.zip", "rb").read().replace(b"a.txt", b"\x82.txt")
open("old.zip", "wb").write(raw)
if make("old.zip", "old.tar"):
    check("zip with names from DOS", tarfile.open("old.tar").getnames() == ["é.txt"], repr(tarfile.open("old.tar").getnames()))
if shutil.which("zip"):
    subprocess.run(["zip", "-qP", "secret", os.path.abspath("locked.zip"), "read me.txt"], cwd="in", check=True)
    check("zip with a password is refused", "password" in run("locked.zip", "locked.tar").stderr, run("locked.zip", "locked.tar").stderr.strip())

# --- tar and what packs it ---
for name, kind in {"gnu": tarfile.GNU_FORMAT, "pax": tarfile.PAX_FORMAT}.items():
    for ext, how in {"tar": "w", "tgz": "w:gz", "tbz2": "w:bz2", "txz": "w:xz"}.items():
        with tarfile.open(f"t-{name}.{ext}", how, format=kind) as t:
            t.add("in", ".")
        os.rename(f"t-{name}.{ext}", f"u-{name}.{ext}")
        holds(f"{ext} ({name})", f"u-{name}.{ext}")
pack("tar.zst (bsdtar)", ["bsdtar", "--zstd", "-cf", "OUT", "."], "b.tar.zst")
pack("tar.zst (zstd at its best)", ["bsdtar", "--zstd", "--options", "zstd:compression-level=19", "-cf", "OUT", "."], "b19.tar.zst")

# --- Ours, opened by others ---
with tarfile.open("start.tar", "w", format=tarfile.PAX_FORMAT) as t:
    t.add("in", ".")
for ext in ["zip", "tar.gz", "tar.bz2", "tar.xz", "tar.zst"]:
    if not make("start.tar", f"ours.{ext}"):
        continue
    for name, command in {"bsdtar": ["bsdtar", "-xpf"], "7z": ["7z", "x", "-bso0"], "unzip": ["unzip", "-q"], "tar": ["tar", "-xpf"]}.items():
        if not shutil.which(name) or (name == "unzip") != (ext == "zip" and name != "bsdtar" and name != "7z") or (name == "7z" and ext != "zip"):
            continue
        shutil.rmtree("out", ignore_errors=True)
        os.mkdir("out")
        r = subprocess.run([*command, f"../ours.{ext}"], cwd="out", capture_output=True, text=True)
        # A Mac may take the accents off the letters in names.
        got = {unicodedata.normalize("NFC", os.path.relpath(os.path.join(d, n), "out")): open(os.path.join(d, n), "rb").read() for d, _, ns in os.walk("out") for n in ns if not os.path.islink(os.path.join(d, n))}
        lost = [n for n in sorted(set(got) | set(stuff)) if got.get(n) != stuff.get(n)]
        if not lost:
            if not os.path.islink("out/link") or os.readlink("out/link") != "read me.txt":
                lost.append("the link")
            if abs(os.stat("out/read me.txt").st_mtime - when) > 2:
                lost.append("the date")
            if not os.stat("out/bin/program").st_mode & 0o111:
                lost.append("that it is a program")
        check(f"our {ext} opens in {name}", r.returncode == 0 and not lost, " ".join([*map(ascii, lost), r.stderr.strip()[-300:]]).strip())

# --- One file, packed ---
text = stuff["read me.txt"]
for ext, theirs, back in [("gz", gzip.compress(text), gzip.decompress), ("bz2", bz2.compress(text), bz2.decompress), ("xz", lzma.compress(text), lzma.decompress)]:
    open(f"one.{ext}", "wb").write(theirs)
    for to, read in [("gz", gzip.decompress), ("bz2", bz2.decompress), ("xz", lzma.decompress)]:
        if to != ext and make(f"one.{ext}", f"one-{ext}.{to}"):
            check(f"{ext} -> {to}", read(open(f"one-{ext}.{to}", "rb").read()) == text)
if shutil.which("zstd") and make("one.gz", "one.zst"):
    check("gz -> zst", subprocess.run(["zstd", "-dc", "one.zst"], capture_output=True).stdout == text)
many = b"".join(bz2.compress(b) for b in [stuff["bin/program"], stuff["zeros"], stuff["noise"]])
open("many.bz2", "wb").write(many)
if make("many.bz2", "many.gz"):
    check("bz2 in several pieces", gzip.decompress(open("many.gz", "rb").read()) == bz2.decompress(many))
for name in ["bin/program", "zeros", "noise", "photo.bmp"]:
    open("b.gz", "wb").write(gzip.compress(stuff[name]))
    if make("b.gz", "b.bz2"):
        made = open("b.bz2", "rb").read()
        check(f"our bz2 of {name}", bz2.decompress(made) == stuff[name], f"{len(made)} bytes, bzip2 makes {len(bz2.compress(stuff[name]))}")
    os.remove("b.bz2")

# --- Comic books ---
if shutil.which("pdfimages"):
    ffmpeg("-f", "lavfi", "-i", "testsrc=s=200x300", "-frames:v", "3", "c%d.jpg")
    ffmpeg("-f", "lavfi", "-i", "testsrc=s=300x200", "-frames:v", "1", "c10.png")
    with zipfile.ZipFile("comic.cbz", "w") as f:
        for n in ["c10.png", "c2.jpg", "c1.jpg", "c3.jpg"]:
            f.write(n, f"book/{n}")
        f.writestr("ComicInfo.xml", "<ComicInfo/>")
    if make("comic.cbz", "comic.pdf"):
        listed = subprocess.run(["pdfimages", "-list", "comic.pdf"], capture_output=True, text=True).stdout.splitlines()[2:]
        subprocess.run(["pdfimages", "-j", "comic.pdf", "page"], check=True)
        same = all(open(f"page-00{i}.jpg", "rb").read() == open(f"c{i + 1}.jpg", "rb").read() for i in range(3))
        check("comic -> pdf", len(listed) == 4 and same and listed[3].split()[3:5] == ["300", "200"], repr(listed))
open("mark.svg", "w").write("<svg xmlns='http://www.w3.org/2000/svg' width='40' height='20'><rect width='20' height='20' fill='#f00'/></svg>")
if make("mark.svg", "mark-plain.png") and make("mark.svg", "mark.svgz") and make("mark.svgz", "marked.png"):
    check("svg -> svgz -> png", gzip.decompress(open("mark.svgz", "rb").read()) == open("mark.svg", "rb").read() and pixels("marked.png") == pixels("mark-plain.png"))
