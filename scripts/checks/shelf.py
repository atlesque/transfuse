"""Old office files, books and letters: made by other programs and read by us, and compared with what those programs say is in them. Run by verify.py."""
import difflib, email.message, email.policy, io

open("shelf.html", "w", encoding="utf-8").write("""<html><head><meta charset="utf-8"><title>Small book</title></head><body><h1>First</h1><p>Some <b>bold</b> and <i>slant</i> café <a href="https://e.com/?a=1&amp;b=2">link</a>.</p>
<ul><li>one</li><li>two<ul><li>deeper</li></ul></li></ul><ol><li>first</li><li>second</li></ol><table border="1"><tr><td>head</td><td>b</td></tr><tr><td>1</td><td>2.50</td></tr></table><h2>Second</h2><p>Last words.</p></body></html>""")
SHELF = "# First\n\nSome **bold** and *slant* café [link](https://e.com/?a=1&b=2).\n\n- one\n- two\n  - deeper\n\n1. first\n2. second\n\n| head | b |\n| --- | --- |\n| 1 | 2.50 |\n\n## Second\n\nLast words.\n"


def ours(src):
    """The file as Markdown, read by us."""
    to = f"{src}.md"
    return open(to, encoding="utf-8").read() if make(src, to) else ""


def same(name, got, want=SHELF):
    """All of it, word for word and sign for sign. Lists may be counted out or not, and stand further in."""
    even = lambda t: re.sub(r"^ {2,3}(?=[-1])", "  ", re.sub(r"^( *)\d+\. ", r"\g<1>1. ", re.sub(r"\n+", "\n", t), flags=re.M), flags=re.M).strip()
    a, b = even(got), even(want)
    check(name, a == b, "the same" if a == b else "\n" + "\n".join(difflib.unified_diff(b.splitlines(), a.splitlines(), "want", "got", lineterm="")))


# Word and its templates, and the OpenDocument ones.
for ext, how in [("doc", "doc:MS Word 97"), ("dot", "dot:MS Word 97 Vorlage"), ("dotx", "dotx:MS Word 2007 XML Template"), ("ott", "ott:writer8_template"), ("fodt", "fodt:OpenDocument Text Flat XML")]:
    if shutil.which("soffice"):
        # LibreOffice turns a web page into a text document only by way of its own format.
        if not os.path.exists("shelf.odt"):
            office("a web page as ODT", "shelf.html", "odt:writer8")
        if office(f"{ext} made", "shelf.odt", how):
            same(f"we read the {ext} of LibreOffice", ours(f"shelf.{ext}"))
if shutil.which("soffice"):
    open("deck.md", "w").write("# One\n\n- point\n- **more**\n\n## Two\n\nLast words\n")
    if make("deck.md", "deck.odp") and office("a slide show", "deck.odp", "ppt:MS PowerPoint 97"):
        got = ours("deck.ppt")
        check("we read the slides of LibreOffice", all(w in got for w in ["One", "- point\n- **more**", "Two", "Last words"]), repr(got))

# AbiWord, both ways.
if not shutil.which("abiword"):
    skip("AbiWord", "it isn't installed")
elif os.path.exists("shelf.doc"):
    def abiword(src, to):
        subprocess.run(["abiword", f"--to={to}", "-o", f"abi.{to}", src], capture_output=True, timeout=120, env={**os.environ, "HOME": work})
        return os.path.exists(f"abi.{to}")
    if abiword("shelf.odt", "abw"):
        got = ours("abi.abw")
        check("we read what AbiWord writes", all(w in got for w in ["# First", "**bold**", "*slant*", "café", "[link](https://e.com/?a=1&b=2)", "- one", "deeper", "| 1 | 2.50 |", "## Second", "Last words."]), "all of it" if got else "nothing")
    else:
        check("AbiWord writes a file", False)

