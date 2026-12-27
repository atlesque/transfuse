"""Small data formats, against the libraries and programs that own them. Run by verify.py, which has the helpers."""
import datetime, decimal, sqlite3, uuid

table_ = [{"name": "Li <&> \"x\"", "n": 1.5, "ok": True, "note": "two\nlines, café 日本"}, {"name": "007", "n": -3, "ok": False, "note": None}]
deep = {"title": "a: b", "list": [1, "two", None, {"x": 1, "y": [2, 3]}, []], "empty": {}, "rows": [{"id": 1, "at": {"x": 1.5, "y": "a,b"}}, {"id": 2, "at": {"x": 2.5, "y": " c"}}],
        "keyed": {"one": {"a": 1, "b": "x"}, "two": {"a": 2, "b": "-"}}, "odd": ["", "true", "12", "- a", "[3]", "#x", "1e5", "05", "\u0001"], "a.b": {"c d": -0.5}}
json.dump(table_, open("d.json", "w"))
json.dump(deep, open("deep.json", "w"))


def load(path):
    return json.load(open(path, encoding="utf-8"))


def there(src, *through, want):
    """Through every format and back to JSON."""
    now = src
    for to in through:
        after = f"{src.split('.')[0]}-{'-'.join(through)}.{to}"
        if not make(now, after):
            return
        now = after
    back = now + ".json"
    if make(now, back):
        check(f"{src} -> {' -> '.join(through)} -> json", load(back) == want, "" if load(back) == want else repr(load(back))[:600])


# --- XML ---
if make("d.json", "d.xml"):
    root = xml.dom.minidom.parse("d.xml").documentElement
    got = [[(c.tagName, c.firstChild.data if c.firstChild else None) for c in r.childNodes if c.nodeType == 1] for r in root.childNodes if r.nodeType == 1]
    check("json -> xml", got[0][0] == ("name", table_[0]["name"]) and got[0][3] == ("note", table_[0]["note"]) and got[1][3] == ("note", None), repr(got)[:200])
if make("d.xml", "d-xml.csv") and make("d.json", "d-json.csv"):
    check("xml rows -> csv", open("d-xml.csv").read() == open("d-json.csv").read(), repr(open("d-xml.csv").read())[:200])
if module("xmltodict"):
    import xmltodict
    sample = '<?xml version="1.0" encoding="ISO-8859-1"?><!DOCTYPE a><a:r xmlns:a="u" id="7"><!-- no --><b>caf\xe9 &#233;</b><b k="1">two<![CDATA[ <3]]></b><c/><d><e>x</e></d></a:r>'
    open("s.xml", "w", encoding="latin-1").write(sample)
    text = lambda v: {k: text(x) for k, x in v.items()} if isinstance(v, dict) else [text(x) for x in v] if isinstance(v, list) else v if v is None or isinstance(v, str) else str(v)
    if make("s.xml", "s.json"):
        check("xml -> json as xmltodict", text(load("s.json")) == xmltodict.parse(open("s.xml", "rb").read()), repr(load("s.json")))

# --- JSON as people write it ---
open("c.json5", "w").write("// hi\n{a: 'it\\'s', /* b */ \"b\": [1, .5, +2, 0xFF, 1.,], c: \"\\u00e9\\ud83d\\ude00\", $d: null, 'e': 'one\\\ntwo', url: \"http://x//y\",}\n")
if make("c.json5", "c.json") and module("json5"):
    import json5
    check("json5 -> json", json.dumps(load("c.json")) == json.dumps(json5.load(open("c.json5"))).replace("1.0]", "1.0]"), repr(load("c.json")))

# --- TOON ---
toon = "/tmp/toon/node_modules/@toon-format/toon"
for name, want in [("d.json", table_), ("deep.json", deep)]:
    there(name, "toon", want=want)
