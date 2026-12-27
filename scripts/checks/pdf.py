"""PDFs: ours read by others, and others' read by ours. Run by verify.py, which has the helpers."""
import csv, difflib


def words(path):
    """What Poppler reads."""
    return re.findall(r"\S+", subprocess.run(["pdftotext", "-raw", path, "-"], capture_output=True, text=True, encoding="utf-8").stdout)


def same_words(name, path, least=0.99):
    out = path + ".txt"
    if not make(path, out):
        return
    a, b = re.findall(r"\S+", open(out, encoding="utf-8").read()), words(path)
    m = difflib.SequenceMatcher(None, a, b, autojunk=False)
    odd = [(a[i:j][:4], b[k:l][:4]) for t, i, j, k, l in m.get_opcodes() if t != "equal"][:3]
    check(name, len(b) > 0 and m.ratio() >= least, f"{m.ratio():.3f} of {len(b)} words {ascii(odd) if odd else ''}")


long = "The quick brown fox jumps over the lazy dog, again and again, so that this text needs some lines and shows how a paragraph breaks between pages. "
text = f"""# Een verslag, “naïef” café

Dit is een **vet woord**, een *schuin*, ***allebei***, `code é`, ~~weg~~ en [een link](https://example.org/a?q=é). Ελληνικά, Русский язык, Հայերեն, ქართული, Tiếng Việt → ≤ 😀.

## Lists

1. First
2. {long}
   - nested **bullet**
     - third level

> A quote with *style*

```
def f(x):
    return x
```

| Name | Amount | Note |
|:--|--:|:-:|
| Aaa | 12.50 | centred |
| {long} | 3 | {long} |

### 日本語の文章、漢字とカナ

""" + "\n\n".join(f"Paragraph {i}. {long * 2}" for i in range(40))
open("doc.md", "w", encoding="utf-8").write(text)
rows = [["id", "first name", "street", "e-mail", "amount", "remarks"]] + [[str(i), "Jean-Baptiste", f"Kerkstraat {i}", f"someone.{i}@example.org", f"{i * 1.25:.2f}", "a remark that is rather long " * (i % 3)] for i in range(300)]
csv.writer(open("rows.csv", "w", newline="")).writerows(rows)
csv.writer(open("wide.csv", "w", newline="")).writerows([[f"r{r}c{c}" for c in range(50)] for r in range(40)])
made = [make("doc.md", "doc.pdf"), make("rows.csv", "rows.pdf"), make("wide.csv", "wide.pdf")]

if all(made) and shutil.which("pdftotext"):
    squeezed = lambda s: re.sub(r"\s+", "", s)
    seen = squeezed(" ".join(words("doc.pdf")))
    want = [squeezed(re.sub(r"[*`~]", "", s)) for s in ("Een verslag, “naïef” café", "Dit is een vet woord, een schuin, allebei, code é, weg en een link.", "Ελληνικά, Русский язык, Հայերեն, ქართული, Tiếng Việt → ≤ 😀.", "日本語の文章、漢字とカナ", "def f(x):", "Paragraph 39. " + long)]
    check("document -> pdf, as Poppler reads it", all(w in seen for w in want), ascii([w for w in want if w not in seen])[:200])
    said = subprocess.run(["pdftotext", "-layout", "doc.pdf", "-"], capture_output=True, text=True).stderr
    check("Poppler has nothing to say about it", not said, said[:200])
    fonts = [r.split() for r in subprocess.run(["pdffonts", "doc.pdf"], capture_output=True, text=True).stdout.splitlines()[2:]]
    check("its letters are inside", all(r[-5] == "yes" for r in fonts if "Heisei" not in r[0]), repr([r[0] for r in fonts]))
    seen = words("rows.pdf")
    check("table -> pdf, every cell", all(any(w in c for w in [r[3]]) for r in rows[1:] for c in [" ".join(seen)]) and seen.count("e-mail") == int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", "rows.pdf"], capture_output=True, text=True).stdout)[1]), "and its first row on every page")
    seen = set(words("wide.pdf"))
    check("fifty columns, in parts", all(f"r{r}c{c}" in seen for r in range(40) for c in range(50)))
    for path in ["doc.pdf", "rows.pdf", "wide.pdf"]:
        same_words(f"{path}, read again", path)
else:
    skip("PDFs as Poppler reads them", "it isn't installed")

if all(made) and module("pikepdf"):
    import pikepdf
    for path in ["doc.pdf", "rows.pdf", "wide.pdf"]:
        with pikepdf.open(path) as f:
            said = f.check_pdf_syntax() if hasattr(f, "check_pdf_syntax") else f.check()
            check(f"{path} is sound to qpdf", not said, repr(said)[:200])
    with pikepdf.open("doc.pdf") as f:
        links = [str(a.A.URI) for p in f.pages for a in p.get("/Annots", [])]
        with f.open_outline() as o:
            heads = [(o.root[0].title, [(c.title, [d.title for d in c.children]) for c in o.root[0].children])]
        check("pdf keeps links and headings", links == ["https://example.org/a?q=%C3%A9"] and heads == [("Een verslag, “naïef” café", [("Lists", ["日本語の文章、漢字とカナ"])])], ascii((links, heads)))

if all(made) and module("pypdfium2"):
    import pypdfium2
    f = pypdfium2.PdfDocument("doc.pdf")
    seen = f[0].get_textpage().get_text_range()
    check("pdf opens in pdfium, the engine of Chrome", "Een verslag" in seen and "Ελληνικά, Русский язык" in seen, ascii(seen[:80]))

# --- PDFs by others, read by us ---
if shutil.which("pdftotext"):
    if shutil.which("soffice") and make("doc.md", "their.docx"):
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "their.docx"], capture_output=True)
        if os.path.exists("their.pdf"):
            same_words("pdf by LibreOffice -> text", "their.pdf")
    if module("reportlab"):
        from reportlab.pdfgen import canvas
        for name, how in {"packed": 1, "plain": 0}.items():
            c = canvas.Canvas(f"rl-{name}.pdf", pageCompression=how)
            t = c.beginText(50, 780)
            t.setFont("Times-Roman", 12)
            for line in ["Héllo wörld, “quoted” – €12", "Second line (with) a \\ in it"]:
                t.textLine(line)
            c.drawText(t)
            c.setFont("Helvetica-Bold", 14)
            c.drawString(50, 600, "Bold title")
            c.drawRightString(500, 600, "Right 12.50")
            c.rotate(90)
            c.drawString(100, -300, "Up the side")
            c.showPage()
            c.drawString(50, 700, "Page two")
            c.save()
            same_words(f"pdf by ReportLab, {name} -> text", f"rl-{name}.pdf", 1)
    if module("fpdf") and os.path.exists("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"):
        from fpdf import FPDF
        f = FPDF()
        f.add_page()
        f.add_font("L", "", "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf")
        f.set_font("L", size=14)
        f.multi_cell(0, 8, "Ünïcode: Ελλάδα и Россия. " * 8)
        f.output("fpdf.pdf")
        same_words("pdf by fpdf, letters by number -> text", "fpdf.pdf", 1)