# FictionBook, both ways.
if shutil.which("pandoc") and make("deck.md", "deck.fb2"):
    got = subprocess.run(["pandoc", "deck.fb2", "-f", "fb2", "-t", "plain", "--wrap=none"], capture_output=True, text=True)
    check("pandoc reads our FictionBook", got.returncode == 0 and all(w in got.stdout for w in ["One", "point", "more", "Two", "Last words"]), got.stderr[:200] or "all words")
    subprocess.run(["pandoc", "shelf.html", "-f", "html", "-t", "fb2", "-o", "theirs.fb2"], capture_output=True)
    got = ours("theirs.fb2")
    check("we read the FictionBook of pandoc", all(w in got for w in ["First", "**bold**", "*slant*", "café", "https://e.com/?a=1&b=2", "deeper", "2.50", "Second", "Last words."]), "all words")

# Kindle: Calibre makes all three kinds that are around, KindleUnpack judges the kind that only Amazon's own tool makes.
if not shutil.which("ebook-convert"):
    skip("Kindle books of Calibre", "it isn't installed")
else:
    quiet = {**os.environ, "QT_QPA_PLATFORM": "offscreen", "QTWEBENGINE_DISABLE_SANDBOX": "1", "CALIBRE_CONFIG_DIRECTORY": f"{work}/.calibre"}
    for name, more in [("new.azw3", []), ("old.mobi", ["--mobi-file-type", "old"]), ("both.mobi", ["--mobi-file-type", "both"])]:
        r = subprocess.run(["ebook-convert", "shelf.html", name, *more], capture_output=True, text=True, env=quiet)
        got = ours(name) if os.path.exists(name) else ""
        want = ["First", "**bold**", "*slant*", "café", "[link](https://e.com/?a=1&b=2)", "- one", "deeper", "| 1 | 2.50 |", "Second", "Last words."]
        lost_ = [w for w in want if w not in got]
        check(f"we read the {name} of Calibre", bool(got) and not lost_, str(lost_ or "all of it") if got else r.stderr[-200:])
    if make("deck.md", "deck2.fb2"):
        r = subprocess.run(["ebook-convert", "deck2.fb2", "deck2.txt"], capture_output=True, text=True, env=quiet)
        got = open("deck2.txt", encoding="utf-8").read() if os.path.exists("deck2.txt") else ""
        check("Calibre reads our FictionBook", all(w in got for w in ["One", "point", "more", "Two", "Last words"]), r.stderr[-200:] if not got else "all words")
words_of_book = " ".join(f"word{i % 37} and the other{i % 11}" for i in range(3000))
page = f"<html><body><h1>First</h1><p>{words_of_book}</p><p>Last words.</p></body></html>".encode()
open("huff.mobi", "wb").write(huff_book(page, b"Pressed"))
got = ours("huff.mobi")
check("a Kindle book pressed by whole phrases", got.split("\n", 2)[2].strip() == f"# First\n\n{words_of_book}\n\nLast words.", f"{len(got):,} letters")
if module("mobi"):
    import mobi
    where, book = mobi.extract("huff.mobi")
    check("KindleUnpack finds the same in it", words_of_book in open(book, encoding="utf-8").read(), "the same letters")
    shutil.rmtree(where, ignore_errors=True)

# Windows help.
if not shutil.which("chmcmd"):
    skip("Windows help", "no chmcmd")
else:
    os.makedirs("help", exist_ok=True)
    shutil.copy("shelf.html", "help/one.htm")
    many = "".join(f"<p>Line {i} of a long page, {i * 7919 % 1000}.</p>" for i in range(4000))
    open("help/two.htm", "w").write(f"<html><body><h1>Long</h1>{many}</body></html>")
    open("help/b.hhp", "w").write("[OPTIONS]\nCompatibility=1.1 or later\nCompiled file=b.chm\nContents file=b.hhc\nDefault topic=one.htm\nTitle=Small book\n[FILES]\none.htm\ntwo.htm\n")
    item = lambda n, f: f'<LI><OBJECT type="text/sitemap"><param name="Name" value="{n}"><param name="Local" value="{f}"></OBJECT>'
    open("help/b.hhc", "w").write(f'<!DOCTYPE HTML PUBLIC "-//IETF//DTD HTML//EN"><HTML><BODY><UL>{item("Long", "two.htm")}{item("First", "one.htm")}</UL></BODY></HTML>')
    subprocess.run(["chmcmd", "b.hhp"], cwd="help", capture_output=True)
    got = ours("help/b.chm")
    # In the order of the list of contents.
    same("we read the help file of Free Pascal", got[got.find("# First"):])
    check("its long page too", all(f"Line {i} of a long page, {i * 7919 % 1000}." in got for i in range(4000)) and 0 < got.find("# Long") < got.find("# First"), "4,000 lines")
    if shutil.which("7z"):
        subprocess.run(["7z", "x", "-y", "-ohelp/out", "help/b.chm"], capture_output=True)
        check("7-Zip unpacks the same", open("help/out/two.htm").read() == open("help/two.htm").read())