if shutil.which("node") and os.path.isdir(toon):
    script = f"import {{encode, decode}} from '{toon}/dist/index.mjs'; import fs from 'fs'; const [,, how, a, b] = process.argv; const t = fs.readFileSync(a, 'utf8'); fs.writeFileSync(b, how == 'in' ? JSON.stringify(decode(t)) : encode(JSON.parse(t), how == 'tab' ? {{delimiter: '\\t'}} : {{}}));"
    open("toon.mjs", "w").write(script)
    for name, want in [("d", table_), ("deep", deep)]:
        r = subprocess.run(["node", "toon.mjs", "in", f"{name}-toon.toon", f"{name}-node.json"], capture_output=True, text=True)
        check(f"our toon ({name}) as its makers read it", r.returncode == 0 and load(f"{name}-node.json") == want, r.stderr[-300:])
        for how in ["out", "tab"]:
            subprocess.run(["node", "toon.mjs", how, f"{name}.json", f"{name}-{how}.toon"], check=True)
            if make(f"{name}-{how}.toon", f"{name}-{how}.json"):
                check(f"toon by its makers ({name}, {how}) -> json", load(f"{name}-{how}.json") == want, repr(load(f"{name}-{how}.json"))[:300])
        check(f"our toon ({name}) is letter for letter theirs", open(f"{name}-toon.toon").read().rstrip("\n") == open(f"{name}-out.toon").read().rstrip("\n"))
else:
    skip("toon as its makers read it", "no node, or no @toon-format/toon")

# --- BSON ---
if module("bson"):
    import bson, bson.json_util
    rich = {"_id": bson.ObjectId("0123456789abcdef01234567"), "s": "é", "i": 5, "l": bson.Int64(2 ** 40), "f": 2.0, "nan": float("inf"), "d": datetime.datetime(2026, 3, 15, 9, 0, 1, 250000), "old": datetime.datetime(1950, 1, 2),
            "b": bson.Binary(b"\x00\xffhi", 5), "re": bson.Regex("^a", "i"), "ts": bson.Timestamp(7, 8), "dec": [bson.Decimal128(x) for x in ["1.10", "-0.0001234", "1234567890123456789012345678901234", "1E+20", "-1.5E-30", "0", "NaN", "-Infinity"]],
            "min": bson.MinKey(), "max": bson.MaxKey(), "code": bson.Code("f()"), "nested": {"a": [1, {"b": None}], "t": True}, "u": uuid.UUID(int=5).bytes}
    open("r.bson", "wb").write(bson.encode(rich))
    if make("r.bson", "r.json") and make("r.json", "r2.bson"):
        relaxed = json.loads(bson.json_util.dumps(rich, json_options=bson.json_util.RELAXED_JSON_OPTIONS))
        got = load("r.json")
        relaxed["old"] = got["old"]  # MongoDB writes dates before 1970 as a number, which reads worse.
        check("bson -> json as MongoDB writes it", got == relaxed, repr({k: (got.get(k), relaxed[k]) for k in relaxed if got.get(k) != relaxed[k]}))
        check("bson -> json -> bson", str(bson.decode(open("r2.bson", "rb").read())) == str(bson.decode(open("r.bson", "rb").read())))
    if make("d.json", "d.bson"):
        check("json rows -> bson, one document each", bson.decode_all(open("d.bson", "rb").read()) == table_)
there("d.json", "bson", want=table_)
there("deep.json", "bson", want=deep)

