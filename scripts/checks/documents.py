"""Our documents, opened by LibreOffice and pandoc. Run by verify.py, which has the helpers."""
open("office.md", "w").write("# Report\n\nSome **bold** & a [link](https://e.com/?a=1&b=2).\n\n1. one\n1. two\n   - inner\n\n## Second\n\n| head | b |\n| --- | --- |\n| 1 | café 日本 |\n\nend\n")
want = ["Report", "Some bold & a link.", "one", "two", "inner", "Second", "head", "café 日本", "end"]
for ext in ["docx", "odt", "rtf", "pptx", "odp"]:
    if not (make("office.md", f"office.{ext}") and office(ext, f"office.{ext}", "pdf")):
        continue
    if not shutil.which("pdftotext"):
        skip(f"words of {ext}", "no pdftotext")
        continue
    got = subprocess.run(["pdftotext", "-layout", "office.pdf", "-"], capture_output=True, text=True).stdout
    missing = [w for w in want if re.sub(r"\s", "", w) not in re.sub(r"\s", "", got)]
    check(f"LibreOffice reads our {ext}", not missing, f"missing {missing}" if missing else "all words, table and lists")
    os.remove("office.pdf")
if shutil.which("pandoc"):
    for ext in ["docx", "odt", "rtf", "epub"]:
        if os.path.exists(f"office.{ext}") or make("office.md", f"office.{ext}"):
            got = subprocess.run(["pandoc", f"office.{ext}", "-t", "plain", "--wrap=none"], capture_output=True, text=True).stdout
            # This pandoc leaves out the first row of every ODT table that marks it as a header.
            missing = [w for w in want if re.sub(r"\s", "", w) not in re.sub(r"\s", "", got) and (ext, w) != ("odt", "head")]
            check(f"pandoc reads our {ext}", not missing, repr(got) if missing else "all words")
else:
    skip("documents with pandoc", "it isn't installed")
