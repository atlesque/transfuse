"""Films, against ffmpeg and its encoders. Run by verify.py, which has the helpers."""
if shutil.which("ffmpeg") and module("numpy"):
    import concurrent.futures
    import numpy as np

    known = ffmpeg("-hide_banner", "-encoders").decode()
    scene = ["-f", "lavfi", "-i", "testsrc2=s=166x118:r=25:d=0.6,noise=alls=9:allf=t"]
    tune = ["-f", "lavfi", "-i", "aevalsrc='0.4*sin(2*PI*(200+300*t)*t)|0.3*sin(2*PI*400*t*t)':s=44100:d=0.6"]

    def film(name, coder, *args, sound="", dots="yuv420p"):
        """How to make a film: its name, the encoder of the pictures and its settings."""
        return name, coder, ["-pix_fmt", dots, "-c:v", coder, *args], (["-c:a", *sound.split()] if sound else [])

    x264, x265 = (lambda p: ("-x264-params", p)), (lambda p: ("-x265-params", "log-level=none:pools=1:frame-threads=1" + (":" + p if p else "")))
    films = [
        film("avc.mp4", "libx264", sound="aac"), film("avc-plain.h264", "libx264", "-profile:v", "baseline"), film("avc-fields.mkv", "libx264", *x264("interlaced=1:keyint=6"), "-vf", "crop=160:112"),
        film("avc-weighed.ts", "libx264", *x264("weightp=2:weightb=1:ref=5:bframes=4:b-pyramid=normal:direct=temporal:keyint=8"), sound="mp2"), film("avc-hands.mov", "libx264", *x264("cabac=0:8x8dct=1:open-gop=1:keyint=5"), sound="alac"),
        film("avc-high10.mkv", "libx264", dots="yuv420p10le", sound="flac"), film("avc-422.mkv", "libx264", dots="yuv422p"), film("avc-444.mkv", "libx264", dots="yuv444p"), film("avc-exact.mkv", "libx264", "-qp", "0"), film("avc-slices.flv", "libx264", *x264("slices=4:aq-mode=3"), sound="aac"),
        film("hevc.mp4", "libx265", *x265(""), "-tag:v", "hvc1", sound="aac"), film("hevc-bare.h265", "libx265", *x265("bframes=4:b-pyramid=1:keyint=8:open-gop=1")), film("hevc-10.mkv", "libx265", *x265("amp=1:rect=1:weightb=1"), dots="yuv420p10le", sound="libopus -b:a 64k"),
        film("hevc-12.mkv", "libx265", *x265(""), dots="yuv422p12le"), film("hevc-444.mkv", "libx265", *x265("tskip=1:cu-lossless=1:slices=2"), dots="yuv444p"), film("hevc-exact.mkv", "libx265", *x265("lossless=1")),
        film("vp8.webm", "libvpx", "-b:v", "300k", "-auto-alt-ref", "1", sound="libvorbis"), film("vp8.ivf", "libvpx", "-b:v", "150k", "-slices", "4", "-error-resilient", "1"), film("vp8-profile3.webm", "libvpx", "-b:v", "150k", "-profile:v", "3"),
        film("vp9.webm", "libvpx-vp9", "-b:v", "300k", sound="libopus"), film("vp9-444.webm", "libvpx-vp9", "-b:v", "300k", "-profile:v", "1", dots="yuv444p"), film("vp9-10.mkv", "libvpx-vp9", "-b:v", "300k", "-profile:v", "2", dots="yuv420p10le"), film("vp9-exact.ivf", "libvpx-vp9", "-lossless", "1"),
        film("av1.mp4", "libaom-av1", "-cpu-used", "5", "-crf", "35", sound="aac"), film("av1-10.webm", "libaom-av1", "-cpu-used", "6", "-crf", "30", dots="yuv420p10le"), film("av1-444.mkv", "libaom-av1", "-cpu-used", "6", "-crf", "40", dots="yuv444p"), film("av1-bare.obu", "libsvtav1", "-preset", "8", "-crf", "35"),
        film("av1-grain.ivf", "libaom-av1", "-cpu-used", "6", "-crf", "40", "-aom-params", "film-grain-test=3"), film("jpegs.mjpeg", "mjpeg", "-q:v", "3", dots="yuvj420p"), film("mpeg1.mpg", "mpeg1video", "-q:v", "4", "-bf", "2", sound="mp2"), film("mpeg2.vob", "mpeg2video", "-q:v", "4", "-bf", "2", sound="ac3"), film("mpeg2-fields.ts", "mpeg2video", "-q:v", "4", "-bf", "2", "-flags", "+ildct+ilme", "-alternate_scan", "1", "-intra_vlc", "1", sound="ac3"),
        film("mpeg2-422.mkv", "mpeg2video", "-q:v", "4", dots="yuv422p"), film("raw.y4m", "rawvideo"), film("photos.avi", "mjpeg", "-q:v", "3", dots="yuvj420p", sound="pcm_s16le"), film("moving.apng", "apng", dots="rgb24"), film("moving.gif", "gif", dots="rgb8"),
    ]
    films += [
        film("divx.mkv", "mpeg4", "-q:v", "5", sound="libmp3lame"), film("divx-between.mp4", "mpeg4", "-q:v", "5", "-bf", "2", "-flags", "+mv4+qpel", "-mpeg_quant", "1", sound="aac"), film("divx-fields.mkv", "mpeg4", "-q:v", "6", "-flags", "+ildct+ilme"),
        film("divx-parts.mp4", "mpeg4", "-q:v", "6", "-ps", "200", "-data_partitioning", "1"), film("xvid.avi", "libxvid", "-q:v", "5", "-gmc", "1", "-mpeg_quant", "1"), film("phone.3gp", "h263", "-q:v", "6", "-vf", "scale=176:144"),
        film("flash.flv", "flv", "-q:v", "5", sound="libmp3lame"), film("theora.ogv", "libtheora", "-q:v", "5", sound="libvorbis"), film("theora-422.ogv", "libtheora", "-q:v", "8", dots="yuv422p"), film("theora-444.mkv", "libtheora", "-q:v", "3", dots="yuv444p"),
    ]
    # Their pictures can't be read, but their sound can.
    voices = [film("windows.wmv", "wmv2", "-q:v", "5", sound="wmav2")]
    # Without this ffmpeg takes short cuts with MPEG-4: other rounding, and no vectors of fields in between.
    exact = ["-threads", "1", "-flags", "bitexact", "-idct", "simple"]

    def raw(f, *more):
        old = f.startswith(("film-divx", "film-xvid", "film-phone", "film-flash"))
        return np.frombuffer(ffmpeg(*(exact if old else []), "-i", f, "-map", "0:v:0", "-fps_mode", "passthrough", *more, "-f", "rawvideo", "-"), np.uint8)

    def probe(f, *what):
        return subprocess.run(["ffprobe", "-v", "error", *what, "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout

    def times(f):
        t = [float(v) for v in re.findall(r"\d+\.\d+", probe(f, "-select_streams", "v:0", "-show_entries", "frame=pts_time"))]
        return np.array(t) - (t[0] if t else 0)

    def heard(f):
        """The sound at 16000 Hz, counted from the first picture."""
        starts = [float(re.search(r"-?\d+\.\d+", probe(f, "-select_streams", k + ":0", "-show_entries", "frame=pts_time") or "0.0")[0]) for k in "va"]
        s = np.frombuffer(ffmpeg("-i", f, "-map", "0:a:0", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"), "<i2").astype(float)
        off = round((starts[1] - starts[0]) * 16000)
        return s[-off:] if off < 0 else np.concatenate([np.zeros(off), s])

    def apart(a, b):
        """How far one sound lies from the other, in steps of 1/16000 s, and how close they are, in dB."""
        n = min(len(a), len(b)) - 1200
        best = min(range(-500, 501), key=lambda k: np.sum((a[600 + k:n - 600 + k] - b[600:n - 600]) ** 2))
        d = a[600 + best:n - 600 + best] - b[600:n - 600]
        return best, 10 * np.log10(np.sum(b[600:n - 600] ** 2) / (np.sum(d ** 2) + 1))

    def one(way):
        name, coder, looks, sound = way
        if not re.search(rf" {coder} ", known):
            return name, None
        stem = "film-" + name.replace(".", "-")
        f = f"film-{name}"
        bare = name.endswith((".h264", ".mjpeg", ".h265", ".ivf", ".y4m", ".obu", ".apng", ".gif"))
        try:
            ffmpeg("-y", *scene, *([] if bare or not sound else tune + sound), *looks, *(["-f", "vob"] if name.endswith((".mpg", ".vob")) else []), f)
            want = raw(f, *(["-pix_fmt", "rgb24"] if coder in ("apng", "gif") else []))
            if coder in ("apng", "gif"):
                # Colours turn into light and shades on the way, so these are only compared by eye.
                r = run(f, stem + ".mp4")
                if r.returncode:
                    return name, r.stderr.strip()
                got = raw(stem + ".mp4", "-pix_fmt", "rgb24")
                off = 10 * np.log10(65025 / np.mean((got.astype(float) - want) ** 2)) if len(got) == len(want) else 0
                return name, "" if off > (22 if coder == "gif" else 26) else f"MP4 differs, {off:.1f} dB"
            r = run(f, stem + ".y4m") if not name.endswith(".y4m") else run(f, stem + ".yuv")
            if r.returncode:
                return name, r.stderr.strip()
            if coder == "mjpeg":
                want = raw(f, "-pix_fmt", "yuv420p")
            got = np.fromfile(stem + ".yuv", np.uint8) if name.endswith(".y4m") else raw(stem + ".y4m")
            if coder == "mjpeg":
                # These go through red, green and blue, which softens the colours of this noise.
                if len(got) != len(want) or np.mean((got.astype(float) - want) ** 2) > 30:
                    return name, "pictures differ"
            elif not np.array_equal(got, want):
                return name, f"pictures differ, {len(got)} and {len(want)} bytes"
            steps = times(f)
            for to in ("mp4", "mov", "mkv"):
                new = f"{stem}.{to}"
                r = run(f, new)
                if r.returncode:
                    return name, f"{to}: {r.stderr.strip()}"
                said = subprocess.run(["ffmpeg", "-v", "warning", "-i", new, "-map", "0", "-f", "null", "-"], capture_output=True, text=True).stderr
                # Raw sound in MKV never says which speaker is which.
                said = "\n".join(v for v in said.strip().split("\n") if "Guessed Channel Layout" not in v)
                if said:
                    return name, f"{to}: ffmpeg says {said[:200]}"
                now = times(new)
                if len(now) != (len(steps) or 15) or len(steps) and name != "av1-bare.obu" and np.max(np.abs(now - steps)) > 0.0021:
                    return name, f"{to}: {len(now)} pictures for {len(steps)}, or at other times"
                same = coder in ("libx264", "libx265") or to == "mkv" and coder not in ("rawvideo", "mjpeg", "flv", "h263")
                a = raw(new) if same else raw(new, "-pix_fmt", "yuv420p")
                b = want if same else raw(f, "-pix_fmt", "yuv420p")
                if same and not np.array_equal(a, b):
                    return name, f"{to}: copied pictures differ"
                if not same and (len(a) != len(b) or np.mean((a.astype(float) - b) ** 2) > 45):
                    return name, f"{to}: packed pictures differ"
                if sound and not bare:
                    lag, close = apart(heard(new), heard(f))
                    # Vorbis in OGV may start with a short block, which isn't counted here.
                    if abs(lag) > (48 if name.endswith(".ogv") else 16) or close < 20:
                        return name, f"{to}: sound is {lag / 16:.1f} ms late, {close:.0f} dB"
            return name, ""
        except subprocess.CalledProcessError as e:
            return name, f"{os.path.basename(str(e.cmd[0]))}: {e.stderr[-200:]}"

    def only_heard(way):
        name, coder, looks, sound = way
        if not re.search(rf" {coder} ", known):
            return name, None
        f = f"film-{name}"
        try:
            ffmpeg("-y", *scene, *tune, *sound, *looks, f)
            r = run(f, f + ".wav")
            if r.returncode:
                return name, r.stderr.strip()
            ours, theirs = (np.frombuffer(ffmpeg("-i", v, "-map", "0:a:0", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"), "<i2").astype(float) for v in (f + ".wav", f))
            lag, close = apart(ours, theirs)
            if abs(lag) > 400 or close < 20:
                return name, f"sound is {lag / 16:.1f} ms late, {close:.0f} dB"
            r = run(f, f + ".mp4")
            return name, "" if r.returncode == 1 and "can't be read yet" in r.stderr else "its pictures should be refused"
        except subprocess.CalledProcessError as e:
            return name, f"{os.path.basename(str(e.cmd[0]))}: {e.stderr[-200:]}"

    with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as crew:
        read = list(crew.map(one, films))
        listened = list(crew.map(only_heard, voices))
    for what, all_ in (("films read like ffmpeg does and saved as MP4, MOV and MKV", read), ("films give their sound", listened)):
        for name, why in all_:
            if why is None:
                skip(f"film-{name}", "ffmpeg here can't make it")
            elif why:
                check(f"film-{name}", False, why)
        check(f"{sum(v == '' for _, v in all_)} {what}", all(not v for _, v in all_) and any(v == "" for _, v in all_))