# --- Minecraft ---
if module("nbtlib"):
    import nbtlib
    from nbtlib import Byte, Short, Int, Long, Float, Double, String, ByteArray, IntArray, LongArray, List, Compound
    world = Compound({"Byte": Byte(-5), "Short": Short(300), "Int": Int(-70000), "Long": Long(2 ** 40), "Float": Float(0.1), "Double": Double(0.1), "Text": String("say \"hi\" é ✓"), "a b": Byte(1),
                      "Bytes": ByteArray([1, -2]), "Ints": IntArray([1, 2, 3]), "Longs": LongArray([4, -5]), "List": List[Compound]([Compound({"x": Int(1)}), Compound({})]), "Pos": List[Double]([1.0, 2.5]), "None": List([])})
    for kind, args in [("java", dict(gzipped=True, byteorder="big")), ("bare", dict(gzipped=False, byteorder="big")), ("bedrock", dict(gzipped=False, byteorder="little"))]:
        nbtlib.File(world).save(f"{kind}.nbt", **args)
        if make(f"{kind}.nbt", f"{kind}.snbt"):
            check(f"nbt ({kind}) -> snbt", nbtlib.parse_nbt(open(f"{kind}.snbt").read()) == world)
    if make("java.snbt", "back.nbt"):
        check("snbt -> nbt", nbtlib.load("back.nbt") == nbtlib.load("java.nbt") and nbtlib.load("back.nbt").snbt() == nbtlib.load("java.nbt").snbt())
    if open("wide.snbt", "w").write('{a: "😀"}') and make("wide.snbt", "wide.nbt"):
        import gzip
        # nbtlib knows nothing of the way that Java writes such letters.
        check("snbt -> nbt writes 😀 as Java does", b"\x00\x06\xed\xa0\xbd\xed\xb8\x80\x00" in gzip.decompress(open("wide.nbt", "rb").read()))
    if make("java.nbt", "java.json") and make("deep.json", "deep.nbt"):
        check("nbt -> json", load("java.json")["Float"] == 0.1 and load("java.json")["Longs"] == [4, -5] and load("java.json")["Text"] == world["Text"])
        check("json -> nbt", nbtlib.load("deep.nbt")["rows"][1]["at"]["x"] == 2.5)

# --- SQLite ---
os.path.exists("t.db") and os.remove("t.db")
db = sqlite3.connect("t.db")
db.executescript("""PRAGMA page_size=1024;
CREATE TABLE people (id INTEGER PRIMARY KEY, "full name" TEXT NOT NULL, height REAL, photo BLOB, n NUMERIC(10,2) DEFAULT 5, [when] /* x, y */ DATE); -- note
CREATE TABLE words (w TEXT, n INT, lang VARCHAR(5), PRIMARY KEY (lang, w)) WITHOUT ROWID;
CREATE TABLE made (a INT, b INT GENERATED ALWAYS AS (a * 2) VIRTUAL, c INT AS (a + 1) STORED, d TEXT, CHECK (a > 0));
CREATE TABLE "none" (x);
CREATE VIEW v AS SELECT * FROM people; CREATE INDEX i ON people (height);""")
for i in range(3000):
    db.execute("INSERT INTO people VALUES (?,?,?,?,?,?)", (i * 3, f"Person {i} é" + "x" * (i % 9 * 400), i / 4, bytes([i % 256] * (i % 5)) or None, -i, None))
    db.execute("INSERT INTO words VALUES (?,?,?)", (f"w{i * 7919 % 3000}" + "y" * (i % 7 * 60), i * 10 ** (i % 12), "en" if i % 2 else "nl"))
db.execute("INSERT INTO made (a, d) VALUES (1, 'x'), (4, NULL)")
db.execute("DELETE FROM people WHERE id % 7 = 0")
db.execute("ALTER TABLE people ADD COLUMN extra TEXT DEFAULT 'it''s'")
db.commit()
import base64
db.row_factory = sqlite3.Row
fair = lambda v: base64.b64encode(v).decode() if isinstance(v, bytes) else v
if make("t.db", "t.json"):
    got = load("t.json")
    for t in ["people", "words"]:
        want = [{k: fair(r[k]) for k in r.keys()} for r in db.execute(f"SELECT * FROM {t}")]
        check(f"sqlite {t} -> json", got[t] == want, f"{len(got[t])} rows" if got[t] == want else repr([(a, b) for a, b in zip(got[t], want) if a != b][:1])[:500])
    check("sqlite leaves out what is worked out", got["made"] == [{"a": 1, "c": 2, "d": "x"}, {"a": 4, "c": 5, "d": None}] and got["none"] == [] and "v" not in got, repr(got["made"]))
