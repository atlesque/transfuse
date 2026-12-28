"""Writes the compound files that older office programs keep everything in, and what a few of them hold."""
import struct, zlib


def cabinet(parts: dict[str, bytes]) -> bytes:
    """A compound file, version 3. A name can have a folder: `BodyText/Section0`."""
    end, free = 0xFFFFFFFE, 0xFFFFFFFF
    folders = sorted({n.rsplit("/", 1)[0] for n in parts if "/" in n})
    entries = [["Root Entry", 5, b"", []]]
    where = {"": 0}
    for f in folders:
        where[f] = len(entries); entries[0][3].append(len(entries)); entries.append([f, 1, b"", []])
    for n, d in parts.items():
        up, _, name = n.rpartition("/")
        entries[where[up]][3].append(len(entries)); entries.append([name, 2, d, []])
    small, small_fat, sectors, fat = bytearray(), [], [], []

    def put(d):
        if not d:
            return end
        first, n = len(sectors), (len(d) + 511) // 512
        for i in range(n):
            sectors.append(d[i * 512:i * 512 + 512].ljust(512, b"\0")); fat.append(first + i + 1 if i + 1 < n else end)
        return first

    starts = [0] * len(entries)
    for i, (_, kind, d, _) in enumerate(entries):
        if kind != 2:
            continue
        if len(d) >= 4096:
            starts[i] = put(d)
        elif d:
            first, n = len(small_fat), (len(d) + 63) // 64
            starts[i] = first
            small.extend(d.ljust(n * 64, b"\0")); small_fat.extend([first + k + 1 for k in range(n - 1)] + [end])
        else:
            starts[i] = end
    starts[0] = put(bytes(small))
    mini = put(b"".join(struct.pack("<I", x) for x in small_fat + [free] * (-len(small_fat) % 128))) if small_fat else end

    def key(i): return (len(entries[i][0]), entries[i][0].upper())

    links = {i: [free, free, free] for i in range(len(entries))}

    def tree(ids):
        """The middle one on top, so each side finds its half."""
        if not ids:
            return free
        m = len(ids) // 2
        links[ids[m]][0], links[ids[m]][1] = tree(ids[:m]), tree(ids[m + 1:])
        return ids[m]

    for i, e in enumerate(entries):
        links[i][2] = tree(sorted(e[3], key=key))
    book = b""
    for i, (name, kind, d, _) in enumerate(entries):
        text = name.encode("utf-16-le")
        size = len(small) if i == 0 else len(d)
        book += text.ljust(64, b"\0") + struct.pack("<HBBIII", len(text) + 2, kind, 1, *links[i]) + bytes(36) + struct.pack("<IQ", starts[i] if kind != 1 else 0, size)
    book += (bytes(68) + b"\xff" * 12 + bytes(48)) * (-len(entries) % 4)
    names = put(book)
    n = 1
    while n * 128 < len(fat) + n:
        n += 1
    at = len(sectors)
    table = fat + [0xFFFFFFFD] * n
    table += [free] * (n * 128 - len(table))
    head = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + bytes(16) + struct.pack("<HHHHH", 0x3E, 3, 0xFFFE, 9, 6) + bytes(6)
    head += struct.pack("<IIIIIIIII", 0, n, names, 0, 4096, mini, (len(small_fat) + 127) // 128, end, 0)
    head += b"".join(struct.pack("<I", at + i if i < n else free) for i in range(109))
    return head + b"".join(sectors) + struct.pack(f"<{len(table)}I", *table)


def outlook(subject: str, sender: str, to: str, body: str = "", html: bytes = b"", rtf: bytes = b"", files: dict[str, bytes] = {}) -> bytes:
    """A message as Outlook keeps it."""
    def text(d, tag, v): d[f"__substg1.0_{tag}001F"] = v.encode("utf-16-le")
    parts: dict[str, bytes] = {}
    text(parts, "001A", "IPM.Note"); text(parts, "0037", subject); text(parts, "0C1A", sender); text(parts, "0E04", to)
    if body: text(parts, "1000", body)
    if html: parts["__substg1.0_10130102"] = html
    if rtf: parts["__substg1.0_10090102"] = rtf
    props = bytes(8) + struct.pack("<IIII", 1, len(files), 1, len(files)) + bytes(8)
    props += struct.pack("<HHIQ", 0x0040, 0x0039, 6, 133500000000000000) + struct.pack("<HHIQ", 0x0003, 0x3FDE, 6, 65001)
    parts["__properties_version1.0"] = props
    for tag in ("0002", "0003", "0004"):
        parts[f"__nameid_version1.0/__substg1.0_{tag}0102"] = b""
    parts["__recip_version1.0_#00000000/__substg1.0_3001001F"] = to.encode("utf-16-le")
    parts["__recip_version1.0_#00000000/__properties_version1.0"] = bytes(8)
    for i, (name, d) in enumerate(files.items()):
        up = f"__attach_version1.0_#{i:08X}/"
        parts[up + "__substg1.0_3707001F"] = name.encode("utf-16-le")
        parts[up + "__substg1.0_37010102"] = d
        parts[up + "__properties_version1.0"] = bytes(8) + struct.pack("<HHIQ", 0x0003, 0x3705, 6, 1)
    return cabinet(parts)


def hangul(paragraphs: list[str]) -> bytes:
    """A document of Hangul 5, pressed, with plain paragraphs."""
    def record(tag, level, d): return struct.pack("<I", tag | level << 10 | min(len(d), 4095) << 20) + (struct.pack("<I", len(d)) if len(d) >= 4095 else b"") + d
    def press(d): c = zlib.compressobj(9, zlib.DEFLATED, -15); return c.compress(d) + c.flush()
    head = b"HWP Document File".ljust(32, b"\0") + struct.pack("<II", 0x05000300, 1) + bytes(216)
    info = record(16, 0, struct.pack("<7H", 1, 1, 1, 1, 1, 1, 1) + bytes(12)) + record(17, 0, struct.pack("<18I", *([0] * 7 + [0, 0, 1, 0, 0, 0, 1, 1, 0, 0, 0])))
    info += record(21, 1, bytes(72)) + record(25, 1, bytes(54)) + record(26, 1, struct.pack("<H", 2) + "본문".encode("utf-16-le") + struct.pack("<H", 6) + "Normal".encode("utf-16-le") + bytes(10))
    body = b""
    for i, p in enumerate(paragraphs):
        # The first paragraph carries the section and its columns, eight letters each.
        t = b"".join(b"\2\0" + c + bytes(8) + b"\2\0" for c in (b"dces", b"dloc") if i == 0) + (p + "\r").encode("utf-16-le")
        body += record(66, 0, struct.pack("<IIHBBHHHI", len(t) // 2 | (0x80000000 if i == len(paragraphs) - 1 else 0), 4 if i == 0 else 0, 0, 0, 3 if i == 0 else 0, 1, 0, 1, i) + bytes(2))
        body += record(67, 1, t) + record(68, 1, struct.pack("<II", 0, 0))
        if i == 0:
            body += record(71, 1, b"dces" + bytes(43)) + record(73, 2, struct.pack("<10I", 59528, 84188, 8504, 8504, 5668, 4252, 4252, 4252, 0, 0)) + record(71, 1, b"dloc" + struct.pack("<HHHBBI", 0x1004, 0, 0, 0, 0, 0))
    about = struct.pack("<HHI16sI", 0xFEFF, 0, 0x00020005, bytes(16), 1) + bytes.fromhex("60b8a29f60a49c43952d6d0ad0d9f1a4")[:16] + struct.pack("<III", 48, 8, 0)
    return cabinet({"\x05HwpSummaryInformation": about, "FileHeader": head, "DocInfo": press(info), "BodyText/Section0": press(body), "PrvText": "\r\n".join(paragraphs).encode("utf-16-le")})


def apple_pages(new: bool = True) -> bytes:
    """A document of Apple Pages, with a title, a list, a link, a note and a table: as it is since 2013, or as it was in 2009."""
    import io, zipfile
    out = io.BytesIO()
    if not new:
        kinds = "".join(f'<sf:list-label-typeinfo sf:type="{t}"/>' for t in ("bullet", "bullet"))
        style = lambda ident, name, more="", up="": f'<sf:paragraphstyle sfa:ID="{ident}" sf:ident="{ident}" sf:name="{name}"{up}><sf:property-map>{more}</sf:property-map></sf:paragraphstyle>'
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("index.xml", f"""<?xml version="1.0"?>
<sl:document xmlns:sl="http://developer.apple.com/namespaces/sl" xmlns:sf="http://developer.apple.com/namespaces/sf" xmlns:sfa="http://developer.apple.com/namespaces/sfa"><sl:stylesheet><sf:styles>
{style("h1", "Heading 1")}{style("body", "Body")}{style("item", "Bullet", '<sf:listStyle><sf:liststyle sfa:ID="ls"><sf:property-map><sf:listLabelTypes><sf:array>' + kinds + '</sf:array></sf:listLabelTypes></sf:property-map></sf:liststyle></sf:listStyle>')}
<sf:characterstyle sfa:ID="b"><sf:property-map><sf:bold><sf:number sfa:number="1" sfa:type="i"/></sf:bold></sf:property-map></sf:characterstyle></sf:styles></sl:stylesheet>
<sf:text-storage sf:kind="body"><sf:attachments><sf:attachment sfa:ID="t"><sf:tabular-info><sf:tabular-model><sf:grid sf:numcols="2" sf:numrows="2"><sf:datasource>
<sf:t sf:ct="1"><sf:ct sfa:s="head"/></sf:t><sf:t sf:ct="1"><sf:ct sfa:s="b"/></sf:t><sf:n sf:v="1.5" sf:ct="255"/><sf:t sf:ct="1"><sf:ct sfa:s="x"/></sf:t></sf:datasource></sf:grid></sf:tabular-model></sf:tabular-info></sf:attachment></sf:attachments>
<sf:footnotes><sf:text-storage sf:kind="note"><sf:text-body><sf:p sf:style="body">a note</sf:p></sf:text-body></sf:text-storage></sf:footnotes>
<sf:text-body><sf:p sf:style="h1">Top<sf:br/></sf:p><sf:p sf:style="body">Some <sf:span sf:style="b">bold</sf:span> café<sf:footnote/> and a <sf:link href="https://e.com/">link</sf:link>.<sf:br/></sf:p>
<sf:p sf:style="item" sf:list-level="0">one<sf:br/></sf:p><sf:p sf:style="item" sf:list-level="1">deeper<sf:br/></sf:p><sf:p sf:style="body"><sf:attachment-ref sfa:IDREF="t"/><sf:br/></sf:p><sf:p sf:style="body">Last words</sf:p></sf:text-body></sf:text-storage></sl:document>""")
        return out.getvalue()

    def many(n):
        b = b""
        while n > 127:
            b += bytes([n & 127 | 128]); n >>= 7
        return b + bytes([n])

    def message(*fields):
        return b"".join(many(f << 3) + many(v) if isinstance(v, int) else many(f << 3 | 2) + many(len(v)) + v for f, v in fields)

    def points(i): return message((1, i))
    def table(*entries): return b"".join(message((1, message((1, at), *([(2, points(i))] if i else [])))) for at, i in entries)

    text = "Top\nSome bold café\x0e and a link.\none\ndeeper\n\ufffc\nLast words"
    at = text.index
    paragraphs = [0] + [i + 1 for i, c in enumerate(text) if c == "\n"]
    cells = [bytes([5, 3]) + bytes(6) + struct.pack("<II", 8, k) for k in (1, 2, 3)] + [bytes([5, 2]) + bytes(6) + struct.pack("<Id", 2, 1.5)]
    def row(i, a, b): return message((1, i), (2, 2), (3, b""), (4, b""), (6, a + b), (7, struct.pack("<HH", 0, len(a)) + b"\xff" * 4))
    objects = [
        (1, 10000, message((4, points(2)))),
        (2, 2001, message((1, 0), (3, text.encode()), (5, table((0, 3), *((p, 4) for p in paragraphs[1:]))),
                          (6, b"".join(message((1, message((1, p), (2, 1 if text[p:].startswith("deeper") else 0)))) for p in paragraphs)),
                          (7, table((0, 15), (at("one"), 5), (at("\ufffc"), 15))),
                          (8, table((0, 0), (at("bold"), 6), (at("bold") + 4, 0))), (9, table((at("\ufffc"), 7))),
                          (11, table((at("link"), 8), (at("link") + 4, 0))), (16, table((at("\x0e"), 9))))),
        (3, 2022, message((1, message((1, b"Heading 1"))))), (4, 2022, message((1, message((1, b"Body"))))),
        (5, 2023, message((1, message((1, b"Bullet"))), (11, 2), (11, 2))), (6, 2021, message((1, message((1, b"Strong"))), (11, message((1, 1))))),
        (15, 2023, message((1, message((1, b"None"))), (11, 0))),
        (7, 2003, message((1, points(10)))), (8, 2032, message((1, b""), (2, b"https://e.com/"))),
        (9, 2008, message((1, b""), (2, points(11)))), (11, 2001, message((1, 2), (3, b"a note"))),
        (10, 6000, message((1, b""), (2, points(12)))),
        (12, 6001, message((1, b"T"), (4, message((3, message((1, message((1, message((1, 0))), (2, points(13)))), (2, 256))), (4, points(14)))), (6, 2), (7, 2))),
        (13, 6002, message((5, row(0, cells[0], cells[1])), (5, row(1, cells[3], cells[2])))),
        (14, 6005, message((1, 1), *((3, message((1, k), (2, 1), (3, w))) for k, w in ((1, b"head"), (2, b"b"), (3, b"x"))))),
    ]
    whole = b""
    for ident, kind, body in objects:
        head = message((1, ident), (2, message((1, kind), (2, b"\1\0\5"), (3, len(body)))))
        whole += many(len(head)) + head + body
    pressed = many(len(whole))
    for i in range(0, len(whole), 60):
        piece = whole[i:i + 60]
        pressed += bytes([(len(piece) - 1) << 2]) + piece
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("Index/Document.iwa", b"\0" + len(pressed).to_bytes(3, "little") + pressed)
    return out.getvalue()
