# Transfuse

Convert files on your own device. Transfuse runs in the browser without uploading anything, as a native app on macOS and Linux, and as a command-line tool. All of them share one codebase, written in [Blood](https://blood-lang.org/).

**Try it: [transfuse.atlesque.dev](https://transfuse.atlesque.dev)**

![Transfuse with an SVG loaded: the file on the left, its picture printed in blood in the middle, and thirteen formats with their sizes and a choice of quality on the right](docs/transfuse.jpg)

The scene in the middle is your file. It starts as one body of liquid, 2,304 drops that move together. Open a file and the drops flow apart and print it. The file you have is on the left. What it can become is on the right, with the size of each.

## What it converts

| From | To |
|---|---|
| PNG, JPG, HEIC (iPhone photos), WEBP, GIF, TIFF, ICO, ICNS (Mac icons), BMP, TGA, QOI, PPM (and PGM, PBM, PAM) | any of the others, or PDF |
| MP4, MOV, MKV, WEBM, AVI, FLV, 3GP, MPG (also VOB), TS (also MTS and M2TS), Y4M and YUV (raw video), IVF, H264, H265, AV1, MJPEG, OGV (Theora), and moving GIF and PNG (APNG) | MP4, MOV, MKV, AVI, Y4M, YUV, a moving GIF or APNG, any of the sounds below, or the first picture |
| WMV | any of the sounds below |
| CUR, ANI and XCUR (mouse pointers), HDR (Radiance), PFM (float maps), FITS (astronomy), DDS (game textures), SGI, PCX, FF (Farbfeld), XPM, XBM, WBMP, RAS (Sun), DPX (film), SIX (Sixel, for terminals) | any of the pictures above and each other, or PDF |
| EPS and PS, EMF and WMF (drawings), EXR (OpenEXR), DCM (medical scans), XCF (GIMP), KRA (Krita), ORA (OpenRaster), ASEPRITE and PISKEL (pixel art) | any of the pictures above, or PDF |
| AVIF, JXL (JPEG XL), JXR (JPEG XR), JP2 (JPEG 2000), and the raw photos of cameras: DNG, CR2, CR3, NEF, ARW, RAF, ORF, RW2, PEF and about 20 more | any of the pictures above, or PDF |
| CIN (Cineon), PCD (Photo CD), PICT and MAC (early Macs), JNG, JLS (JPEG-LS), XWD, MIFF, VICAR, VIFF, VIPS, CALS, MSP, PIX, AVS, AAI, MTV, HRZ, OTB, RGF, SCR (ZX Spectrum), MPO | any of the pictures above, or PDF |
| SVG, SVGZ (zipped SVG), PSD (Photoshop, also PSB) | any of the pictures above, or PDF. An SVG and an SVGZ become each other |
| XLSX, ODS, FODS, CSV, TSV, JSON, JSONL, YAML, TOML, INI, XML, TOON, BSON, NBT and SNBT (Minecraft), VCF (contacts), ICS (calendars) | any of the others, a PDF, or a Markdown table |
| BIB (BibTeX and BibLaTeX), RIS, CSL JSON, EndNote XML (references) | any of the others, or any of the tables above. A table with titles or authors also becomes references |
| XLS (Excel before 2007), SQLite, JSON with comments, GeoJSON, PBF (OpenStreetMap), HAR (web traffic), DBF, DIF, WK1 (Lotus 1-2-3) | any of the tables above, a PDF, or a Markdown table |
| MP3, M4A (AAC, HE-AAC or Apple Lossless), OGG (Vorbis or FLAC), OPUS, FLAC, WAV, AIFF, AU, QOA, CAF (Apple), W64 and RF64 (large WAV), TTA (True Audio), VOC, 8SVX, GSM, SPH (speech research) | any of the others, or a ringtone |
| RTTTL and Nokia ringtones | any of the sounds above |
| AC3 and EAC3 (Dolby), WMA, AMR (phone recordings), APE (Monkey's Audio), WV (WavPack), MP2, SPX (Speex), DSF and DFF (DSD) | any of the sounds above |
| SF (IRCAM), AVR, PAF, PVF, SOX, HCOM, G722, ADX, VAG, AST, BRSTM, BCSTM, BFSTM, AUD (Westwood), DFPWM (old computers and consoles) | any of the sounds above |
| MOD, S3M, XM, IT, MPTM, MTM, MED, 669, STM, ULT, OKT, FAR (tracker music), MID (MIDI) | any of the sounds above |
| DOCX, ODT, RTF, EPUB, FB2 (FictionBook), PPTX, ODP, HTML, XHTML, Markdown, RST (reStructuredText), TEX (LaTeX), ORG, ADOC (AsciiDoc), IPYNB (Jupyter notebooks), MediaWiki, DokuWiki, Jira and Textile (wikis), DBK (DocBook), OPML (outlines), MAN and MS (Unix manuals) | any of the others, TYP (Typst), PDF or plain text |
| DOC and PPT (Word and PowerPoint before 2007), PAGES (Apple), ABW (AbiWord), HWP and HWPX (Hangul), MOBI and AZW3 (Kindle), CHM (Windows help), EML and MSG (e-mail), HTMLZ and TXTZ, JATS (scientific papers), TEI (editions), BBCode, and the wikis Creole, TWiki, Tiki, Vimwiki and txt2tags | any of the documents above, PDF or plain text |
| PDF | plain text |
| SRT, VTT, ASS, SSA, SUB (MicroDVD, SubViewer and MPsub), MPL2, LRC (song words), SBV, SAMI, TTML, SCC (American TV captions) | any of the others, or plain text |
| JSS (JACOsub), RT (RealText), AQT, PJS, VPlayer, STL (Spruce), SubViewer 1, and TED's captions | any of the subtitles above, or plain text |
| ZIP (also JAR, APK, IPA and XPI), TAR, TGZ, TBZ2, TXZ, TZST, GZ, BZ2, XZ, ZST, 7Z, RAR, LZH | ZIP, TAR, TGZ, TBZ2, TXZ or TZST. One file by itself also GZ, BZ2, XZ or ZST |
| CBZ, CBR, CB7, CBT (comic books) | PDF, or any of the archives above |
| DJVU (scanned books) | PDF, CBZ, or the words as plain text |
| TTF, OTF, WOFF, WOFF2, TTC (font collections), PFB and PFA (PostScript Type 1), DFONT (early Mac OS X) | TTF, OTF, WOFF or WOFF2 |
| GLB and GLTF, STL, OBJ, 3MF, PLY, DAE (Collada), X3D, WRL (VRML), AMF, OFF | any of the others, or a PNG or JPG of the model |
| STEP (CAD), IFC (buildings), FBX, USD and USDZ, 3DS, KMZ (Google Earth), X3DB, VOX (MagicaVoxel), MD2 and MD3 (Quake II and III), SMD (Half-Life), MS3D (MilkShape), LWO (LightWave), AC (AC3D), ASE and ASK (3D Studio), ZAE and IFCZIP | any of the 3D models above, or a PNG or JPG |
| XYZ, PCD (loose points) | PLY, GLB, GLTF, OBJ, OFF, or a PNG or JPG |

HEIC photos come out the right way up, in standard sRGB colours. Transparency is kept; depth maps and extra pictures in the same file are left out. MP3, M4A, OGG, OPUS and HEIC come in three qualities: small, good and best. For stereo music, MP3 uses 128, 192 or 320 kbit/s. M4A and OGG use what the sound needs, for most music around 100, 160 or 240 kbit/s. OPUS does too, around 85, 140 or 240, and always at 48,000 samples a second. HE-AAC is only read: an M4A is saved as ordinary AAC. All of these save mono or stereo, so surround sound is mixed down. JPG, HEIC, MP3, M4A, OGG, OPUS and GIF lose some detail by design, and an ICO is at most 256 pixels wide. A JPG goes into a PDF unchanged. A GIF that moves keeps all its pictures as a film, and only the first as another picture. TIFFs keep their first page and workbooks their first sheet. Songs keep their title, artist, album, other tags and one cover picture. Documents keep their text, headings, lists, tables and links, but not their pictures or page layout.

Sizes are shown before you convert. Small files are simply converted, so those sizes are exact. For large pictures Transfuse converts a few strips and works out the rest, which it marks as "about". On our test photos most came within 5%, HEIC about 10% too high, WEBP about 12% and GIF about 19%. The size of an MP3 is always exact; for longer M4A, OGG and OPUS files it was within about 5%.

## Its own HEIC, MP3, M4A, OGG and OPUS

Blood can't read or write these yet, so Transfuse does it itself, in Blood.

- **Reading** ([`hevc.blood`](core/hevc.blood), [`heic.blood`](core/heic.blood), [`mp3.blood`](core/mp3.blood)): pictures from 60 different x265 settings decode to exactly the pixels they should, and MP3 sound is at most 1 step in 32,768 away from ffmpeg's.
- **Reading AVIF** ([`av1.blood`](core/av1.blood), [`av1_block.blood`](core/av1_block.blood), [`av1_guess.blood`](core/av1_guess.blood), [`av1_finish.blood`](core/av1_finish.blood)): about 1,300 pictures from four encoders, in every depth, with film grain and with parts copied from elsewhere, decode to exactly the pixels that dav1d gives.
- **Reading JPEG XL, JPEG XR and JPEG 2000** ([`jxl.blood`](core/jxl.blood), [`jxr.blood`](core/jxr.blood), [`jp2.blood`](core/jp2.blood)): the official test files of all three match the reference programs, except the colours of a JPEG XL for printing.
- **Developing raw photos** ([`rawphoto.blood`](core/rawphoto.blood), [`rawcodes.blood`](core/rawcodes.blood), [`develop.blood`](core/develop.blood)): of 238 photos, each from another camera, 204 open at full size, 16 as the smaller photo that the camera made, and 18 are refused. How they look was compared with dcraw and LibRaw.
- **Writing HEIC** ([`hevc_write.blood`](core/hevc_write.blood), [`heic_write.blood`](core/heic_write.blood)): on seven test pictures the files were 28 to 87% smaller than JPGs with the same measured error, and close to those of Apple's own encoder. x265 still makes them up to about 18% smaller. Apple's software, libheif and ffmpeg all open them.
- **Writing MP3** ([`mp3_write.blood`](core/mp3_write.blood)): on 16 test clips the average noise compared with what the ear can hear was a little lower than LAME's at the same size. That is a calculation, not a listening test. ffmpeg, Apple's software and LAME all play the files, without a gap at the start or end.
- **Reading M4A and OGG** ([`aac.blood`](core/aac.blood), [`alac.blood`](core/alac.blood), [`m4a.blood`](core/m4a.blood), [`ogg.blood`](core/ogg.blood)): 213 test files from ffmpeg's and Apple's encoders, of which 211 match ffmpeg: Apple Lossless exactly, AAC and Vorbis to within about 1 step in 32,768. Of the other two, one has a speaker layout that is refused and one only has its surround speakers in another order.
- **Writing M4A and OGG** ([`hearing.blood`](core/hearing.blood), [`aac_write.blood`](core/aac_write.blood), [`ogg_write.blood`](core/ogg_write.blood)): on 15 test clips the average noise compared with what the ear can hear was about the same as with Apple's AAC encoder at a similar size. That too is a calculation, not a listening test. The files keep the exact length of the original.
- **Reading HE-AAC** ([`sbr.blood`](core/sbr.blood), [`ps.blood`](core/ps.blood)): files from Apple's encoder, in both versions, differ from Apple's own decoder by a remainder 87 dB or more below the sound, from the first sample to the last.
- **Reading OPUS** ([`opus.blood`](core/opus.blood), [`opus_music.blood`](core/opus_music.blood), [`opus_speech.blood`](core/opus_speech.blood)): speech, music and both together, up to eight channels, within 1 step in 32,768 of the official decoder. The exceptions are peaks above full scale, which the official one rounds off, and frames that were lost or change kind without a bridge, for which the format prescribes no sound.
- **Writing OPUS** ([`opus_write.blood`](core/opus_write.blood)): on 15 test clips the average noise compared with what the ear can hear was about the same as with the official encoder at the same size. A calculation again, not a listening test.

In a browser on an Apple Silicon Mac, a 12-megapixel photo or a four-minute song opens in about a second. Saving a two-minute song as MP3 takes under two seconds, and a one-minute song as M4A, OGG or OPUS in about one. A 12-megapixel photo becomes a HEIC in one to five seconds, depending on how much detail it has, and the page stands still meanwhile.

## Its own video

A film is opened, taken apart and put together again without any outside program. Where the pictures already fit the new file, they are copied and lose nothing: H.264 and H.265 go into MP4, MOV and MKV as they are, and VP8, VP9, AV1 and MPEG-2 into MKV. Otherwise they are packed anew as H.264.

- **Files** ([`film_mov.blood`](core/film_mov.blood), [`film_mkv.blood`](core/film_mkv.blood), [`film_avi.blood`](core/film_avi.blood), [`film_mpg.blood`](core/film_mpg.blood), [`film_write.blood`](core/film_write.blood), [`film_lay.blood`](core/film_lay.blood)): 46 kinds of film made with ffmpeg open, and the MP4, MOV and MKV made of them play in ffmpeg without a warning, with every picture at its own time and the sound in step.
- **Reading pictures**: compared dot by dot with ffmpeg, dav1d and the checksums that come with the official test films. H.264 ([`avc.blood`](core/avc.blood)): 186 of 195 test films are exact, up to 14 bits and with fields. H.265 ([`hevc_film.blood`](core/hevc_film.blood)): 170 of 188. VP8 ([`vp8.blood`](core/vp8.blood)): all 17. VP9 ([`vp9.blood`](core/vp9.blood)): all 226. AV1 ([`av1_film.blood`](core/av1_film.blood)): all 67. MPEG-1 and MPEG-2 ([`mpeg.blood`](core/mpeg.blood)): the same as ffmpeg but for a few pictures, where a film is cut off or uses an old way of motion that ffmpeg reads otherwise. MPEG-4 as in DivX and Xvid, H.263 and Sorenson ([`mp4v.blood`](core/mp4v.blood)) and Theora ([`theora.blood`](core/theora.blood)): the same as ffmpeg, or off by a step where it rounds in its own way. The others use rare extensions, listed under [Limits](#limits), or are damaged on purpose.
- **Writing H.264** ([`avc_make.blood`](core/avc_make.blood)): the simplest kind of H.264, which every player knows. On four test clips the files were 20% smaller to 19% larger than x264's with the same tools and step size, with a slightly larger error. Next to x264 at its best they are much larger.

## Its own archives and fonts

- **Archives** ([`lzma.blood`](core/lzma.blood), [`ppmd.blood`](core/ppmd.blood), [`packing.blood`](core/packing.blood), [`lha.blood`](core/lha.blood), [`sevenzip.blood`](core/sevenzip.blood), [`rar.blood`](core/rar.blood)): 7Z from 7-Zip in 17 ways of packing, RAR from versions 3 to 7 and LZH from jLHA in 9 ways give back the same files, names and dates. What Transfuse saves, 7-Zip, unzip, tar and bsdtar open.
- **Fonts** ([`font.blood`](core/font.blood), [`outlines.blood`](core/outlines.blood), [`brotli_write.blood`](core/brotli_write.blood)): between TTF or OTF and the web fonts, every table stays the same. A WOFF2 is 7 to 10% larger than with Google's packer, a WOFF about 5% smaller than with fontTools. From TTF to OTF or back the curves are drawn anew, and FreeType shows both the same to within 3% of the ink.

- **Type 1 and early Macs** ([`type_one.blood`](core/type_one.blood)): a PostScript font is a small program, so it is run. In about 180 fonts from a Linux system every letter has the shape and width that fontTools finds in it.

## Its own rare formats

About 70 formats of laboratories, consoles, games and forgotten programs open too: pictures ([`rare_pictures.blood`](core/rare_pictures.blood), [`quickdraw.blood`](core/quickdraw.blood)), sound ([`rare_sound.blood`](core/rare_sound.blood)), subtitles ([`old_subtitles.blood`](core/old_subtitles.blood)), markup ([`small_wikis.blood`](core/small_wikis.blood)) and 3D ([`old_worlds.blood`](core/old_worlds.blood), [`infoset.blood`](core/infoset.blood)). Files made by ImageMagick, Pillow, SoX, ffmpeg and pandoc come out the same as in those programs, and about 90 models from the test collection of Assimp have the same shape as there. Where nobody makes such files any more, they were packed by hand after the description.

## Its own old documents and books

- **Office before 2007** ([`word.blood`](core/word.blood), [`deck.blood`](core/deck.blood)): 20 Word and 11 PowerPoint files from the test collection of Apache POI hold the same words as in LibreOffice, apart from notes, raised letters and a few old alphabets.
- **Books and letters** ([`kindle.blood`](core/kindle.blood), [`chm.blood`](core/chm.blood), [`fiction.blood`](core/fiction.blood), [`mail.blood`](core/mail.blood)): Kindle books match Calibre, Windows help matches 7-Zip, FictionBook matches pandoc, and 51 e-mails from Python's own tests open.
- **Apple Pages and Hangul** ([`iwork.blood`](core/iwork.blood), [`hangul.blood`](core/hangul.blood)): Pages of 2009 and since 2013, and Hangul since version 5.
- **DjVu** ([`djvu.blood`](core/djvu.blood)): written from the public specification. Black and white pages are exactly what DjVuLibre shows, and pages in colour differ only by what the JPG loses.

## Its own 3D models

- **Open and save** ([`gltf.blood`](core/gltf.blood), [`mesh_files.blood`](core/mesh_files.blood), [`scene_files.blood`](core/scene_files.blood), [`world_files.blood`](core/world_files.blood)): trimesh, Assimp, MeshLab and lib3mf read back the same bodies, and the makers of glTF have a checker that finds no errors or warnings in GLB and GLTF.
- **STEP and IFC** ([`drafting.blood`](core/drafting.blood), [`solids.blood`](core/solids.blood), [`building.blood`](core/building.blood)): these hold exact curves, which become triangles. On 22 test files the volume is within 1% of what OpenCascade measures, and every body is closed. In a building, windows and doors are cut out of the walls. Of 36 kinds of parts, the ones that IfcOpenShell opens came out with the same size, except for a Z-beam and models placed by way of another origin, where we follow the text of the standard.
- **USD and FBX** ([`usd.blood`](core/usd.blood), [`fbx.blood`](core/fbx.blood)): scenes from Blender, Assimp and OpenUSD have the same triangles in the same places.

## Its own PDF

- **Writing** ([`pdf_write.blood`](core/pdf_write.blood)): documents and tables become pages of A4 with headings, lists, tables, links, code and quotes, page numbers, and the headings as a list beside the pages. The letters travel inside the file, so it looks the same everywhere. A table that is too wide lies on its side, gets smaller letters, and is cut in parts when that isn't enough. Its first row comes back on every page. Poppler, qpdf and the PDF engine of Chrome open the files without a remark.
- **Reading** ([`pdf_read.blood`](core/pdf_read.blood)): only the text. On PDFs from Chrome, LibreOffice, LaTeX, ReportLab and fpdf the words matched Poppler's to at least 99.7%.

## What comes next

The [roadmap](ROADMAP.md) lists the formats that other open source converters know and this one doesn't yet. The rule for all of them: it works offline, in the browser and in the apps, without a server.

## Adding a format

Every format is one row in [`kinds.blood`](core/kinds.blood). That row says how to recognise it, what can be saved as it, and where it stands in the lists. The interface, the command line and the sizes all follow from the table.

1. Add the name to `Format` and a row to `FORMATS`.
2. Write a reader, a writer or both. A reader turns the file into what its family shares: pixels, rows, Markdown, sound samples, timed lines, packed files, font tables, strands of film or triangles. A writer does the reverse.
3. Point to them in the family's file: [`picture.blood`](core/picture.blood), [`data.blood`](core/data.blood), [`paper.blood`](core/paper.blood), [`sound.blood`](core/sound.blood), [`subtitles.blood`](core/subtitles.blood), [`bundle.blood`](core/bundle.blood), [`font.blood`](core/font.blood), [`film.blood`](core/film.blood) or [`models.blood`](core/models.blood).

Writers of documents can start from [`parts.blood`](core/parts.blood), which takes any document apart into headings, paragraphs, lists and tables.

So a new format needs no code for each pair: with one reader it can become everything its family can. The test "every row of the table does what it says" makes a file of every kind, recognises it and converts it to all its targets. It fails as soon as the table and the code disagree. For a format that can only be read, add a small sample to [`kinds_tests.blood`](core/kinds_tests.blood).

## How it is put together

| Folder | What it does |
|---|---|
| `core` | Recognises and converts files. Has no access to files, network or clock. |
| `studio` | The interface, and the liquid as triangles for native windows. |
| `web` | Exports the studio as WebAssembly. `web/host` holds the page around it. |
| `desktop` | Opens the studio in a native window with the system's file dialogs. |
| `cli` | The `transfuse` command. |

The WebAssembly file has no imports, so it can't reach the network by itself. The page's content security policy also blocks requests to any other site.

Blood does all the motion: it places every drop on every platform. In the browser, WebGL2 then melts the drops into one surface, lights it, and prints it as a halftone of cells. The liquid also parts around your pointer there. Blood can only fill flat triangles in a native window, so there it does the melting and lighting itself, and prints the result as pixel art in five inks. Metal draws that on macOS and wgpu on Linux.

The same code in a native Linux window, photographed by [the build](.github/workflows/build.yml):

![Transfuse on Linux with a small CSV loaded, one bar of blood per table field](docs/linux.png)

## Build it

You need an Apple Silicon Mac or 64-bit Linux, and [Blood 0.0.19](https://blood-lang.org/). `scripts/install-blood.sh` installs that version. The browser version also needs `wasm-ld` from LLVM 23 (`brew install lld`), and Linux needs the packages listed in [the build workflow](.github/workflows/build.yml).

```bash
blood test                          # unit tests
scripts/build-native.sh             # build/transfuse, plus Transfuse.app (macOS) or transfuse-studio (Linux)
scripts/verify.py build/transfuse   # checks the output; needs ffmpeg and libtiff, and uses LibreOffice, pandoc, Asciidoctor, groff, mandoc, LaTeX, 7-Zip, RAR, jLHA, Assimp, AbiWord, Calibre, DjVuLibre and the libraries in scripts/checks when they are there
scripts/build-web.sh                # the site, in dist/
```

```bash
build/transfuse photo.png            # lists what it can become, with sizes
build/transfuse photo.png photo.webp
build/transfuse people.csv json
open build/Transfuse.app            # macOS
build/transfuse-studio photo.png    # Linux
```

On macOS, `scripts/build-native.sh --install` also puts the app in Applications. After that, every build refreshes it there.

While you work on the code, `scripts/dev.mjs photo.png` rebuilds after every change, in about three seconds. It refreshes <http://localhost:8931> and restarts the app with that file open. If the code doesn't compile, the page shows why and the last working version stays. It needs Node 22 or newer.

## Limits

- Blood is at version 0.0.19, and so is much of what Transfuse relies on. Keep your originals.
- Copy-protected songs and books can't be read. Transfuse says so when you open one.
- Documents keep their words, headings, lists, tables, links, bold and italics. Pictures and page layout are left out. Notes appear in brackets where they are mentioned, and speaker notes as quotes.
- Of PowerPoint files from before 1997 only the words come out. A Word or PowerPoint file with a password is refused, and so is a Hangul document from before version 5.
- Templates of office programs, and files with macros, open as ordinary documents. The macros are left out.
- Of Apple's programs only Pages is read, not Numbers or Keynote. Text boxes come after the text.
- A Kindle book with copy protection is refused. One that is really a PDF (AZW4) gives its text, which has not been tried on a real one.
- Files from before Unicode say in which alphabet they are. Transfuse knows those of Europe and the Middle East. Chinese, Japanese and Korean letters in such old files come out wrong; in newer files they are fine.
- An e-mail keeps who, when, what about, the text and the names of what was attached. The attached files themselves are left out.
- The pages of a DjVu book become pictures, as sharp as the scan. Pages with colour become JPGs, which can make the PDF several times larger than the book. The words that some books hold behind their pages are only in the plain text, not in the PDF. A book whose pages are in separate files is refused.
- LaTeX, AsciiDoc and Org are small programming languages. Transfuse knows their usual commands, and macros without conditions. Files that a document includes are not read, and commands it doesn't know give only the words in them.
- LaTeX saved here is meant for any LaTeX, but letters beyond Latin, such as Chinese or emoji, need XeLaTeX or LuaLaTeX with a font that has them.
- Formulas go along as LaTeX writes them. AsciiDoc, Org, notebooks, wikis and web pages show those; the formulas of Typst and of old Unix manuals (eqn) are another language, and stay as they are typed.
- Of a wiki page, templates and links to other pages of the same wiki become plain words. A notebook keeps its code, text, pictures and what was printed; a document becomes a notebook with a cell for every piece of code in its main language.
- References keep who, what, when and where, by the names of the Citation Style Language. Fields it has no name for are left out. Titles keep the capitals they were written with.
- A document saved as slides starts a new one at every heading of the first two levels, and goes on on the next when a slide is full.
- Of a spreadsheet, only the first sheet is read, and only the values, not the formulas.
- A SQLite database becomes all its tables in JSON, YAML, XML and the like. In a table such as CSV or XLSX only the first table with rows fits. Views and made-up tables are left out, and so is what still stands in a separate `-wal` file.
- Contacts and calendars become rows with names such as `phone (mobile)` and `start`. A table with other columns still becomes a VCF or ICS: columns with unknown names go along as `X-` fields. Alarms are left out, and a row without a date becomes a to-do.
- Long notes of a DBF stand in a second file, which isn't read.
- An OpenStreetMap file of more than 256 MB unpacked is refused.
- Subtitles keep their times, words, bold, italics, underlining and speakers. Colours, fonts and places on the screen are left out. SUB counts frames, and Transfuse takes 25 of them for a second when the file doesn't say.
- Archives with a password or in several parts are refused, and so are RAR files from before version 3 or with RAR 7's method for very large files, ZIP with Deflate64, and the LHA methods lh2 and lh3. At most 1 GB is unpacked. A TAR in another form keeps names, dates, links and whether a file is a program, not its owner.
- Old LZH files don't say in which alphabet their names are. Transfuse reads those as DOS did in Western Europe.
- A font turned from TTF into OTF or back loses its hinting, the fine-tuning for small sizes on old screens. A variable font keeps only its normal weight then. Of a font collection only the first font is taken.
- Of a film, one picture strand and one sound strand go along. Subtitles, chapters, covers and further languages are left out. The pictures of WMV, On2 VP6 and the DivX from before version 4 can't be read yet; their sound can. MPEG-4 with shapes cut out, a still background, several layers or partitions that read backwards is refused, and so is H.263 with its rarer additions. WEBM can be opened but not saved.
- Films packed anew are H.264 in 8 bits with colour at half size, which suits films from a camera. Films for very bright screens are not brought down to ordinary light, and come out pale. Packing takes time: about 150 small pictures (320 by 240) a second in the app, and fewer in the browser, where the page shows how far it is and can stop.
- H.264 with separate colour planes, with several layers or for two eyes gives only its base picture or is refused, and so do such films in H.265. Films with copy protection are refused.
- Bare MJPEG doesn't say how fast it runs. Transfuse takes 25 pictures a second.
- Of raw YUV the file doesn't say how large the pictures are. Transfuse guesses among the usual sizes, and takes 25 pictures a second.
- G722 and DFPWM hold only sound, not how fast it runs. Transfuse takes the pace they are always made with: 16,000 and 48,000 samples a second. AUD opens with the usual packing, not the oldest one of Westwood.
- Subtitles in Spruce STL and AQTitle count pictures, and Transfuse takes 25 of them for a second. Of a wiki page in the rare kinds, plugins and macros are left out.
- AU and QOA have no place for song titles or covers.
- There is no Windows version yet. The code compiles for Windows, but Blood 0.0.19 has no Windows download to build it with.
- Blood has no file dialogs on Linux yet. Start the app with a file, and it saves into the folder you started it from.
- Blood's native windows don't accept dropped files yet. The browser version does.
- A PDF saved here has Latin, Greek, Cyrillic, Armenian and Georgian letters inside. Chinese, Japanese and Korean are drawn with a font of the program that opens it. Arabic, Hebrew, Thai and the scripts of India are refused for now, and an unknown sign such as a rare emoji becomes an empty box.
- Of a PDF only the text is read, in the order in which the file has it. A locked PDF, a scan, and one that doesn't say which letters its numbers stand for are refused.
- HEIC files that use tiles inside one picture, or uncompressed blocks, should work but are untested: no encoder here makes them. Pictures over 67 megapixels are refused, and a GIF stops at 32.
- Pictures with more light than a screen can show (HDR, PFM, EXR, FITS and some DDS) are turned into ordinary ones, and saving as HDR or PFM doesn't bring that light back. EXR with DWA packing or with only separate depth samples is refused.
- Of a moving pointer, a scan with several slices and pixel art with several frames, the first picture is taken. A scan is shown with the brightness its file asks for. Don't use the result to judge a scan.
- Of an animated AVIF, WEBP or JPEG XL, the first picture is taken. An AVIF or JPEG XL that comes in steps from rough to fine opens: of an AVIF you get the first, roughest step. Pictures for very bright screens are brought to a normal one, and what is brighter than white paper becomes white.
- JPEG XL files made for printing (CMYK) come out in slightly other colours, and a few that mix sizes of extra layers are refused. Noise that a JPEG XL asks for is drawn, but was only checked without enlarging.
- JPEG XR in 5 or 6 bits per colour, with shared exponents, or from the earliest version of the format should work but are untested: no program here makes them.
- A raw photo is developed with the camera's own white balance and colours, close to dcraw's. Where Transfuse doesn't know how a camera packs its photos, you get the smaller finished photo that the camera put in the file. That goes for sRAW and mRAW from Canon, compressed and Super CCD files from Fujifilm, the newest Panasonics, and Sigma. Files without such a photo are refused: Kodak and Canon models from around 1999, GoPro's GPR, and DNG packed with loss in 12 bits.
- PICT files open when they hold a picture made of dots. One that only holds a drawing is refused. A Photo CD opens at the size of a television picture (768 by 512), not at its larger ones, which are packed in another way.
- An EPS is run as the little program it is, and only its first page is drawn. CMYK colours follow PostScript's own simple rule, not a printer's profile. Letters whose font isn't in the file are drawn with a plain font of ours, at the widths of Times when they ask for that. Fonts in the CFF form and Asian fonts named by an outside table are refused or left out.
- A Type 1 font loses its hinting and its table of letter pairs, which stands in a second file (AFM or PFM). A DFONT opens when it holds a TrueType font, and then the first one.
- Models of games open in their first pose. Pictures on them stand in files of their own, and are left out. Rounded surfaces of LightWave and AC3D stay as angular as they were drawn.
- 3D models keep their shape, names, colours and plain finishes. Pictures on them are kept between GLB, GLTF, USDZ and FBX when they are inside the file, and saved only in GLB and GLTF. Movement, bones, cameras and lamps are left out. Of something that moves you get one moment.
- STL, 3MF and AMF count in millimetres and GLB, GLTF, X3D and WRL in metres, and Transfuse converts between those. OBJ, PLY, OFF and the loose points don't say what they count in, or which way is up, so their numbers stay as they are.
- Bodies in STEP and IFC are cut into flat pieces that are off by about a thousandth of their size at most. Sketches, dimensions, layers and the properties of a building are left out. Where a hole is cut out of an IFC wall, the triangles around it fit but don't share all their corners.
- GLTF files that need a second file, or that are packed with Draco or meshopt, are refused, and so are VRML 1 and FBX from before 2011. A USD that only points to other files can't be opened by itself; a USDZ can.
- EMF files with only the newer EMF+ drawing inside are refused. Text in an EMF or WMF has been tested in Latin letters only.
- Krita and OpenRaster give the finished picture their program stored inside. They were tested with files made by hand after the description, not with ones saved by those programs.
- Titles and covers go along between MP3, M4A, OGG, OPUS, FLAC, WAV and AIFF. In the other sound formats they are neither read nor written.
- Of Windows Media, the ordinary kind (WMA 7, 8 and 9) opens. WMA Professional, Lossless and Voice, and files with copy protection, are refused. So are Dolby files with "enhanced coupling", AMR with several channels, Monkey's Audio from before version 3.95, DSD inside WavPack, and images of Super Audio CDs. A WavPack correction file (WVC) is not used.
- Where Dolby and WMA leave gaps to be filled with noise, the noise is ours, so it differs a little from what another player makes. DSD becomes 24-bit sound at 88,200 samples a second.
- Tracker music plays the way libopenmpt does it, and only the first song in a file. Effect plug-ins and special tunings in MPTM, packed samples in OGG inside IT, and packed samples in MED are not supported.
- MIDI holds notes, not sound. Transfuse plays them with 128 simple instruments and 47 drums of its own, which it calculates, so it will not sound like a real piano. Other sound banks a file asks for are ignored. Songs and MIDI stop after 30 minutes.
- A ringtone holds one melody. When saving one, Transfuse listens for the clearest note at every moment, so a voice or one instrument works and a whole band does not. The sound may last 15 minutes at most.
- FLAC files hold 16 or 24 bits per sample. 8-bit sound becomes 16-bit, and 32-bit whole-number sound is refused.

## Design

- **Idea:** a transfusion. Your file is on the left, the result on the right, and the blood in between. Each format is a vial: the larger the file would be, the fuller the vial.
- **Colours:** three inks on near-black `#0c0a0b`: blood `#f0243e`, bone `#f4eee3`, and a pink `#ff8d92` where they meet.
- **Lettering:** [Plus Jakarta Sans](https://github.com/tokotype/PlusJakartaSans), included under the Open Font Licence.
- **Accessible:** every control is a real button with a visible focus ring, news is announced to screen readers, and motion stops with a button or your system's reduced-motion setting.

## Licence

[MIT](LICENSE). Some readers are ported from other open source projects, listed in [THIRD-PARTY.md](THIRD-PARTY.md). `web/host/vendor` contains Blood's browser host with small changes marked `transfuse`, under [its own MIT licence](web/host/vendor/LICENSE). Plus Jakarta Sans is under the [Open Font Licence](web/host/fonts/OFL.txt).
