# Roadmap

The goal: open and save what [p2r3/convert](https://github.com/p2r3/convert) and [ConvertX](https://github.com/C4illin/ConvertX) can, one format at a time, in our own code.

**The rule for every format:** it works offline, in the browser and in the standalone apps, from the same code. No server, no upload, nothing fetched while converting. A format that can't be done that way is not added.

Only the names of formats were taken from these projects. Their licences (GPL and AGPL) don't allow their code in Transfuse, so don't copy from it. Use specifications, or code under a licence such as MIT, and list that in [THIRD-PARTY.md](THIRD-PARTY.md).

## Where we stand

ConvertX names 1,079 formats and convert 370, together 1,256. Counted on 27 December 2026, by the names in their source code. Many are second names for the same thing, so these numbers are larger than the number of real formats.

| | Names |
|---|---|
| Transfuse knows them | 523 |
| Rare, to look at later | 507 |
| Left out, with a reason | 226 |

"Knows" is not always both ways: SVG, PSD, XLS, DOC, PPT, Pages, AbiWord, Hangul, Kindle, CHM, e-mail, DjVu, SQLite, GeoJSON, OSM, HAR, JSON5, DBF, DIF, WK1, 7-Zip, RAR, LHA, font collections, OpenEXR, DICOM, AVIF, JPEG XL, JPEG XR, JPEG 2000, camera raw, EPS, EMF, WMF, the files of GIMP, Krita, OpenRaster, Aseprite and Piskel, and the 3D files STEP, IFC, FBX, USD, 3DS, KMZ, VOX, X3DB, MD2, XYZ and PCD can only be opened, and so can the films WEBM, WMV, FLV, 3GP, MPG, TS, OGV, IVF and bare H.264, H.265 and AV1, and the sound files AC3, WMA, AMR, APE, WavPack, MP2, Speex, DSD, MIDI and tracker music, PDF gives only its text, and Typst can only be saved. The rare ones in stage 3 can only be opened too, except for four. The missing half is in stage 1 where it makes sense.

## How to work through it

1. Take the next row. Small ones (S) take one sitting, medium ones (M) a few, and large ones (L) are projects of their own.
2. Follow [Adding a format](README.md#adding-a-format).
3. Check it against files from other programs, not only our own.
4. Change ☐ into ☑ here.

## Next up

1. Windows Media Professional, Lossless and Voice
2. The pictures of WMV
3. Saving WEBM
4. Whatever somebody asks for from stage 3

## Stage 1: what people use every day

### Documents

| | Format | Extensions | Goal | Size | In |
|---|---|---|---|---|---|
| ☑ | Word | docx | save | M | both |
| ☑ | E-book | epub | save | S | both |
| ☑ | PDF from documents and tables | pdf | save | L | both |
| ☑ | OpenDocument text | odt | save | S | both |
| ☑ | Rich text | rtf | save | S | both |
| ☑ | PowerPoint | pptx | save | M | both |
| ☑ | OpenDocument slides | odp | save | M | both |
| ☑ | Word before 2007 | doc dot | open | L | ConvertX |
| ☑ | PowerPoint before 2007 | ppt pps pot | open | L | ConvertX |

### Pictures

| | Format | Extensions | Goal | Size | In |
|---|---|---|---|---|---|
| ☑ | AVIF | avif avifs | open | L | both |
| ☑ | Zipped SVG | svgz | open, save | S | both |
| ☑ | JPEG XL | jxl | open | L | ConvertX |

### Subtitles (new family)

| | Format | Extensions | Goal | Size | In |
|---|---|---|---|---|---|
| ☑ | SubRip | srt | open, save | S | ConvertX |
| ☑ | Web subtitles | vtt webvtt | open, save | S | ConvertX |
| ☑ | Styled subtitles | ass ssa | open, save | S | ConvertX |

### Archives (new family)

| | Format | Extensions | Goal | Size | In |
|---|---|---|---|---|---|
| ☑ | ZIP | zip jar apk ipa xpi | open, save | M | both |
| ☑ | Tar | tar | open, save | S | convert |
| ☑ | Gzip | gz gzip tar.gz | open, save | S | convert |
| ☑ | 7-Zip | 7z | open | L | convert |
| ☑ | Comic book, to PDF | cbz | open | S | both |

### Fonts (new family)

| | Format | Extensions | Goal | Size | In |
|---|---|---|---|---|---|
| ☑ | TrueType | ttf ttc | open, save | M | both |
| ☑ | OpenType | otf | open, save | S | both |
| ☑ | Web font | woff | open, save | S | convert |
| ☑ | Web font 2 | woff2 | open, save | L | convert |

### Tables and data

| | Format | Extensions | Goal | Size | In |
|---|---|---|---|---|---|
| ☑ | XML | xml | open, save | M | both |
| ☑ | Contacts | vcf | open, save | S | ConvertX |
| ☑ | Calendar | ics | open, save | S | convert |
| ☑ | JSON with comments | json5 jsonc | open | S | convert |
| ☑ | Excel templates and macros, values only | xlsm xltx xltm xlt | open | S | ConvertX |

### Video (new family)

| | Format | Extensions | Goal | Size | In |
|---|---|---|---|---|---|
| ☑ | Take the sound out of a video | mp4 m4v mov | open | M | both |
| ☑ | The same for WebM and MKV | webm mkv mka mk3d | open | M | both |
| ☑ | Moving GIF and PNG, all frames | gif apng | open, save | M | both |

## Stage 2: common in one line of work

### Pictures

| | Format | Extensions | Goal | Size | In |
|---|---|---|---|---|---|
| ☑ | Radiance HDR | hdr rgbe | open, save | S | ConvertX |
| ☑ | OpenEXR | exr | open | L | ConvertX |
| ☑ | Game textures | dds dxt1 dxt5 | open, save | M | ConvertX |
| ☑ | PC Paintbrush | pcx dcx | open, save | S | ConvertX |
| ☑ | JPEG 2000 | jp2 j2k j2c jpc jpx jpf jpm | open | L | ConvertX |
| ☑ | Camera raw: first the photo inside it, then the sensor data | dng cr2 nef arw orf rw2 raf pef srw cr3 crw nrw 3fr erf kdc dcr dcraw mrw x3f raw iiq rwl sr2 srf mef mos fff k25 | open | L | ConvertX |
| ☑ | PostScript picture | eps epsf epsi eps2 eps3 | open | L | ConvertX |
| ☑ | Windows drawings | emf wmf | open | M | ConvertX |
| ☑ | Mouse pointers | cur ani xcur | open, save | S | both |
| ☑ | Farbfeld | farbfeld ff | open, save | S | ConvertX |
| ☑ | X icons | xbm xpm picon | open, save | S | ConvertX |
| ☑ | Old phone pictures | wbmp | open, save | S | ConvertX |
| ☑ | Silicon Graphics | sgi rgb rgba | open, save | S | both |
| ☑ | Float maps | pfm phm | open, save | S | ConvertX |
| ☑ | Astronomy | fits fit fts | open, save | M | ConvertX |
| ☑ | Medical scans | dcm | open | L | ConvertX |
| ☑ | JPEG XR | jxr | open | L | convert |
| ☑ | GIMP | xcf | open | M | both |
| ☑ | Krita, the picture inside | kra | open | S | convert |
| ☑ | OpenRaster | ora | open | S | ConvertX |
| ☑ | Pixel art | aseprite piskel | open | M | convert |

### Tables and data

| | Format | Extensions | Goal | Size | In |
|---|---|---|---|---|---|
| ☑ | SQLite tables | sqlite3 db | open | M | convert |
| ☑ | Binary JSON | bson | open, save | S | convert |
| ☑ | Minecraft data | nbt snbt | open, save | M | convert |
| ☑ | Maps | geojson pbf | open | M | both |
| ☑ | Web traffic | har | open | S | convert |
| ☑ | References | bib bibtex biblatex | open, save | M | both |
| ☑ | References, other kinds | ris csljson endnotexml | open, save | M | both |
| ☑ | Flat ODS | fods | open, save | S | ConvertX |
| ☑ | Old spreadsheets | wk1 dbf dif | open | M | ConvertX |
| ☑ | TOON | toon | open, save | S | convert |

### Documents

| | Format | Extensions | Goal | Size | In |
|---|---|---|---|---|---|
| ☑ | reStructuredText | rst | open, save | M | both |
| ☑ | LaTeX | latex tex | open, save | L | both |
| ☑ | Org | org | open, save | M | both |
| ☑ | AsciiDoc | asciidoc adoc asciidoctor asciidoc_legacy | open, save | M | both |
| ☑ | Typst | typst typ | save | M | both |
| ☑ | Jupyter notebook | ipynb | open, save | S | both |
| ☑ | Wikipedia | mediawiki | open, save | M | both |
| ☑ | Other wikis | dokuwiki jira textile | open, save | M | both |
| ☑ | FictionBook | fb2 | open, save | S | both |
| ☑ | Kindle without copy protection | mobi azw3 azw4 | open | L | both |
| ☑ | Outlines | opml | open, save | S | both |
| ☑ | DocBook | docbook docbook4 docbook5 | open, save | M | both |
| ☑ | Unix manuals | man ms | open, save | M | both |
| ☑ | Strict HTML | xhtml | open, save | S | both |
| ☑ | Templates and other covers of office files | fodt fodp ott ots otp docm dotx dotm pptm ppsx ppsm potx potm sxw stw | open | S | ConvertX |
| ☑ | Hangul | hwpx hwp | open | M | both |
| ☑ | AbiWord | abw zabw | open | S | ConvertX |
| ☑ | Apple Pages | pages | open | L | ConvertX |
| ☑ | E-mail | msg eml | open | M | ConvertX |
| ☑ | Scanned books | djvu | open | L | ConvertX |
| ☑ | Windows help | chm | open | L | ConvertX |

### Sound

| | Format | Extensions | Goal | Size | In |
|---|---|---|---|---|---|
| ☑ | Dolby | ac3 eac3 ec3 | open | L | ConvertX |
| ☑ | Windows Media 7 to 9, Standard | wma | open | L | ConvertX |
| ☐ | Windows Media Professional, Lossless and Voice | (also wma) | open | L | ConvertX |
| ☑ | Phone recordings | amr amrnb amrwb awb | open | L | ConvertX |
| ☑ | Monkey's Audio | ape | open | M | ConvertX |
| ☑ | WavPack | wv | open | M | ConvertX |
| ☑ | True Audio | tta | open, save | S | ConvertX |
| ☑ | Apple's Core Audio | caf | open, save | S | both |
| ☑ | QuickTime audio | qta | open | S | both |
| ☑ | Large WAV | w64 rf64 | open, save | S | ConvertX |
| ☑ | MPEG layers 1 and 2 | mp1 mp2 mpa m2a | open | S | ConvertX |
| ☑ | Speex | spx | open | M | ConvertX |
| ☑ | Tracker music | mod xm s3m it mptm mtm med 669 stm ult okt far | open | L | both |
| ☑ | MIDI, with sounds of its own | mid midi | open | L | both |
| ☑ | Old recordings | gsm voc 8svx iff | open, save | S | ConvertX |
| ☑ | DSD | dsf dff | open | M | ConvertX |
| ☑ | Ringtones | rtttl nokring | open, save | S | convert |

### Archives

| | Format | Extensions | Goal | Size | In |
|---|---|---|---|---|---|
| ☑ | Bzip2 | bz2 tar.bz2 bzip2 | open, save | M | convert |
| ☑ | XZ | xz tar.xz | open, save | L | convert |
| ☑ | Zstandard | zst tar.zst | open, save | L | convert |
| ☑ | RAR | rar cbr | open | L | both |
| ☑ | LHA | lzh | open | M | convert |
| ☑ | Other comic books | cbt cb7 | open | S | both |

### 3D models (new family)

| | Format | Extensions | Goal | Size | In |
|---|---|---|---|---|---|
| ☑ | STL | stl stlb | open, save | S | both |
| ☑ | OBJ | obj objnomtl | open, save | S | both |
| ☑ | PLY | ply plyb | open, save | S | both |
| ☑ | glTF | glb gltf glb2 gltf2 | open, save | M | both |
| ☑ | 3D printing | 3mf | open, save | M | both |
| ☑ | OFF | off | open, save | S | ConvertX |
| ☑ | AMF | amf | open, save | S | both |
| ☑ | Collada | dae collada | open, save | M | both |
| ☑ | Web 3D | x3d vrml wrl | open, save | M | both |
| ☑ | Web 3D, packed (Fast Infoset) | x3db | open | M | both |
| ☑ | 3D Studio | 3ds | open | M | both |
| ☑ | USD | usdz usda usdc usd | open | L | both |
| ☑ | FBX | fbx fbxa | open | L | both |
| ☑ | CAD | step stp ifc | open | L | both |
| ☑ | Others that three.js opens | kmz pcd xyz vox md2 | open | M | both |

### Subtitles

| | Format | Extensions | Goal | Size | In |
|---|---|---|---|---|---|
| ☑ | Older text subtitles | sub microdvd subviewer mpsub mpl2 | open, save | S | ConvertX |
| ☑ | Song words | lrc | open, save | S | ConvertX |
| ☑ | Web and TV | sbv smi sami ttml scc | open, save | M | ConvertX |

### Video

| | Format | Extensions | Goal | Size | In |
|---|---|---|---|---|---|
| ☑ | AVI, first with MJPEG inside | avi | open, save | M | both |
| ☑ | Raw video | y4m yuv | open, save | S | ConvertX |
| ☑ | H.264 decoder | h264 avc 264 | open | L | ConvertX |
| ☑ | H.265 decoder; the still part exists already | h265 hevc 265 | open | L | ConvertX |
| ☑ | VP8 and VP9 | vp8 vp9 ivf | open | L | ConvertX |
| ☑ | AV1; shares its core with AVIF | av1 obu | open | L | ConvertX |
| ☑ | MPEG-1 and 2 | mpg mpeg m2v m1v vob ts m2ts mts dvd m2t mpegts | open | L | both |
| ☑ | Other containers, for their sound first | flv f4v 3gp 3g2 wmv asf ogv | open | M | both |

Theora, MPEG-4 part 2 (DivX and Xvid), H.263 and Sorenson are read too. The pictures of WMV, On2 VP6 and the DivX from before version 4 can't be read yet, only the sound beside them.

H.264 and H.265 are patented. That matters if Transfuse ever becomes a commercial product.

## Stage 3: rare

Everything else that the two projects name. Mostly game files, old recorders, laboratory equipment and forgotten programs. Pick one when somebody asks for it.

These are done, chosen because other programs here could tell whether they are right:

| | Format | Extensions | Goal |
|---|---|---|---|
| ☑ | Sun raster, DPX, Sixel | sun ras sunras im1 im8 im24 dpx six sixel | open, save |
| ☑ | Film, Photo CD and early Macs | cin photocd pcds pict pct pic qdraw mac jng | open |
| ☑ | Workstations and laboratories | xwd miff vicar viff xv vips v cals cal mtv avs jls jpegls | open |
| ☑ | Consoles, telephones and robots | aai hrz otb rgf scr msp pix | open |
| ☑ | Photos for two eyes, and other names for TGA | mpo jps icb vda | open |
| ☑ | SPHERE, for speech | sph nist nistsphere | open, save |
| ☑ | Sound of old computers | sf ircam avr paf fap pvf sox hcom g722 722 dfpwm | open |
| ☑ | Sound of consoles and games | adx vag ast brstm bcstm bfstm aud wsaud | open |
| ☑ | Subtitles of old players | jss jacosub rt realtext aqt aqtitle pjs vplayer subviewer1 tedcaptions | open |
| ☑ | More wikis and markup | creole twiki tikiwiki vimwiki t2t txt2tags bbcode htmlz txtz | open |
| ☑ | Papers and editions | jats jats_archiving jats_articleauthoring jats_publishing tei | open |
| ☑ | PostScript | ps ps2 ps3 | open, the first page |
| ☑ | PostScript fonts and early Macs | pfb pfa dfont | open |
| ☑ | 3D of games and older studios | md3 ms3d smd lwo ac ac3d acc ask zae ifczip | open |
| ☑ | Bare JPEG film | mjpeg mjpg | open |

<details><summary>All 507 names that are left</summary>

`` `266` `302` `3d` `3dostr` `4xm` `602` `667` `a64` `aa3` `ac4` `ace` `acm` `act` `adf` `adp` `ads` `aea` `afc` `ai` `aix` `alp` `amj` `ams` `amv` `anm` `ans` `apac` `apc` `apf` `apl` `apm` `app` `apworld` `argo_asf` `argo_brp` `art` `asc` `asf_o` `ashlar` `assbin` `assjson` `assxml` `av1.mkv` `av1.mp4` `avci` `avcs` `avs2` `avs3` `b3d` `bbmodel` `beamer` `bethsoftvid` `bfi` `bie` `bif` `bink` `binka` `bit` `bits` `blend` `bmv` `boa` `bonk` `brarchive` `brf` `bruh` `bsor` `bsp` `bunlevel` `bvh` `c2` `c67` `c93` `cavs` `cavsvideo` `cba` `cdata` `cdg` `cdxl` `cgbi-png` `cgi` `cgp` `chk` `cif` `cine` `cip` `clip` `cmap` `cob` `codec2` `codec2raw` `context` `cpk` `cri` `csm` `cube` `cut` `cvd` `cvg` `cwk` `daud` `dav` `dbm` `dcstr` `dem` `derf` `dfa` `dhav` `digi` `dirac` `diz` `djot` `dks` `dmf` `dnxhd` `dnxhr` `dpic` `drc` `dsicin` `dsm` `dss` `dsym` `dtk` `dtm` `dts` `dtshd` `dv` `dvbsub` `dvbtxt` `dvf` `dvi` `dxa` `dxf` `dzi` `dzslides` `ea` `ea_cdata` `ecmap` `enff` `epaf` `epi` `etx` `evc` `fax` `fc` `fc13` `fc14` `fen` `file` `film_cpk` `filmstrip` `fl32` `flic` `flif` `flm` `flo` `flp` `fmt` `frm` `fsb` `fst` `ftm` `fwse` `g3` `g4` `g723_1` `g726` `g726le` `g729` `gdlvl` `gdm` `gdv` `genh` `gmc` `gmd` `gmd2` `goldsrc-bmp` `gpl` `group4` `gt2` `gtk` `gxf` `h261` `h263` `h265.mkv` `h265.mp4` `h266` `h266.mkv` `h26l` `haddock` `hca` `hdr.gz` `hmb` `hmp` `hnm` `hpgl` `htlz` `iac` `ic` `ice` `icml` `idcin` `idx` `ifv` `ilbc` `imf` `img` `img.gz` `ims` `imx` `ingenient` `ipl` `ipmovie` `ipu` `iqm` `irr` `irrmesh` `ism` `isma` `ismv` `isobrl` `isobrl6` `iss` `itdb` `itp` `iv8` `ivr` `j2b` `jb2` `jbg` `jbig` `jbig2` `jnx` `jv` `kss` `kux` `kvag` `laf` `lang` `lbc` `level` `ljpg` `lmlm4` `love` `lrf` `luodat` `lvf` `lwp` `lws` `lxf` `lxo` `m15` `m3d` `m3u8` `markua` `mca` `mcc` `mcmap` `mcmap_grid` `mcw` `md5anim` `md5camera` `md5mesh` `mdc` `mdl` `mesh` `mesh.xml` `minecraft-lang` `mj2` `mlp` `mlv` `mm` `mmcmp` `mmf` `mms` `mng` `mo3` `mods` `moflex` `molecule` `mot` `mpc8` `mpd` `mrxs` `msf` `msnwctcp` `mt2` `mtaf` `muse` `musicxml` `musx` `mv` `mvi` `mw` `mwd` `mxf` `mxg` `mxl` `n64` `nc` `ndo` `ndpi` `nff` `nfo` `nia` `nia.gz` `nii` `nii.gz` `nsp` `nst` `nsv` `nut` `nuv` `odg` `oeb` `ogex` `oma` `omg` `osk` `osq` `osz` `ota` `oxm` `palm` `pandoc native` `pango` `pbrt` `pdb` `pdfa` `pdv` `pes` `pgn` `pgx` `pictor` `pk3` `pkm` `plm` `pml` `pmp` `pmx` `pod` `postscript` `pov` `pp` `prj` `psm` `psp` `psw` `psxstr` `pt36` `ptm` `ptx` `puma` `puzzle` `pva` `pwp` `q3o` `q3s` `qcif` `qcp` `r3d` `ra` `rak` `rb` `rco` `rcv` `redspark` `revealjs` `rka` `rl2` `rla` `rle` `rm` `rmf` `roq` `rpl` `rsd` `rso` `rtm` `s337m` `s5` `sb3` `sbg` `scale the image up or down` `scn` `sct` `sdns` `sdr2` `sds` `sdw` `sdx` `ser` `sfw` `sfx` `sfx2` `sga` `shn` `sib` `sif` `siff` `slideous` `slidy` `smk` `smod` `smush` `snb` `sol` `son` `ss2` `st26` `stk` `str` `stx` `sup` `svag` `svs` `svslide` `swf` `symmod` `szi` `tak` `tcb` `tco` `tcr` `ter` `texinfo` `thd` `thp` `tiertexseq` `tm2` `tmv` `topol` `truehd` `tun` `txd` `ty` `ty+` `ubrl` `ubrl6` `uc` `umx` `unic` `usm` `utf-1` `utf-32 be` `utf-32 le` `utf-7` `utf-8-mod` `utf-ebcdic` `v64` `vb` `vbn` `vc1` `vc1test` `vc2` `vectordrawable` `vidc` `viv` `vividas` `vivo` `vmd` `vms` `vmu` `vobsub` `vpk` `vqe` `vqf` `vql` `vta` `vtf` `vvc` `wa` `wad` `way` `wc3movie` `wld` `wn` `wow` `wpd` `wpg` `wps` `wpt` `wri` `wsd` `wsvqa` `wtv` `wve` `xa` `xbin` `xc` `xdv` `xface` `xfig` `xgl` `xl` `xmd` `xmf` `xmv` `xpk` `xvag` `xwiki` `xwma` `yop` `z64` `zgl` `zimwiki`

</details>

## Left out

- **Test patterns, clipboards, devices and network addresses.** `8bim` `8bimtext` `8bimwtext` `alias_pix` `alsa` `any` `app1` `app1jpeg` `bin` `brender_pix` `canvas` `caption` `cdda` `clipboard` `concat` `dash` `dat` `data` `dpx_pipe` `ept` `ept2` `ept3` `exif` `exr_pipe` `fbdev` `ffmeta` `ffmetadata` `fractal` `ftp` `ftxt` `fxg` `gimppath` `gradient` `hald` `histogram` `hls` `http` `https` `icc` `icm` `identity` `idf` `iec61883` `image` `image2` `image2pipe` `info` `inline` `iptc` `iptctext` `iptcwtext` `j2k_pipe` `jack` `jpeg_pipe` `jpegls_pipe` `jpt` `kmsgrab` `label` `latm` `lavfi` `loas` `map` `mask` `mat` `matte` `mpc` `mpjpeg` `msl` `msvg` `mvg` `null` `number` `openal` `oss` `pattern` `pdfpage` `plasma` `png_pipe` `pocketmod` `preview` `pulse` `qoi_pipe` `radial` `rawvideo` `rsvg` `rtp` `rtsp` `sap` `screenshot` `sdp` `sgi_pipe` `smjpeg` `sndio` `sparse` `spdif` `stegano` `strimg` `svg_pipe` `thumbnail` `tiff_pipe` `tile` `tim` `tty` `uil` `vid` `video4linux2` `vst` `vt` `webp_pipe` `x` `x11grab` `xmp`
- **Bare samples without a header, which nobody can recognise.** `al` `alaw` `aptx` `aptxhd` `b` `bayer` `bayera` `bgr` `bgra` `bgro` `bitpacked` `c` `cmyk` `cmyka` `f32be` `f32le` `f64be` `f64le` `g` `gray` `graya` `k` `m` `mono` `msbc` `mulaw` `o` `pal` `pcm` `pgmyuv` `r` `r16` `r24` `r32` `rgb565` `rgbo` `s16be` `s16le` `s24be` `s24le` `s32be` `s32le` `s8` `sb` `sbc` `sln` `sw` `u16be` `u16le` `u24be` `u24le` `u32be` `u32le` `u8` `ub` `ul` `uw` `uyvy` `v210` `v210x` `v308` `v408` `v410` `y` `y41p` `ycbcr` `ycbcra` `yuv10`
- **Programs and compilers: that is building software, not converting files.** `als` `asm` `asm-arm-linux` `asm-arm-windows` `asm-arm64-linux` `asm-arm64-windows` `asm-riscv64-linux` `asm-wasm` `asm-x86-64-linux` `asm-x86-64-windows` `asm-x86-linux` `asm-x86-windows` `bat` `batch` `cpp` `cs` `css` `dll` `elf` `elf-arm` `elf-arm64` `elf-riscv64` `elf-x86` `exe` `exe-arm` `exe-arm64` `exe-x86` `go` `grub` `js` `less` `py` `rs` `s` `scss` `sh` `wasm` `wat`
- **Protected on purpose, or a brand of printer only.** `aa` `aax` `lit` `pcl` `pclm` `pwg` `rpgmvp` `xps`