# E-mail, written by Python and by Outlook's rules.
letter = email.message.EmailMessage(policy=email.policy.SMTP)
letter["From"], letter["To"], letter["Subject"], letter["Date"] = "José <jose@example.com>", "日本 <nihon@example.com>", "Très long subject " + "with many words " * 8 + "€", "Wed, 17 Jan 2024 21:20:00 +0100"
letter.set_content("plain only\n")
letter.add_alternative(open("shelf.html", encoding="utf-8").read(), subtype="html", charset="utf-8", cte="quoted-printable")
letter.add_attachment(b"\0" * 5000, maintype="application", subtype="x-thing", filename="résumé €.bin")
open("letter.eml", "wb").write(letter.as_bytes())
got = ours("letter.eml")
check("we read the e-mail of Python", all(w in got for w in ["José", "日本", letter["Subject"].strip(), "résumé €.bin"]) and "plain only" not in got, "heads and the attached name")
same("and what it says", got[got.find("# First"):got.rfind("---\n\n**Attached")])
for charset, cte in [("iso-8859-15", "quoted-printable"), ("windows-1251", "base64"), ("koi8-r", "8bit"), ("utf-8", "base64")]:
    text = {"iso-8859-15": "café 5 €", "utf-8": "日本 😀"}.get(charset, "Привет, мир")
    one = email.message.EmailMessage(policy=email.policy.SMTP)
    one["From"], one["To"], one["Subject"] = "a@example.com", "b@example.com", "x"
    one.set_content(text + "\n", charset=charset, cte=cte)
    open(f"{charset}.eml", "wb").write(one.as_bytes())
    check(f"an e-mail in {charset}, {cte}", text in ours(f"{charset}.eml"), text)
open("letter.msg", "wb").write(outlook("Small letter 日本", "Ann <ann@example.com>", "Bob", html=open("shelf.html", encoding="utf-8").read().encode(), files={"note.txt": b"hello"}))
got = ours("letter.msg")
same("we read an Outlook message", got[got.find("# First"):got.rfind("---\n\n**Attached")])
if module("extract_msg"):
    import extract_msg
    theirs = extract_msg.openMsg("letter.msg")
    check("extract-msg finds the same", f"# {theirs.subject}\n" in got and theirs.attachments[0].longFilename in got and b"Last words" in theirs.htmlBody, f"{theirs.subject}, {theirs.attachments[0].longFilename}")

# Hangul and Pages: we can only judge with files made by their rules.
lines = ["제목입니다", "Second 한글 line & more", *[f"문단 {i}" for i in range(500)], "Last words"]
open("letter.hwp", "wb").write(hangul(lines))
same("we read a Hangul document", ours("letter.hwp"), "\n\n".join(lines))
if module("hwp5"):
    theirs = subprocess.run([sys.executable, "-W", "ignore", "-c", "from hwp5.hwp5txt import main; main()", "letter.hwp"], capture_output=True, text=True).stdout.splitlines()
    check("pyhwp finds the same", [l for l in theirs if l.strip()] == lines, f"{len(theirs)} lines")
PAGES = "# Top\n\nSome **bold** café (a note) and a [link](https://e.com/).\n\n- one\n  - deeper\n\n| head | b |\n| --- | --- |\n| 1.5 | x |\n\nLast words\n"
for name, new in [("new", True), ("old", False)]:
    open(f"{name}.pages", "wb").write(apple_pages(new))
    same(f"we read the {name} kind of Pages", ours(f"{name}.pages"), PAGES)
