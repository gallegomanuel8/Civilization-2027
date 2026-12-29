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
    # bone_name puede ser un hueso o varios con su peso: (("tank_bone_MFwheel", .88), ("tank_bone_Mwheel", .12)); los pesos suman 255
    rep = None
    if isinstance(v.get("bone_name"), tuple) and names:
        L = sorted(((names.index(b), w) for b, w in v["bone_name"] if b in names), key=lambda a: -a[1]); tot = sum(w for _, w in L)
        w = [int(round(255 * p / tot)) for _, p in L]; w[0] += 255 - sum(w); rep = [b for b, _ in L], w
    for m in g.members(vtype):
        n, t, k = m["name"], m["type"], m["asize"]
        if n == "Position": vals = list(v["pos"])
        elif n == "Normal": vals = list(v.get("normal", (0, 0, 1)))
        elif n.startswith("TextureCoordinates"): vals = list(v.get("uv", (0, 0)))
        elif n == "BoneWeights": vals = (rep[1] if rep else [255]) + [0] * k
        elif n == "BoneIndices":
            b = v.get("bone", bone)
            if rep: vals = rep[0] + [0] * k; b = None
            elif v.get("bone_name") and names and v["bone_name"] in names: b = names.index(v["bone_name"])
            if b is not None: vals = [b] * k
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

def add_bones(src, dst, bones):
    """Añade huesos quietos al esqueleto (puntos de efectos que las animaciones del juego no mueven por su cuenta).

    bones: lista de (nombre, gemelo, padre, (x, y, z), media_vuelta). El hueso nuevo copia la orientacion de su 'gemelo' (con media
    vuelta sobre la vertical Y, si se pide), va colocado en el punto dado (coordenadas del modelo) y sigue a su 'padre'. Se inserta
    justo detras del gemelo: Granny guarda los huesos ordenados por su error de detalle (LODError), de mayor a menor."""
    import numpy as np
    g = gm.Granny(src); sk = g.read(g.type_root, g.root)["Skeletons"][0]; B = sk["Bones"]
    data = [bytearray(s["data"]) for s in g.secs]
    fix = [[list(struct.unpack_from("<III", s["fixups"], k * 12)) for k in range(s["nfix"])] for s in g.secs]
    at, _ = _field(g, sk, "Bones"); sec, off0 = g.p((at[0], at[1] + 4)); tam = sum(g.size(m) for m in g.members(B[0]["_type"]))
    assert tam == 152 and B[1]["_at"] == (sec, off0 + tam), "formato de hueso inesperado"
    W = {b["Name"]: np.linalg.inv(np.array(b["InverseWorldTransform"], float).reshape(4, 4)) for b in B}
    filas = [(b["Name"], k, None) for k, b in enumerate(B)]                    # (nombre, indice antiguo, datos del hueso nuevo)
    for name, twin, parent, pos, turn in bones:
        assert name not in W and twin in W and parent in W, name
        w = np.eye(4); w[:3, :3] = W[twin][:3, :3] @ (np.diag([-1.0, 1.0, -1.0]) if turn else np.eye(3)); w[3, :3] = pos; W[name] = w
        filas.insert([f[0] for f in filas].index(twin) + 1, (name, [b["Name"] for b in B].index(twin), parent))
    orden = {f[0]: k for k, f in enumerate(filas)}
    def cuat(R):                                                              # matriz de vectores fila -> cuaternion (x, y, z, w)
        R = R.T; k = [1 + R[0, 0] - R[1, 1] - R[2, 2], 1 - R[0, 0] + R[1, 1] - R[2, 2], 1 - R[0, 0] - R[1, 1] + R[2, 2], 1 + R[0, 0] + R[1, 1] + R[2, 2]]
        i = int(np.argmax(k)); s = 2 * k[i] ** .5; d = (R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]); e = (R[1, 2] + R[2, 1], R[0, 2] + R[2, 0], R[0, 1] + R[1, 0])
        q = [[s / 4, e[2] / s, e[1] / s, d[0] / s], [e[2] / s, s / 4, e[0] / s, d[1] / s], [e[1] / s, e[0] / s, s / 4, d[2] / s], [d[0] / s, d[1] / s, d[2] / s, s / 4]][i]
        return q
    data[sec].extend(b"\0" * (-len(data[sec]) % 16)); off = len(data[sec]); viejos = [e for e in fix[sec] if off0 <= e[0] < off0 + tam * len(B)]
    for k, (name, i, parent) in enumerate(filas):
        rec = bytearray(g.data[sec][off0 + i * tam:off0 + (i + 1) * tam]); padre = parent or (B[B[i]["ParentIndex"]]["Name"] if B[i]["ParentIndex"] >= 0 else None)
        struct.pack_into("<i", rec, 4, orden[padre] if padre else -1)
        if parent:
            L = W[name] @ np.linalg.inv(W[parent])
            struct.pack_into("<I3f4f9f", rec, 8, 3, *L[3, :3], *cuat(L[:3, :3]), 1, 0, 0, 0, 1, 0, 0, 0, 1)
            struct.pack_into("<16f", rec, 76, *np.linalg.inv(W[name]).ravel())
        data[sec].extend(rec)
        fix[sec] += [[off + k * tam + e[0] - off0 - i * tam, e[1], e[2]] for e in viejos if off0 + i * tam <= e[0] < off0 + (i + 1) * tam]
    for k, (name, i, parent) in enumerate(filas):                             # los nombres nuevos, al final de la seccion de los antiguos
        if not parent: continue
        ns = g.p((sec, off0 + i * tam))[0]; pos = len(data[ns]); data[ns].extend(name.encode() + b"\0" * (4 - len(name) % 4))
        next(e for e in fix[sec] if e[0] == off + k * tam)[1:] = [ns, pos]
    struct.pack_into("<I", data[at[0]], at[1], len(filas))
    next(e for e in fix[at[0]] if e[0] == at[1] + 4)[1:] = [sec, off]
    raw = open(src, "rb").read()
    for s, d, f in zip(g.secs, data, fix):
        d.extend(b"\0" * (-len(d) % 4)); s["data"] = d; f.sort(key=lambda e: e[0]); s["fixups"] = b"".join(struct.pack("<III", *e) for e in f); s["nfix"] = len(f)
    g2.write_gr2(raw, g.secs, dst)
    return dst

