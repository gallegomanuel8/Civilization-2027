#!/usr/bin/env python3
"""Lector de geometria de modelos Granny (.gr2, 32 bits) de Civilization V.

Recorre el arbol de tipos de Granny (tras aplicar las reubicaciones) y extrae de cada malla
los vertices (posicion, coordenadas de textura) y los triangulos. Sirve para saber que zona
de la textura corresponde a cada parte del modelo y con que orientacion se ve.

Uso: python3 tools/gr2_mesh.py MODELO.gr2 TEXTURA.dds SALIDA.png
     -> mapa de textura anotado: color por orientacion de la cara (rojo = un costado,
        verde = el otro, azul = cubierta/arriba, gris = abajo), flecha amarilla hacia la proa
        (el extremo +eje longitudinal), flecha cian hacia arriba del mundo y 'M' donde la pieza
        se ve en espejo.
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gr2_retexture as g2

PRIM = {10: ("f", 4), 11: ("b", 1), 12: ("B", 1), 13: ("b", 1), 14: ("B", 1), 15: ("h", 2), 16: ("H", 2),
        17: ("h", 2), 18: ("H", 2), 19: ("i", 4), 20: ("I", 4), 21: ("H", 2)}

class Granny:
    def __init__(self, path):
        raw, self.secs = g2.read_gr2(path)
        self.data = [bytes(s["data"]) for s in self.secs]
        self.ptr = {}
        for si, s in enumerate(self.secs):
            for k in range(s["nfix"]):
                src, dsec, doff = struct.unpack_from("<III", s["fixups"], k * 12)
                self.ptr[(si, src)] = (dsec, doff)
        info = struct.unpack_from("<5I4I", raw, g2.HDR)
        self.type_root = (info[5], info[6]); self.root = (info[7], info[8])

    def p(self, at):                      # puntero almacenado en 'at' (sec, off) -> (sec, off) o None
        return self.ptr.get(at)

    def u32(self, at): return struct.unpack_from("<I", self.data[at[0]], at[1])[0]

    def cstr(self, at):
        if not at: return None
        d = self.data[at[0]]; e = d.index(b"\0", at[1]); return d[at[1]:e].decode("latin-1")

    def members(self, tptr):
        out = []; off = 0
        while True:
            at = (tptr[0], tptr[1] + off * 32)
            typ, _, _, asize = struct.unpack_from("<IIIi", self.data[at[0]], at[1])
            if typ == 0: return out
            out.append(dict(type=typ, name=self.cstr(self.p((at[0], at[1] + 4))), children=self.p((at[0], at[1] + 8)), asize=max(1, asize)))
            off += 1

    def size(self, m):
        t = m["type"]
        if t in PRIM: s = PRIM[t][1]
        elif t in (2, 8, 22): s = 4
        elif t in (3, 4, 5): s = 8
        elif t == 7: s = 12
        elif t == 9: s = 68
        elif t == 1: s = sum(self.size(c) for c in self.members(m["children"]))
        else: raise ValueError(f"tipo {t}")
        return s * m["asize"]

    def read(self, tptr, at, depth=0):
        obj = {"_at": at, "_type": tptr}; off = 0
        for m in self.members(tptr):
            a = (at[0], at[1] + off); t = m["type"]; v = None
            if t in PRIM:
                fmt, sz = PRIM[t]
                v = list(struct.unpack_from("<%d%s" % (m["asize"], fmt), self.data[a[0]], a[1]))
                if m["asize"] == 1: v = v[0]
            elif t == 8: v = self.cstr(self.p(a))
            elif t == 1: v = self.read(m["children"], a, depth + 1)
            elif t == 2 and depth < 12:
                q = self.p(a); v = self.read(m["children"], q, depth + 1) if q and m["children"] else None
            elif t == 3 and depth < 12:
                n = self.u32(a); q = self.p((a[0], a[1] + 4)); v = []
                if q and n:
                    es = sum(self.size(c) for c in self.members(m["children"]))
                    v = [self.read(m["children"], (q[0], q[1] + i * es), depth + 1) for i in range(n)]
            elif t == 4 and depth < 12:
                n = self.u32(a); q = self.p((a[0], a[1] + 4)); v = []
                for i in range(n if q else 0):
                    r = self.p((q[0], q[1] + i * 4)); v.append(self.read(m["children"], r, depth + 1) if r else None)
            elif t == 5 and depth < 12:
                tp = self.p(a); q = self.p((a[0], a[1] + 4))
                v = self.read(tp, q, depth + 1) if tp and q else None
            elif t == 7 and depth < 12:
                tp = self.p(a); n = self.u32((a[0], a[1] + 4)); q = self.p((a[0], a[1] + 8)); v = []
                if tp and q and n:
                    es = sum(self.size(c) for c in self.members(tp))
                    v = [self.read(tp, (q[0], q[1] + i * es), depth + 1) for i in range(n)]
            obj[m["name"]] = v
            off += self.size(m)
        return obj

    def meshes(self):
        root = self.read(self.type_root, self.root)
        out = []
        for mesh in root.get("Meshes") or []:
            if not mesh or not mesh.get("PrimaryVertexData"): continue
            verts = (mesh.get("PrimaryVertexData") or {}).get("Vertices") or []
            topo = mesh.get("PrimaryTopology") or {}
            idx = [d["Int32"] for d in topo.get("Indices") or []] or [d["UInt16"] for d in topo.get("Indices16") or []]
            pos = [v.get("Position") for v in verts]
            uvkey = next((k for k in (verts[0].keys() if verts else []) if k.startswith("TextureCoordinates")), None)
            uv = [v.get(uvkey) for v in verts] if uvkey else []
            mats = []
            for b in mesh.get("MaterialBindings") or []:
                mats.append(_dds_names((b or {}).get("Material")))
            uvoff = None
            if verts and uvkey:
                uvoff = 0
                for mm in self.members(verts[0]["_type"]):
                    if mm["name"] == uvkey: break
                    uvoff += self.size(mm)
            out.append(dict(name=mesh.get("Name"), pos=pos, uv=uv, tris=[idx[i:i + 3] for i in range(0, len(idx) - 2, 3)],
                            textures=sorted({n for m in mats for n in m}),
                            uv_at=[(v["_at"][0], v["_at"][1] + uvoff) for v in verts] if uvoff is not None else []))
        return out

def _dds_names(o, d=0):
    out = set()
    if d > 10 or o is None: return out
    if isinstance(o, str):
        if o.lower().endswith(".dds"): out.add(o.replace("\\", "/").split("/")[-1].lower())
    elif isinstance(o, dict):
        for k, v in o.items():
            if not k.startswith("_"): out |= _dds_names(v, d + 1)
    elif isinstance(o, list):
        for v in o: out |= _dds_names(v, d + 1)
    return out

def remap_uvs(path, fn):
    """Reescribe 'path' cambiando coordenadas de textura: fn(malla, indice, posicion, uv) -> nuevo uv o None (sin cambio).
    Devuelve cuantos vertices cambio. Solo valido para .gr2 de 32 bits; reescribe las secciones sin comprimir."""
    g = Granny(path); n = 0
    data = [bytearray(s["data"]) for s in g.secs]
    for m in g.meshes():
        for i, (p, uv, at) in enumerate(zip(m["pos"], m["uv"], m["uv_at"])):
            new = fn(m, i, p, uv)
            if new is None: continue
            struct.pack_into("<2f", data[at[0]], at[1], *new); n += 1
    raw = open(path, "rb").read()
    for s, d in zip(g.secs, data): s["data"] = d
    g2.write_gr2(raw, g.secs, path)
    return n

def annotate(gr2_path, tex_path, out_path):
    from PIL import Image, ImageDraw
    tex = Image.open(tex_path).convert("RGB"); W, H = tex.size
    over = Image.new("RGBA", tex.size, (0, 0, 0, 0)); d = ImageDraw.Draw(over)
    ms = Granny(gr2_path).meshes()
    allp = [p for m in ms for p in m["pos"] if p]
    ext = [max(p[i] for p in allp) - min(p[i] for p in allp) for i in range(3)]
    up = 2 if ext[2] < ext[1] else 1                       # eje vertical (Civ V: Z arriba)
    longi = max((i for i in range(3) if i != up), key=lambda i: ext[i])
    side = next(i for i in range(3) if i not in (up, longi))
    center = [(max(p[i] for p in allp) + min(p[i] for p in allp)) / 2 for i in range(3)]
    stats = []
    for m in ms:
        for t in m["tris"]:
            if max(t) >= len(m["pos"]) or not m["uv"]: continue
            P = [m["pos"][i] for i in t]; U = [m["uv"][i] for i in t]
            e1 = [P[1][i] - P[0][i] for i in range(3)]; e2 = [P[2][i] - P[0][i] for i in range(3)]
            n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]]
            if all(abs(x) < 1e-9 for x in n): continue
            c = [sum(p[i] for p in P) / 3 for i in range(3)]
            outward = 1 if c[side] >= center[side] else -1
            # cara vista desde fuera del barco por el lado 'outward' (o desde arriba si es horizontal)
            horiz = abs(n[up]) > max(abs(n[side]), abs(n[longi]))
            if horiz: col = (60, 110, 255, 110) if n[up] > 0 else (120, 120, 120, 90)
            else: col = (230, 50, 50, 110) if outward > 0 else (40, 200, 70, 110)
            px = [(u[0] * W, u[1] * H) for u in U]
            d.polygon(px, fill=col, outline=(255, 255, 255, 60))
            if not horiz and abs(n[side]) > 1e-9:
                # orientacion de la textura respecto al mundo: gradiente de (u,v) a lo largo del barco y hacia arriba
                du = [U[1][0] - U[0][0], U[2][0] - U[0][0]]; dv = [U[1][1] - U[0][1], U[2][1] - U[0][1]]
                a = [e1[longi], e2[longi]]; b = [e1[up], e2[up]]
                det = a[0] * b[1] - a[1] * b[0]
                if abs(det) < 1e-9: continue
                # d(uv)/d(longi) y d(uv)/d(up)
                ul = (du[0] * b[1] - du[1] * b[0]) / det; vl = (dv[0] * b[1] - dv[1] * b[0]) / det
                uu = (a[0] * du[1] - a[1] * du[0]) / det; vu = (a[0] * dv[1] - a[1] * dv[0]) / det
                # visto desde fuera, la proa (+longi) queda a la derecha si el lado es 'outward' * signo
                right_is_bow = (outward > 0) == (n[side] * outward > 0)
                stats.append(dict(cx=sum(q[0] for q in px) / 3, cy=sum(q[1] for q in px) / 3, bow=(ul * W, vl * H), upw=(uu * W, vu * H),
                                  side=outward, area=abs((px[1][0] - px[0][0]) * (px[2][1] - px[0][1]) - (px[2][0] - px[0][0]) * (px[1][1] - px[0][1]))))
    img = Image.alpha_composite(tex.convert("RGBA"), over); d = ImageDraw.Draw(img)
    big = sorted(stats, key=lambda s: -s["area"])[:60]
    for s in big:
        for vec, col in ((s["bow"], (255, 230, 0, 255)), (s["upw"], (0, 230, 255, 255))):
            L = (vec[0] ** 2 + vec[1] ** 2) ** 0.5
            if L == 0: continue
            k = 14 / L * (W / 512)
            d.line((s["cx"], s["cy"], s["cx"] + vec[0] * k, s["cy"] + vec[1] * k), fill=col, width=2)
        # espejo: con 'arriba' hacia arriba en la imagen y la proa a la derecha deberia ser upw.y<0 y bow.x>0 vista desde estribor
        bx, by = s["bow"]; ux, uy = s["upw"]
        cross = bx * uy - by * ux                           # >0 o <0 segun la textura este o no reflejada
        s["mirror"] = cross
    img.save(out_path)
    return ms, stats, (up, longi, side)

if __name__ == "__main__":
    ms, stats, axes = annotate(*sys.argv[1:4])
    print("ejes (arriba, longitudinal, lateral):", axes, "mallas:", [(m["name"], len(m["pos"]), len(m["tris"])) for m in ms])

# ----------------------------------------------------------------------------- orientacion de textos
_MESHES = {}

def text_frame(gr2_path, size, point, up=None, want=None, meshes=None):
    """Para un punto (x, y) de la textura (en pixeles, textura de tamano 'size'), devuelve como debe
    colocarse un texto para leerse bien desde fuera del modelo (sistema de coordenadas a derechas):
    (R, U, info): R = direccion de lectura y U = 'arriba' del texto, ambas en pixeles de textura."""
    W, H = size; x, y = point
    ms = meshes or _MESHES.setdefault(gr2_path, Granny(gr2_path).meshes())
    allp = [p for m in ms for p in m["pos"] if p]
    ext = [max(p[i] for p in allp) - min(p[i] for p in allp) for i in range(3)]
    center = [(max(p[i] for p in allp) + min(p[i] for p in allp)) / 2 for i in range(3)]
    if up is None: up = 2 if ext[2] < ext[1] else 1
    best = None
    for m in ms:
        if not m["uv"]: continue
        for t in m["tris"]:
            if max(t) >= len(m["pos"]): continue
            U = [(m["uv"][i][0] * W, m["uv"][i][1] * H) for i in t]
            (x0, y0), (x1, y1), (x2, y2) = U
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-12: continue
            a = ((y1 - y2) * (x - x2) + (x2 - x1) * (y - y2)) / den
            b = ((y2 - y0) * (x - x2) + (x0 - x2) * (y - y2)) / den
            c = 1 - a - b
            if min(a, b, c) < -1e-6: continue
            P = [m["pos"][i] for i in t]
            e1 = [P[1][k] - P[0][k] for k in range(3)]; e2 = [P[2][k] - P[0][k] for k in range(3)]
            n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]]
            cen = [sum(p[k] for p in P) / 3 for k in range(3)]
            # normal exterior: la que se aleja del eje central del modelo
            away = [cen[k] - center[k] if k != up else 0 for k in range(3)]
            if sum(n[k] * away[k] for k in range(3)) < 0: n = [-v for v in n]
            nl = sum(v * v for v in n) ** 0.5; n = [v / nl for v in n]
            if want and not want(n, cen): continue
            upv = [1.0 if k == up else 0.0 for k in range(3)]
            r = [upv[1] * n[2] - upv[2] * n[1], upv[2] * n[0] - upv[0] * n[2], upv[0] * n[1] - upv[1] * n[0]]   # up x n
            # jacobiano: d(uv)/d(mundo) restringido al plano del triangulo
            du1, dv1 = x1 - x0, y1 - y0; du2, dv2 = x2 - x0, y2 - y0
            g11 = sum(e1[k] * e1[k] for k in range(3)); g12 = sum(e1[k] * e2[k] for k in range(3)); g22 = sum(e2[k] * e2[k] for k in range(3))
            det = g11 * g22 - g12 * g12
            def tex_dir(w):
                p1 = sum(w[k] * e1[k] for k in range(3)); p2 = sum(w[k] * e2[k] for k in range(3))
                s1 = (g22 * p1 - g12 * p2) / det; s2 = (g11 * p2 - g12 * p1) / det
                return (s1 * du1 + s2 * du2, s1 * dv1 + s2 * dv2)
            R = tex_dir(r)
            # 'arriba' del texto: componente vertical proyectada en la cara
            Uw = [upv[k] - n[k] * n[up] for k in range(3)]
            Ut = tex_dir(Uw)
            area = abs(den)
            if best is None or area > best[2]: best = (R, Ut, area, dict(normal=n, mesh=m["name"]))
    return best

if __name__ == "__main__" and len(sys.argv) > 4 and sys.argv[1] == "--frame":
    pass

# ----------------------------------------------------------------------------- vista previa
BG = (176, 188, 198)             # fondo claro de las vistas previas

def render(gr2_path, tex, view=(1, 0, 0), up=None, size=700, meshes=None, only=None, uvbuf=False, bg=BG, ss=3):
    """Dibuja el modelo con su textura (PIL.Image) en proyeccion ortografica, mirando desde la direccion 'view'
    (vector desde el modelo hacia la camara). 'only': filtro de mallas por nombre. Devuelve una imagen RGB.
    'ss': sobremuestreo (se dibuja a 'ss' veces el tamaño y se reduce, sin dientes de sierra en las lineas finas)."""
    import numpy as np
    from PIL import Image
    if ss > 1 and not uvbuf:
        big = render(gr2_path, tex, view, up, size * ss, meshes, only, False, bg, 1)
        return big.resize((max(1, big.width // ss), max(1, big.height // ss)), Image.LANCZOS)
    ms = meshes or Granny(gr2_path).meshes()
    ms = [m for m in ms if m["uv"] and (only is None or only(m))]
    P = np.array([p for m in ms for p in m["pos"]], float); P = P[np.isfinite(P).all(1)]
    ext = P.max(0) - P.min(0)
    if up is None: up = 2 if ext[2] < ext[1] else 1
    U = np.eye(3)[up]; V = np.array(view, float); V /= np.linalg.norm(V)
    R = np.cross(U, V); R /= np.linalg.norm(R); U = np.cross(V, R)
    pr = P @ np.stack([R, U]).T
    lo, hi = np.nanmin(pr, 0), np.nanmax(pr, 0); sc = (size - 20) / max(hi - lo)
    Wd, Ht = int((hi - lo)[0] * sc) + 20, int((hi - lo)[1] * sc) + 20
    img = np.empty((Ht, Wd, 3), np.uint8); img[:] = bg; zb = np.full((Ht, Wd), -1e30); ub = np.full((Ht, Wd, 2), np.nan)
    T = np.asarray(tex.convert("RGB")); th, tw = T.shape[:2]
    light = np.array([0.4, 0.8, 0.45]) @ np.stack([R, U, V]); light /= np.linalg.norm(light)
    for m in ms:
        pos = np.array(m["pos"], float); uv = np.array(m["uv"], float)
        sx = (pos @ R - lo[0]) * sc + 10; sy = Ht - ((pos @ U - lo[1]) * sc + 10); dz = pos @ V
        for t in m["tris"]:
            if max(t) >= len(pos): continue
            a, b, c = t
            x0, y0, x1, y1, x2, y2 = sx[a], sy[a], sx[b], sy[b], sx[c], sy[c]
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-9: continue
            n = np.cross(pos[b] - pos[a], pos[c] - pos[a]); nl = np.linalg.norm(n)
            if nl == 0: continue
            shade = 0.45 + 0.55 * abs(n @ light) / nl
            xa, xb = int(max(0, min(x0, x1, x2))), int(min(Wd - 1, max(x0, x1, x2)) + 1)
            ya, yb = int(max(0, min(y0, y1, y2))), int(min(Ht - 1, max(y0, y1, y2)) + 1)
            if xa >= xb or ya >= yb: continue
            gx, gy = np.meshgrid(np.arange(xa, xb) + 0.5, np.arange(ya, yb) + 0.5)
            l0 = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) / den
            l1 = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) / den
            l2 = 1 - l0 - l1
            ins = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
            if not ins.any(): continue
            z = l0 * dz[a] + l1 * dz[b] + l2 * dz[c]
            sub = zb[ya:yb, xa:xb]; ok = ins & (z > sub)
            if not ok.any(): continue
            u = l0 * uv[a, 0] + l1 * uv[b, 0] + l2 * uv[c, 0]; v = l0 * uv[a, 1] + l1 * uv[b, 1] + l2 * uv[c, 1]
            px = np.clip((u % 1) * tw, 0, tw - 1).astype(int); py = np.clip((v % 1) * th, 0, th - 1).astype(int)
            col = (T[py, px] * shade).astype(np.uint8)
            img[ya:yb, xa:xb][ok] = col[ok]; sub[ok] = z[ok]
            ubs = ub[ya:yb, xa:xb]; ubs[ok] = np.stack([u % 1, v % 1], -1)[ok]
    if uvbuf == "full":
        return Image.fromarray(img), ub, zb
    return (Image.fromarray(img), ub) if uvbuf else Image.fromarray(img)
