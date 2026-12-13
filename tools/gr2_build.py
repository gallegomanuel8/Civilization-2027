#!/usr/bin/env python3
"""Sustituye la geometria de una malla de un modelo Granny (.gr2, 32 bits) de Civilization V.

Se conserva todo lo demas de la plantilla (esqueleto, materiales, modelo, animaciones del .fxsxml): solo cambian
los vertices, los triangulos y el grupo de material de la malla. Los datos nuevos se anaden al final de la seccion
donde estaban los antiguos y se redirigen los punteros (tabla de reubicaciones); el fichero se escribe sin comprimir
con tools/gr2_retexture.py.

    replace_mesh(src, dst, verts, tris, mesh=None, bone=0)
      verts: lista de dict(pos=(x,y,z), normal=(x,y,z), uv=(u,v))   (uv con v hacia abajo, como en la textura)
      tris:  lista de (a, b, c) indices de vertice
      bone:  indice en BoneBindings de la malla al que se atan todos los vertices (0 = Bone_Root normalmente)
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gr2_retexture as g2
import gr2_mesh as gm

def _offset_of(g, tptr, name):
    off = 0
    for m in g.members(tptr):
        if m["name"] == name: return off, m
        off += g.size(m)
    raise KeyError(name)

def _field(g, obj, name):
    off, m = _offset_of(g, obj["_type"], name)
    return (obj["_at"][0], obj["_at"][1] + off), m

def _pack_vertex(g, vtype, v, bone, names=None):
    out = b""
    for m in g.members(vtype):
        n, t, k = m["name"], m["type"], m["asize"]
        if n == "Position": vals = list(v["pos"])
        elif n == "Normal": vals = list(v.get("normal", (0, 0, 1)))
        elif n.startswith("TextureCoordinates"): vals = list(v.get("uv", (0, 0)))
        elif n == "BoneWeights": vals = [255] + [0] * (k - 1)
        elif n == "BoneIndices":
            b = v.get("bone", bone)
            if v.get("bone_name") and names and v["bone_name"] in names: b = names.index(v["bone_name"])
            vals = [b] * k
        elif n == "Tangent" or n == "Binormal": vals = [1, 0, 0] + [0] * (k - 3)
        else: raise ValueError(f"componente de vertice no soportado: {n}")
        if t not in gm.PRIM: raise ValueError(f"tipo {t} en {n}")
        fmt, _ = gm.PRIM[t]
        vals = (vals + [0] * k)[:k]
        if fmt in "bBhHiI": vals = [int(x) for x in vals]
        out += struct.pack("<%d%s" % (k, fmt), *vals)
    return out

def replace_mesh(src, dst, verts, tris, mesh=None, bone=0):
    g = gm.Granny(src)
    root = g.read(g.type_root, g.root)
    meshes = [m for m in root["Meshes"] if m and (mesh is None or m["Name"] == mesh)]
    assert meshes, f"no hay malla {mesh!r}"
    m = meshes[0]
    data = [bytearray(s["data"]) for s in g.secs]
    fix = [[list(struct.unpack_from("<III", s["fixups"], k * 12)) for k in range(s["nfix"])] for s in g.secs]

    def append(sec, blob):
        pad = (-len(data[sec])) % 16
        data[sec].extend(b"\0" * pad); off = len(data[sec]); data[sec].extend(blob); return off

    def repoint(ptr_at, sec, off):
        """El puntero almacenado en ptr_at pasa a apuntar a (sec, off)."""
        for e in fix[ptr_at[0]]:
            if e[0] == ptr_at[1]:
                e[1], e[2] = sec, off; return
        fix[ptr_at[0]].append([ptr_at[1], sec, off])

    # --- vertices (referencia variante a array: tipo, numero, puntero)
    vd = m["PrimaryVertexData"]
    at, fm = _field(g, vd, "Vertices")
    vtype = vd["Vertices"][0]["_type"]
    names = [bb.get("BoneName") for bb in m.get("BoneBindings") or []]
    if isinstance(bone, str): bone = names.index(bone)               # hueso por nombre (p. ej. "Bone_Root")
    blob = b"".join(_pack_vertex(g, vtype, v, bone, names) for v in verts)
    old = g.p((at[0], at[1] + 8))
    off = append(old[0], blob)
    struct.pack_into("<I", data[at[0]], at[1] + 4, len(verts))
    repoint((at[0], at[1] + 8), old[0], off)

    # --- indices (array de structs de un entero: numero, puntero)
    topo = m["PrimaryTopology"]
    flat = [i for t in tris for i in t]
    use16 = not topo.get("Indices") and topo.get("Indices16")
    name = "Indices16" if use16 else "Indices"
    at, fm = _field(g, topo, name)
    blob = struct.pack("<%d%s" % (len(flat), "H" if use16 else "i"), *flat)
    old = g.p((at[0], at[1] + 4))
    off = append(old[0], blob)
    struct.pack_into("<I", data[at[0]], at[1], len(flat))
    repoint((at[0], at[1] + 4), old[0], off)

    # --- grupos de material: todo en el primero
    for k, gr in enumerate(topo["Groups"]):
        a1, _ = _field(g, gr, "TriFirst"); a2, _ = _field(g, gr, "TriCount")
        struct.pack_into("<i", data[a1[0]], a1[1], 0)
        struct.pack_into("<i", data[a2[0]], a2[1], len(tris) if k == 0 else 0)

    raw = open(src, "rb").read()
    for s, d, f in zip(g.secs, data, fix):
        s["data"] = d
        f.sort(key=lambda e: e[0])
        s["fixups"] = b"".join(struct.pack("<III", *e) for e in f); s["nfix"] = len(f)
    g2.write_gr2(raw, g.secs, dst)
    return dst

def box(lo, hi):
    """Caja con normales hacia fuera y cada cara con la textura completa (u izquierda->derecha, v arriba->abajo)."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    faces = [((1, 0, 0), [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]),
             ((-1, 0, 0), [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)]),
             ((0, 1, 0), [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)]),
             ((0, -1, 0), [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]),
             ((0, 0, 1), [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]),
             ((0, 0, -1), [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)])]
    verts, tris = [], []
    for n, q in faces:                       # q: abajo-izq, abajo-der, arriba-der, arriba-izq (vista desde fuera)
        b = len(verts)
        for p, uv in zip(q, ((0, 1), (1, 1), (1, 0), (0, 0))):
            verts.append(dict(pos=p, normal=n, uv=uv))
        tris += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    return verts, tris