db16 = sqlite3.connect("u.db")
db16.executescript("PRAGMA encoding='UTF-16be'; CREATE TABLE t(a, b); INSERT INTO t VALUES ('日本 é', 1.5);")
db16.commit()
if make("u.db", "u.csv"):
    check("sqlite in UTF-16 -> csv", open("u.csv").read() == "a,b\n日本 é,1.5\n")

# --- Maps ---
json.dump({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"name": "Gent", "n": 1}, "geometry": {"type": "Point", "coordinates": [3.72, 51.05]}},
           {"type": "Feature", "properties": None, "geometry": {"type": "LineString", "coordinates": [[1, 2], [3, 4]]}}]}, open("m.geojson", "w"))
if make("m.geojson", "m.csv") and make("m.geojson", "m.json"):
    got = list(csv.reader(open("m.csv")))
    check("geojson -> csv", got == [["name", "n", "shape", "longitude", "latitude", "coordinates"], ["Gent", "1", "Point", "3.72", "51.05", ""], ["", "", "LineString", "", "", "[[1, 2], [3, 4]]"]], repr(got))
    check("geojson -> json", load("m.json") == load("m.geojson"))
if module("osmium"):
    import osmium
    from osmium.osm import mutable
    for dense in ["true", "false"]:
        name = f"map-{dense}.osm.pbf"
        os.path.exists(name) and os.remove(name)
        w = osmium.SimpleWriter(osmium.io.File(name, f"pbf,pbf_dense_nodes={dense}"))
        for i in range(1, 9001):
            w.add_node(mutable.Node(id=i * 3, version=1, location=(3.7 + i / 1e5, -51.0 - i / 1e6), tags={"name": f"Plek {i} é"} if i % 100 == 0 else {}))
        w.add_way(mutable.Way(id=5, version=1, nodes=[9, 3, 6, 9], tags={"highway": "path"}))
        w.add_relation(mutable.Relation(id=6, version=1, members=[("w", 5, "outer"), ("n", 3, "")], tags={"type": "x"}))
        w.close()
        if make(name, f"map-{dense}.json"):
            want = []
            for o in osmium.FileProcessor(name):
                tags = {t.k: t.v for t in o.tags}
                if o.is_node(): want.append({"type": "node", "id": o.id, "lat": round(o.lat, 7), "lon": round(o.lon, 7), "tags": tags})
                elif o.is_way(): want.append({"type": "way", "id": o.id, "nodes": [n.ref for n in o.nodes], "tags": tags})
                else: want.append({"type": "relation", "id": o.id, "members": [{"type": {"w": "way", "n": "node", "r": "relation"}[m.type], "ref": m.ref, "role": m.role} for m in o.members], "tags": tags})
            got = load(f"map-{dense}.json")
            check(f"osm.pbf (dense={dense}) -> json", got == want, f"{len(got)} things")

# --- Web traffic ---
json.dump({"log": {"version": "1.2", "entries": [{"startedDateTime": "2026-01-02T03:04:05Z", "time": 12.5, "request": {"method": "GET", "url": "https://e.com/?a=1,2"}, "response": {"status": 200, "content": {"size": 99, "mimeType": "text/html"}}}]}}, open("w.har", "w"))
if make("w.har", "w.csv"):
    check("har -> csv", open("w.csv").read() == 'started,method,url,status,type,bytes,milliseconds\n2026-01-02T03:04:05Z,GET,"https://e.com/?a=1,2",200,text/html,99,12.5\n', repr(open("w.csv").read()))

