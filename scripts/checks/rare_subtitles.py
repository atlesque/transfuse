"""Subtitles of old players, against ffmpeg. Run by verify.py, which has the helpers."""


def rare_cues(path):
    out = []
    for part in re.split(r"\n\n+(?=\d+\n)", open(path, encoding="utf-8").read().strip()):
        lines = part.split("\n")
        times = [sum(float(x) * y for x, y in zip(t.replace(",", ".").split(":"), (3600, 60, 1))) for t in lines[1].split(" --> ")]
        words = re.sub(r"\s+", " ", re.sub(r"<[^>]*>|\{[^}]*\}", "", " ".join(lines[2:])).replace("&amp;", "&")).strip()
        if words:
            out.append((round(times[0] * 1000), round(times[1] * 1000), words))
    return out


# Each file, and how far the ends may lie apart. ffmpeg lets the last piece of a kind without ends stay for ever.
for name, text, step in [
    ("talk.jss", "#T100\n# a note\n0:00:01.00 0:00:02.50 D Hello \\Iyou\\i{aside} there\n0:00:03.25 0:00:04.00 JL Two\\nlines here\n@600 @750 D By number\n", 10),
    ("talk.rt", "<window type='generic' duration='30'>\n<time begin=\"00:00:01.00\" end=\"00:00:02.50\"/>Hello <i>you</i>\n<time begin=\"3.20\" end=\"5\"/><clear/>Two<br/>lines &amp; more\n</window>\n", 10),
    ("talk.aqt", "-->> 000025\nHello\nthere\n\n-->> 000075\n\n-->> 000100\nAgain\n\n-->> 000150\n\n", 10),
    ("talk.pjs", "10,25,\"Hello there\"\n30,45,\"Two|lines\"\n", 100),
    ("talk.vplayer", "00:00:01:Hello there\n00:00:03:Two|lines\n00:00:05:End\n00:00:07: \n", 10),
    ("one.sub", "[TITLE]\nx\n[AUTHOR]\n[SOURCE]\n[BEGIN]\n[00:00:01]\nHello there\n[00:00:03]\n\n[00:00:04]\nTwo|lines\n[00:00:06]\n\n[END]\n", 10),
]:
    open(name, "w", encoding="utf-8").write(text)
    if not make(name, f"rare-{name}.srt"):
        continue
    how = ["-f", "subviewer1"] if name == "one.sub" else ["-f", "vplayer"] if name.endswith("vplayer") else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", *how, "-i", name, f"theirs-{name}.srt"], check=True)
    ours, theirs = rare_cues(f"rare-{name}.srt"), rare_cues(f"theirs-{name}.srt")
    same = len(ours) == len(theirs) and all(abs(a[0] - b[0]) <= step and a[2] == b[2] and (abs(a[1] - b[1]) <= step or i + 1 == len(ours)) for i, (a, b) in enumerate(zip(ours, theirs)))
    check(f"{name} opens", same, "" if same else f"{ours} {theirs}")

# ffmpeg counts the pictures of Spruce as thousandths and shifts the talks of TED by their title, so these are told here.
open("disc.stl", "w").write("//Comment\n$FontSize = 30\n00:00:01:00 , 00:00:02:10 , Hello ^Iyou^I there\n00:00:03:05,00:00:04:00,Two|lines\n")
if make("disc.stl", "disc.srt"):
    check("disc.stl opens", rare_cues("disc.srt") == [(1000, 2400, "Hello you there"), (3200, 4000, "Two lines")], repr(rare_cues("disc.srt")))
json.dump({"captions": [{"duration": 1500, "content": "Hello\nthere", "startOfParagraph": True, "startTime": 1000}, {"duration": 800, "content": "Again", "startOfParagraph": False, "startTime": 3000}]}, open("talk.json", "w"))
if make("talk.json", "talk.srt"):
    check("talk.json of TED opens", rare_cues("talk.srt") == [(1000, 2500, "Hello there"), (3000, 3800, "Again")], repr(rare_cues("talk.srt")))
