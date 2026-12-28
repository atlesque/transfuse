"""PostScript pictures, written here and by other programs, next to what Ghostscript makes of them. Run by verify.py, which has the helpers."""
gs = shutil.which("gs")

SAMPLES = {
    # Shapes, lines, dashes, corners, clipping and saving.
    "shapes": """
2 setlinewidth 1 0 0 setrgbcolor 20 20 60 40 rectfill 0 setgray 20 20 60 40 rectstroke
gsave 120 50 translate 30 rotate 1 .5 scale 0 0 30 0 360 arc closepath gsave .2 .6 .9 setrgbcolor fill grestore stroke grestore
8 setlinewidth 0 1 2 { dup setlinejoin dup setlinecap 60 mul 20 add dup 100 moveto dup 20 add 140 lineto 40 add 100 lineto stroke } for
3 setlinewidth [12 4 2 4] 3 setdash 20 160 moveto 100 200 150 120 190 165 curveto stroke [] 0 setdash
gsave newpath 250 50 40 0 360 arc 250 50 20 0 360 arcn clip 0 1 40 { /i exch def i 40 div dup 1 exch sub 0 setrgbcolor 205 i 2.3 mul add 5 2.4 90 rectfill } for grestore
newpath 210 110 moveto 270 110 270 170 15 arct 270 170 lineto 210 170 lineto closepath 0 .5 0 setrgbcolor fill
newpath 220 180 moveto 40 0 rlineto -30 -25 rlineto 10 40 rlineto 10 -40 rlineto closepath .5 0 .5 setrgbcolor eofill
save /x 5 def restore /x where { pop 1 0 0 setrgbcolor 0 0 300 200 rectfill } if""",
    # The language itself: whatever it works out becomes bars.
    "language": """
/bar { /h exch def /n n 1 add def n 11 mul 10 add 10 8 h rectfill } def /n 0 def 0 0 .6 setrgbcolor
7 3 add bar 100 7 idiv 5 mul bar 100 7 mod 10 mul bar 2 5 exp bar 90 sin 40 mul bar 1 1 atan bar (abc) length 20 mul bar
[ 10 20 30 ] { bar } forall << /a 25 /b 45 >> begin a bar b bar end 1 2 3 4 5 3 -1 roll 10 mul bar clear
(12 34) cvx exec add bar { stop } stopped { 33 } { 1 } ifelse bar { 1 0 div } stopped { 44 } if bar clear
(key=value) (=) search { length 10 mul bar pop length 10 mul bar } if 16#40 bar 3.99 cvi 10 mul bar -3.5 round neg 10 mul bar
/s 5 string def 65 s cvs length 25 mul bar 0 1 1 10 { add } for bar 0 { 1 add dup 37 ge { exit } if } loop bar
/f { dup 1 le { pop 1 } { dup 1 sub f mul } ifelse } bind def 4 f bar""",
    # Fonts of its own, and the edges of letters.
    "letters": """
/Own 10 dict def Own begin /FontType 3 def /FontMatrix [.01 0 0 .01 0 0] def /FontBBox [0 0 100 100] def /Encoding 256 array def 0 1 255 { Encoding exch /.notdef put } for
Encoding 97 /box put Encoding 98 /ring put /Procs << /.notdef {} /box { 10 0 80 80 rectfill } /ring { 50 40 40 0 360 arc 50 40 20 360 0 arcn fill } >> def
/BuildGlyph { exch /Procs get exch get 100 0 0 0 100 100 setcachedevice exec } def /BuildChar { 1 index /Encoding get exch get 1 index /BuildGlyph get exec } def end
/Own Own definefont pop .8 0 0 setrgbcolor /Own 40 selectfont 10 140 moveto (abab) show 5 0 (ab) ashow (ab) stringwidth pop 3 div 0 rmoveto (a) show
/Helvetica findfont [30 0 10 30 0 0] makefont setfont 0 setgray 10 90 moveto (Slanted) show
/Helvetica-Bold 60 selectfont 10 30 moveto (Edge) true charpath gsave 0 .6 .8 setrgbcolor fill grestore 1.5 setlinewidth stroke
gsave 170 30 moveto (Cut) false charpath clip 0 4 120 { dup 120 div 0 1 index 1 exch sub setrgbcolor 170 add 20 4 80 rectfill } for grestore
/Courier 14 selectfont 150 100 moveto 0 .4 0 setrgbcolor (one two) { pop 32 eq { 0 -14 rmoveto } if } exch kshow""",
    # Colours of every kind, and pictures.
    "colours": """
/w { /x exch def x 20 mul 10 add 150 18 40 rectfill } def
.5 setgray 0 w .3 .8 .9 sethsbcolor 1 w 1 0 0 .2 setcmykcolor 2 w [/Indexed /DeviceRGB 1 <ff800000ff80>] setcolorspace 1 setcolor 3 w 0 setcolor 4 w
[/Separation /Gold /DeviceCMYK { dup .3 mul exch dup .8 mul exch 0 mul 0 4 1 roll exch }] setcolorspace .7 setcolor 5 w
gsave 10 80 translate 60 60 scale 4 4 8 [4 0 0 -4 0 4] <004080c04080c0ff80c0ff00c0ff0040> image grestore
gsave 80 80 translate 60 60 scale 2 2 8 [2 0 0 2 0 0] {<ff000000ff000000ffffff00>} false 3 colorimage grestore
gsave 150 80 translate 60 60 scale .8 .2 0 setrgbcolor 8 8 true [8 0 0 -8 0 8] {<3c42a581a599423c>} imagemask grestore
gsave 220 80 translate 60 60 scale /DeviceRGB setcolorspace << /ImageType 4 /Width 4 /Height 1 /BitsPerComponent 8 /ImageMatrix [4 0 0 1 0 0] /Decode [0 1 0 1 0 1] /MaskColor [255 255 255] /DataSource (\\377\\377\\377\\000\\200\\377\\377\\377\\377\\377\\100\\000) >> image grestore
gsave 10 10 translate 60 60 scale /DeviceGray setcolorspace << /ImageType 1 /Width 8 /Height 8 /BitsPerComponent 1 /ImageMatrix [8 0 0 8 0 0] /Decode [1 0] /DataSource currentfile /ASCIIHexDecode filter /RunLengthDecode filter >> image
07 aa55 aa55 aa55 aa55 80 >
grestore gsave 80 10 translate 60 60 scale /DeviceRGB setcolorspace << /ImageType 3 /InterleaveType 3 /DataDict << /ImageType 1 /Width 2 /Height 2 /BitsPerComponent 8 /ImageMatrix [2 0 0 2 0 0] /Decode [0 1 0 1 0 1] /DataSource <ff0000 00ff00 0000ff ff00ff> >>
/MaskDict << /ImageType 1 /Width 4 /Height 4 /BitsPerComponent 1 /ImageMatrix [4 0 0 4 0 0] /Decode [0 1] /DataSource <90000090> >> >> image grestore""",
    # Patterns, and colours that run into each other in all seven ways.
    "running": """
/two << /FunctionType 2 /Domain [0 1] /C0 [1 .2 0] /C1 [0 .3 1] /N 1 >> def
/three << /FunctionType 3 /Domain [0 1] /Bounds [.4] /Encode [0 1 1 0] /Functions [two two] >> def
/sampled << /FunctionType 0 /Domain [0 1] /Range [0 1 0 1 0 1] /Size [3] /BitsPerSample 8 /DataSource <ff0000 00ff00 0000ff> >> def
gsave 10 130 80 60 rectclip << /ShadingType 2 /ColorSpace /DeviceRGB /Coords [20 0 80 20] /Function three /Extend [true true] >> shfill grestore
<< /ShadingType 3 /ColorSpace /DeviceRGB /Coords [130 170 5 150 160 30] /Function sampled /Extend [true false] >> shfill
gsave 200 130 translate << /ShadingType 1 /ColorSpace /DeviceRGB /Domain [0 1 0 1] /Matrix [80 0 0 60 0 0] /Function << /FunctionType 0 /Domain [0 1 0 1] /Range [0 1 0 1 0 1] /Size [2 2] /BitsPerSample 8 /DataSource <ff0000 00ff00 0000ff ffff00> >> >> shfill grestore
<< /ShadingType 4 /ColorSpace /DeviceRGB /DataSource [0 10 70 1 0 0 0 80 70 0 1 0 0 45 120 0 0 1 1 100 120 1 1 0] >> shfill
<< /ShadingType 5 /ColorSpace /DeviceRGB /VerticesPerRow 2 /DataSource [110 70 1 0 0 180 70 0 1 0 110 95 0 0 1 180 95 1 1 1 120 120 0 0 0 170 120 1 0 1] >> shfill
<< /ShadingType 6 /ColorSpace /DeviceRGB /DataSource [0 200 70 190 85 210 105 200 120 220 130 250 110 280 120 290 105 270 85 280 70 250 60 220 80 1 0 0 0 1 0 0 0 1 1 1 0] >> shfill
gsave << /PatternType 1 /PaintType 1 /TilingType 1 /BBox [0 0 10 10] /XStep 12 /YStep 12 /PaintProc { pop .9 .5 0 setrgbcolor 0 0 6 6 rectfill 0 .3 .6 setrgbcolor 8 8 2 0 360 arc fill } >> [1 .2 0 1 0 0] makepattern setpattern 10 10 80 50 rectfill grestore
gsave << /PatternType 1 /PaintType 2 /TilingType 1 /BBox [0 0 8 8] /XStep 8 /YStep 8 /PaintProc { pop 1 setlinewidth 0 0 moveto 8 8 lineto stroke } >> matrix makepattern [/Pattern /DeviceRGB] setcolorspace 0 .5 0 4 -1 roll setcolor 150 35 25 0 360 arc fill grestore
gsave << /PatternType 2 /Shading << /ShadingType 2 /ColorSpace /DeviceRGB /Coords [200 0 280 0] /Function two >> >> matrix makepattern setpattern /Helvetica-Bold 50 selectfont 195 15 moveto (Aa) show grestore""",
}