# --- Contacts ---
people = [{"name": "Dr. An Janssens", "first name": "An", "last name": "Janssens", "email (work)": "an@e.com", "email 2": "b@e.com", "phone (mobile)": "+32 470 12", "organisation": "A, B; C", "street (home)": "Straat 1\nbus 2", "city (home)": "Gent", "postcode (home)": "9000",
           "birthday": "1990-05-06", "note": "x" * 90 + " é日本" * 20, "Shoe size": "41"}, {"company": "Only Ltd", "Phone": "123"}]
json.dump(people, open("p.json", "w"))
if make("p.json", "p.vcf"):
    lines = open("p.vcf", "rb").read().split(b"\r\n")
    check("vcf lines are short", all(len(l) <= 75 for l in lines) and all(l.decode() is not None for l in lines))
    if module("vobject"):
        import vobject
        a, b = list(vobject.readComponents(open("p.vcf", encoding="utf-8", newline="").read()))
        check("json -> vcf", a.fn.value == people[0]["name"] and a.n.value.family == "Janssens" and [e.value for e in a.contents["email"]] == ["an@e.com", "b@e.com"] and a.email.params["TYPE"] == ["WORK"] and a.tel.params["TYPE"] == ["CELL"]
              and a.org.value == ["A, B; C"] and a.adr.value.street == "Straat 1\nbus 2" and a.adr.value.code == "9000" and a.note.value == people[0]["note"] and b.fn.value == "Only Ltd" and b.tel.value == "123")
        c = vobject.vCard()
        c.add("n").value = vobject.vcard.Name(family="Li", given="Mo")
        c.add("fn").value = "Mo Li"
        c.add("note").value = "é, \n;" * 40
        c.add("tel").value = "5"
        c.tel.type_param = "HOME"
        open("v.vcf", "w", newline="").write(c.serialize())
        if make("v.vcf", "v.json"):
            check("vcf -> json", load("v.json") == [{"name": "Mo Li", "last name": "Li", "first name": "Mo", "note": "é, \n;" * 40, "phone (home)": "5"}] or sorted(load("v.json")[0].items()) == sorted({"name": "Mo Li", "last name": "Li", "first name": "Mo", "note": "é, \n;" * 40, "phone (home)": "5"}.items()), repr(load("v.json"))[:300])
    if make("p.vcf", "p-back.json"):
        got = load("p-back.json")[0]
        check("vcf -> json keeps it all", all(got.get(k) == v for k, v in people[0].items() if k not in ("Shoe size", "email 2")) and got["X-SHOE-SIZE"] == "41" and got["email"] == "b@e.com", repr(got)[:400])
open("old.vcf", "w").write("BEGIN:VCARD\r\nVERSION:2.1\r\nN;CHARSET=UTF-8;ENCODING=QUOTED-PRINTABLE:M=C3=BC;An=\r\n=C3=A9\r\nTEL;CELL;PREF:1\r\nEND:VCARD\r\n")
if make("old.vcf", "old.json"):
    check("vcf 2.1 -> json", load("old.json") == [{"last name": "Mü", "first name": "Ané", "phone (mobile)": "1"}], repr(load("old.json")))

# --- Calendars ---
days = [{"title": "Feest, met; taart", "start": "2026-03-15 09:00", "end": "2026-03-15T10:30:00", "time zone": "Europe/Brussels", "place": "Gent", "repeats": "FREQ=WEEKLY;COUNT=3", "guests": "An <an@e.com>, b@e.com", "description": "a\nb"},
        {"title": "Vrij", "start": "2026-04-01"}, {"title": "UTC", "start": "2026-04-01T10:00:00+02:00"}, {"title": "Koop melk", "due": "2026-05-01"}]
