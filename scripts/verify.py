#!/usr/bin/env python3
"""Runs the built `transfuse` program and judges its output with other people's decoders.

Needs ffmpeg. Usage: scripts/verify.py build/transfuse
"""
import csv, json, math, os, struct, subprocess, sys, tempfile, tomllib, wave

tool = os.path.abspath(sys.argv[1])
work = tempfile.mkdtemp(prefix="transfuse-")
os.chdir(work)
failures = 0


def check(name, ok, detail=""):
    global failures
    failures += not ok
    print(("ok    " if ok else "FAIL  ") + name + (f"  {detail}" if detail else ""))


def run(*args):
    return subprocess.run([tool, *args], capture_output=True, text=True, encoding="utf-8")


def make(src, to):
    r = run(src, to)
    if r.returncode:
        check(f"{src} -> {to}", False, r.stderr.strip())
    return r.returncode == 0


def ffmpeg(*args):
    return subprocess.run(["ffmpeg", "-v", "error", *args], capture_output=True, check=True).stdout


def pixels(path):
    return ffmpeg("-i", path, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-")


def psnr(a, b):
    if len(a) != len(b):
        return 0.0
    error = sum((x - y) ** 2 for x, y in zip(a, b)) / len(a)
    return 99.0 if error == 0 else 10 * math.log10(255 ** 2 / error)


# A smooth picture with hard edges, made by ffmpeg.
ffmpeg("-f", "lavfi", "-i", "gradients=s=320x200:c0=red:c1=gold:c2=navy:n=3:seed=4:d=1,drawbox=60:50:90:70:white:fill",
       "-frames:v", "1", "-pix_fmt", "rgb24", "photo.png")
original = pixels("photo.png")
for to, least in [("webp", 99), ("bmp", 99), ("qoi", 99), ("ppm", 99), ("jpg", 32), ("gif", 28)]:
    if make("photo.png", f"out.{to}"):
        score = psnr(original, pixels(f"out.{to}"))
        check(f"png -> {to}", score >= least, f"{score:.1f} dB")
for source in ["webp", "bmp", "qoi", "ppm"]:
    if make(f"out.{source}", f"from-{source}.png"):
        check(f"{source} -> png", pixels(f"from-{source}.png") == original, "same pixels")
for source, least in [("jpg", 32), ("gif", 28)]:
    if make(f"out.{source}", f"from-{source}.png"):
        score = psnr(original, pixels(f"from-{source}.png"))
        check(f"{source} -> png", score >= least, f"{score:.1f} dB")
open("mark.svg", "w").write("<svg xmlns='http://www.w3.org/2000/svg' width='40' height='20'><rect width='20' height='20' fill='#ff0000'/><rect x='20' width='20' height='20' fill='#0000ff'/></svg>")
if make("mark.svg", "mark.png"):
    p = pixels("mark.png")
    left, right = p[(10 * 40 + 5) * 3:][:3], p[(10 * 40 + 35) * 3:][:3]
    check("svg -> png", len(p) == 2400 and left == b"\xff\0\0" and right == b"\0\0\xff")

with wave.open("tone.wav", "wb") as w:
    w.setnchannels(2), w.setsampwidth(2), w.setframerate(44100)
    w.writeframes(b"".join(struct.pack("<hh", int(12000 * math.sin(i / 20)), int(9000 * math.sin(i / 31))) for i in range(44100)))
sound = lambda path: ffmpeg("-i", path, "-f", "s16le", "-")
if make("tone.wav", "tone.flac"):
    check("wav -> flac", sound("tone.flac") == sound("tone.wav"), "same samples")
if make("tone.flac", "again.wav"):
    check("flac -> wav", sound("again.wav") == sound("tone.wav"), "same samples")

table = [["name", "age", "note"], ["Janssens, An", "41", 'says "hi"'], ["José", "29", ""], ["Li", "35", "007"]]
with open("people.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows(table)
if make("people.csv", "people.json"):
    rows = json.load(open("people.json", encoding="utf-8"))
    check("csv -> json", rows[0] == {"name": "Janssens, An", "age": 41, "note": 'says "hi"'} and rows[2]["note"] == "007", json.dumps(rows[2]))
if make("people.json", "back.csv"):
    check("json -> csv", list(csv.reader(open("back.csv", newline="", encoding="utf-8"))) == table)
if make("people.csv", "people.toml"):
    tomllib.load(open("people.toml", "rb"))
    check("csv -> toml", True, "parses")
settings = {"title": "Transfuse", "owner": {"name": "An", "ports": [80, 443], "live": True, "ratio": 0.5}}
json.dump(settings, open("settings.json", "w"))
if make("settings.json", "settings.toml"):
    check("json -> toml", tomllib.load(open("settings.toml", "rb")) == settings)
if make("settings.json", "settings.yaml") and make("settings.yaml", "round.json"):
    check("json -> yaml -> json", json.load(open("round.json")) == settings)

open("notes.md", "w").write("# Notes\n\nSome **bold** text.\n\n<script>alert(1)</script>\n")
if make("notes.md", "notes.html"):
    page = open("notes.html").read()
    check("md -> html", "<strong>bold</strong>" in page and "<script>" not in page, "scripts are left out")

before = open("out.jpg", "rb").read()
check("never replaces a file", run("photo.png", "out.jpg").returncode == 1 and open("out.jpg", "rb").read() == before)
check("refuses a missing file", run("nope.png", "jpg").returncode == 1)
check("refuses an impossible pair", run("notes.md", "x.png").returncode == 1 and not os.path.exists("x.png"), run("notes.md", "x.png").stderr.strip())
open("broken.png", "wb").write(open("photo.png", "rb").read()[:400])
check("refuses a broken file", run("broken.png", "b.jpg").returncode == 1, run("broken.png", "b.jpg").stderr.strip())
print(f"\n{failures} failed" if failures else "\nAll good")
sys.exit(failures > 0)
