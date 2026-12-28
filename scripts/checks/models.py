"""3D models: files of other programs read here, and files from here read by other programs. Run by verify.py, which has the helpers."""


def body(path):
    """All triangles in a file as one body, by trimesh."""
    m = trimesh.load(path, force="mesh", process=False)
    m.merge_vertices(merge_norm=True, merge_tex=True)
    return m


def like(name, path, volume, area, near=1e-4):
    """Converts a file to STL and compares what it encloses with what another program says."""
    out = os.path.splitext(path)[0] + "-" + os.path.splitext(path)[1][1:] + ".stl"
    if not make(path, out):
        return None
    m = body(out)
    v, a = m.volume / volume - 1, m.area / area - 1
    check(name, abs(v) < near and abs(a) < near, f"{len(m.faces)} triangles, volume {v:+.4%}, area {a:+.4%}")
    return m


if module("numpy") and module("trimesh"):
    import numpy as np
    import trimesh

    # A scene of a ball, a block and a post, each in a colour of its own, a metre to a step.
    s = trimesh.Scene()
    parts = {
        "ball": (trimesh.creation.icosphere(2, 1.0), (0, 0, 0), (230, 40, 40, 255)),
        "block": (trimesh.creation.box((1, 2, 3)), (3, 0, 0), (40, 200, 60, 255)),
        "post": (trimesh.creation.cylinder(0.5, 2.5, sections=24), (0, 4, 1), (50, 70, 230, 255)),
    }
    for name, (m, at, colour) in parts.items():
        m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=name, baseColorFactor=colour, metallicFactor=0.0))
        s.add_geometry(m, geom_name=name, node_name=name, transform=trimesh.transformations.translation_matrix(at))
    s.export("scene.glb")
    truth = s.to_mesh() if hasattr(s, "to_mesh") else body("scene.glb")
    size, skin = truth.volume, truth.area

    # Each kind goes out and is read by others. Kinds in thousandths of a metre are a thousand times as large.
    assimp = shutil.which("assimp")
    if not assimp:
        skip("models with Assimp", "it isn't installed")
    for ext, big in [("glb", 1), ("gltf", 1), ("stl", 1000), ("obj", 1), ("ply", 1), ("off", 1), ("3mf", 1000), ("amf", 1000), ("dae", 1), ("x3d", 1), ("wrl", 1)]:
        out = f"scene-out.{ext}"
        if not make("scene.glb", out):
            continue
        if ext in ("glb", "gltf", "stl", "obj", "ply", "off", "3mf"):
            m = body(out)
            check(f"{ext.upper()} opens in trimesh", abs(m.volume / size / big**3 - 1) < 1e-4 and abs(m.area / skin / big**2 - 1) < 1e-4, f"{len(m.faces)} triangles")
        # Assimp reads neither VRML without a helper nor the units of 3MF.
        if assimp and ext not in ("wrl", "3mf"):
            r = subprocess.run([assimp, "export", out, f"by-assimp-{ext}.stl"], capture_output=True, text=True)
            if os.path.exists(f"by-assimp-{ext}.stl"):
                m = body(f"by-assimp-{ext}.stl")
                k = m.extents.max() / truth.extents.max()
                check(f"{ext.upper()} opens in Assimp", abs(m.volume / size / k**3 - 1) < 1e-3 and abs(m.area / skin / k**2 - 1) < 1e-3, f"{len(m.faces)} triangles")
            else:
                check(f"{ext.upper()} opens in Assimp", False, (r.stdout + r.stderr)[-200:])
        # And back here. Three kinds don't say what they count in, so their numbers stay.
        k = 1 if ext in ("obj", "ply", "off") else 1000
        like(f"{ext.upper()} comes back", out, size * k**3, skin * k**2)

    if module("lib3mf"):
        import lib3mf

        w = lib3mf.get_wrapper()
        model = w.CreateModel()
        r = model.QueryReader("3mf")
        r.SetStrictModeActive(True)
        r.ReadFromFile("scene-out.3mf")
        n, it = 0, model.GetMeshObjects()
        while it.MoveNext():
            n += it.GetCurrentMeshObject().GetTriangleCount()
        check("3MF opens in lib3mf, strictly", n == len(truth.faces) and r.GetWarningCount() == 0, f"{n} triangles")

    # The judge of the makers of glTF.
    judge = "/tmp/toon/node_modules/gltf-validator"
    if shutil.which("node") and os.path.isdir(judge):
        script = "const v=require(process.argv[1]),f=require('fs');v.validateBytes(new Uint8Array(f.readFileSync(process.argv[2]))).then(r=>console.log(JSON.stringify(r.issues)))"
        for f in ("scene-out.glb", "scene-out.gltf"):
            r = json.loads(subprocess.run(["node", "-e", script, judge, f], capture_output=True, text=True).stdout)
            check(f"{f} pleases the glTF validator", r["numErrors"] == 0 and r["numWarnings"] == 0, f"{r['numErrors']} errors, {r['numWarnings']} warnings")
    else:
        skip("glTF validator", "it isn't installed")

    # What Assimp writes is read here.
    if assimp:
        for kind, ext in [("fbx", "fbx"), ("fbxa", "fbx"), ("3ds", "3ds"), ("collada", "dae"), ("x3d", "x3d"), ("ply", "ply"), ("plyb", "ply"), ("objnomtl", "obj"), ("stl", "stl")]:
            f = f"assimp-{kind}.{ext}"
            # One body at a time: its 3DS writer mixes up the places of several.
            subprocess.run([assimp, "export", "scene-out.stl" if kind == "3ds" else "scene.glb", f, f"-f{kind}"], capture_output=True)
            if os.path.exists(f):
                k = {"fbx": 10, "fbxa": 10, "3ds": 1000, "collada": 1000, "x3d": 1000}.get(kind, 1)
                like(f"{kind.upper()} by Assimp", f, size * k**3, skin * k**2, 1e-3)
            else:
                skip(f"{kind} by Assimp", "it can't write that")

    if module("pxr"):
        from pxr import Gf, Usd, UsdGeom, UsdUtils

        for ext in ("usda", "usdc"):
            st = Usd.Stage.CreateNew(f"pixar.{ext}")
            UsdGeom.SetStageUpAxis(st, "Z")
            UsdGeom.SetStageMetersPerUnit(st, 0.001)
            w = UsdGeom.Xform.Define(st, "/W")
            w.AddTranslateOp().Set((1, 2, 3))
            w.AddRotateXYZOp().Set((10, 20, 30))
            w.AddScaleOp().Set((1, 2, 0.5))
            c = UsdGeom.Cube.Define(st, "/W/Cube")
            c.CreateSizeAttr(1.5)
            c.AddTranslateOp(UsdGeom.XformOp.PrecisionDouble, "pivot").Set((1, 0, 0))
            c.AddOrientOp().Set(Gf.Quatf(0.8, 0.6, 0, 0))
            c.AddTranslateOp(UsdGeom.XformOp.PrecisionDouble, "pivot", True)
            m = UsdGeom.Mesh.Define(st, "/Grid")
            n = 30
            m.CreatePointsAttr([(x, y, (x * y) % 7 * 0.1) for y in range(n + 1) for x in range(n + 1)])
            m.CreateFaceVertexCountsAttr([4] * n * n)
            m.CreateFaceVertexIndicesAttr([v for y in range(n) for x in range(n) for i in [y * (n + 1) + x] for v in (i, i + 1, i + n + 2, i + n + 1)])
            g = UsdGeom.PointInstancer.Define(st, "/Many")
            a = UsdGeom.Cube.Define(st, "/Many/P/A")
            g.CreatePrototypesRel().SetTargets([a.GetPath()])
            g.CreateProtoIndicesAttr([0] * 40)
            g.CreatePositionsAttr([(i * 3, 50, i % 5) for i in range(40)])
            g.CreateScalesAttr([(1, 1, 1 + i / 10) for i in range(40)])
            UsdGeom.Cube.Define(st, "/Hidden").MakeInvisible()
            st.GetRootLayer().Save()
            box = UsdGeom.BBoxCache(Usd.TimeCode.Default(), ["default", "render"]).ComputeWorldBound(st.GetPseudoRoot()).ComputeAlignedRange()
            files = [f"pixar.{ext}"]
            if ext == "usdc":
                UsdUtils.CreateNewUsdzPackage("pixar.usdc", "pixar.usdz")
                files.append("pixar.usdz")
            for f in files:
                if make(f, f + ".stl"):
                    m = trimesh.load(f + ".stl", process=False)
                    off = np.abs(m.bounds - [list(box.GetMin()), list(box.GetMax())]).max()
                    check(f"{f} by OpenUSD", len(m.faces) == 2 * n * n + 41 * 12 and off < 1e-3, f"{len(m.faces)} triangles, corners off by {off:.6f}")

    if module("OCP"):
        from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
        from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeWire
        from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
        from OCP.BRepGProp import BRepGProp
        from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
        from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCone, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeSphere, BRepPrimAPI_MakeTorus
        from OCP.gp import gp_Ax2, gp_Circ, gp_Dir, gp_Pnt
        from OCP.GProp import GProp_GProps
        from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer
        from OCP.TopAbs import TopAbs_EDGE
        from OCP.TopExp import TopExp_Explorer
        from OCP.TopoDS import TopoDS

        def axis(p, z=(0, 0, 1)):
            return gp_Ax2(gp_Pnt(*p), gp_Dir(*z))

        def rounded(s, r):
            f, e, seen = BRepFilletAPI_MakeFillet(s), TopExp_Explorer(s, TopAbs_EDGE), []
            while e.More():
                edge = getattr(TopoDS, "Edge", None) or TopoDS.Edge_s
                x = edge(e.Current())
                if not any(x.IsSame(y) for y in seen):
                    f.Add(r, x)
                    seen.append(x)
                e.Next()
            return f.Shape()

        def loft(wires):
            t = BRepOffsetAPI_ThruSections(True, False)
            for w in wires:
                t.AddWire(w)
            return t.Shape()

        def square(z, turn):
            p = BRepBuilderAPI_MakePolygon()
            for k in range(4):
                p.Add(gp_Pnt(5 * math.cos(turn + k * math.pi / 2), 5 * math.sin(turn + k * math.pi / 2), z))
            p.Close()
            return p.Wire()

        block = BRepPrimAPI_MakeBox(30.0, 20.0, 10.0).Shape()
        drilled = BRepAlgoAPI_Cut(block, BRepPrimAPI_MakeCylinder(axis((15, 10, -1)), 4.0, 12.0).Shape()).Shape()
        shapes = {
            "a block with a hole and round edges": rounded(drilled, 1.0),
            "a ball": BRepPrimAPI_MakeSphere(axis((1, 2, 3), (1, 1, 0)), 7.0).Shape(),
            "a ball with a hole": BRepAlgoAPI_Cut(BRepPrimAPI_MakeSphere(gp_Pnt(0, 0, 0), 8.0).Shape(), BRepPrimAPI_MakeCylinder(axis((0, 0, 0), (1, 0.3, 0.2)), 2.0, 20.0).Shape()).Shape(),
            "a cone": BRepPrimAPI_MakeCone(axis((0, 0, 0)), 5.0, 0.0, 9.0).Shape(),
            "a ring with a bite": BRepAlgoAPI_Cut(BRepPrimAPI_MakeTorus(10.0, 3.0).Shape(), BRepPrimAPI_MakeBox(gp_Pnt(0, 0, -5), 20.0, 20.0, 10.0).Shape()).Shape(),
            "a vase": loft(BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(axis((0, 0, z)), r)).Edge()).Wire() for z, r in ((0, 5.0), (6, 2.0), (12, 6.0))),
            "a twisted post": loft(square(z, a) for z, a in ((0, 0), (6, 0.5), (12, 1.1))),
        }
        for i, (name, shape) in enumerate(shapes.items()):
            w = STEPControl_Writer()
            w.Transfer(shape, STEPControl_AsIs)
            w.Write(f"occt{i}.step")
            v, a = GProp_GProps(), GProp_GProps()
            BRepGProp.VolumeProperties_s(shape, v)
            BRepGProp.SurfaceProperties_s(shape, a)
            m = like(f"STEP by OpenCascade: {name}", f"occt{i}.step", v.Mass(), a.Mass(), 0.01)
            if m is not None:
                check(f"  {name} is closed", m.is_watertight)

    if module("ifcopenshell"):
        import ifcopenshell
        import ifcopenshell.geom
        import ifcopenshell.guid

        f = ifcopenshell.file(schema="IFC4")
        new = f.create_entity
        point = lambda *p: new("IfcCartesianPoint", [float(x) for x in p])
        way = lambda *p: new("IfcDirection", [float(x) for x in p])
        place = lambda p=(0, 0, 0), z=None, x=None: new("IfcAxis2Placement3D", point(*p), way(*z) if z else None, way(*x) if x else None)
        flat = new("IfcAxis2Placement2D", point(0, 0), None)
        units = new("IfcUnitAssignment", [new("IfcSIUnit", None, "LENGTHUNIT", "MILLI", "METRE")])
        space = new("IfcGeometricRepresentationContext", None, "Model", 3, 1e-5, place())
        new("IfcProject", ifcopenshell.guid.new(), None, "p", None, None, None, None, [space], units)
        push = lambda outline, high, d=(0, 0, 1), at=None: new("IfcExtrudedAreaSolid", outline, at or place(), way(*d), float(high))
        rect = lambda x, y: new("IfcRectangleProfileDef", "AREA", None, flat, float(x), float(y))
        disc = lambda r: new("IfcCircleProfileDef", "AREA", None, flat, float(r))
        line = lambda pts: new("IfcPolyline", [point(*p) for p in pts])

        def thing(name, item, kind="IfcBuildingElementProxy", at=None, within=None):
            n = len(f.by_type("IfcProduct")) + 1
            spot = new("IfcLocalPlacement", within, place(at) if at else place((n * 3000, 0, 0), (0, 0, 1), (math.cos(n), math.sin(n), 0)))
            shape = new("IfcProductDefinitionShape", None, None, [new("IfcShapeRepresentation", space, "Body", "SolidModel", [item])])
            return new(kind, ifcopenshell.guid.new(), None, name, None, None, spot, shape, None)

        wall = thing("wall", push(rect(4000, 200), 2700), "IfcWall")
        for x, z, a, b in ((-1000, 900, 1200, 1100), (1000, 0, 900, 2100)):
            hole = thing("hole", push(rect(a, 400), b), "IfcOpeningElement", (x, 0, z), wall.ObjectPlacement)
            new("IfcRelVoidsElement", ifcopenshell.guid.new(), None, None, None, wall, hole)
        thing("tube", push(new("IfcCircleHollowProfileDef", "AREA", None, flat, 250.0, 20.0), 1000))
        thing("beam", push(new("IfcIShapeProfileDef", "AREA", None, flat, 200.0, 400.0, 10.0, 16.0, 20.0), 1000))
        thing("angle", push(new("IfcLShapeProfileDef", "AREA", None, flat, 200.0, 100.0, 10.0, 12.0, 5.0), 1000))
        thing("channel", push(new("IfcUShapeProfileDef", "AREA", None, flat, 200.0, 80.0, 8.0, 11.0, 10.0), 1000))
        thing("slanted", push(new("IfcArbitraryProfileDefWithVoids", "AREA", None, line([(0, 0), (1000, 0), (1000, 400), (400, 400), (400, 1000), (0, 1000), (0, 0)]), [line([(100, 100), (300, 100), (300, 300), (100, 300), (100, 100)])]), 500, (0.3, 0.2, 1)))
        half = new("IfcHalfSpaceSolid", new("IfcPlane", place((0, 0, 1500), (1, 0, 1))), False)
        thing("gable", new("IfcBooleanClippingResult", "DIFFERENCE", push(rect(2000, 300), 2500), half))
        side = lambda: push(disc(200), 900, at=place((300, 0, 0)))
        thing("joined", new("IfcBooleanResult", "UNION", push(rect(600, 600), 600), side()))
        thing("shared", new("IfcBooleanResult", "INTERSECTION", push(rect(600, 600), 600), side()))
        v = [(0, 0, 0), (1000, 0, 0), (1000, 1000, 0), (0, 1000, 0), (0, 0, 500), (1000, 0, 500), (1000, 1000, 500), (0, 1000, 500)]
        q = [point(*x) for x in v]
        faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        thing("brep", new("IfcFacetedBrep", new("IfcClosedShell", [new("IfcFace", [new("IfcFaceOuterBound", new("IfcPolyLoop", [q[i] for i in t]), True)]) for t in faces])))
        thing("polygons", new("IfcPolygonalFaceSet", new("IfcCartesianPointList3D", [[float(y) for y in x] for x in v]), True, [new("IfcIndexedPolygonalFace", [i + 1 for i in t]) for t in faces]))
        f.write("house.ifc")
        settings = ifcopenshell.geom.settings()
        settings.set("use-world-coords", True)
        settings.set("mesher-linear-deflection", 0.002)
        if make("house.ifc", "house.obj"):
            corners, bodies = [], {}
            for l in open("house.obj"):
                w = l.split()
                if w and w[0] == "v":
                    corners.append([float(x) / 1000 for x in w[1:4]])
                elif w and w[0] in ("o", "g"):
                    now = bodies.setdefault(w[1], [])
                elif w and w[0] == "f":
                    i = [int(x.split("/")[0]) - 1 for x in w[1:]]
                    now.extend((i[0], i[k], i[k + 1]) for k in range(1, len(i) - 1))
            off = []
            for e in f.by_type("IfcProduct"):
                if e.is_a("IfcOpeningElement"):
                    continue
                g = ifcopenshell.geom.create_shape(settings, e).geometry
                t = trimesh.Trimesh(np.array(g.verts).reshape(-1, 3), np.array(g.faces).reshape(-1, 3))
                u = trimesh.Trimesh(np.array(corners), np.array(bodies.get(e.Name, [(0, 0, 0)])))
                p = u.vertices[u.faces.ravel()]
                d = max(np.abs(p.min(0) - t.bounds[0]).max(), np.abs(p.max(0) - t.bounds[1]).max())
                if abs(u.volume / t.volume - 1) > 0.01 or d > 0.003:
                    off.append(f"{e.Name}: volume {u.volume / t.volume - 1:+.3%}, corners off by {d:.4f} m")
            check("IFC has the same parts as in IfcOpenShell", not off and len(bodies) == 11, "; ".join(off) or f"{len(bodies)} parts")
