# Transfuse

Convert files on your own device. Transfuse runs in the browser without uploading anything, as a native app on macOS and Linux, and as a command-line tool. All of them share one codebase, written in [Blood](https://blood-lang.org/).

**Try it: [transfuse.atlesque.dev](https://transfuse.atlesque.dev)**

![Transfuse with an SVG loaded: the file on the left, its picture printed in blood in the middle, and eleven formats with their sizes on the right](docs/transfuse.jpg)

The scene in the middle is your file. It starts as one body of liquid, 2,304 drops that move together. Open a file and the drops flow apart and print it. The file you have is on the left. What it can become is on the right, with the size of each.

## What it converts

| From | To |
|---|---|
| PNG, JPG, WEBP, GIF, TIFF, ICO, BMP, TGA, QOI, PPM | any of the others, or PDF |
| HEIC (iPhone photos), SVG | any of the pictures above, or PDF |
| CSV, XLSX, JSON, YAML, TOML, TSV | any of the others, or a Markdown table |
| WAV, FLAC, AIFF | any of the others |
| MP3 | WAV, FLAC or AIFF |
| Markdown, HTML, DOCX | HTML, Markdown or plain text (not DOCX) |
| PDF | plain text |

HEIC photos come out the right way up, in standard sRGB colours. Transparency is kept; depth maps and extra pictures in the same file are left out. JPG and GIF lose some quality by design, and an ICO is at most 256 pixels wide. A JPG goes into a PDF unchanged. Animated GIFs keep their first frame, TIFFs their first page and workbooks their first sheet. Documents keep their text, headings, lists, tables and links, but not their pictures or page layout.

Sizes are shown before you convert. Small files are simply converted, so those sizes are exact. For large pictures Transfuse converts a few strips and works out the rest, which it marks as "about". On our test photos most came within 5%, WEBP about 12% too high and GIF about 19% too high.

## Its own decoders

Blood has no HEIC or MP3 reader yet, so Transfuse has its own, written in Blood: [`core/hevc.blood`](core/hevc.blood) with [`core/heic.blood`](core/heic.blood), and [`core/mp3.blood`](core/mp3.blood). Pictures from 60 different x265 settings decode to exactly the pixels they should, and MP3 sound is at most 1 step in 32,768 away from ffmpeg's. In a browser on an Apple Silicon Mac, a 12-megapixel photo or a four-minute song opens in about a second.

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
scripts/verify.py build/transfuse   # checks the output; needs ffmpeg and libtiff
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
- AVIF, OGG, M4A and the old DOC and XLS can't be read yet. Transfuse says so when you open one.
- There is no Windows version yet. The code compiles for Windows, but Blood 0.0.19 has no Windows download to build it with.
- Blood has no file dialogs on Linux yet. Start the app with a file, and it saves into the folder you started it from.
- Blood's native windows don't accept dropped files yet. The browser version does.
- Many PDFs, such as those saved by Chrome, number their letters in a way Blood 0.0.19 can't read. Transfuse refuses those instead of saving nonsense.
- HEIC files that use tiles inside one picture, or uncompressed blocks, should work but are untested: no encoder here makes them. Pictures over 67 megapixels are refused, and a GIF stops at 32.
- FLAC files hold 16 or 24 bits per sample. 8-bit sound becomes 16-bit, and 32-bit whole-number sound is refused.

## Design

- **Idea:** a transfusion. Your file is on the left, the result on the right, and the blood in between. Each format is a vial: the larger the file would be, the fuller the vial.
- **Colours:** three inks on near-black `#0c0a0b`: blood `#f0243e`, bone `#f4eee3`, and a pink `#ff8d92` where they meet.
- **Lettering:** [Plus Jakarta Sans](https://github.com/tokotype/PlusJakartaSans), included under the Open Font Licence.
- **Accessible:** every control is a real button with a visible focus ring, news is announced to screen readers, and motion stops with a button or your system's reduced-motion setting.

## Licence

[MIT](LICENSE). `web/host/vendor` contains Blood's browser host with small changes marked `transfuse`, under [its own MIT licence](web/host/vendor/LICENSE). Plus Jakarta Sans is under the [Open Font Licence](web/host/fonts/OFL.txt).