def move_bones(src, dst, points):
    """Lleva huesos de efectos a otro punto sin cambiarles la orientacion. points: {nombre: (x, y, z)} en coordenadas del modelo.

    Los hijos que no se nombran conservan su sitio. Sirve para puntos que no llevan malla, como la salida del misil."""
    import numpy as np
    g = gm.Granny(src); sk = g.read(g.type_root, g.root)["Skeletons"][0]; B = sk["Bones"]; data = [bytearray(s["data"]) for s in g.secs]
    at, _ = _field(g, sk, "Bones"); sec, off0 = g.p((at[0], at[1] + 4)); tam = sum(g.size(m) for m in g.members(B[0]["_type"]))
    assert tam == 152 and B[1]["_at"] == (sec, off0 + tam), "formato de hueso inesperado"
    W = [np.linalg.inv(np.array(b["InverseWorldTransform"], float).reshape(4, 4)) for b in B]; n = {b["Name"]: k for k, b in enumerate(B)}
    for name, p in points.items(): W[n[name]] = W[n[name]].copy(); W[n[name]][3, :3] = p
    tocados = {n[k] for k in points}
    for k, b in enumerate(B):
        if k not in tocados and b["ParentIndex"] not in tocados: continue
        o = off0 + k * tam; L = W[k] @ np.linalg.inv(W[b["ParentIndex"]]); flags = struct.unpack_from("<I", data[sec], o + 8)[0]
        struct.pack_into("<I3f", data[sec], o + 8, flags | 1, *L[3, :3])      # solo cambia la posicion; la orientacion respecto al padre es la misma
        if k in tocados: struct.pack_into("<16f", data[sec], o + 76, *np.linalg.inv(W[k]).ravel())
    raw = open(src, "rb").read()
    for s, d in zip(g.secs, data): s["data"] = d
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
