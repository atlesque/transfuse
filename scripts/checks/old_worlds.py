"""3D files of games and older studios, packed here and read by Assimp as well. Run by verify.py, which has the helpers."""
import io
import struct
import zipfile
import zlib

# A box of 1.5 by 2 by 3, one half red and one half blue.
SPOTS = [(x, y, z) for z in (0.0, 3.0) for y in (0.0, 2.0) for x in (0.0, 1.5)]
SIDES = [(0, 2, 3), (0, 3, 1), (4, 5, 7), (4, 7, 6), (0, 1, 5), (0, 5, 4), (2, 6, 7), (2, 7, 3), (0, 4, 6), (0, 6, 2), (1, 3, 7), (1, 7, 5)]


def smd():
    out = "version 1\nnodes\n0 \"root\" -1\nend\nskeleton\ntime 0\n0 0 0 0 0 0 0\nend\ntriangles\n"
    for i, t in enumerate(SIDES):
        out += ("red.bmp" if i < 6 else "blue.bmp") + "\n" + "".join("0 %g %g %g 0 0 1 %g %g\n" % (*SPOTS[p], k == 1, k == 2) for k, p in enumerate(t))
    return (out + "end\n").encode()


def ms3d():
    out = b"MS3D000000" + struct.pack("<iH", 4, 8) + b"".join(struct.pack("<B3fbB", 0, *p, -1, 0) for p in SPOTS)
    out += struct.pack("<H", 12) + b"".join(struct.pack("<H3H9f3f3fBB", 0, *t, *(0, 0, 1) * 3, 0, 1, 0, 0, 0, 1, 1, i // 6) for i, t in enumerate(SIDES))
    out += struct.pack("<H", 2) + b"".join(struct.pack("<B32sH6Hb", 0, b"half", 6, *range(g * 6, g * 6 + 6), g) for g in (0, 1))
    skins = [(b"red", 1, 0), (b"blue", 0, 1)]
    out += struct.pack("<H", 2) + b"".join(struct.pack("<32s4f4f4f4fffB128s128s", n, 0, 0, 0, 1, r, 0, b, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, b"", b"") for n, r, b in skins)
    return out + struct.pack("<fffiH", 24, 0, 0, 0, 0)


def md3():
    parts = b""
    for g in (0, 1):
        faces = b"".join(struct.pack("<3i", t[0], t[2], t[1]) for t in SIDES[g * 6:g * 6 + 6])
        skin = struct.pack("<64si", (b"red", b"blue")[g], 0)
        st, xyz = b"".join(struct.pack("<2f", 0, 0) for _ in SPOTS), b"".join(struct.pack("<3h2B", *(int(v * 64) for v in p), 0, 0) for p in SPOTS)
        a = 108 + len(faces)
        parts += struct.pack("<4s64s10i", b"IDP3", b"half", 0, 1, 1, 8, 6, 108, a, a + len(skin), a + len(skin) + len(st), a + len(skin) + len(st) + len(xyz)) + faces + skin + st + xyz
    frame = struct.pack("<10f16s", 0, 0, 0, 1.5, 2, 3, 0, 0, 0, 4, b"")
    return struct.pack("<4si64s9i", b"IDP3", 15, b"box", 0, 1, 0, 2, 0, 108, 164, 164, 164 + len(parts)) + frame + parts


def lwo(new):
    def chunk(kind, d, size=">I"):
        return kind + struct.pack(size, len(d)) + d + b"\0" * (len(d) % 2)

    dots = chunk(b"PNTS", b"".join(struct.pack(">3f", x, y, -z) for x, y, z in SPOTS))
    # Listed with the clock in a world where the third axis points away.
    ways = [t[::-1] for t in SIDES]
    if new:
        faces = chunk(b"POLS", b"FACE" + b"".join(struct.pack(">4H", 3, *t) for t in ways)) + chunk(b"PTAG", b"SURF" + b"".join(struct.pack(">2H", i, i // 6) for i in range(12)))
        skin = lambda n, c: chunk(b"SURF", n + b"\0\0" + chunk(b"COLR", struct.pack(">3fH", *c, 0), ">H"))
        d = b"LWO2" + chunk(b"TAGS", b"red\0blue\0\0") + chunk(b"LAYR", struct.pack(">HH3f", 0, 0, 0, 0, 0) + b"box\0") + dots + faces + skin(b"red\0", (1, 0, 0)) + skin(b"blue\0\0", (0, 0, 1))
    else:
        faces = chunk(b"POLS", b"".join(struct.pack(">4Hh", 3, *t, i // 6 + 1) for i, t in enumerate(ways)))
        skin = lambda n, c: chunk(b"SURF", n + chunk(b"COLR", bytes(c) + b"\0", ">H"))
        d = b"LWOB" + dots + chunk(b"SRFS", b"red\0blue\0\0") + faces + skin(b"red\0", (255, 0, 0)) + skin(b"blue\0\0", (0, 0, 255))
    return chunk(b"FORM", d)


def ac3d():
    out = "AC3Db\n" + "".join(f'MATERIAL "{n}" rgb {r} 0 {b}  amb 0.2 0.2 0.2  emis 0 0 0  spec 0.5 0.5 0.5  shi 10  trans 0\n' for n, r, b in [("red", 1, 0), ("blue", 0, 1)])
    # Half of the way in the group, half in the thing itself.
    out += 'OBJECT world\nkids 1\nOBJECT group\nname "g"\nloc 1 0 0\nkids 1\nOBJECT poly\nname "box"\ndata 3\nabc\nloc -1 0 0\nnumvert 8\n' + "".join("%g %g %g\n" % p for p in SPOTS)
    out += "numsurf 12\n" + "".join("SURF 0x10\nmat %d\nrefs 3\n%d 0 0\n%d 1 0\n%d 0 1\n" % (i // 6, *t) for i, t in enumerate(SIDES)) + "kids 0\n"
    return out.encode()


def ask():
    skin = "".join(f'*SUBMATERIAL {i} {{\n*MATERIAL_NAME "{n}"\n*MATERIAL_AMBIENT 0 0 0\n*MATERIAL_DIFFUSE {r} 0 {b}\n*MATERIAL_SPECULAR 0 0 0\n}}\n' for i, (n, r, b) in enumerate([("red", 1, 0), ("blue", 0, 1)]))
    out = f'*3DSMAX_ASCIIEXPORT\t200\n*COMMENT "by hand"\n*MATERIAL_LIST {{\n*MATERIAL_COUNT 1\n*MATERIAL 0 {{\n*MATERIAL_NAME "both"\n*NUMSUBMTLS 2\n{skin}}}\n}}\n*GEOMOBJECT {{\n*NODE_NAME "box"\n'
    out += "*NODE_TM {\n*NODE_NAME \"box\"\n*TM_ROW0 1 0 0\n*TM_ROW1 0 1 0\n*TM_ROW2 0 0 1\n*TM_ROW3 0 0 0\n}\n*MESH {\n*TIMEVALUE 0\n*MESH_NUMVERTEX 8\n*MESH_NUMFACES 12\n*MESH_VERTEX_LIST {\n"
    out += "".join("*MESH_VERTEX %d %g %g %g\n" % (i, *p) for i, p in enumerate(SPOTS)) + "}\n*MESH_FACE_LIST {\n"
    out += "".join("*MESH_FACE %d: A: %d B: %d C: %d AB: 1 BC: 1 CA: 1 *MESH_SMOOTHING 1 *MESH_MTLID %d\n" % (i, *t, i // 6) for i, t in enumerate(SIDES)) + "}\n}\n*MATERIAL_REF 0\n}\n"
    return out.encode()


def zae(dae):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.xml", "<dae_root>box.dae</dae_root>")
        z.writestr("box.dae", dae)
    return out.getvalue()


def x3db():
    """The same box in one colour. X3D's own list says which number each name has."""
    elements = {'X3D': 138, 'Scene': 118, 'Shape': 0, 'Appearance': 1, 'Material': 2, 'IndexedFaceSet': 3, 'Coordinate': 8}
    names = {'profile': 239, 'version': 314, 'diffuseColor': 28, 'creaseAngle': 96, 'coordIndex': 11, 'point': 24}

    def word(b):
        return (bytes([len(b) - 1]) if len(b) <= 64 else bytes([0x40, len(b) - 65])) + b

    def field(k, v):
        i = names[k]
        out = bytes([i]) if i < 64 else bytes([0x40 | (i - 64) >> 8, (i - 64) & 255])
        if isinstance(v, str):
            how, d = None, v.encode()
        elif isinstance(v[0], float):
            how, d = 6, struct.pack(">%df" % len(v), *v)
        else:
            # Whole numbers as steps from the row before, packed.
            how, d = 33, struct.pack(">IB", len(v), 4) + zlib.compress(struct.pack(">%di" % len(v), *(x - (v[i - 4] if i >= 4 else 0) + 1 for i, x in enumerate(v))))
        n = len(d)
        long = bytes([n - 1]) if n <= 8 else bytes([8, n - 9]) if n < 265 else bytes([12]) + struct.pack(">I", n - 265)
        if how is None:
            return out + long + d
        return out + bytes([0x30 | how >> 4, (how & 15) << 4 | long[0]]) + long[1:] + d

    def element(n, fields, kids):
        i, h = elements[n], 0x40 if fields else 0
        out = bytes([h | i]) if i < 32 else bytes([h | 0x20 | (i - 32) >> 8, (i - 32) & 255])
        if fields:
            out += b"".join(field(*f) for f in fields) + b"\xf0"
        return out + b"".join(element(*k) for k in kids) + b"\xf0"

    faces = [("creaseAngle", "0"), ("coordIndex", [i for t in SIDES for i in (*t, -1)])]
    shape = [("Appearance", [], [("Material", [("diffuseColor", [1.0, 0.0, 0.0])], [])]), ("IndexedFaceSet", faces, [("Coordinate", [("point", [v for p in SPOTS for v in p])], [])])]
    doc = ("X3D", [("profile", "Interchange"), ("version", "3.2")], [("Scene", [], [("Shape", [], shape)])])
    return b"\xe0\0\0\x01\x20\x10\0" + word(b"urn:web3d:x3d:fi-vocabulary-3.2") + element(*doc) + b"\xf0"


if module("trimesh"):
    import trimesh

    with open("w-box.stl", "wb") as f:
        f.write(trimesh.Trimesh(SPOTS, SIDES, process=False).export(file_type="stl"))
    make("w-box.stl", "w-box.dae")
    made = {"smd": smd(), "ms3d": ms3d(), "md3": md3(), "lwo": lwo(True), "old.lwo": lwo(False), "ac": ac3d(), "ask": ask(), "zae": zae(open("w-box.dae", "rb").read()), "x3db": x3db()}
    for ext, data in made.items():
        with open(f"w.{ext}", "wb") as f:
            f.write(data)
        kind, out = ext.split(".")[-1].upper(), f"w-{ext}.stl"
        if not make(f"w.{ext}", out):
            continue
        m = trimesh.load(out, force="mesh")
        k = m.extents.max() / 3
        check(f"{ext} is the same box", len(m.faces) == 12 and abs(m.volume / k**3 / 9 - 1) < 1e-4, f"{len(m.faces)} triangles, volume {m.volume / k**3:.5f}")
        # Assimp of today no longer reads packed X3D.
        if shutil.which("assimp") and ext != "x3db":
            theirs = f"w-{ext}-assimp.stl"
            subprocess.run(["assimp", "export", f"w.{ext}", theirs], capture_output=True)
            t = trimesh.load(theirs, force="mesh") if os.path.exists(theirs) else None
            # It counts in other steps now and then.
            j = t.extents.max() / 3 if t else 1
            check(f"Assimp sees the same in {ext}", bool(t) and abs(t.volume / j**3 / 9 - 1) < 1e-4, f"volume {t.volume / j**3:.5f}" if t else "it can't open it")
        if ext in ("smd", "md3", "zae", "x3db"):
            continue
        # These have colours of their own.
        if make(f"w.{ext}", f"w-{ext}.glb"):
            found = {}
            for g in trimesh.load(f"w-{ext}.glb").geometry.values():
                found[tuple(int(v) for v in g.visual.material.main_color[:3])] = len(g.faces)
            check(f"{ext} keeps both colours", found == {(255, 0, 0): 6, (0, 0, 255): 6}, str(found))
    if os.path.exists("house.ifc"):
        with zipfile.ZipFile("house.ifczip", "w", zipfile.ZIP_DEFLATED) as z:
            z.write("house.ifc")
        if make("house.ifc", "one.stl") and make("house.ifczip", "two.stl"):
            check("ifczip is the building in it", open("one.stl", "rb").read() == open("two.stl", "rb").read())
