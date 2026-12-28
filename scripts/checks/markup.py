"""Markup, notebooks and references, written by us and read by the programs they are for, and the other way round. Run by verify.py, which has the helpers."""
import difflib, io, zlib

chunk = lambda name, data: struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))
open("mk.png", "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 2, 2, 8, 0, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(b"\0\x10\x20" * 2)) + chunk(b"IEND", b""))

open("mk.md", "w").write("""# Report on things

Some **bold**, *slant*, ~~gone~~, `code_x = "a*b"` and a [link](https://e.com/?a=1&b=2_x) & 5 \\* 3 at 100%.

1. one
2. two
   - inner
   - more

> a quote with **bold**

## Second

| head | b |
| :--- | ---: |
| 1 | café 日本 |

```python
def f(x):
    return "*" + x
```

![a picture](mk.png)

Last words, $x^2$ and C:\\\\new.
""")
want = ["Report on things", "bold", "slant", "code_x", "link", "100%", "one", "two", "inner", "more", "a quote with", "Second", "head", "1", "café 日本", "def f(x):", "Last words"]


def words(text):
    return re.sub(r"[\W_]+", " ", text).split()


def lost(text, wanted=want):
    # A terminal prints bold by typing a letter twice.
    text = "".join(words(re.sub(".\x08", "", text)))
    return [w for w in wanted if "".join(words(w)) not in text]


def pandoc(*args):
    return subprocess.run(["pandoc", *args], capture_output=True, text=True)


def judged(name, args, made=None, quiet=()):
    """A program that complains on its own must not have a word to say."""
    if not shutil.which(args[0]):
        return skip(name, f"no {args[0]}")
    r = subprocess.run(args, capture_output=True, text=True)
    said = [l for l in r.stderr.splitlines() if l.strip() and not any(q in l for q in quiet)]
    missing = lost(r.stdout if made is None else open(made).read()) if made != "" else []
    check(name, r.returncode == 0 and not said and not missing, "; ".join(said)[:300] or (f"missing {missing}" if missing else "no complaints, all words"))


made = {ext: make("mk.md", f"mk.{ext}") for ext in ["rst", "adoc", "man", "ms", "dbk", "xhtml", "tex", "textile", "typ", "org", "mediawiki", "dokuwiki", "jira", "ipynb", "opml"]}
judged("Asciidoctor reads our AsciiDoc", ["asciidoctor", "-w", "-v", "-o", "mk.adoc.html", "mk.adoc"], "mk.adoc.html")
judged("groff reads our manual", ["groff", "-t", "-man", "-Tutf8", "-ww", "mk.man"])
judged("groff reads our ms", ["groff", "-t", "-ms", "-Tutf8", "-ww", "mk.ms"], quiet=["font", "HTML"])
judged("mandoc reads our manual", ["mandoc", "-Tutf8", "-Werror", "mk.man"])
for ext in ["dbk", "xhtml", "opml"]:
    judged(f"xmllint reads our {ext}", ["xmllint", "--noout", f"mk.{ext}"], f"mk.{ext}")
judged("LaTeX sets our LaTeX", ["pdflatex", "-interaction=nonstopmode", "-draftmode", "mk.latin.tex"], "") if shutil.which("pdflatex") and open("mk.latin.tex", "w").write(open("mk.tex").read().replace("日本", "").replace("\\includegraphics", "% ")) else skip("LaTeX", "no pdflatex")
if module("docutils"):
    import docutils.core
    said = io.StringIO()
    page = docutils.core.publish_string(open("mk.rst").read(), writer="html5", settings_overrides={"warning_stream": said, "syntax_highlight": "none", "output_encoding": "unicode"})
    check("docutils reads our reStructuredText", not said.getvalue() and not lost(page), said.getvalue() or str(lost(page) or "no complaints, all words"))
if module("textile"):
    import textile
    page = textile.textile(open("mk.textile").read())
    check("textile reads our Textile", not lost(page), str(lost(page) or "all words"))
if module("typst"):
    import typst
    open("mk.nopic.typ", "w").write(re.sub(r"#image\([^)]*\)", "", open("mk.typ").read()))
    try:
        typst.compile("mk.nopic.typ", output="mk.typ.pdf")
        check("Typst sets our Typst", True, "a PDF")
    except Exception as e:
        check("Typst sets our Typst", False, str(e)[:300])
if module("nbformat"):
    import nbformat
    book = nbformat.read("mk.ipynb", 4)
    nbformat.validate(book)
    kinds = [c.cell_type for c in book.cells]
    check("nbformat reads our notebook", kinds == ["markdown", "code", "markdown"] and book.cells[1].source == 'def f(x):\n    return "*" + x', str(kinds))

if not shutil.which("pandoc"):
    skip("markup and references with pandoc", "it isn't installed")
else:
    readers = {"rst": "rst", "org": "org", "tex": "latex", "man": "man", "dbk": "docbook", "mediawiki": "mediawiki", "dokuwiki": "dokuwiki", "jira": "jira", "textile": "textile", "xhtml": "html", "ipynb": "ipynb", "opml": "opml"}
    for ext, kind in readers.items():
        got = pandoc(f"mk.{ext}", "-f", kind, "-t", "plain", "-s", "--wrap=none")
        missing = lost(got.stdout)
        check(f"pandoc reads our {ext}", got.returncode == 0 and not missing, got.stderr[:200] or str(missing or "all words"))
    # And what pandoc writes, read by us: nearly the same words in the same order.
    writers = {"rst": "rst", "org": "org", "tex": "latex", "adoc": "asciidoc", "man": "man", "dbk": "docbook5", "mediawiki": "mediawiki", "dokuwiki": "dokuwiki", "jira": "jira", "textile": "textile", "xhtml": "html4", "ipynb": "ipynb", "opml": "opml"}
    plain = words(pandoc("mk.md", "-f", "gfm", "-t", "plain", "--wrap=none").stdout)
    for ext, kind in writers.items():
        pandoc("mk.md", "-f", "gfm", "-t", kind, "-s", "-o", f"theirs.{ext}")
        if not make(f"theirs.{ext}", f"theirs.{ext}.md"):
            continue
        got = words(pandoc(f"theirs.{ext}.md", "-f", "gfm", "-t", "plain", "--wrap=none").stdout)
        alike = difflib.SequenceMatcher(None, plain, got, False).ratio()
        # Manuals have no word for some of this, so pandoc spells it out.
        check(f"we read the {ext} of pandoc", alike > (0.85 if ext == "man" else 0.93), f"{alike:.1%} of the words")

    # References: ours against pandoc's, field by field.
    open("lib.bib", "w").write(r"""@string{acm = "Association for " # {Computing Machinery}}
@article{goedel, author = {G{\"o}del, Kurt and van der Berg, Jan}, title = {On the {B}eauty of H\textsubscript{2}O and \emph{more}}, journal = {J. Things}, volume = 4, number = {2}, pages = {10--19}, year = 1999, month = feb, doi = {10.1000/a_b}}
@book{knuth, author = {Donald E. Knuth}, title = {The {\TeX}book}, publisher = {Addison-Wesley}, address = {Reading, Mass.}, year = 1984, edition = {Second}, isbn = {0-201-13447-0}}
@inproceedings{roe, author = {Roe, Ann and {W3C}}, title = {Fast sorting}, booktitle = {Proc. of Sorting}, editor = {Poe, Bo}, pages = {1--5}, publisher = acm, year = 2001}
@phdthesis{doe, author = {Doe, C. D.}, title = {A thesis}, school = {MIT}, year = 2010}
@misc{site, author = {Smith, Eve}, title = {A site}, url = {https://a.b/c_d?e=1&f=2}, year = 2020}
""")

    def plainly(v):
        if isinstance(v, dict):
            # The same names, split a little differently.
            if "family" in v or "literal" in v:
                return " ".join(plainly(v.get(k, "")) for k in ["dropping-particle", "non-dropping-particle", "family", "literal", "given"]).split()
            return {k: plainly(x) for k, x in v.items()}
        if isinstance(v, list):
            return [plainly(x) for x in v]
        return " ".join(re.sub(r"<[^>]*>", "", str(v)).replace("–", "-").replace("\xa0", " ").split()).lower()

    def works(text):
        return [plainly(w) for w in json.loads(text)]

    for ext in ["bib", "ris", "endnotexml", "csljson"]:
        make("lib.bib", f"ours.{ext}") if ext != "bib" else (make("lib.bib", "lib.json"), make("lib.json", "ours.bib"))
    theirs = works(pandoc("lib.bib", "-f", "bibtex", "-t", "csljson").stdout)
    mine = works(open("ours.csljson" if os.path.exists("ours.csljson") else "ours.json").read())
    keys = ["id", "author", "editor", "title", "container-title", "volume", "issue", "page", "issued", "publisher", "publisher-place", "DOI", "URL", "ISBN"]
    wrong = [(a["id"], k, a.get(k), b.get(k)) for a, b in zip(theirs, mine) for k in keys if a.get(k) != b.get(k)]
    check("we read BibTeX as pandoc does", len(theirs) == len(mine) == 5 and not wrong, str(wrong[:3] or "5 references, 14 fields each"))
    for ext, kind, less in [("bib", "bibtex", []), ("ris", "ris", ["issued", "publisher-place", "ISBN"]), ("endnotexml", "endnotexml", ["id", "editor", "page", "issue", "issued", "DOI", "URL", "ISBN"])]:
        got = works(pandoc(f"ours.{ext}", "-f", kind, "-t", "csljson").stdout)
        wrong = [(a["id"], k, a.get(k), b.get(k)) for a, b in zip(mine, got) for k in keys if k not in less and a.get(k) != b.get(k)]
        check(f"pandoc reads our {ext}", len(got) == 5 and not wrong, str(wrong[:3] or f"5 references, {len(keys) - len(less)} fields each"))
    open("ref.aux", "w").write("\\citation{*}\n\\bibstyle{plain}\n\\bibdata{ours}\n")
    if shutil.which("bibtex"):
        r = subprocess.run(["bibtex", "ref"], capture_output=True, text=True)
        check("BibTeX reads our BibTeX", r.returncode == 0 and "Warning" not in r.stdout and open("ref.bbl").read().count("\\bibitem") == 5, r.stdout[-300:] if r.returncode or "Warning" in r.stdout else "5 references, no warnings")
