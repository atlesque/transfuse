# Other people's work in Transfuse

Transfuse is [MIT](LICENSE). These parts of it build on code by others.

## anydoc

[`rtf.blood`](core/rtf.blood), [`xls.blood`](core/xls.blood), [`odf.blood`](core/odf.blood) and [`slides.blood`](core/slides.blood) are ported in part, from Rust to Blood, from [firecrawl/anydoc](https://github.com/firecrawl/anydoc) at commit `6feb6c2`.

MIT License

Copyright (c) 2026 Sideguide Technologies Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## PPMd

[`ppmd.blood`](core/ppmd.blood) follows PPMd variant H by Dmitry Shkarin, as used in 7-Zip by Igor Pavlov. Both put it in the public domain.

## QOA

[`qoa.blood`](core/qoa.blood) follows the description and reference code of the [Quite OK Audio format](https://github.com/phoboslab/qoa).

MIT License

Copyright (c) 2023 Dominic Szablewski

The same permission and disclaimer as above apply.

## Sound: WavPack, Monkey's Audio, OpenMPT, Speex, GSM and AMR

These were written anew in Blood, with the following libraries as the description of the format. Tables of numbers were taken over from some of them.

- [`wavpack.blood`](core/wavpack.blood): [WavPack](https://github.com/dbry/WavPack). Copyright (c) 1998 - 2025 David Bryant.
- [`ape.blood`](core/ape.blood): [Monkey's Audio](https://monkeysaudio.com). Copyright 2000-2027 Matthew T. Ashland.
- [`tune.blood`](core/tune.blood), [`tune_files.blood`](core/tune_files.blood), [`tune_more.blood`](core/tune_more.blood) and [`tune_med.blood`](core/tune_med.blood): [OpenMPT](https://openmpt.org). Copyright (c) 2004-2026 OpenMPT Project Developers and Contributors, copyright (c) 1997-2003 Olivier Lapicque.
- [`speex.blood`](core/speex.blood) and [`speex_books.blood`](core/speex_books.blood): [Speex](https://www.speex.org). Copyright 2002-2008 Xiph.org Foundation, 2002-2008 Jean-Marc Valin, 2005-2007 Analog Devices Inc., 2005-2008 Commonwealth Scientific and Industrial Research Organisation (CSIRO), 1993, 2002, 2006 David Rowe, 2003 EpicGames, 1992-1994 Jutta Degener, Carsten Bormann.

For these four, the BSD licence:

Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer.
2. Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the documentation and/or other materials provided with the distribution.
3. Neither the name of the copyright holder nor the names of its contributors may be used to endorse or promote products derived from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

[`gsm.blood`](core/gsm.blood) follows [libgsm](https://www.quut.com/gsm/). Copyright 1992, 1993, 1994 by Jutta Degener and Carsten Bormann, Technische Universitaet Berlin.

Permission to use, copy, modify, and distribute this software for any purpose with or without fee is hereby granted, provided that this notice is not removed and that neither the authors nor the Technische Universitaet Berlin are deemed to have made any representations as to the suitability of this software for any purpose nor are held responsible for any defects of this software. THERE IS ABSOLUTELY NO WARRANTY FOR THIS SOFTWARE.

[`voices.blood`](core/voices.blood), [`amr.blood`](core/amr.blood) and [`amr_wide.blood`](core/amr_wide.blood) follow [opencore-amr](https://sourceforge.net/projects/opencore-amr/) and hold its tables, in another shape. Copyright (C) 1998-2009 PacketVideo. Licensed under the [Apache License, Version 2.0](licences/Apache-2.0.txt).

## TOON

[`toon.blood`](core/toon.blood) is ported from the reference code of [toon-format/toon](https://github.com/toon-format/toon), from TypeScript to Blood.

MIT License

Copyright (c) 2025-PRESENT Johann Schopplich

The same permission and disclaimer as above apply.

## Liberation Sans, Liberation Mono and DejaVu Sans

[`faces.blood`](core/faces.blood) holds the letters for PDFs. [`make-faces.py`](scripts/make-faces.py) cut them out of these fonts and gave the parts other names.

Liberation: digitized data copyright (c) 2010 Google Corporation with Reserved Font Arimo, Tinos and Cousine. Copyright (c) 2012 Red Hat, Inc. with Reserved Font Name Liberation. Licensed under the SIL Open Font License, Version 1.1, of which [this is the text](web/host/fonts/OFL.txt). The parts in `faces.blood` stay under that licence.

DejaVu: glyphs imported from Arev fonts are copyright (c) 2006 by Tavmjong Bah, under the same terms as these of Bitstream Vera.

Copyright (c) 2003 by Bitstream, Inc. All Rights Reserved.
Bitstream Vera is a trademark of Bitstream, Inc.
DejaVu changes are in public domain.

Permission is hereby granted, free of charge, to any person obtaining a copy
of the fonts accompanying this license ("Fonts") and associated
documentation files (the "Font Software"), to reproduce and distribute the
Font Software, including without limitation the rights to use, copy, merge,
publish, distribute, and/or sell copies of the Font Software, and to permit
persons to whom the Font Software is furnished to do so, subject to the
following conditions:

The above copyright and trademark notices and this permission notice shall
be included in all copies of one or more of the Font Software typefaces.

The Font Software may be modified, altered, or added to, and in particular
the designs of glyphs or characters in the Fonts may be modified and
additional glyphs or characters may be added to the Fonts, only if the fonts
are renamed to names not containing either the words "Bitstream" or the word
"Vera".

This License becomes null and void to the extent applicable to Fonts or Font
Software that has been modified and is distributed under the "Bitstream
Vera" names.

The Font Software may be sold as part of a larger software package but no
copy of one or more of the Font Software typefaces may be sold by itself.

THE FONT SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS
OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT OF COPYRIGHT, PATENT,
TRADEMARK, OR OTHER RIGHT. IN NO EVENT SHALL BITSTREAM OR THE GNOME
FOUNDATION BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, INCLUDING
ANY GENERAL, SPECIAL, INDIRECT, INCIDENTAL, OR CONSEQUENTIAL DAMAGES,
WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF
THE USE OR INABILITY TO USE THE FONT SOFTWARE OR FROM OTHER DEALINGS IN THE
FONT SOFTWARE.

Except as contained in this notice, the names of Gnome, the Gnome
Foundation, and Bitstream Inc., shall not be used in advertising or
otherwise to promote the sale, use or other dealings in this Font Software
without prior written authorization from the Gnome Foundation or Bitstream
Inc., respectively. For further information, contact: fonts at gnome dot
org.

## Adobe Glyph List

[`letter_names.blood`](core/letter_names.blood) holds names and numbers from the [Adobe Glyph List For New Fonts](https://github.com/adobe-type-tools/agl-aglfn), and from the older lists beside it, the one of Zapf Dingbats included.

Copyright 2002-2019 Adobe (http://www.adobe.com/).

Redistribution and use in source and binary forms, with or
without modification, are permitted provided that the
following conditions are met:

Redistributions of source code must retain the above
copyright notice, this list of conditions and the following
disclaimer.

Redistributions in binary form must reproduce the above
copyright notice, this list of conditions and the following
disclaimer in the documentation and/or other materials
provided with the distribution.

Neither the name of Adobe nor the names of its contributors
may be used to endorse or promote products derived from this
software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND
CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES,
INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF
MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR
CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT
NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION)
HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR
OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

## JPEG XL: jxl-oxide

[`jxl.blood`](core/jxl.blood), [`jxl_codes.blood`](core/jxl_codes.blood), [`jxl_plain.blood`](core/jxl_plain.blood), [`jxl_waves.blood`](core/jxl_waves.blood) and [`jxl_look.blood`](core/jxl_look.blood) are ported in part, from Rust to Blood, from [jxl-oxide](https://github.com/tirr-c/jxl-oxide), which may be used under the MIT License or the Apache License 2.0. The MIT License was chosen here.

MIT License

Copyright (c) Wonwoo Choi and the contributors to jxl-oxide

The same permission and disclaimer as above apply.

## JPEG XR: jxrlib

[`jxr.blood`](core/jxr.blood) is ported from C to Blood from jxrlib, Microsoft's own reader of JPEG XR.

BSD 2-Clause License. Copyright © Microsoft Corp. All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

* Redistributions of source code must retain the above copyright notice, this
  list of conditions and the following disclaimer.

* Redistributions in binary form must reproduce the above copyright notice,
  this list of conditions and the following disclaimer in the documentation
  and/or other materials provided with the distribution.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

## AVIF: dav1d and AV1's specification

[`av1_waves.blood`](core/av1_waves.blood) is ported to Blood from [dav1d](https://code.videolan.org/videolan/dav1d), by way of its translation to Rust, [rav1d](https://github.com/memorysafety/rav1d). [`av1.blood`](core/av1.blood) and the other files for AVIF were written from the specification of AV1 by the Alliance for Open Media. The tables of numbers in [`av1_tables.blood`](core/av1_tables.blood) are the ones in that specification, which every reader of AV1 has to use, dav1d too.

BSD 2-Clause License. Copyright © 2018-2019, VideoLAN and dav1d authors. Copyright © 2023-2024, VideoLAN, dav1d authors, and Internet Security Research Group. All rights reserved.

The same conditions and disclaimer as above, for JPEG XR, apply.

## X3DB: Assimp

The way through a Fast Infoset file in [`infoset.blood`](core/infoset.blood), and its lists of names from ISO/IEC 19776-3, are ported to Blood from [Assimp](https://github.com/assimp/assimp) 5.0.1.

Copyright (c) 2006-2019, assimp team. All rights reserved.

The BSD licence with three conditions applies, as above for WavPack and the others.

## Films in Theora: libtheora

[`theora.blood`](core/theora.blood) was written from the Theora specification by the Xiph.Org Foundation. Its tables of numbers, and some steps where that text leaves room, come from [libtheora](https://gitlab.xiph.org/xiph/theora).

Copyright (C) 2002-2009 Xiph.org Foundation

The BSD licence with three conditions applies, as above for WavPack and the others, with "Xiph.org Foundation" in place of the copyright holder.

## Films in VP8 and VP9: libvpx

[`vp8.blood`](core/vp8.blood) was written from RFC 6386 and [`vp9.blood`](core/vp9.blood) and its parts from Google's description of VP9. The tables of numbers in [`vp8_tables.blood`](core/vp8_tables.blood) and [`vp9_tables.blood`](core/vp9_tables.blood) come from [libvpx](https://chromium.googlesource.com/webm/libvpx).

Copyright (c) 2010, The WebM Project authors. All rights reserved.

The BSD licence with three conditions applies, as above for WavPack and the others, with "Google, nor the WebM Project" in place of the copyright holder.

## Camera raw: dcraw

[`rawphoto.blood`](core/rawphoto.blood), [`rawcodes.blood`](core/rawcodes.blood) and [`develop.blood`](core/develop.blood) were written anew, with [dcraw](https://www.dechifro.org/dcraw/) by Dave Coffin (copyright 1997-2018) as the description of how each camera packs its photos. Tables of numbers were taken over from it. None of its restricted functions for Foveon sensors were used; all its other code is free for all uses.

## Blood's browser host and Plus Jakarta Sans

See [their](web/host/vendor/LICENSE) [licences](web/host/fonts/OFL.txt).
