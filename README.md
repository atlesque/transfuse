# Transfuse

Convert files on your own device. Transfuse runs in the browser without uploading anything, as a native app on macOS and Linux, and as a command-line tool. All of them share one codebase, written in [Blood](https://blood-lang.org/).

**Try it: [transfuse.atlesque.dev](https://transfuse.atlesque.dev)**

![The app halfway through loading a picture: red blood cells stream across to form it](docs/transfuse.jpg)

The scene in the middle is your file. Transfuse rebuilds a picture, waveform, table or page out of 420 red blood cells, and they flow into the new shape when you convert it.

## What it converts

| From | To |
|---|---|
| PNG, JPG, WEBP, GIF, BMP, QOI, PPM | any of the others |
| SVG | any of the pictures above |
| CSV, TSV, JSON, YAML, TOML | any of the others, or a Markdown table |
| WAV, FLAC | the other one |
| Markdown | HTML, with scripts left out |
| PDF | plain text |

JPG and GIF lose some quality by design. The other pictures keep every pixel, and WAV and FLAC keep every sample. An animated GIF keeps only its first frame.

## How it is put together

| Folder | What it does |
|---|---|
| `core` | Recognises and converts files. Has no access to files, network or clock. |
| `studio` | The interface, and the 3D scene as triangles for native windows. |
| `web` | Exports the studio as WebAssembly. `web/host` holds the page around it. |
| `desktop` | Opens the studio in a native window with the system's file dialogs. |
| `cli` | The `transfuse` command. |

The WebAssembly file has no imports, so it can't reach the network by itself. The page's content security policy also blocks requests to any other site.

Blood does all the motion: it places and turns every cell on every platform. In the browser, about 300 lines of WebGL2 light those cells for each pixel and lay a wet sheen over the whole shape. Blood can only fill flat triangles in a native window, so there it also lights a mesh of about 70,000 of them, 60 times a second. Metal draws them on macOS and wgpu on Linux. The browser version looks the smoothest.

The same code in a native Linux window, photographed by [the build](.github/workflows/build.yml):

![Transfuse on Linux with a small CSV loaded, one cell per table field](docs/linux.png)

## Build it

You need an Apple Silicon Mac or 64-bit Linux, and [Blood 0.0.19](https://blood-lang.org/). `scripts/install-blood.sh` installs that version. The browser version also needs `wasm-ld` from LLVM 23 (`brew install lld`), and Linux needs the packages listed in [the build workflow](.github/workflows/build.yml).

```bash
blood test                          # unit tests
scripts/build-native.sh             # build/transfuse, plus Transfuse.app (macOS) or transfuse-studio (Linux)
scripts/verify.py build/transfuse   # checks the output with ffmpeg and Python
scripts/build-web.sh                # the site, in dist/
```

```bash
build/transfuse photo.png photo.webp
build/transfuse people.csv json
open build/Transfuse.app            # macOS
build/transfuse-studio photo.png    # Linux
```

On macOS, `scripts/build-native.sh --install` also puts the app in Applications. After that, every build refreshes it there.

While you work on the code, `scripts/dev.mjs photo.png` rebuilds after every change, in about three seconds. It refreshes <http://localhost:8931> and restarts the app with that file open. If the code doesn't compile, the page shows why and the last working version stays. It needs Node 22 or newer.

## Limits

- Blood is at version 0.0.19, and so is much of what Transfuse relies on. Keep your originals.
- There is no Windows version yet. The code compiles for Windows, but Blood 0.0.19 has no Windows download to build it with.
- Blood has no file dialogs on Linux yet. Start the app with a file, and it saves into the folder you started it from.
- Blood's native windows don't accept dropped files yet. The browser version does.
- Many PDFs, such as those saved by Chrome, number their letters in a way Blood 0.0.19 can't read. Transfuse refuses those instead of saving nonsense.
- FLAC files hold 16 or 24 bits per sample. 8-bit sound becomes 16-bit, and 32-bit whole-number sound is refused.

## Design

- **Idea:** a blood bag's label, a donor and a recipient. The file type is set as large as a blood group, and the barcode is a fingerprint of the file's bytes.
- **Colours:** paper `#f4eee3`, ink `#1d0b0f`, blood `#b5122b`, plasma `#e9b44c`, and a near-black `#12060a` behind it all.
- **Accessible:** every control is a real button with a visible focus ring, news is announced to screen readers, and motion stops with a button or your system's reduced-motion setting.

## Licence

[MIT](LICENSE). `web/host/vendor` contains Blood's browser host with small changes marked `transfuse`, under [its own MIT licence](web/host/vendor/LICENSE).
