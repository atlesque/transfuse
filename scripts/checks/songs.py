"""One small song of our own, written in each tracker's file format, and as MIDI. Used by recordings.py."""
import math
import random
import struct

# Three sounds of 8 bits: a soft tone and a sharper one that go round, and a drum that stops.
_dice = random.Random(3)
SOFT = bytes(round(100 * math.sin(2 * math.pi * i / 32)) & 255 for i in range(64))
SHARP = bytes(round(90 * math.sin(2 * math.pi * i / 32) * (1 - i % 32 / 40) + 20 * math.sin(6 * math.pi * i / 32)) & 255 for i in range(64))
DRUM = bytes(round(_dice.uniform(-110, 110) * (1 - i / 1200) ** 2) & 255 for i in range(1200))
SOUNDS = [(SOFT, True, 48), (SHARP, True, 40), (DRUM, False, 64)]
RATE = 8363


def cells(rows):
    """What happens: (row, channel) -> (halftones above middle C, sound, volume, command, argument). The commands are those of a MOD."""
    song = {}
    for i in range(0, rows, 8):
        song[i, 0] = (-12 + [0, 5, 7, 0][i // 8 % 4], 1, None, 0, 0)
        song[i + 2, 2] = (0, 3, None, 0, 0)
        song[i + 6, 2] = (0, 3, 24, 0, 0)
    for i, up in enumerate([0, 4, 7, 11, 7, 4, 2, -1] * (rows // 16 + 1)):
        if i * 2 < rows:
            song[i * 2, 1] = (up, 2, 36 if i % 2 else None, 0, 0)
    for i in range(4, rows, 16):
        song[i, 3] = (7, 1, None, 0, 0x47)
        song[i + 1, 3] = (None, 0, None, 0xA, 0x04)
        song[i + 2, 3] = (12, 2, None, 0x4, 0x46)
        song[i + 3, 3] = (None, 0, None, 0x4, 0x46)
        song[i + 5, 3] = (0, 1, None, 0, 0)
        song[i + 6, 3] = (None, 0, None, 0x1, 0x06)
        song[i + 7, 3] = (None, 0, None, 0x2, 0x04)
    return song


def _unsigned(d):
    return bytes(b ^ 128 for b in d)


def _pad(text, n):
    return text.encode()[:n].ljust(n, b"\0")


def _grid(song, rows, write, empty, ways=4):
    return [[write(*song[r, c]) if (r, c) in song else empty for c in range(ways)] for r in range(rows)]


def mod(rows=64):
    song = cells(rows)
    if rows < 64:
        song[rows - 1, 0] = (None, 0, None, 0xD, 0)

    def cell(up, inst, much, fx, arg):
        period = 0 if up is None else round(428 / 2 ** (up / 12))
        if much is not None:
            fx, arg = 0xC, much
        return bytes([inst & 0xF0 | period >> 8, period & 255, (inst & 15) << 4 | fx, arg])
    heads = b""
    for i in range(31):
        d, loop, much = SOUNDS[i] if i < 3 else (b"", False, 0)
        heads += _pad(f"sound {i}" if d else "", 22) + struct.pack(">HBBHH", len(d) // 2, 0, much, 0, len(d) // 2 if loop else 1)
    body = b"".join(b"".join(r) for r in _grid(song, 64, cell, bytes(4)))
    return _pad("transfuse", 20) + heads + bytes([1, 127]) + bytes(128) + b"M.K." + body + b"".join(s[0] for s in SOUNDS)


def _letters(fx, arg):
    """The commands of a MOD in the letters of Scream Tracker 3."""
    return {0: ("J", arg) if arg else ("@", 0), 1: ("F", arg), 2: ("E", arg), 4: ("H", arg), 0xA: ("D", arg), 0xD: ("C", arg)}[fx]


def s3m(rows=64):
    song = cells(rows)
    if rows < 64:
        song[rows - 1, 0] = (None, 0, None, 0xD, 0)
    pattern = b""
    for r in range(64):
        for c in range(4):
            if (r, c) in song:
                up, inst, much, fx, arg = song[r, c]
                letter, arg = _letters(fx, arg)
                what, data = c, b""
                if up is not None:
                    what, data = what | 32, bytes([(up + 48) // 12 << 4 | (up + 48) % 12, inst])
                if much is not None:
                    what, data = what | 64, data + bytes([much])
                if letter != "@":
                    what, data = what | 128, data + bytes([ord(letter) - 64, arg])
                pattern += bytes([what]) + data
        pattern += b"\0"
    pattern = struct.pack("<H", len(pattern) + 2) + pattern
    head = _pad("transfuse", 28) + struct.pack("<BBHHHHHHH4sBBBBBB8xH", 26, 16, 0, 2, 3, 1, 0, 0x1320, 2, b"SCRM", 64, 6, 125, 0xB0, 0, 0, 0) + bytes([0, 8, 9, 1] + [255] * 28) + b"\0\xff"
    at = -(-(len(head) + 8) // 16) * 16
    places, parts = [], b""
    where = at + 80 * 3
    data = pattern.ljust(-(-len(pattern) // 16) * 16, b"\0")
    place = where
    where += len(data)
    for d, loop, much in SOUNDS:
        places.append(at + len(parts))
        parts += struct.pack("<B12sBHIIIBBBBI12x28s4s", 1, b"", where >> 20, where >> 4 & 0xFFFF, len(d), 0, len(d) if loop else 0, much, 0, 0, 1 if loop else 0, RATE, b"sound", b"SCRS")
        data += _unsigned(d).ljust(-(-len(d) // 16) * 16, b"\x80")
        where = at + 240 + len(data)
    return (head + struct.pack("<4H", *[p // 16 for p in places], place // 16)).ljust(at, b"\0") + parts + data


def xm(rows=64):
    song = cells(rows)

    def cell(up, inst, much, fx, arg):
        return bytes([0 if up is None else 49 + up, inst, 0 if much is None else 16 + much, fx, arg])
    body = b"".join(b"".join(r) for r in _grid(song, rows, cell, b"\x80"))
    out = b"Extended Module: " + _pad("transfuse", 20) + b"\x1a" + _pad("transfuse", 20) + struct.pack("<HIHHHHHHHH", 0x104, 276, 1, 0, 4, 1, 3, 1, 6, 125) + bytes(256)
    out += struct.pack("<IBHH", 9, 0, rows, len(body)) + body
    for i, (d, loop, much) in enumerate(SOUNDS):
        curve = [(0, 64), (20, 40), (60, 50)] if i == 1 else []
        points = b"".join(struct.pack("<HH", *p) for p in curve).ljust(48, b"\0")
        out += struct.pack("<I22sBH", 263, b"sound", 0, 1) + struct.pack("<I", 40) + bytes(96) + points + bytes(48) + bytes([len(curve), 0, 1, 0, 0, 0, 0, 0, 3 if curve else 0, 0, 0, 0, 0, 0]) + struct.pack("<H22x", 1024)
        out += struct.pack("<IIIBbBBbB22s", len(d), 0, len(d) if loop else 0, much, 0, 1 if loop else 0, [100, 160, 128][i], 0, 0, b"sound")
        out += bytes((d[k] - (d[k - 1] if k else 0)) & 255 for k in range(len(d)))
    return out


def it(rows=64):
    song, pattern = cells(rows), b""
    for r in range(rows):
        for c in range(4):
            if (r, c) in song:
                up, inst, much, fx, arg = song[r, c]
                letter, arg = _letters(fx, arg)
                what, data = 0, b""
                if up is not None:
                    what, data = 3, bytes([60 + up, inst])
                if much is not None:
                    what, data = what | 4, data + bytes([much])
                if letter != "@":
                    what, data = what | 8, data + bytes([ord(letter) - 64, arg])
                pattern += bytes([c + 1 | 128, what]) + data
        pattern += b"\0"
    pattern = struct.pack("<HH4x", len(pattern), rows) + pattern
    head = b"IMPM" + _pad("transfuse", 26) + struct.pack("<HHHHHHHHHBBBBBBHII", 0x1004, 2, 0, 3, 1, 0x214, 0x214, 9, 0, 128, 48, 6, 125, 128, 0, 0, 0, 0)
    head += bytes([20, 44, 40, 24] + [160] * 60) + bytes([64] * 64) + b"\0\xff"
    at = len(head) + 16
    where = at + 240 + len(pattern)
    parts, data = b"", pattern
    for d, loop, much in SOUNDS:
        parts += b"IMPS" + bytes(13) + bytes([64, 17 if loop else 1, much]) + _pad("sound", 26) + bytes([1, 32]) + struct.pack("<IIIIIIIBBBB", len(d), 0, len(d) if loop else 0, RATE, 0, 0, where, 0, 0, 0, 0)
        data += d
        where += len(d)
    return head + struct.pack("<4I", at, at + 80, at + 160, at + 240) + parts + data


def mtm(rows=64):
    song = cells(rows)
    if rows < 64:
        song[rows - 1, 0] = (None, 0, None, 0xD, 0)

    def cell(up, inst, much, fx, arg):
        if much is not None:
            fx, arg = 0xC, much
        note = 0 if up is None else up + 24
        return bytes([note << 2 | inst >> 4, (inst & 15) << 4 | fx, arg])
    grid = _grid(song, 64, cell, bytes(3))
    out = b"MTM\x10" + _pad("transfuse", 20) + struct.pack("<HBBHBBBB", 4, 0, 0, 0, 3, 0, 64, 4) + bytes([3, 12, 10, 5] + [8] * 28)
    for d, loop, much in SOUNDS:
        out += _pad("sound", 22) + struct.pack("<IIIBBB", len(d), 0, len(d) + 1 if loop else 0, 0, much, 0)
    out += bytes(128) + b"".join(grid[r][c] for c in range(4) for r in range(64)) + struct.pack("<32H", 1, 2, 3, 4, *[0] * 28)
    return out + b"".join(_unsigned(s[0]) for s in SOUNDS)


def composer(rows=64):
    song = cells(rows)

    def cell(up, inst, much, fx, arg):
        if up is None:
            return b"\xff\0\xff"
        loud = (SOUNDS[inst - 1][2] if much is None else much) * 15 // 64
        return bytes([up + 24 << 2, (inst - 1) << 4 | loud, 0xFF])
    grid = _grid(song, 64, cell, b"\xff\0\xff", 8)
    out = b"if" + _pad("transfuse", 108) + bytes([3, 1, 0]) + b"\0".ljust(128, b"\xff") + bytes([4] * 128) + bytes([rows - 1] * 128)
    for d, loop, _ in SOUNDS:
        out += _pad("sound", 13) + struct.pack("<III", len(d), 0, len(d) if loop else 0xFFFFF)
    return out + b"".join(b"".join(r) for r in grid) + b"".join(_unsigned(s[0]) for s in SOUNDS)


def far(rows=64):
    song = cells(rows)

    def cell(up, inst, much, fx, arg):
        if up is None:
            return bytes(4)
        return bytes([up + 13, inst - 1, (SOUNDS[inst - 1][2] if much is None else much) // 4 or 1, 0])
    grid = _grid(song, rows, cell, bytes(4), 16)
    body = bytes([rows - 2, 0]) + b"".join(b"".join(r) for r in grid)
    out = b"FAR\xfe" + _pad("transfuse", 40) + b"\r\n\x1a" + struct.pack("<HB", 98 + 256 + 3 + 512, 0x10) + bytes([1] * 16) + bytes(9) + bytes([4]) + bytes([3, 12, 10, 5] + [8] * 12) + bytes(4) + struct.pack("<H", 0)
    out += b"\0".ljust(256, b"\xff") + bytes([1, 1, 0]) + struct.pack("<256H", len(body), *[0] * 255) + body + bytes([7]) + bytes(7)
    for d, loop, much in SOUNDS:
        out += _pad("sound", 32) + struct.pack("<IBBIIBB", len(d), 0, 15, 0, len(d) if loop else 0, 0, 8 if loop else 0) + d
    return out


def ult(rows=64):
    song = cells(rows)
    if rows < 64:
        song[rows - 1, 0] = (None, 0, None, 0xD, 0)

    def cell(up, inst, much, fx, arg):
        other, more = (0xC, much * 255 // 64) if much is not None else (0, 0)
        return bytes([0 if up is None else up + 25, inst, fx << 4 | other, more, arg])
    grid = _grid(song, 64, cell, bytes(5))
    out = b"MAS_UTrack_V004" + _pad("transfuse", 32) + b"\0" + bytes([3])
    for d, loop, much in SOUNDS:
        out += _pad("sound", 32) + bytes(12) + struct.pack("<IIIIBBHh", 0, len(d) if loop else 0, 0, len(d), much * 255 // 64, 8 if loop else 0, RATE, 0)
    out += b"\0".ljust(256, b"\xff") + bytes([3, 0]) + bytes([3, 12, 10, 5]) + b"".join(grid[r][c] for c in range(4) for r in range(64))
    return out + b"".join(s[0] for s in SOUNDS)


def stm(rows=64):
    song = cells(rows)

    def cell(up, inst, much, fx, arg):
        letter, arg = _letters(fx, arg)
        much = 65 if much is None else much
        note = 255 if up is None else (up + 24) // 12 << 4 | (up + 24) % 12
        return bytes([note, inst << 3 | much & 7, (much & 0x78) << 1 | ord(letter) - 64, arg])
    if rows < 64:
        song[rows - 1, 0] = (None, 0, None, 0xD, 0)
    grid = _grid(song, 64, cell, b"\xff\x01\x80\0")
    head = _pad("transfuse", 20) + b"!Scream!\x1a\x02\x02\x15" + bytes([0x60, 1, 64]) + bytes(13)
    at, data = 48 + 31 * 32 + 128 + 1024, b""
    for i in range(31):
        d, loop, much = SOUNDS[i] if i < 3 else (b"", False, 0)
        head += _pad("sound" if d else "", 12) + struct.pack("<BBHHHHBBHIH", 0, 0, (at + len(data)) // 16 if d else 0, len(d), 0, len(d) if loop else 65535, much, 0, RATE if d else 8448, 0, 0)
        data += d.ljust(-(-len(d) // 16) * 16, b"\0")
    return head + b"\0".ljust(128, b"\x63") + b"".join(b"".join(r) for r in grid) + data


def okt(rows=64):
    song = cells(rows)

    def cell(up, inst, much, fx, arg):
        return bytes([0 if up is None else up + 13, max(inst - 1, 0), 31 if much is not None else 0, much or 0])
    part = lambda name, d: name + struct.pack(">I", len(d)) + d
    heads = b"".join(_pad("sound", 20) + struct.pack(">IHHHH", len(d), 0, len(d) // 2 if loop else 0, much, 1) for d, loop, much in SOUNDS) + bytes(32 * 33)
    grid = b"".join(b"".join(r) for r in _grid(song, rows, cell, bytes(4)))
    out = b"OKTASONG" + part(b"CMOD", bytes(8)) + part(b"SAMP", heads) + part(b"SPEE", struct.pack(">H", 6)) + part(b"SLEN", struct.pack(">H", 1)) + part(b"PLEN", struct.pack(">H", 1)) + part(b"PATT", bytes(128))
    return out + part(b"PBOD", struct.pack(">H", rows) + grid) + b"".join(part(b"SBOD", s[0]) for s in SOUNDS)


def med(rows=64):
    song = cells(rows)

    def cell(up, inst, much, fx, arg):
        if much is not None:
            fx, arg = 0xC, int(f"{much:d}", 16)
        return bytes([0 if up is None else up + 13, inst << 4 | fx, arg])
    heads = b""
    for i in range(63):
        d, loop, much = SOUNDS[i] if i < 3 else (b"", False, 0)
        heads += struct.pack(">HHBBBb", 0, len(d) // 2 if loop else 0, 0, 0, much, 0)
    heads += struct.pack(">HH", 1, 1) + bytes(256) + struct.pack(">HbBBB", 125, 0, 0, 0x20 | 3, 6) + bytes([64] * 16) + bytes([64, 3])
    block = bytes([4, rows - 1]) + b"".join(b"".join(r) for r in _grid(song, rows, cell, bytes(3)))
    block += bytes(len(block) & 1)
    at = 52 + len(heads)
    sounds = [struct.pack(">Ih", len(s[0]), 0) + s[0] for s in SOUNDS]
    lists = at + len(block)
    first = lists + 4 + 12
    places = [first, first + len(sounds[0]), first + len(sounds[0]) + len(sounds[1])]
    whole = heads + block + struct.pack(">I", at) + struct.pack(">3I", *places) + b"".join(sounds)
    return b"MMD0" + struct.pack(">IIHHIIIIII", 52 + len(whole), 52, 0, 0, lists, 0, lists + 4, 0, 0, 0) + bytes(12) + whole


def midi(beats=16):
    """A few instruments and drums, with a bend, a pedal and a change of tempo."""
    def far_on(n):
        out = [n & 127]
        while n > 127:
            n >>= 7
            out.insert(0, n & 127 | 128)
        return bytes(out)

    def track(events):
        out, now = b"", 0
        for at, what in sorted(events, key=lambda e: e[0]):
            out += far_on(at - now) + what
            now = at
        out += b"\0\xff\x2f\0"
        return b"MTrk" + struct.pack(">I", len(out)) + out
    note = lambda way, key, at, long, hard=100: [(at + long, bytes([0x80 | way, key, 64])), (at, bytes([0x90 | way, key, hard]))]
    beat, lead, bass, drums = 96, [(0, b"\xc0\x00"), (0, b"\xb0\x0a\x28")], [(0, b"\xc1\x20")], []
    for i in range(beats):
        lead += note(0, 60 + [0, 4, 7, 12, 11, 7, 5, 2][i % 8], i * beat, 80)
        if i % 4 == 0:
            bass += note(1, 36 + [0, 5, 7, 0][i // 4 % 4], i * beat, beat * 4 - 10)
        drums += note(9, 38 if i % 2 else 36, i * beat, 20, 90) + note(9, 42, i * beat + 48, 20, 60)
    lead += [(beat * 3, b"\xe0\x00\x50"), (beat * 4, b"\xe0\x00\x40"), (beat * 5, b"\xb0\x40\x7f"), (beat * 7, b"\xb0\x40\x00")]
    pace = [(0, b"\xff\x51\x03" + (500000).to_bytes(3, "big")), (beat * 8, b"\xff\x51\x03" + (400000).to_bytes(3, "big"))]
    return b"MThd" + struct.pack(">IHHH", 6, 1, 4, beat) + b"".join(map(track, [pace, lead, bass, drums]))


KINDS = {"mod": mod, "s3m": s3m, "xm": xm, "it": it, "mtm": mtm, "669": composer, "far": far, "ult": ult, "stm": stm, "okt": okt, "med": med, "mid": midi}