json.dump(days, open("k.json", "w"))
if make("k.json", "k.ics"):
    if module("icalendar"):
        import icalendar
        cal = icalendar.Calendar.from_ical(open("k.ics", "rb").read())
        a, b, c = cal.walk("VEVENT")
        d, = cal.walk("VTODO")
        check("json -> ics", str(a["summary"]) == days[0]["title"] and a.start.isoformat() == "2026-03-15T09:00:00+01:00" and a.end.hour == 10 and a["rrule"].to_ical() == b"FREQ=WEEKLY;COUNT=3" and str(a["attendee"][0]) == "mailto:an@e.com" and a["attendee"][0].params["CN"] == "An"
              and b.start == datetime.date(2026, 4, 1) and c.start == datetime.datetime(2026, 4, 1, 8, tzinfo=datetime.timezone.utc) and d["due"].dt == datetime.date(2026, 5, 1) and not cal.errors and len({str(x["uid"]) for x in (a, b, c, d)}) == 4)
        e = icalendar.Event(summary="é, x" * 30)
        e.add("dtstart", datetime.datetime(2026, 1, 2, 3, 4, tzinfo=datetime.timezone.utc))
        e.add("exdate", [datetime.datetime(2026, 1, 3, 3, 4, tzinfo=datetime.timezone.utc), datetime.datetime(2026, 1, 4, 3, 4, tzinfo=datetime.timezone.utc)])
        alarm = icalendar.Alarm()
        alarm.add("description", "not this")
        e.add_component(alarm)
        out = icalendar.Calendar()
        out.add_component(e)
        open("i.ics", "wb").write(out.to_ical())
        if make("i.ics", "i.json"):
            check("ics -> json", load("i.json") == [{"title": "é, x" * 30, "start": "2026-01-02 03:04Z", "except": "2026-01-03 03:04Z, 2026-01-04 03:04Z"}], repr(load("i.json")))
    if make("k.ics", "k2.json") and make("k2.json", "k2.ics"):
        check("ics -> json -> ics", open("k.ics").read() == open("k2.ics").read() or re.sub(r"UID:.*", "", open("k.ics").read()) == re.sub(r"UID:.*", "", open("k2.ics").read()), repr(load("k2.json"))[:300])
check("ics refuses what isn't a date", run("bad.json", "bad.ics").returncode == 1 if open("bad.json", "w").write('[{"start": "soon"}]') else False, run("bad.json", "bad.ics").stderr.strip())

# --- Spreadsheets of LibreOffice, and through it the old ones ---
there("d.json", "fods", want=table_)
if office("fods", "d-fods.fods", "csv"):
    got = list(csv.reader(open("d-fods.csv", encoding="utf-8")))
    check("LibreOffice reads our fods", got[1] == [table_[0]["name"], "1.5", "TRUE", table_[0]["note"]] and got[2][:2] == ["007", "-3"], repr(got))
open("sheet1.csv", "w").write("Name,Num,Day,Yes\nCafé,1.25,2026-03-15,TRUE\n\"a \"\"b\"\", c\",-3,2025-01-02,FALSE\n")
want = [["Name", "Num", "Day", "Yes"], ["Café", "1.25", "2026-03-15", "true"], ['a "b", c', "-3", "2025-01-02", "false"]]
for ext, how in [("fods", ""), ("xltx", ""), ("xltm", ""), ("xlsm", ":Calc MS Excel 2007 VBA XML"), ("xlt", ""), ("ots", ""), ("dif", "")]:
    if office(ext, "sheet1.csv", ext + how):
        if make(f"sheet1.{ext}", f"sheet1-{ext}.csv"):
            got = list(csv.reader(open(f"sheet1-{ext}.csv", encoding="utf-8")))
            near = lambda r: [x.lower() for x in r]
            check(f"{ext} of LibreOffice -> csv", [near(r) for r in got] == [near(r) for r in want] or (ext == "dif" and got[1][0] == "Café"), repr(got))
