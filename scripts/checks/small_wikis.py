"""Markup of smaller wikis, forums, journals and old books, against pandoc. Run by verify.py, which has the helpers."""


SMALL = {
    "creole": """= Top heading =
== Second

Some **bold**, //slanted// and **//both//** words text.
A second line \\\\ broken, http://a.b/c?d=1 and [[http://x.y|a link]] and [[http://bare.org]].

* one
* two
** inner
** inner b
* three
# first
# second

|=Head|=Other|
|cell 1|cell **2**|

{{{
raw **code**
}}}

----
Text with {{pic.png|a picture}} and {{{inline}}} end.
""",
    "twiki": """---+ Top heading
---++ Second

Some *bold*, _slanted_, __both__ and =mono= words, ==bold mono==.
A line %BR% broken [[http://x.y][a link]] end.

   * one
   * two
      * inner
   * three

   1. first
   1. second

| *Head* | *Other* |
| cell 1 | cell *2* |

<verbatim>
raw *code*
</verbatim>

---
Last <b>html</b> &amp; words.
""",
    "tikiwiki": """! Top heading
!! Second

Some __bold__, ''slanted'' and -+mono+- words, --gone--.
[http://x.y|a link] here.

* one
* two
** inner
* three

# first
# second

||Head|Other
cell 1|cell __2__||

{CODE(colors="python")}
raw __code__
{CODE}

----
Last ~np~__not bold__~/np~ words.
""",
    "vimwiki": """= Top heading =
== Second ==

Some *bold*, _slanted_ and `mono` words, ~~gone~~.
[[http://x.y|a link]] here.

* one
* two
    * inner
    * inner b
* three

1. first
2. second

| Head | Other |
|------|-------|
| cell 1 | cell *2* |

{{{python
raw *code*
}}}

----
Last words.
""",
    "t2t": """

= Top heading =
== Second ==

Some **bold**, //slanted//, __under__ and ``mono`` words, --gone--.
[a link http://x.y] here and [pic.png].

- one
- two
  - inner
- three


+ first
+ second


|| Head | Other |
| cell 1 | cell **2** |

```
raw **code**
```

% comment
--------------------
Last ""**not bold**"" words.
""",
    "bbcode": """[h1]Top[/h1]
Some [b]bold[/b], [i]slanted [u]under[/u][/i] and [s]gone[/s] words.
Second line [url=http://x.y]a link[/url] and [url]http://bare.org[/url].

[list]
[*]one
[*]two [b]x[/b]
[/list]
[list=1][*]first[*]second[/list]
[quote=Ann]said é[/quote]
[code]raw [b]code[/b]
line 2[/code]
[img]http://a.b/c.png[/img] [color=red]red[/color] [unknown] end
[table][tr][td]a[/td][td]b[/td][/tr][/table]
""",
}
SCHOLAR = """---
title: A Study
author: Ann Bee
---

# First

Some **bold**, *slant*, `code_x`, ~~gone~~ H~2~O and x^2^ with a [link](https://a.b/?c=1&d=2).

1. one
2. two

- a
- b
    - inner

> quoted words

```python
if a < b:
    print("*")
```

## Deeper

| h | k |
|---|---|
| 1 | 2 |

A note.[^1] End é 日.

[^1]: The *note*.
"""

if shutil.which("pandoc"):
    def in_pandoc(path, kind, to="plain"):
        return subprocess.run(["pandoc", path, "-f", kind, "-t", to, "--wrap=none", "--no-highlight"], capture_output=True, text=True, encoding="utf-8").stdout

    bare_words = lambda t: re.findall(r"[^\W_]+", t.replace("₂", "2").replace("²", "2"))
    for kind, text in SMALL.items():
        name = f"small.{kind}"
        open(name, "w", encoding="utf-8").write(text)
        if not make(name, f"{name}.md"):
            continue
        ours = in_pandoc(f"{name}.md", "gfm")
        if kind == "bbcode":
            # Nobody here reads it, so these words are told.
            said = open(f"{name}.md", encoding="utf-8").read()
            want = ["# Top\n", "**bold**", "[a link](http://x.y)", "- one\n- two **x**", "1. first\n2. second", "> said é", "raw [b]code[/b]\nline 2", "![](http://a.b/c.png)", "| a | b |"]
            lost = [w for w in want if w not in said]
            check("bbcode opens", not lost, str(lost or "all of it"))
            continue
        theirs = in_pandoc(name, kind)
        check(f"we read {kind} as pandoc does", bare_words(ours) == bare_words(theirs) and len(bare_words(ours)) > 25, f"{len(bare_words(ours))} words")
        # The same shape too: as many of every kind of block.
        shape = lambda path, kind: {t: len(re.findall(f"<{t}[ >]", in_pandoc(path, kind, "html"))) for t in ["h1", "h2", "ul", "ol", "li", "strong", "em", "pre", "a", "table", "td", "hr"]}
        a, b = shape(f"{name}.md", "gfm"), shape(name, kind)
        # Some of these have no heads for their tables, which Markdown needs.
        off = {t: (a[t], b[t]) for t in a if a[t] != b[t] and t not in (("td", "strong") if kind in ("tikiwiki", "twiki", "creole") else ())}
        check(f"we give {kind} the shape that pandoc does", not off, str(off or "headings, lists, tables, code and links"))
    open("scholar.md", "w", encoding="utf-8").write(SCHOLAR)
    for kind in ["jats", "tei"]:
        subprocess.run(["pandoc", "-s", "scholar.md", "-t", kind, "-o", f"scholar.{kind}"], check=True)
        if make(f"scholar.{kind}", f"scholar-{kind}.md"):
            said = open(f"scholar-{kind}.md", encoding="utf-8").read()
            want = ["# A Study\n", "Ann Bee", "## First", "**bold**", "*slant*", "`code_x`", "~~gone~~", "H₂O", "x²", "[link](https://a.b/?c=1&d=2)", "1. one\n2. two", "- a\n- b\n  - inner", "> quoted words", "if a < b:\n    print(", "### Deeper", "| 1 | 2 |", "The *note*.", "End é 日."]
            lost = [w for w in want if w not in said]
            check(f"we read the {kind} of pandoc", not lost, str(lost or "all of it"))
else:
    skip("smaller wikis with pandoc", "it isn't installed")

# Calibre's web page in a ZIP, and its plain words in one.
if shutil.which("ebook-convert"):
    open("zipped.html", "w").write("<html><body><h1>Top</h1><p>One <b>two</b> three</p><h2>Next</h2><p>Last words</p></body></html>")
    for ext in ("htmlz", "txtz"):
        subprocess.run(["ebook-convert", "zipped.html", f"zipped.{ext}"], capture_output=True, env={**os.environ, "QTWEBENGINE_DISABLE_SANDBOX": "1"})
        if not os.path.exists(f"zipped.{ext}"):
            skip(f"{ext} from Calibre", "it wrote none")
        elif make(f"zipped.{ext}", f"{ext}.md"):
            said = open(f"{ext}.md").read()
            check(f"{ext} from Calibre opens", all(w in said for w in ("Top", "two", "Last words")) and (ext == "txtz" or "**two**" in said and "# Top" in said), repr(said[:80]))
else:
    skip("htmlz and txtz", "Calibre isn't here")