if office("the old kind of Pages", "old.pages", "txt:Text (encoded):UTF8"):
    got = open("old.txt", encoding="utf-8-sig").read()
    check("LibreOffice reads the same words", all(w in got for w in ["Top", "Some bold café", "deeper", "Last words"]), "all but the table, which it leaves out")

# Scanned books.
if not shutil.which("cjb2"):
    skip("DjVu", "no cjb2")
else:
    ink = bytearray(b"\0" * 75 * 400)
    # Black shapes of all sizes, with many that look alike.
    for k in range(60):
        x0, y0, r = (k * 53) % 560 + 8, (k // 12) * 75 + 20 + k % 5, 6 + k % 4 * 5
        for y in range(y0, y0 + r * 2):
            for x in range(x0, x0 + r * 2):
                if (x - x0 - r) ** 2 + (y - y0 - r) ** 2 < r * r + (k % 3) * 9 and (x - x0) % 7:
                    ink[y * 75 + x // 8] |= 128 >> x % 8
    open("bw.pbm", "wb").write(b"P4 600 400\n" + bytes(ink))
    ffmpeg("-y", "-f", "lavfi", "-i", "mandelbrot=size=320x240", "-frames:v", "1", "-vf", "gblur=sigma=4", "wave.ppm")
    ffmpeg("-y", "-f", "lavfi", "-i", "mandelbrot=size=320x240", "-frames:v", "1", "-vf", "format=gray", "gray.pgm")
    ffmpeg("-y", "-f", "lavfi", "-i", "mandelbrot=size=320x240", "-frames:v", "1", "sharp.ppm")
    flat = pixels("sharp.ppm")
    open("few.ppm", "wb").write(b"P6 320 240 255\n" + bytes(v & 0xC0 for v in flat))
    sh = lambda *a: subprocess.run(a, check=True, capture_output=True)
    sh("cjb2", "-dpi", "150", "bw.pbm", "p1.djvu")
    sh("cjb2", "-dpi", "150", "-lossy", "bw.pbm", "p2.djvu")
    sh("c44", "-dpi", "100", "-slice", "74+10+7", "wave.ppm", "p3.djvu")
    sh("c44", "-dpi", "100", "gray.pgm", "p4.djvu")
    sh("cpaldjvu", "-dpi", "100", "-colors", "30", "few.ppm", "p5.djvu")
    open("words.txt", "w", encoding="utf-8").write('(page 0 0 600 400 (line 10 340 300 380 (word 10 340 150 380 "Hello") (word 160 340 300 380 "caf\\303\\251")) (line 10 300 300 330 "Last words"))')
    sh("djvused", "p1.djvu", "-e", "select 1; set-txt words.txt", "-s")
    sh("djvm", "-c", "book.djvu", *[f"p{i}.djvu" for i in range(1, 6)])
    if make("book.djvu", "book.cbz") and make("book.djvu", "book.txt") and make("book.djvu", "book.pdf"):
        with zipfile.ZipFile("book.cbz") as z:
            names = sorted(z.namelist())
            for i, n in enumerate(names):
                open(n.replace(" ", ""), "wb").write(z.read(n))
                sh("ddjvu", "-format=ppm", f"-page={i + 1}", "book.djvu", f"theirs{i + 1}.ppm")
                near = psnr(pixels(n.replace(" ", "")), pixels(f"theirs{i + 1}.ppm"))
                what = ["black on white", "with shapes that look alike", "in colour", "in grey", "with a few colours"][i]
                check(f"a DjVu page {what} is what DjVuLibre shows", near == 99 if i < 2 else near > (45 if i == 4 else 33), f"{near:.1f} dB")
        theirs = subprocess.run(["djvutxt", "book.djvu"], capture_output=True, text=True, encoding="utf-8").stdout.split()
        check("the words of a DjVu book", open("book.txt", encoding="utf-8").read().split() == theirs == ["Hello", "café", "Last", "words"], " ".join(theirs))
        if module("pypdfium2"):
            import pypdfium2
            sizes = [tuple(round(v) for v in p.get_size()) for p in pypdfium2.PdfDocument("book.pdf")]
            check("a DjVu book as a PDF keeps its sizes", sizes == [(288, 192)] * 2 + [(230, 173)] * 3, str(sizes))