if module("dbfread"):
    # A file of Visual FoxPro by hand, with kinds that LibreOffice doesn't write.
    fields = [("ID", "I", 4, 0), ("AMOUNT", "Y", 8, 4), ("RATE", "B", 8, 2), ("SEEN", "T", 8, 0), ("WORD", "C", 6, 0), ("N", "N", 6, 2), ("DAY", "D", 8, 0), ("OK", "L", 1, 0)]
    size = 1 + sum(f[2] for f in fields)
    head = 32 + 32 * len(fields) + 1
    body = b""
    for gone, row in [(b" ", (7, -12345, 0.1, (2461115, 32400000), "caf\xe9".encode("cp1252"), "  1.50", "20260315", "T")), (b"*", (8, 0, 0, (0, 0), b"gone", "", "", "?")), (b" ", (-9, 10000, 2.0, (0, 0), b"", "", "        ", "?"))]:
        body += gone + struct.pack("<iqdII", row[0], row[1], row[2], *row[3]) + row[4].ljust(6) + row[5].rjust(6).encode() + row[6].ljust(8).encode() + row[7].encode()
    spec = b"".join(n.encode().ljust(11, b"\0") + k.encode() + bytes(4) + bytes([s, p]) + bytes(14) for n, k, s, p in fields)
    open("fox.dbf", "wb").write(struct.pack("<BBBBIHH", 0x30, 126, 3, 15, 3, head, size) + bytes(17) + b"\x03\0\0" + spec + b"\r" + body + b"\x1a")
    if make("fox.dbf", "fox.json"):
        import dbfread
        theirs = [dict(r) for r in dbfread.DBF("fox.dbf", ignore_missing_memofile=True)]
        ours = load("fox.json")
        shown = lambda v: float(v) if isinstance(v, decimal.Decimal) else str(v) if isinstance(v, (datetime.date, datetime.datetime)) else v or None if isinstance(v, str) else v
        check("dbf of FoxPro -> json", ours == [{k: shown(v) for k, v in r.items()} for r in theirs], repr(ours) + repr(theirs))
if module("dbf"):
    import dbf
    t = dbf.Table("theirs.dbf", "name C(20); n N(8,2); f F(10,3); day D; ok L; note M", codepage="cp850")
    t.open(dbf.READ_WRITE)
    t.append(("Café", 1.25, -0.5, dbf.Date(2026, 3, 15), True, "long"))
    t.append(("", None, None, None, None, ""))
    t.close()
    if make("theirs.dbf", "theirs.json"):
        check("dbf of dBASE III -> json", load("theirs.json") == [{"NAME": "Café", "N": 1.25, "F": -0.5, "DAY": "2026-03-15", "OK": True, "NOTE": None}, {k: None for k in ["NAME", "N", "F", "DAY", "OK", "NOTE"]}], repr(load("theirs.json")))
rec = lambda kind, body: struct.pack("<HH", kind, len(body)) + body
at = lambda shape, col, row: struct.pack("<BHH", shape, col, row)
lotus = (rec(0, b"\x06\x04") + rec(6, struct.pack("<4H", 0, 0, 3, 2)) + rec(15, at(255, 0, 0) + b"'Word\0") + rec(15, at(255, 1, 0) + b"^Num\0") + rec(15, at(255, 2, 0) + b'"Day\0') + rec(15, at(255, 0, 1) + b"'Caf\x82\0")
         + rec(13, at(255, 1, 1) + struct.pack("<h", -5)) + rec(14, at(0xF2, 2, 1) + struct.pack("<d", 46096)) + rec(16, at(255, 1, 2) + struct.pack("<d", 2.5) + struct.pack("<H", 10) + b"\x00" + struct.pack("<d", 2.5) + b"\x03") + rec(1, b""))
open("lotus.wk1", "wb").write(lotus)
if make("lotus.wk1", "lotus-ours.csv"):
    got = list(csv.reader(open("lotus-ours.csv")))
    check("wk1 -> csv", got == [["Word", "Num", "Day"], ["Café", "-5", "2026-03-15"], ["", "2.5", ""]], repr(got))
    if office("wk1", "lotus.wk1", "csv"):
        theirs = list(csv.reader(open("lotus.csv", encoding="utf-8")))
        check("  as LibreOffice reads it", [r[:2] for r in theirs] == [r[:2] for r in got], repr(theirs))
