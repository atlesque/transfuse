"""Makes e-books that only the shops' own tools can write."""
import struct


def huff_book(html: bytes, name: bytes = b"Huff") -> bytes:
    """A Mobipocket book pressed with codes for whole phrases (HUFF and CDIC)."""
    count: dict[bytes, int] = {}
    for w in html.split(b" "):
        if len(w) > 2:
            count[w + b" "] = count.get(w + b" ", 0) + 1
    often = [w for w, n in sorted(count.items(), key=lambda x: -x[1] * len(x[0])) if n > 1][:300]
    groups = [(8, often[:64]), (10, often[64:]), (11, [bytes([i]) for i in range(256)])]
    groups = [g for g in groups if g[1]]
    # Short codes are the highest. The place in the dictionary is how far a code is below the highest of its length.
    codes: dict[bytes, tuple[int, int]] = {}
    least, most, words, top = {}, {}, [], 1 << 32
    for size, group in groups:
        step = 1 << (32 - size)
        first = (top >> (32 - size)) - 1
        for i, w in enumerate(group):
            codes.setdefault(w, (first - i, size))
        most[size] = first + len(words)
        words += group
        top -= step * len(group)
        least[size] = top >> (32 - size)

    def press(text: bytes, limit: int = 1 << 30) -> bytes:
        bits, i = "", 0
        while i < len(text):
            end = text.find(b" ", i) + 1
            w = text[i:end] if end and text[i:end] in codes and end - i < limit else text[i : i + 1]
            code, size = codes[w]
            bits += format(code, f"0{size}b")
            i += len(w)
        bits += "0" * (-len(bits) % 8)
        return int(bits or "0", 2).to_bytes(len(bits) // 8, "big")

    quick = b""
    for i in range(256):
        for size, _ in groups:
            if (i << 24 | 0xFFFFFF) >= least[size] << (32 - size) if size > 8 else (i >> (8 - size)) >= least[size]:
                break
        quick += struct.pack(">I", (most[size] << 8) | (128 if size <= 8 else 0) | size)
    slow = b"".join(struct.pack(">II", least.get(n, 0 if n > 11 else (1 << n) - 1), most.get(n, 0)) for n in range(1, 33))
    huff = b"HUFF" + struct.pack(">IIIII", 24, 24, 24 + 1024, 24, 24) + quick + slow
    # Half of the phrases are pressed themselves, letter by letter.
    entries = []
    for i, w in enumerate(words):
        nested = len(w) > 1 and i % 2 == 0
        body = press(w, 2) if nested else w
        entries.append(struct.pack(">H", len(body) | (0 if nested else 0x8000)) + body)
    spots, at = b"", 2 * len(entries)
    for e in entries:
        spots += struct.pack(">H", at)
        at += len(e)
    cdic = b"CDIC" + struct.pack(">III", 16, len(words), 12) + spots + b"".join(entries)
    pieces = [press(html[i : i + 4096]) for i in range(0, len(html), 4096)]
    head = bytearray(16 + 232 + 4)
    struct.pack_into(">HHIHHHH", head, 0, 17480, 0, len(html), len(pieces), 4096, 0, 0)
    head[16:20] = b"MOBI"
    struct.pack_into(">IIIII", head, 20, 232, 2, 65001, 1, 6)
    struct.pack_into(">I", head, 80, len(pieces) + 1)
    struct.pack_into(">II", head, 84, len(head), len(name))
    struct.pack_into(">II", head, 112, len(pieces) + 1, 2)
    head[0x28:0x50] = b"\xff" * 40
    struct.pack_into(">I", head, 244, 0xFFFFFFFF)
    records = [bytes(head) + name + bytes(4), *pieces, huff, cdic, b"\xe9\x8e\r\n"]
    out = name.ljust(32, b"\0") + bytes(28) + b"BOOKMOBI" + bytes(8) + struct.pack(">H", len(records))
    at = 78 + 8 * len(records) + 2
    for i, r in enumerate(records):
        out += struct.pack(">II", at, i * 2)
        at += len(r)
    return out + b"\0\0" + b"".join(records)