if module("numpy") and module("PIL"):
    import numpy as np
    from PIL import Image

    for name, body in SAMPLES.items():
        open(f"{name}.eps", "w").write("%!PS-Adobe-3.0 EPSF-3.0\n%%BoundingBox: 0 0 300 200\n%%EndComments\n" + body.strip() + "\nshowpage\n%%EOF\n")

    # Files from other programs: pictures in every packing, and drawings with their own fonts.
    y, x = np.mgrid[0:90, 0:140]
    photo = Image.fromarray(np.dstack([x * 255 // 139, y * 255 // 89, (x + y) % 256]).astype(np.uint8))
    photo.save("photo.png")
    photo.save("pillow.eps")
    photo.convert("CMYK").save("pillow-ink.eps")
    if shutil.which("convert"):
        for kind, more in [("eps2", ["-compress", "JPEG", "-quality", "95"]), ("eps2", ["-compress", "RLE"]), ("eps3", ["-compress", "LZW"]), ("eps3", ["-compress", "Zip"]), ("eps", []), ("epi", [])]:
            subprocess.run(["convert", "photo.png", *more, f"{kind}:magick-{kind}-{more[1].lower() if more else 'plain'}.eps"], capture_output=True)
        # With a small picture beside it, the way Windows programs save them.
        subprocess.run(["convert", "photo.png", "ept:magick-windows.eps"], capture_output=True)
    if gs:
        subprocess.run([gs, "-q", "-dNOPAUSE", "-dBATCH", "-dEPSCrop", "-sDEVICE=eps2write", "-sOutputFile=ghostscript.eps", "letters.eps"], capture_output=True)
        subprocess.run([gs, "-q", "-dNOPAUSE", "-dBATCH", "-dEPSCrop", "-sDEVICE=pdfwrite", "-sOutputFile=running.pdf", "running.eps"], capture_output=True)
        subprocess.run([gs, "-q", "-dNOPAUSE", "-dBATCH", "-dEPSCrop", "-sDEVICE=pdfwrite", "-sOutputFile=letters.pdf", "letters.eps"], capture_output=True)
        if shutil.which("pdftops"):
            for level in ["-level2", "-level3"]:
                subprocess.run(["pdftops", level, "-eps", "running.pdf", f"poppler{level}.eps"], capture_output=True)
            # Letters by number, two bytes each.
            open("numbers.md", "w").write("# Größe\n\nLetters by number, čšž and **bold** ones.\n")
            if make("numbers.md", "numbers.pdf"):
                subprocess.run(["pdftops", "-level3", "-eps", "numbers.pdf", "poppler-numbers.eps"], capture_output=True)
            subprocess.run(["pdftops", "-eps", "letters.pdf", "poppler-letters.eps"], capture_output=True)
    if shutil.which("soffice"):
        open("drawn.svg", "w").write('<svg xmlns="http://www.w3.org/2000/svg" width="300" height="200"><defs><linearGradient id="g"><stop offset="0" stop-color="#e40"/><stop offset="1" stop-color="#04e"/></linearGradient></defs><rect x="10" y="10" width="120" height="80" fill="url(#g)"/><circle cx="200" cy="60" r="40" fill="#2a6" stroke="#000" stroke-width="4"/><text x="20" y="160" font-size="36" font-family="Liberation Serif">Written ÄÖ</text></svg>')
        subprocess.run(["soffice", "--headless", "--convert-to", "eps", "drawn.svg"], capture_output=True, timeout=180)
        if os.path.exists("drawn.eps"):
            os.rename("drawn.eps", "libreoffice.eps")

    if not gs:
        skip("eps next to Ghostscript", "it isn't installed")
    for path in sorted(f for f in os.listdir(".") if f.endswith(".eps")):
        name = path[:-4]
        if not make(path, f"{name}.png"):
            continue
        if not gs:
            continue
        ours = Image.open(f"{name}.png").convert("RGB")
        text = open(path, "rb").read().decode("latin1")
        box = re.search(r"%%HiResBoundingBox:\s*([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)", text) or re.search(r"%%BoundingBox:\s*([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)", text)
        dense = 72 * max(ours.width / (float(box[3]) - float(box[1])), ours.height / (float(box[4]) - float(box[2])))
        said = subprocess.run([gs, "-q", "-dNOPAUSE", "-dBATCH", "-dSAFER", "-dUseFastColor", "-dEPSCrop", f"-r{dense}", "-dTextAlphaBits=4", "-dGraphicsAlphaBits=4", "-sDEVICE=png16m", f"-sOutputFile={name}-gs.png", path], capture_output=True, text=True)
        if not os.path.exists(f"{name}-gs.png"):
            skip(f"{path} next to Ghostscript", "it can't draw it: " + said.stdout.strip()[:80])
            continue
        theirs = Image.open(f"{name}-gs.png").convert("RGB")
        near = abs(ours.width - theirs.width) < 4 and abs(ours.height - theirs.height) < 4
        a, b = (np.asarray(one.resize((ours.width // 6, ours.height // 6), Image.BOX)).astype(int) for one in [ours, theirs])
        off = np.abs(a - b)
        # A thin line can fall a little to the side, so single spots may differ, but no surface. Fonts that are only named look a little different.
        check(f"{path} -> png, as Ghostscript draws it", near and off.mean() < 6 and (off.max(-1) > 60).mean() < (0.05 if name == "letters" else 0.01), f"{off.mean() / 2.55:.2f}% off, {(off.max(-1) > 60).mean() * 100:.2f}% of the sheet looks different")

    # A page meant for a printer is the same language.
    open("page.ps", "w").write("%!PS\n%%BoundingBox: 0 0 300 200\n" + SAMPLES["shapes"].strip() + "\nshowpage\nshowpage\n%%EOF\n")
    if make("page.ps", "page-ps.png") and make("shapes.eps", "page-eps.png"):
        check("the first page of a PS file is drawn", open("page-ps.png", "rb").read() == open("page-eps.png", "rb").read())
