#!/usr/bin/env python3
"""Generador parametrico de buques para Civilization V.

Construye la malla de un buque (casco, superestructura, mastil, armas...) a partir de una descripcion en Python,
le asigna coordenadas de textura automaticas (cada cara en su sitio de un atlas, sin solapes y sin espejos, de modo
que los textos se leen bien desde fuera), pinta la textura y la mete en un .gr2 plantilla con tools/gr2_build.py
(conservando esqueleto y animaciones).

Convenciones (las de las fragatas de Civ V): eje Z arriba, proa hacia -Y, flotacion en z = 0.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# ----------------------------------------------------------------------------- utilidades vectoriales
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a):
    l = math.sqrt(dot(a, a)) or 1.0; return (a[0] / l, a[1] / l, a[2] / l)

FONT = "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"

# ----------------------------------------------------------------------------- malla
class Ship:
    def __init__(self):
        self.faces = []          # dict(pts, kind, chart, bone)
        self.ncyl = 0            # contador de cilindros: nombre estable de sus trozos de textura

    def face(self, pts, kind, inside=None, chart=None, bone=0):
        """Poligono convexo plano. 'inside': punto interior de la pieza para orientar la normal hacia fuera."""
        n = norm(cross(sub(pts[1], pts[0]), sub(pts[2], pts[0])))
        if inside is not None:
            c = mul(tuple(map(sum, zip(*pts))), 1 / len(pts))
            if dot(n, sub(c, inside)) < 0: pts = pts[::-1]; n = mul(n, -1)
        self.faces.append(dict(pts=list(pts), n=n, kind=kind, chart=chart, bone=bone))

    def prism(self, x0, x1, y0, y1, z0, z1, kind, inset=0.0, inset_y=0.0, bone=0, top=True, bottom=False, faces_kind=None):
        """Bloque con los costados inclinados (sigilo): la tapa superior se estrecha 'inset' (fraccion) en X e 'inset_y' en Y."""
        dx = (x1 - x0) * inset / 2; dy = (y1 - y0) * inset_y / 2
        b = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
        t = [(x0 + dx, y0 + dy, z1), (x1 - dx, y0 + dy, z1), (x1 - dx, y1 - dy, z1), (x0 + dx, y1 - dy, z1)]
        c = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
        names = faces_kind or {}
        for i in range(4):
            j = (i + 1) % 4
            side = ("front", "right", "back", "left")[i]
            self.face([b[i], b[j], t[j], t[i]], names.get(side, kind), c, bone=bone)
        if top: self.face(t, names.get("top", kind + "_top"), c, bone=bone)
        if bottom: self.face(b, kind, c, bone=bone)

    def lathe(self, profile, axis_z, kind, seg=16, bone=0, bone_name=None, prefix="sub", flat_top=None):
        """Cuerpo de revolucion alrededor del eje Y (a la altura axis_z): profile = [(y, radio), ...] de proa a popa.
        Las caras se agrupan en cuatro zonas de textura segun hacia donde miran (arriba, abajo, cada banda)."""
        def ring(y, r):
            pts = []
            for k in range(seg):
                a = 2 * math.pi * k / seg; x, z = r * math.cos(a), r * math.sin(a)
                if flat_top is not None and z > flat_top * r:          # lomo plano (cubierta del casco)
                    z = flat_top * r + (z - flat_top * r) * 0.4     # lomo aplanado pero con una ligera curva
                pts.append((x, y, axis_z + z))
            return pts
        rings = [ring(y, r) for y, r in profile]
        for i in range(len(profile) - 1):
            ins = (0, (profile[i][0] + profile[i + 1][0]) / 2, axis_z)
            for k in range(seg):
                j = (k + 1) % seg
                a, b, c, d = rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]
                if profile[i][1] < 1e-6: P = [a, c, d]
                elif profile[i + 1][1] < 1e-6: P = [a, b, c]
                else: P = [a, b, c, d]
                ang = 2 * math.pi * (k + 0.5) / seg; nz, nx = math.sin(ang), math.cos(ang)
                key = prefix + ("_top" if nz > 0.72 else "_bot" if nz < -0.72 else "_xp" if nx > 0 else "_xn")
                self.face(P, kind, ins, chart=key, bone=bone)
                if bone_name: self.faces[-1]["bone_name"] = bone_name

    def poly_prism(self, foot, z0, z1, kind, shrink=0.0, edge_kinds=None, top_kind=None, bone=0):
        """Bloque de planta poligonal (lista de (x, y) en orden) con los costados inclinados: la tapa se encoge
        'shrink' (fraccion) hacia el centro. edge_kinds: {indice de arista: tipo} para caras especiales."""
        cx = sum(p[0] for p in foot) / len(foot); cy = sum(p[1] for p in foot) / len(foot)
        b = [(x, y, z0) for x, y in foot]
        t = [(cx + (x - cx) * (1 - shrink), cy + (y - cy) * (1 - shrink * 0.3), z1) for x, y in foot]
        c = (cx, cy, (z0 + z1) / 2); ek = edge_kinds or {}
        for i in range(len(foot)):
            j = (i + 1) % len(foot)
            self.face([b[i], b[j], t[j], t[i]], ek.get(i, kind), c, bone=bone)
        self.face(t, top_kind or kind + "_top", c, bone=bone)

    def obox(self, center, half, kind, yaw=0.0, pitch=0.0, bone=0, inset=0.0):
        """Caja orientada: 'half' = semiejes (x, y, z); giro 'yaw' (grados, sobre Z) y 'pitch' (sobre X, eleva la proa
        de la caja). 'inset' estrecha la tapa superior."""
        cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        def tr(p):
            x, y, z = p
            y, z = y * cp - z * sp, y * sp + z * cp
            x, y = x * cy - y * sy, x * sy + y * cy
            return (center[0] + x, center[1] + y, center[2] + z)
        hx, hy, hz = half; k = 1 - inset
        b = [tr(p) for p in ((-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz))]
        t = [tr(p) for p in ((-hx * k, -hy * k, hz), (hx * k, -hy * k, hz), (hx * k, hy * k, hz), (-hx * k, hy * k, hz))]
        for i in range(4):
            j = (i + 1) % 4
            self.face([b[i], b[j], t[j], t[i]], kind, center, bone=bone)
        self.face(t, kind + "_top", center, bone=bone); self.face(b, kind, center, bone=bone)

    def wall(self, p0, p1, h, thick, kind, bone=0):
        """Mamparo delgado entre p0 y p1 (a ras de su z), de altura h."""
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy)
        c = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, p0[2] + h / 2)
        self.obox(c, (thick / 2, L / 2, h / 2), kind, yaw=math.degrees(math.atan2(-dx, dy)), bone=bone)

    def dome(self, c, r, kind, seg=8, rings=3, bone=0):
        """Cupula (media esfera) apoyada en c."""
        pts = [[(c[0] + r * math.cos(math.pi / 2 * i / rings) * math.cos(2 * math.pi * k / seg),
                 c[1] + r * math.cos(math.pi / 2 * i / rings) * math.sin(2 * math.pi * k / seg),
                 c[2] + r * math.sin(math.pi / 2 * i / rings)) for k in range(seg)] for i in range(rings)]
        top = (c[0], c[1], c[2] + r); inside = (c[0], c[1], c[2] + r * 0.3)
        for i in range(rings - 1):
            for k in range(seg):
                j = (k + 1) % seg
                self.face([pts[i][k], pts[i][j], pts[i + 1][j], pts[i + 1][k]], kind, inside, bone=bone)
        for k in range(seg):
            self.face([pts[-1][k], pts[-1][(k + 1) % seg], top], kind, inside, bone=bone)

    def boat(self, c, L, B, H, kind="boat", bone=0):
        """Bote semirrigido: casco en punta a proa (-Y)."""
        x, y, z = c
        bot = [(x - B * 0.35, y + L / 2, z), (x + B * 0.35, y + L / 2, z), (x + B * 0.3, y - L * 0.25, z), (x, y - L / 2, z + H * 0.3), (x - B * 0.3, y - L * 0.25, z)]
        top = [(x - B / 2, y + L / 2, z + H), (x + B / 2, y + L / 2, z + H), (x + B / 2, y - L * 0.25, z + H), (x, y - L / 2, z + H), (x - B / 2, y - L * 0.25, z + H)]
        ins = (x, y, z + H / 2)
        for i in range(5):
            j = (i + 1) % 5
            self.face([bot[i], bot[j], top[j], top[i]], kind, ins, bone=bone)
        self.face(top, kind + "_top", ins, bone=bone)

    def cylinder(self, p0, p1, r, kind, seg=8, bone=0):
        ax = norm(sub(p1, p0)); a = norm(cross(ax, (0, 0, 1) if abs(ax[2]) < 0.9 else (1, 0, 0))); b = cross(ax, a)
        ring = lambda p: [add(p, add(mul(a, r * math.cos(2 * math.pi * k / seg)), mul(b, r * math.sin(2 * math.pi * k / seg)))) for k in range(seg)]
        r0, r1 = ring(p0), ring(p1); c = mul(add(p0, p1), 0.5)
        self.ncyl += 1
        for k in range(seg):
            j = (k + 1) % seg
            self.face([r0[k], r0[j], r1[j], r1[k]], kind, c, chart=f"cyl{self.ncyl}_{k}", bone=bone)
        self.face(r1, kind, c, bone=bone)

    # ---------------------------------------------------------------- casco
    def hull(self, y_bow, y_stern, half_beam, deck, draft, bow_len, stem_rake=0.06, flare=0.06, stations=30, transom=0.88, bow_fine=0.8):
        """Casco por secciones. deck(y) -> altura de cubierta; proa en y_bow (menor), espejo de popa en y_stern.
        La roda es una recta inclinada (proa lanzada): a la altura de la cubierta esta en y_bow y en la quilla
        'stem_rake' * eslora mas a popa. Cada nivel de altura recorre la eslora desde su punto de la roda."""
        L = y_stern - y_bow
        zs = lambda y: [-draft, -draft * 0.55, 0.0, deck(y) * 0.5, deck(y)]
        def stem(fz):                       # fz: 0 = quilla, 1 = cubierta
            return y_bow + stem_rake * L * (1 - fz)
        def section(fz, z):                 # forma de la seccion (fraccion de la semimanga)
            if z < 0: return 0.05 + 0.95 * math.sin(max(0.0, (z + draft) / draft) * math.pi / 2) ** 0.55
            return 1.0 + flare * fz
        ts = [(k / stations) ** 1.6 for k in range(stations + 1)]      # estaciones mas densas a proa
        grid = []
        for t in ts:
            row = []
            for j in range(5):
                fz = j / 4
                y0 = stem(fz); y = y0 + t * (y_stern - y0)
                z = zs(y)[j]
                tb = (y - y0) / bow_len
                fb = 1.0 if tb >= 1 else math.sin(tb * math.pi / 2) ** bow_fine
                fs = 1 - (1 - transom) * max(0.0, (y - (y_stern - 0.25 * L)) / (0.25 * L))
                row.append((half_beam * fb * fs * section(fz, z), y, z))
            grid.append(row)
        for s in (1, -1):
            kind = "hull_s" if s > 0 else "hull_p"
            for i in range(len(grid) - 1):
                for j in range(4):
                    a, b, c, d = grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]
                    P = [(s * p[0], p[1], p[2]) for p in (a, b, c, d)]
                    self.face(P, kind, (0, (a[1] + c[1]) / 2, (a[2] + b[2]) / 2), chart=kind)
        for i in range(len(grid) - 1):                                  # cubierta
            a, b = grid[i][-1], grid[i + 1][-1]
            P = [(a[0], a[1], a[2]), (b[0], b[1], b[2]), (-b[0], b[1], b[2]), (-a[0], a[1], a[2])]
            if a[0] < 1e-6: P = [P[0], P[1], P[2]]
            self.face(P, "deck", (0, (a[1] + b[1]) / 2, -100), chart="deck")
        last = grid[-1]                                                  # espejo de popa
        cz = sum(p[2] for p in last) / len(last)
        for k in range(4):
            a, b = last[k], last[k + 1]
            self.face([(a[0], a[1], a[2]), (b[0], b[1], b[2]), (-b[0], b[1], b[2]), (-a[0], a[1], a[2])], "transom", (0, y_stern - 10, cz), chart="transom")

# ----------------------------------------------------------------------------- coordenadas de textura y atlas
def _basis(n, kind):
    """Ejes (R, U) de la cara vista desde fuera: R hacia la derecha, U hacia arriba. Las caras horizontales usan
    la eslora como 'arriba' (proa arriba en la textura)."""
    if abs(n[2]) > 0.8:
        U = (0, -1, 0) if n[2] > 0 else (0, 1, 0)
        R = cross(U, n)
    else:
        R = norm(cross((0, 0, 1), n)); U = norm(cross(n, R))
    return R, U

MUESTRA = 24                    # lado, en pixeles, de la muestra de color que comparten las caras lisas
def unwrap(ship, density, size=1024, pad=3):
    """Agrupa las caras por 'chart' (o una por cara), proyecta cada grupo en su plano y empaqueta en el atlas."""
    groups = {}
    for k, f in enumerate(ship.faces):
        groups.setdefault(("liso", f["kind"]) if f.get("liso") else f["chart"] or ("f", k), []).append(f)      # liso: cara de un solo color, sin sitio propio en el atlas
    charts = []
    for key, fs in groups.items():
        n = norm(tuple(map(sum, zip(*[f["n"] for f in fs]))))
        if key in ("hull_s", "hull_p"): n = (1, 0, 0) if key == "hull_s" else (-1, 0, 0)
        R, U = fs[0].get("axes") or _basis(n, fs[0]["kind"])   # axes: ejes propios (palas de rotor en diagonal, para no malgastar atlas)
        pts = [(dot(p, R), dot(p, U)) for f in fs for p in f["pts"]]
        x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts); y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
        if fs[0].get("liso"): charts.append(dict(key=key, faces=fs, R=R, U=U, x0=x0, y1=y1, k=1.0, w=MUESTRA, h=MUESTRA, liso=True)); continue
        k = fs[0].get("esc", 1.0)                              # esc: escala propia en el atlas (piezas lisas, que no necesitan resolucion)
        charts.append(dict(key=key, faces=fs, R=R, U=U, x0=x0, y1=y1, k=k, w=(x1 - x0) * density * k, h=(y1 - y0) * density * k))
    # empaquetado por estantes, de mas alto a mas bajo
    charts.sort(key=lambda c: -c["h"])
    x = y = 0; shelf = 0
    for c in charts:
        w, h = math.ceil(c["w"]) + 2 * pad, math.ceil(c["h"]) + 2 * pad
        if x + w > size: x = 0; y += shelf; shelf = 0
        c["px"], c["py"] = x + pad, y + pad; x += w; shelf = max(shelf, h)
    if y + shelf > size: return None
    return charts

def build_uv(ship, size=1024):
    lo, hi = 0.1, 20.0
    for _ in range(30):                     # mayor densidad que quepa
        mid = (lo + hi) / 2
        if unwrap(ship, mid, size): lo = mid
        else: hi = mid
    charts = unwrap(ship, lo, size)
    verts, tris = [], []
    for c in charts:
        for f in c["faces"]:
            f["chart_obj"] = c
            base = len(verts)
            for p in f["pts"]:
                px = c["px"] + (dot(p, c["R"]) - c["x0"]) * lo * c["k"]
                py = c["py"] + (c["y1"] - dot(p, c["U"])) * lo * c["k"]
                if c.get("liso"): px, py = c["px"] + MUESTRA / 2, c["py"] + MUESTRA / 2
                verts.append(dict(pos=p, normal=f["n"], uv=(px / size, py / size), bone=f["bone"], bone_name=f.get("bone_name")))
            for k in range(1, len(f["pts"]) - 1):
                tris.append((base, base + k, base + k + 1))
    return verts, tris, charts, lo

def suelda(verts, tris):
    """Une los vertices repetidos (mismo punto, normal, textura y hueso). El juego no admite mas de 65.535 por malla."""
    G, out, idx = {}, [], []
    for v in verts:
        k = (tuple(round(c, 2) for c in v["pos"]), tuple(round(c, 2) for c in v["normal"]), tuple(round(c, 5) for c in v["uv"]), v.get("bone"), v.get("bone_name"))
        if k not in G: G[k] = len(out); out.append(v)
        idx.append(G[k])
    T = [tuple(idx[i] for i in t) for t in tris]
    return out, [t for t in T if len(set(t)) == 3]

# ----------------------------------------------------------------------------- pintura
NAVY = (138, 141, 138)          # gris de la Armada (casco y superestructura)
DECK = (86, 89, 90)

def paint(ship, charts, density, size, extra=None, seed=7, colours=None, plain=None, grime=1.0, bleed=8):
    """Pinta el atlas: color base por tipo de cara y despues, cara a cara, detalle procedimental en coordenadas del
    mundo (juntas de paneles, oclusion en la base, borde superior iluminado, regueros de suciedad, antideslizante)."""
    import numpy as np
    rnd = random.Random(seed)
    base_cols = {"deck": DECK, "funnel_top": (35, 35, 37), "vls_top": (74, 76, 78), "mast_top": (64, 66, 68),
                 "boat": (60, 62, 64), "boat_top": (40, 40, 42), "raft": (168, 170, 166), "raft_top": (168, 170, 166),
                 "dark": (48, 50, 52), "dark_top": (48, 50, 52), "barrel": (24, 24, 26), "radome": (210, 212, 210), "antenna": (60, 60, 62)}
    base_cols.update(colours or {})
    img = Image.new("RGB", (size, size), NAVY); A = np.asarray(img).astype(np.float32).copy()
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) + 0.5
    MALL = np.zeros((size, size), bool)                       # pixeles cubiertos por alguna cara (para el sangrado)
    for c in charts:
        if c.get("liso"): A[c["py"]:c["py"] + MUESTRA, c["px"]:c["px"] + MUESTRA] = base_cols.get(c["faces"][0]["kind"], NAVY); MALL[c["py"]:c["py"] + MUESTRA, c["px"]:c["px"] + MUESTRA] = True; continue
        # sombreado de los costados calculado sobre toda la pieza (p. ej. el casco entero), no cara a cara: si no,
        # cada tira de caras se oscurece por abajo y se ilumina por arriba y el casco parece hecho de lamas
        cu0 = min(dot(p, c["U"]) for f in c["faces"] for p in f["pts"]); cu1 = max(dot(p, c["U"]) for f in c["faces"] for p in f["pts"])
        srnd_c = np.random.default_rng(rnd.randrange(1 << 30))
        streak_cols = srnd_c.random(int(max(2, c["w"] / 2.5)) + 2)
        for f in c["faces"]:
            k = f["kind"]
            col = base_cols.get(k)
            if col is None: col = (112, 115, 114) if k.endswith("_top") else NAVY
            poly = [(c["px"] + (dot(p, c["R"]) - c["x0"]) * density * c["k"], c["py"] + (c["y1"] - dot(p, c["U"])) * density * c["k"]) for p in f["pts"]]
            xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
            x0, x1 = max(0, int(min(xs)) - 1), min(size, int(max(xs)) + 2); y0, y1 = max(0, int(min(ys)) - 1), min(size, int(max(ys)) + 2)
            if x1 <= x0 or y1 <= y0: continue
            m = Image.new("L", (x1 - x0, y1 - y0), 0)
            ImageDraw.Draw(m).polygon([(px - x0, py - y0) for px, py in poly], fill=255)
            M = np.asarray(m) > 0
            if not M.any(): continue
            MALL[y0:y1, x0:x1] |= M
            gx, gy = xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]
            # coordenadas del mundo en el plano de la cara (unidades del modelo)
            r = (gx - c["px"]) / (density * c["k"]) + c["x0"]; u = c["y1"] - (gy - c["py"]) / (density * c["k"])
            vert = abs(f["n"][2]) < 0.6
            if plain and k in plain:                          # acabado sencillo (sin chapas ni suciedad marcadas)
                val = np.ones(gx.shape, np.float32) * (1.0 + f["n"][0] * 0.025 + f["n"][1] * 0.02)
                if vert:
                    fu0, fu1 = cu0, cu1
                    rel = (u - fu0) / max(1e-3, fu1 - fu0)
                    val *= 0.80 + 0.20 * np.clip(rel * 2.5, 0, 1)
                    val *= np.where(fu1 - u < 0.7, 1.10, 1.0)
                    val *= np.where((np.abs(((r + 3) % 23.0) - 0) < 0.2), 0.95, 1.0)
                    val *= np.where((np.abs((u % 9.0)) < 0.15) & (rel > 0.05), 0.965, 1.0)
                col = np.array(col, np.float32); reg = A[y0:y1, x0:x1]
                reg[M] = np.clip(col[None, :] * val[M][:, None], 0, 255)
                continue
            # luz pintada: segun hacia donde mira la cara (luz alta, de proa y de babor)
            L = norm((-0.35, -0.45, 0.82)); ndl = dot(f["n"], L)
            val = np.ones(gx.shape, np.float32) * float(min(1.15, max(0.70, 0.80 + 0.28 * ndl)))
            matte = k in ("antenna", "radome", "flag", "prop")
            if not matte:
                # retícula de chapas con tonos ligeramente distintos
                ci, cj = np.floor(r / 11.0), np.floor(u / 7.0)
                hsh = np.modf(np.abs(np.sin(ci * 12.9898 + cj * 78.233 + len(c["faces"])) * 43758.5453))[0]
                val *= 0.95 + 0.10 * hsh
            if vert and not matte:
                fu0, fu1 = cu0, cu1
                h = max(1e-3, fu1 - fu0); rel = (u - fu0) / h
                val *= 1 - 0.34 * grime * (1 - np.clip(rel * 2.2, 0, 1))         # oclusion en la base
                val *= np.where(fu1 - u < 0.8, 1.15, 1.0)                         # borde superior iluminado
                val *= np.where(np.abs(r % 11.0) < 0.22, 0.84, 1.0)               # juntas verticales
                val *= np.where((np.abs(u % 7.0) < 0.2) & (rel > 0.04), 0.88, 1.0)  # juntas horizontales
                # regueros de suciedad que bajan desde arriba
                idx = np.clip(((gx - c["px"]) / 2.5).astype(int), 0, len(streak_cols) - 1)
                streak = np.where(streak_cols[idx] > 0.78, 1.0, 0.0) * np.clip(rel, 0, 1) ** 1.5
                val *= 1 - 0.13 * grime * streak
                if k.startswith("hull"):                                          # franja sucia sobre la flotacion
                    val *= np.where(u < 10.0, 0.80 + 0.20 * np.clip((u - 2.0) / 8.0, 0, 1), 1.0)
            elif k in ("deck", "fdeck") or k.endswith("_top"):
                srnd = np.random.default_rng(rnd.randrange(1 << 30))
                val *= 0.92 + 0.12 * srnd.random(gx.shape)                       # antideslizante
                val *= np.where((np.abs(u % 14.0) < 0.25) | (np.abs(r % 18.0) < 0.25), 0.88, 1.0)
                blot = np.random.default_rng(rnd.randrange(1 << 30)).random((max(2, int((max(ys) - min(ys)) / 20) + 2), max(2, int((max(xs) - min(xs)) / 20) + 2)))
                bi = np.clip(((gy - min(ys)) / 20).astype(int), 0, blot.shape[0] - 1); bj = np.clip(((gx - min(xs)) / 20).astype(int), 0, blot.shape[1] - 1)
                val *= 0.93 + 0.10 * blot[bi, bj]                                 # manchas de uso
            col = np.array(col, np.float32)
            reg = A[y0:y1, x0:x1]
            reg[M] = np.clip(col[None, :] * val[M][:, None], 0, 255)
    img = Image.fromarray(A.astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    def to_px(c, p):
        return (c["px"] + (dot(p, c["R"]) - c["x0"]) * density * c["k"], c["py"] + (c["y1"] - dot(p, c["U"])) * density * c["k"])
    if extra: extra(img, d, charts, density, to_px)
    if bleed:                                                 # sangrado: el color de cada pieza se extiende mas alla
        arr = np.asarray(img.convert("RGB")).astype(np.float32)   # de su borde para que no se cuele el fondo del atlas
        mask = MALL.copy()
        for _ in range(bleed):
            acc = np.zeros_like(arr); cnt = np.zeros(mask.shape, np.float32)
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                sm = np.roll(mask, (dy, dx), (0, 1)); acc += np.roll(arr, (dy, dx), (0, 1)) * sm[..., None]; cnt += sm
            new = (~mask) & (cnt > 0)
            arr[new] = acc[new] / cnt[new][:, None]; mask |= new
        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    return img

def chart(charts, key):
    return next(c for c in charts if c["key"] == key)
