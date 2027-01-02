"""La Legion (Brigada «Rey Alfonso XIII» II y Comandancias de Ceuta y Melilla), para tools/shipgen.py.

Mismo soldado animado que los Boinas Verdes (boinas.py): esqueleto, pesos y las 31 animaciones no se tocan. Aqui cambia mas ropa que en los otros soldados,
porque el legionario va en camisa: se quitan la mochila y los bolsillos, se cierra la espalda, las mangas quedan remangadas por encima del codo con los brazos al
aire, y se añaden el cuello abierto, el correaje de cuero, las cartucheras, la funda del machete, el chapiri con su borla y el fusil G36E. Todas las piezas que
van pegadas al cuerpo toman los pesos de hueso del punto del cuerpo que tienen debajo, asi que se doblan con el.

Sigue fotos de los desfiles del 12 de octubre de 2022 y 2026 (Javier Perez Montes, Wikimedia Commons), que no se reparten. Las coordenadas son las de boinas.py; el
fusil se dibuja en el mismo perfil (0,586 mm por pixel), con la empuñadura en el mismo sitio.
"""
import collections, functools, math
import numpy as np
from PIL import Image, ImageDraw
import shipgen as sg
import boinas as base
from boinas import CABEZA, CB, borde, mezcla, muestra, oscurece, plancha, pon, raya, ruido, tubo

serie = base.soldado                                              # el soldado del juego, tal cual
PELVIS, CINTURA, MUSLO = "Base HumanPelvis", "Base HumanSpine1", "Base HumanLThigh"
v3 = lambda *a: np.array(a, float)
uni = lambda a: a / (np.linalg.norm(a) + 1e-12)

# ------------------------------------------------------------------------------------------------------------------ herramientas de ropa
class Malla:
    """Triangulos con pesos de hueso, para apoyar encima piezas nuevas."""
    def __init__(s, X, W, suave=None): s.X = np.array(X, float); s.W = W; s.N = suave; s.a, s.e1, s.e2 = s.X[:, 0], s.X[:, 1] - s.X[:, 0], s.X[:, 2] - s.X[:, 0]; s.n = np.cross(s.e1, s.e2); s.n /= np.linalg.norm(s.n, axis=1)[:, None] + 1e-12
    def rayo(s, o, d):
        """Ultimo corte de la malla desde o en la direccion d: distancia, o None."""
        p = np.cross(d, s.e2); det = (s.e1 * p).sum(1); ok = np.abs(det) > 1e-9; det = np.where(ok, det, 1); t = o - s.a; u = (t * p).sum(1) / det; q = np.cross(t, s.e1); v = (q @ d) / det; h = (s.e2 * q).sum(1) / det
        ok &= (u > -1e-4) & (v > -1e-4) & (u + v < 1.0001) & (h > .05); return float(h[ok].max()) if ok.any() else None
    def cerca(s, p):
        """Punto mas cercano: (punto, normal suave, pesos)."""
        d = p - s.a; a, b, c = (s.e1 * s.e1).sum(1), (s.e1 * s.e2).sum(1), (s.e2 * s.e2).sum(1); e, f = (s.e1 * d).sum(1), (s.e2 * d).sum(1); D = a * c - b * b + 1e-12; u, v = (c * e - b * f) / D, (a * f - b * e) / D
        C = [(u, v)]; C += [(np.clip(e / (a + 1e-12), 0, 1), 0 * u), (0 * u, np.clip(f / (c + 1e-12), 0, 1))]; g = np.clip(((d - s.e1) * (s.e2 - s.e1)).sum(1) / (((s.e2 - s.e1) ** 2).sum(1) + 1e-12), 0, 1); C += [(1 - g, g)]; best = None
        for k, (u, v) in enumerate(C):
            q = s.a + s.e1 * u[:, None] + s.e2 * v[:, None]; r = ((q - p) ** 2).sum(1)
            if k == 0: r = np.where((u < 0) | (v < 0) | (u + v > 1), 1e9, r)
            i = int(r.argmin())
            if best is None or r[i] < best[0]: best = r[i], q[i], i, u[i], v[i]
        _, q, i, u, v = best; B = (1 - u - v, u, v); w = collections.Counter()
        for b_, W in zip(B, s.W[i]):
            for h, x in W: w[h] += b_ * x
        n = uni(sum(b_ * m for b_, m in zip(B, s.N[i]))) if s.N is not None else s.n[i]; return q, n, entero(w)
def entero(w):
    """Como mucho cuatro huesos, en enteros que suman 255."""
    L = sorted(w.items(), key=lambda a: -a[1])[:4]; t = sum(x for _, x in L); L = [[h, int(round(x / t * 255))] for h, x in L]; L[0][1] += 255 - sum(x for _, x in L); return tuple((h, x) for h, x in L if x > 0)

class Ropa:
    """Lista de triangulos nuevos del cuerpo, con normal y pesos en cada esquina."""
    def __init__(s): s.P, s.N, s.W, s.T, s.Z = [], [], [], [], []
    def tri(s, p, n, w, z):
        p = [v3(*q) for q in p]; f = np.cross(p[1] - p[0], p[2] - p[0])
        if np.linalg.norm(f) < 1e-7: return
        if f @ sum(v3(*q) for q in n) < 0: p, n, w = p[::-1], list(n)[::-1], list(w)[::-1]
        k = len(s.P); s.P += p; s.N += [uni(v3(*q)) for q in n]; s.W += list(w); s.T.append((k, k + 1, k + 2)); s.Z.append(z)
    def cinta(s, A, B, z, cierra=False):
        """Banda entre dos filas de (punto, normal, pesos)."""
        m = len(A)
        for i in range(m if cierra else m - 1):
            j = (i + 1) % m
            for L in ((A[i], A[j], B[j]), (A[i], B[j], B[i])): s.tri(*zip(*L), z)

# ------------------------------------------------------------------------------------------------------------------ el cuerpo, en camisa
HOM = dict(i=v3(13.6, 2.6, 96.4), d=v3(-15.9, 4.0, 94.2)); COD = dict(i=v3(26.3, -6.3, 86.2), d=v3(-18.9, -2.4, 73.9)); MUN = dict(i=v3(15.9, -12.9, 96.6), d=v3(-18.7, -16.4, 68.3))
Z0, Z1 = 70.2, 74.0                                               # cinturon
EJE = v3(-.6, -1.6, 0)                                            # centro del tronco

def espalda(P, N, W, T, Z, R):
    """Cierra el hueco que tapaba la mochila."""
    q = {}
    for k in np.unique(T[Z == "torso"]): q.setdefault(tuple(np.round(P[k], 2)), (P[k], N[k], W[k]))
    def s(*p): k = min(q, key=lambda a: sum((x - y) ** 2 for x, y in zip(a, p))); return q[k]
    iz = [s(9.87, 10.14, 95.46), s(8.09, 8.39, 85.56), s(7.04, 5.32, 78.56), s(6.01, 5.53, 73.25)]; de = [s(-11.2, 11.06, 94.34), s(-8.72, 9.1, 84.94), s(-7.69, 5.76, 78.16), s(-6.36, 5.9, 72.92)]; ar, ab = s(-.55, 12.13, 95.44), s(-.14, 4.68, 70.61)
    def medio(a, b, t, y): w = collections.Counter(); [w.update({h: x * f}) for L, f in ((a[2], 1 - t), (b[2], t)) for h, x in L]; p = a[0] * (1 - t) + b[0] * t; return v3(p[0], y, p[2]), uni(v3((t - .5) * -.9, 1, -.12)), entero(w)
    C = [[ar]] + [[medio(a, b, t, y + c) for t, c in ((.28, 0), (.5, .35), (.72, 0))] for a, b, y in zip(iz[1:], de[1:], (10.3, 7.7, 6.9))]
    F = [[iz[k]] + C[k] + [de[k]] for k in (1, 2, 3)]
    for L in ((iz[0], iz[1], C[1][0]), (iz[0], C[1][0], ar), (ar, C[1][0], C[1][1]), (ar, C[1][1], C[1][2]), (ar, C[1][2], de[0]), (de[0], C[1][2], de[1])): R.tri(*zip(*L), "torso")
    for a, b in zip(F, F[1:]): R.cinta(a, b, "torso")
    for a, b in zip(F[2], F[2][1:]): R.tri(*zip(a, b, ab), "torso")

def corta_manga(l, R, T, P, N, W, ks):
    """Recorta la manga de serie donde empieza el brazo al aire."""
    e = uni(COD[l] - HOM[l]); t1 = np.linalg.norm(COD[l] - HOM[l]) * .60 - 1.2
    for k in ks:
        if min(sum(x for h, x in W[i] if "Forearm" in h or "Palm" in h) for i in T[k]) > 60: continue      # esto ya es el antebrazo de la manga larga
        L = [(P[i], N[i], dict(W[i]), (P[i] - HOM[l]) @ e - t1) for i in T[k]]; out = []
        for a, b in zip(L, L[1:] + L[:1]):
            if a[3] <= 0: out.append(a)
            if (a[3] <= 0) != (b[3] <= 0): f = a[3] / (a[3] - b[3]); w = collections.Counter(); [w.update({h: x * g}) for q, g in ((a[2], 1 - f), (b[2], f)) for h, x in q.items()]; out.append((a[0] * (1 - f) + b[0] * f, uni(a[1] * (1 - f) + b[1] * f), w, 0))
        for i in range(1, len(out) - 1): q = (out[0], out[i], out[i + 1]); R.tri([x[0] for x in q], [x[1] for x in q], [entero(x[2]) for x in q], "brazo_" + l)
def tapa_mano(l, R, T, P, N, W, ks):
    """Cierra la mano por la muñeca."""
    q = lambda i: tuple(np.round(P[i], 2)); c = collections.Counter(frozenset((q(a), q(b))) for k in ks for a, b in zip(T[k], np.roll(T[k], -1))); f = uni(MUN[l] - COD[l]); w = {q(i): W[i] for k in ks for i in T[k]}; L = [tuple(x) for x, n in c.items() if n == 1 and len(x) == 2]; L = [x for x in L if abs((v3(*x[0]) - MUN[l]) @ f) < 3 and abs((v3(*x[1]) - MUN[l]) @ f) < 3]
    if L: m = np.mean([p for x in L for p in x], 0); [R.tri((x[0], x[1], m - f * .2), [-f] * 3, (w[x[0]], w[x[1]], w[x[0]]), "mano_" + l) for x in L]

def brazo(l, R, manga):
    """Manga remangada: vuelta de tela por encima del codo y brazo al aire hasta la muñeca."""
    H, C, M = HOM[l], COD[l], MUN[l]; L = l.upper().replace("I", "L").replace("D", "R") if l in "id" else l; L = {"i": "L", "d": "R"}[l]; BR, AB, PA = "Base Human%sUpperarm" % L, "Base Human%sForearm" % L, "Base Human%sPalm" % L
    e, f = uni(C - H), uni(M - C); lado = uni(np.cross(e, f)); n = 10; W = [2 * math.pi * k / n for k in range(n)]
    def aro(c, d, r, chato=1.0): a = uni(np.cross(lado, d)); return [(c + lado * r * chato * math.cos(w) + a * r * math.sin(w), lado * math.cos(w) + a * math.sin(w)) for w in W]
    largo = np.linalg.norm(C - H); t0 = largo * .60; corte = H + e * t0
    # brazo: bíceps, codo (tres aros en el pliegue), antebrazo y muñeca
    rb, rc, ra = 4.0, 3.15, 3.35; a = math.acos(float(np.clip(e @ f, -1, 1))); g = rc * .92 * math.tan(a / 2) * .75; cruz = uni(e + f)
    F = [(corte - e * .8, e, rb * .93, {BR: 255}), (H + e * (t0 + (largo - t0) * .30), e, rb, {BR: 255}), (C - e * min(g, (largo - t0) * .55), e, rc * 1.03, {BR: 200, AB: 55}), (C + uni(e - f) * .35, cruz, rc * 1.06, {BR: 127, AB: 128})]
    lar = np.linalg.norm(M - C); F += [(C + f * min(g, lar * .30), f, rc * 1.06, {AB: 205, BR: 50}), (C + f * lar * .46, f, ra * .98, {AB: 255}), (C + f * lar * .74, f, ra * .78, {AB: 240, PA: 15}), (M + f * .6, f, 2.15, {AB: 140, PA: 115})]
    filas = [[(p, m, entero(w)) for p, m in aro(c, d, r)] for c, d, r, w in F]
    for A_, B_ in zip(filas, filas[1:]): R.cinta(A_, B_, "piel_" + l, True)
    u = filas[-1]; c_ = np.mean([p for p, _, _ in u], 0) + f * .9; [R.tri((u[k][0], u[(k + 1) % n][0], c_), (uni(u[k][1] + f), uni(u[(k + 1) % n][1] + f), f), (u[k][2], u[(k + 1) % n][2], u[k][2]), "piel_" + l) for k in range(n)]      # cierra la muñeca
    # vuelta de la manga: dos dobleces de tela, por fuera de la manga de serie
    def corona(t, mas, minimo=0.0):
        c = H + e * t; out = []
        for p, m in aro(c, e, 1.0): d = uni(p - c); r = manga.rayo(c, d) or 5.0; out.append((c + d * max(r + mas, minimo), d))
        return out
    an = 4.3; top, mid, baj = corona(t0 - an, .10), corona(t0 - an + .2, .62), corona(t0 - .35, .62); rad = np.mean([np.linalg.norm(p - (H + e * (t0 - .35))) for p, _ in baj]); w = entero({BR: 255}); wt = [manga.cerca(p)[2] for p, _ in top]
    f0 = lambda A_, d=None, W_=None: [(p, uni(m + (d if d is not None else 0)), (W_[k] if W_ else w)) for k, (p, m) in enumerate(A_)]
    sua = lambda A_, t: [((H + e * t) + uni(p - (H + e * t)) * (.5 * np.linalg.norm(p - (H + e * t)) + .5 * rad), m) for p, m in A_]      # la tela doblada se redondea
    mid2 = [(p if np.linalg.norm(p - q) < .01 or np.linalg.norm(p - (H + e * (t0 - an + .2))) > np.linalg.norm(q - (H + e * (t0 - an + .2))) else q, m) for (p, m), (q, _) in zip(mid, sua(mid, t0 - an + .2))]; baj2 = [(q, m) for (q, m) in sua(baj, t0 - .35)]
    R.cinta(f0(top, -e, wt), f0(mid2, -e * .6, wt), "puno_" + l, True); R.cinta(f0(mid2, None, wt), f0(baj2), "puno_" + l, True)
    den = [(corte - e * .35 + uni(p - (corte - e * .35)) * rb * .90, m) for p, m in baj2]; R.cinta(f0(baj2, e * 1.4), [(p, e, w) for p, _ in den], "puno_" + l, True)

def firme(w):
    """El cinturon no sigue a los muslos: va con la cintura y la cadera."""
    t = collections.Counter({h: x for h, x in w if "Thigh" not in h}); k = sum(t.values()); t = collections.Counter({h: x / k * .5 for h, x in t.items()}); t[CINTURA] += .5; return entero(t)
def cinturon(R, M):
    n = 30; O = lambda z: v3(EJE[0], EJE[1], z); D = [v3(math.sin(2 * math.pi * k / n), -math.cos(2 * math.pi * k / n), 0) for k in range(n)]
    def fila(z, mas): return [(O(z) + d * ((M.rayo(O(z), d) or 9) + mas), d) for d in D]
    rs = np.array([max(np.linalg.norm((a - O(Z0))[:2]), np.linalg.norm((b - O(Z1))[:2])) for (a, _), (b, _) in zip(fila(Z0, 0), fila(Z1, 0))]); rs = np.maximum(rs, (np.roll(rs, 1) + np.roll(rs, -1)) / 2); P0 = [O(Z0) + d * (r + .42) for d, r in zip(D, rs)]; P1 = [O(Z1) + d * (r + .42) for d, r in zip(D, rs)]
    w0, w1 = [[firme(M.cerca(p)[2]) for p in P_] for P_ in (P0, P1)]; up = v3(0, 0, 1)
    R.cinta([(p, d, w) for p, d, w in zip(P0, D, w0)], [(p, d, w) for p, d, w in zip(P1, D, w1)], "cinto", True)
    for P_, w_, z, s in ((P1, w1, Z1, 1), (P0, w0, Z0, -1)): R.cinta([(p, up * s, w) for p, w in zip(P_, w_)], [(O(z + .05 * s) + d * (np.linalg.norm((p - O(z))[:2]) - 1.3), up * s, w) for p, d, w in zip(P_, D, w_)], "cinto", True)
    return lambda w: float(np.interp(math.degrees(w) % 360, np.arange(n + 1) * 360 / n, list(rs) + [rs[0]])) + .42

def correa(R, M, puntos, ancho, alto, kind, paso=2.2, puntas=False):
    """Tira de cuero apoyada en la ropa, por los puntos dados."""
    Q = [v3(*p) for p in puntos]; s = np.r_[0, np.cumsum([np.linalg.norm(b - a) for a, b in zip(Q, Q[1:])])]; m = max(3, int(s[-1] / paso)); u = np.linspace(0, s[-1], m + 1); C = np.stack([np.interp(u, s, [q[k] for q in Q]) for k in range(3)], 1)
    al = [alto * max(.25, math.sin(math.pi * k / m) ** .6) if puntas else alto for k in range(m + 1)]; L = [M.cerca(c) for c in C]; X = np.array([q + n * h for h, (q, n, _) in zip(al, L)]); X[1:-1] = X[1:-1] * .5 + (X[:-2] + X[2:]) * .25; X = np.array([x + n * max(0, h * .8 - (x - q) @ n) for h, x, (q, n, _) in zip(al, X, L)]); t = np.gradient(X, axis=0); A_, B_, a_, b_ = [], [], [], []
    for x, g, (q, n, w), alto in zip(X, t, L, al):
        d = uni(np.cross(uni(g), n)) * ancho / 2
        for s_, O, o in ((1, A_, a_), (-1, B_, b_)): p = x + d * s_; r, m_, w2 = M.cerca(p); p = p + m_ * max(0, .22 - (p - r) @ m_); O.append((p, uni(n + .25 * uni(d) * s_), w2)); o.append((p - n * (alto + .35), uni(d) * s_, w2))
    R.cinta(A_, B_, kind); R.cinta([(p, uni(o[1]), w) for (p, _, w), o in zip(A_, a_)], a_, kind + "_l"); R.cinta([(p, uni(o[1]), w) for (p, _, w), o in zip(B_, b_)], b_, kind + "_l"); return X, L

PICO = v3(-1.0, -7.6, 91.6)                                       # hasta donde baja el escote
def cuello(R, M):
    """Cuello abierto: pie que rodea la nuca y solapas vueltas sobre el pecho."""
    L_ = {1: ([(-1.0, 9.1, 105.0), (1.6, 7.7, 105.1), (3.9, 5.9, 105.2), (3.5, 3.2, 104.0), (3.0, .9, 103.0), (2.9, -1.5, 102.3), (2.3, -3.3, 99.6), (1.4, -5.3, 96.4), (-.3, -7.0, 92.4)], [(-1.0, 11.0, 101.4), (3.0, 10.2, 101.8), (6.3, 7.6, 102.9), (6.6, 3.6, 102.9), (6.4, -.4, 101.2), (6.2, -3.8, 97.6), (4.2, -5.6, 95.4), (2.2, -6.6, 93.4), (.5, -7.4, 91.8)]),
          -1: ([(-1.0, 9.1, 105.0), (-4.2, 7.8, 104.6), (-7.2, 6.3, 104.1), (-6.3, 3.2, 103.3), (-5.4, .9, 102.6), (-5.0, -1.6, 101.8), (-4.1, -3.3, 99.4), (-3.2, -5.3, 96.2), (-1.6, -7.0, 92.3)], [(-1.0, 11.0, 101.4), (-5.2, 10.2, 101.2), (-9.5, 7.4, 101.8), (-9.4, 3.4, 101.5), (-8.8, -.8, 100.0), (-8.4, -3.8, 97.2), (-6.0, -5.8, 95.0), (-3.9, -6.7, 93.2), (-2.3, -7.4, 91.7)])}; PIE = (.9, .85, .8, .8, .7, .5, .35, .35, .3)      # borde de dentro y de fuera a cada lado: los hombros de serie no son simetricos
    for s in (1, -1):
        I, O, B, K = [], [], [], []
        for a, b, h in zip(*L_[s], PIE):
            q, n, w = M.cerca(v3(*a)); r, m, w2 = M.cerca(v3(*b)); rad = v3(q[0] + 1.5, q[1] - 2.2, 0); p = q + v3(0, 0, 1) * h * .7 + uni(n) * .45; f = r + m * .70; I.append((p, uni(n + v3(0, 0, .5)), w)); O.append((f, m, w2)); B.append((r - m * .1, uni(f - p), w2)); K.append((q - uni(rad) * .5 - v3(0, 0, .6), -uni(rad + v3(0, 0, .01)), w))
        def paso(i, o): p = i[0] * .5 + o[0] * .5; r, m, w = M.cerca(p); n = uni(i[1] + o[1]); return p + m * max(.0, 1.15 - (p - r) @ m), n, w
        mi = [paso(i, o) for i, o in zip(I, O)]; k = "cuello_i" if s > 0 else "cuello_d"; R.cinta(I, mi, k); R.cinta(mi, O, k); R.cinta([(p, b[1], w) for (p, _, w), b in zip(O, B)], B, k + "_l"); R.cinta([(p, k_[1], w) for (p, _, w), k_ in zip(I, K)], K, k + "_l")
        R.tri(*zip((I[-1][0], I[-1][1], I[-1][2]), O[-1], K[-1]), k)
def hombreras(R, M):
    """Trabillas de los hombros: el tirante pasa por debajo."""
    for k, Q in (("hombrera_i", [(6.8, 4.3, 103.3), (8.6, 4.3, 103.5), (11.2, 4.1, 103.5), (13.3, 3.7, 102.9)]), ("hombrera_d", [(-10.0, 4.3, 101.9), (-12.0, 4.5, 101.7), (-14.6, 4.7, 101.0), (-16.6, 4.7, 99.8)])): correa(R, M, Q, 2.9, .95, k, 1.6, True)

def tela_corrida(P, N, T, Z):
    """La camisa va por dentro del pantalon y las mangas son finas: se quita el quiebro de luz del faldon y de la axila de serie."""
    N = N.copy(); G = collections.defaultdict(set); S_ = collections.defaultdict(lambda: np.zeros(3)); q = lambda i: tuple(np.round(P[i], 2))
    for k, t in enumerate(T):
        z = Z[k].split("_")[0]
        if z in ("torso", "pierna", "brazo"):
            f = np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])
            for i in t: G[q(i)].add(int(i)); S_[q(i)] += f
    clase = {int(i): Z[k].split("_")[0] for k, t in enumerate(T) for i in t}
    for p, L in G.items():
        if len({clase[i] for i in L}) > 1 or any(clase[i] == "brazo" for i in L):
            n = uni(uni(sum(N[i] for i in L)) * .6 + uni(S_[p]) * .8)
            for i in L: N[i] = n
    return N

TIRANTES = {}
@functools.lru_cache(None)
def soldado():
    """El soldado de serie sin mochila ni bolsillos, con la ropa del legionario."""
    P, N, W, T, Z = serie(); N = tela_corrida(P, N, T, Z); R = Ropa(); torso = [k for k in range(len(T)) if Z[k] == "torso"]; quita = set()
    for k, t in enumerate(T):
        z = Z[k]
        if z == "mochila" or z.startswith("bols") or (z == "hebilla" and P[t][:, 2].min() > 50): quita.add(k)
        elif z.startswith("mano") and sum(any("Forearm" in h and x > 190 for h, x in W[i]) for i in t) >= 1: quita.add(k)      # boca de la manga larga
    espalda(P, N, W, T, Z, R); cerrado = Malla(np.concatenate([P[T[torso]], np.array(R.P)[np.array(R.T)]]), [[W[i] for i in T[k]] for k in torso] + [[R.W[i] for i in t] for t in R.T], np.concatenate([N[T[torso]], np.array(R.N)[np.array(R.T)]]))
    for l in "id":
        b = [k for k in range(len(T)) if Z[k] == "brazo_" + l]; n0 = len(R.T); corta_manga(l, R, T, P, N, W, b); quita.update(b); m = R.T[n0:]; brazo(l, R, Malla(np.array(R.P)[np.array(m)], [[R.W[i] for i in t] for t in m], np.array(R.N)[np.array(m)])); tapa_mano(l, R, T, P, N, W, [k for k in range(len(T)) if Z[k] == "mano_" + l and k not in quita])
    CINTO["r"] = cinturon(R, cerrado); cuello(R, cerrado)
    for s in (1, -1):                                             # tirantes: suben del cinturon por el pecho, pasan el hombro por fuera del cuello y se cruzan en la espalda
        x = lambda a, z: float(np.interp(z, (74, 88, 102), (-.6, -.8, -1.65))) + s * a
        TIRANTES[s] = correa(R, cerrado, [(x(a, z), y, z) for a, y, z in ((5.9, -11, 73.2), (6.1, -10.5, 82), (6.9, -8.6, 90), (8.3, -5.2, 96.4), (9.6, -1.5, 101.0), (9.7, 3.2, 103.2), (8.9, 7.6, 102.0), (7.0, 10.8, 97.5), (4.0, 11.4, 91), (.5, 10.6, 84.4), (-2.4, 8.4, 78), (-4.0, 7.0, 73.4))], 2.3, .50 if s > 0 else .42, "trincha", 1.5)
    hombreras(R, cerrado)
    queda = [k for k in range(len(T)) if k not in quita]; n0 = len(P); return np.concatenate([P, np.array(R.P)]), np.concatenate([N, np.array(R.N)]), list(W) + R.W, np.concatenate([T[queda], np.array(R.T) + n0]), np.array(list(Z[queda]) + R.Z, object)
CINTO = {}

# ------------------------------------------------------------------------------------------------------------------ el chapiri
NORM = {}                                                         # luz propia de las piezas de la cabeza
YF, YB = -4.55, 11.7                                              # picos de delante y de atras
def cima(u): return (float(np.interp(u, (0, .12, .30, .50, .70, .88, 1), (120.9, 120.3, 119.2, 118.3, 117.75, 117.9, 118.55))), YF + (YB - YF) * u, .95 * math.sin(math.pi * u) ** .55)      # altura, sitio y media anchura de la boca
def vuelta(u): return float(np.interp(u, (0, .15, .35, .55, .75, .9, 1), (.64, .76, .90, .94, .90, .80, .74)))      # altura del borde de la vuelta, de 0 (abajo) a 1 (arriba)
def ceñido(w):
    """Apoyo del chapiri en la frente y la nuca, y avance u de delante (0) a atras (1)."""
    r, z = borde(w); d = v3(math.sin(w), -math.cos(w), 0); p = v3(CB[0], CB[1], z - .45) + d * (r + .40); return p, d
def lateral(w, v, mas=0.0):
    """Punto de la pared: w, direccion; v, subida."""
    p, d = ceñido(w); a, b = ceñido(0)[0][1], ceñido(math.pi)[0][1]; u = float(np.clip((p[1] - a) / (b - a), 0, 1)); z, y, h = cima(u); s = math.sin(w); x = -1.45 + h * (1 if s > 1e-6 else -1 if s < -1e-6 else 0); q = v3(x, y, z); o = p * (1 - v) + q * v; n = uni(v3(d[0], d[1] * .75, .30)); return o + n * (.55 * math.sin(math.pi * v) * abs(s) ** .6 + mas), n, u
def caraN(S, P, kind, c, N, chart=None, liso=False, esc=None, hueso=CABEZA):
    pon(S, P, kind, c, chart, hueso, liso=liso, esc=esc); f = S.faces[-1]; L = [tuple(np.round(p, 5)) for p in P]
    for x in f["pts"]: NORM[base.llave(x, f["n"])] = tuple(map(float, uni(v3(*N[L.index(tuple(np.round(x, 5)))]))))
ANG = {1: [math.radians(a) for a in (0, 10, 19.6, 32, 44, 66, 90, 109, 128, 148.5, 164, 180)], -1: [-math.radians(a) for a in (0, 12, 25.7, 38, 49.8, 72, 95, 114, 134, 153.8, 168, 180)]}      # direcciones de la malla: pasan por las esquinas del corte de la cabeza
def chapiri(S):
    c = (-1.5, 3, 114.5); V = (0, .30, .62, .84, 1)
    for s in (1, -1):
        W = ANG[s]; G = [[lateral(w, v) for w in W] for v in V]
        for A_, B_ in zip(G, G[1:]):
            for k in range(len(W) - 1):
                q = [A_[k], A_[k + 1], B_[k + 1], B_[k]]
                for L in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                    if np.linalg.norm(np.cross(L[1][0] - L[0][0], L[2][0] - L[0][0])) > 1e-6: caraN(S, [tuple(p[0]) for p in L], "chapiri", c, [p[1] for p in L], "chapiri_" + "id"[s < 0] + "ab"[k > 5], esc=2.3)
        # boca: la tela baja hacia la raya del centro
        for k in range(len(W) - 1):
            a, b = G[-1][k][0], G[-1][k + 1][0]; m = lambda q: v3(-1.45, q[1], q[2] - 1.5 * math.sin(math.pi * np.clip((q[1] - YF) / (YB - YF), 0, 1)) ** .8); n = uni(v3(-s * .55, 0, 1))
            for L in ((a, b, m(b)), (a, m(b), m(a))):
                if np.linalg.norm(np.cross(L[1] - L[0], L[2] - L[0])) > 1e-6: caraN(S, [tuple(p) for p in L], "chapiri", (L[0] + L[1] + L[2]) / 3 - n, [n] * 3, "chapiri_b", esc=1.5)
        # vivos rojos: canto de arriba, borde de la vuelta, y las dos costuras de los picos
        fino = [s * math.radians(a) for a in np.linspace(0, 180, 19)]; vivo(S, [lateral(w, 1.0, .0) for w in fino], .22); vivo(S, [lateral(w, vuelta(lateral(w, 0)[2]), .04) for w in fino], .20); (vivo(S, [lateral(math.pi, v, -.04) for v in np.linspace(.04, .76, 5)], .20) if s > 0 else None); vivo(S, [lateral(s * math.radians(3.5), v, .03) for v in np.linspace(.64, 1, 3)], .15)
        # dobladillo y forro
        for k in range(len(W) - 1):
            a, b = G[0][k], G[0][k + 1]; n = v3(0, 0, -1); i, j = (q[0] - q[1] * .9 + v3(0, 0, .25) for q in (a, b)); caraN(S, [tuple(a[0]), tuple(b[0]), tuple(j), tuple(i)], "forro", (-1.5, 3, 125), [n] * 4, liso=True)
    boton = []
    for s in (1, -1):                                             # boton dorado del barboquejo
        p, n, _ = lateral(s * math.radians(116), .17, .30); a = uni(np.cross(n, v3(0, 0, 1))); b = np.cross(n, a); D = [p + n * .22 + (a * math.cos(t) + b * math.sin(t)) * .55 for t in np.arange(8) * math.pi / 4]; E = [q - n * .55 for q in D]; caraN(S, [tuple(q) for q in D], "laton", tuple(p - n), [uni(n + .5 * uni(q - p)) for q in D], liso=True); boton.append((s, p))
        for k in range(8): j = (k + 1) % 8; caraN(S, [tuple(D[k]), tuple(D[j]), tuple(E[j]), tuple(E[k])], "laton", tuple(p), [uni(D[k] - p), uni(D[j] - p), uni(D[j] - p), uni(D[k] - p)], liso=True)
    return boton
def vivo(S, L, g, kind="vivo"):
    """Cordoncillo de seccion triangular sobre una linea de (punto, normal)."""
    X = np.array([q[0] for q in L]); N = np.array([q[1] for q in L]); t = np.gradient(X, axis=0)
    F = [(x + uni(np.cross(n, uni(d))) * g, x + n * g * 1.1, x - uni(np.cross(n, uni(d))) * g, uni(np.cross(n, uni(d))), n) for x, n, d in zip(X, N, t)]
    for a, b in zip(F, F[1:]):
        for i, j, s in ((0, 1, 1), (1, 2, -1)):
            m = [uni(a[4] + a[3] * s * .8), uni(a[4] + a[3] * s * .8), uni(b[4] + b[3] * s * .8), uni(b[4] + b[3] * s * .8)]; P = [tuple(a[i]), tuple(a[j]), tuple(b[j]), tuple(b[i])]
            if np.linalg.norm(np.cross(v3(*P[1]) - P[0], v3(*P[2]) - P[0])) > 1e-7: caraN(S, P, kind, tuple((a[1] + b[1]) / 2 - a[4] * 3), m, liso=True)
BORLA = v3(-2.15, -5.35, 0)                                       # eje de la borla: cae por delante, un poco a su derecha
def borla(S):
    top = lateral(0, 1.0, .1)[0]; a, b = top + v3(0, -.05, -.1), v3(BORLA[0], BORLA[1] - .30, 117.9); vivo(S, [(a + (b - a) * t, v3(0, -1, .2)) for t in (0, .5, 1)], .26)
    F = [(118.3, .22, 0), (118.0, .62, 0), (117.3, .74, 0), (116.9, .56, 0), (116.5, .70, -.02), (115.2, .92, -.16), (113.9, 1.10, -.36)]; n = 10; R = [[(BORLA[0] + r * math.sin(2 * math.pi * k / n), BORLA[1] - .35 + d - r * .85 * math.cos(2 * math.pi * k / n), z) for k in range(n)] for z, r, d in F]; c = (BORLA[0], BORLA[1] - .35, 116)
    for A_, B_ in zip(R, R[1:]):
        for k in range(n): j = (k + 1) % n; q = lambda i: v3(math.sin(2 * math.pi * i / n), -math.cos(2 * math.pi * i / n), .1); caraN(S, [A_[k], A_[j], B_[j], B_[k]], "borla", c, [q(k), q(j), q(j), q(k)], "borla_%d" % (k // 5), esc=1.5)
    caraN(S, R[-1], "borla", c, [(0, 0, -1)] * n, "borla_b", esc=1.0)
def orejas(S):
    """Orejas de verdad: pabellon despegado por detras."""
    P, N, W, T, Z = serie(); q = T[Z == "cabeza"]; M = Malla(P[q], [[W[i] for i in t] for t in q], N[q])
    for s in (1, -1):
        o = v3(CB[0], 2.25, 110.3); d = v3(s, 0, 0); r = M.rayo(o, d) or 5.0; c = o + d * r; n = 9; L = []
        for k in range(n): t = 2 * math.pi * k / n; y, z = 1.15 * math.cos(t) * (1 if math.sin(t) > -.3 else .75), 1.75 * math.sin(t); L.append((c + v3(s * (.38 + .34 * math.cos(t) + .10 * math.sin(t)), y + .20 * z, z), c + v3(-s * .25, y * .72 + .20 * z, z * .80), uni(v3(s * .5, math.cos(t), math.sin(t)))))
        h = c + v3(s * .10, -.05, .15)
        for k in range(n):
            j = (k + 1) % n; a, b = L[k], L[j]; m = lambda q: q[0] * .62 + h * .38; i1, i2 = m(a), m(b); u = uni(v3(s, -.35, 0))
            caraN(S, [tuple(a[0]), tuple(b[0]), tuple(i2), tuple(i1)], "oreja", tuple(c - d * 3), [uni(u + a[2] * .5), uni(u + b[2] * .5), u, u], liso=True); caraN(S, [tuple(i1), tuple(i2), tuple(h)], "oreja_c", tuple(c - d * 3), [u] * 3, liso=True); caraN(S, [tuple(a[0]), tuple(b[0]), tuple(b[1]), tuple(a[1])], "oreja", tuple(c), [a[2], b[2], b[2], a[2]], liso=True)
def barboquejo(S, botones):
    """Correa de cuero del chapiri, llevada por delante de la barbilla."""
    P, N, W, T, Z = serie(); q = T[Z == "cabeza"]; M = Malla(P[q], [[W[i] for i in t] for t in q], N[q]); L = []
    for w in np.radians(np.linspace(-116, 116, 25)):
        t = max(0.0, 1 - abs(math.degrees(w)) / 116); z = 112.9 - 6.7 * math.sin(math.pi / 2 * t) ** 1.25; o = v3(CB[0], CB[1] - .6, z); d = v3(math.sin(w), -math.cos(w), 0); L.append([w, z, (M.rayo(o, d) or 6.0), o, d])
    r = np.array([l[2] for l in L]); XY = np.array([(l[4] * l[2])[:2] for l in L])
    for _ in range(40):                                           # tirante: no se mete en los huecos de la cara
        m = (XY[:-2] + XY[2:]) / 2; k = (np.linalg.norm(m, axis=1) > np.linalg.norm(XY[1:-1], axis=1)); XY[1:-1][k] = m[k]
    A_, B_ = [], []
    for (w, z, _, o, d), xy in zip(L, XY):
        p = v3(o[0] + xy[0], o[1] + xy[1], z) + d * .30; t = abs(math.degrees(w)) / 116; up = uni(v3(0, 0, 1) + uni(v3(math.cos(w), math.sin(w), 0)) * (.55 * math.sin(math.pi * t)) * (1 if w < 0 else -1)); A_.append((p + up * .62, d)); B_.append((p - up * .62, d))
    for s_, p in botones:
        q = (A_, B_); e = [(p + v3(0, -.35, .45), uni(p - v3(CB[0], CB[1], p[2]))), (p + v3(0, .35, -.55), uni(p - v3(CB[0], CB[1], p[2])))]
        for L_, x in zip(q, e): L_.append(x) if s_ > 0 else L_.insert(0, x)
    for k in range(len(A_) - 1): caraN(S, [tuple(A_[k][0]), tuple(A_[k + 1][0]), tuple(B_[k + 1][0]), tuple(B_[k][0])], "cuero", (CB[0], CB[1], 109), [A_[k][1], A_[k + 1][1], B_[k + 1][1], B_[k][1]], liso=True)
    for X, s in ((A_, 1), (B_, -1)):                              # canto
        for k in range(len(X) - 1): a, b = X[k], X[k + 1]; caraN(S, [tuple(a[0]), tuple(b[0]), tuple(b[0] - b[1] * .5), tuple(a[0] - a[1] * .5)], "cuero_c", (CB[0], CB[1], 109 - 20 * s), [v3(0, 0, s)] * 4, liso=True)

# ------------------------------------------------------------------------------------------------------------------ cartucheras, funda del machete y hebillas
CAJAS = {}
def caja(S, k, c, fuera, medio, hueso, kind, bisel=.35, arriba=None):
    """Caja de cantos matados: fuera, hacia donde mira; medio = (fondo, ancho, alto) a la mitad."""
    n = uni(v3(*fuera)); up = v3(0, 0, 1) if arriba is None else uni(arriba); up = uni(up - n * (n @ up)); a = np.cross(up, n); c = v3(*c); CAJAS[k] = c, n, a, up, medio; h, w, z = medio; Q = lambda i, s: [c + n * i + a * x * (w - s) + up * y * (z - s) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; A_, B_, C_ = Q(-h, 0), Q(h - bisel, 0), Q(h, bisel)
    for X, Y in ((A_, B_), (B_, C_)):
        for i in range(4): j = (i + 1) % 4; pon(S, [tuple(X[i]), tuple(X[j]), tuple(Y[j]), tuple(Y[i])], kind, tuple(c), None, hueso)
    pon(S, [tuple(p) for p in C_], kind, tuple(c), k, hueso, esc=1.2); pon(S, [tuple(p) for p in A_], kind, tuple(c), None, hueso)
def aro_cinto(w, mas=0.0): d = v3(math.sin(w), -math.cos(w), 0); return v3(EJE[0], EJE[1], 0) + d * (CINTO["r"](w) + mas), d
def avios(S):
    for k, g in (("cartu_i", 128), ("cartu_d", -128)): w = math.radians(g); p, d = aro_cinto(w, 1.75); caja(S, k, p + v3(0, 0, 67.6), d + v3(0, 0, .05), (1.9, 3.5, 6.1), CINTURA, "cartu", .45)
    w = math.radians(82); p, d = aro_cinto(w, .45); caja(S, "tahali", p + v3(0, 0, 70.2), d, (.40, 1.15, 4.0), CINTURA, "lona", .15)              # presilla de lona y funda del machete, a su izquierda
    P, N, W, T, Z = serie(); t = T[Z == "pierna"]; M = Malla(P[t], [[W[i] for i in q] for q in t]); o = v3(8.4, p[1], 53.5); ab = o + d * (M.rayo(o, d) + 1.0); ar = p + d * .55 + v3(0, 0, 67.6); up = uni(ar - ab); c = ab + up * 7.3; caja(S, "funda", c, d, (.62, 1.10, 6.6), MUSLO, "funda", .22, up); caja(S, "contera", ab - up * .45, d, (.74, .88, 1.3), MUSLO, "contera", .25, up)
    p, d = aro_cinto(0, .12); caja(S, "chapa", p + v3(0, 0, (Z0 + Z1) / 2), d, (.30, 2.0, 2.05), CINTURA, "chapa", .18)                          # chapa dorada del cinturon
    for s in (1, -1):                                             # hebillas de los tirantes
        X, L = TIRANTES[s]; i = int(np.argmin(np.abs(X[:len(X) // 2, 2] - 86.5))); x, n = X[i], L[i][1]; t = uni(X[i + 1] - X[i - 1]); a = uni(np.cross(t, n)); hueso = max(L[i][2], key=lambda b: b[1])[0]
        for o, g, e in ((1, a, t), (-1, a, t), (1, t, a), (-1, t, a)):
            c = x + n * .22 + g * o * (1.5 if g is a else 1.25); M_ = [c + e * u * (1.5 if g is t else 1.5) + g * q_ * .24 for u, q_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; pon(S, [tuple(m) for m in M_], "laton", tuple(x - n * 3), None, hueso, liso=True)
            for i2 in range(4): j2 = (i2 + 1) % 4; pon(S, [tuple(M_[i2]), tuple(M_[j2]), tuple(M_[j2] - n * .3), tuple(M_[i2] - n * .3)], "laton", tuple(c), None, hueso, liso=True)

# ------------------------------------------------------------------------------------------------------------------ el fusil G36E
def g36e(S):
    # culata, caja del mecanismo, empuñadura, guardamonte, disparador y cargador: los del G36K de boinas.py
    plancha(S, [(28, 148), (82, 148), (98, 268), (92, 326), (74, 392), (30, 395)], 34, "arma", .16)
    plancha(S, [(80, 150), (380, 143), (380, 160), (95, 167), (82, 167)], 24, "arma"); plancha(S, [(303, 158), (324, 158), (324, 242), (306, 243)], 24, "arma")
    plancha(S, [(322, 144), (410, 137), (410, 176), (322, 176)], 24, "arma"); plancha(S, [(322, 220), (410, 220), (410, 241), (322, 241)], 24, "arma")
    plancha(S, [(88, 266), (322, 239), (322, 248), (150, 286)], 24, "arma"); plancha(S, [(88, 266), (150, 286), (112, 330), (76, 352)], 24, "arma"); plancha(S, [(410, 137), (470, 109), (502, 107), (502, 240), (410, 240)], 34, "arma", .12)
    plancha(S, [(498, 118), (512, 106), (912, 106), (912, 226), (870, 240), (498, 240)], 46, "arma", .22); plancha(S, [(690, 238), (868, 238), (840, 287), (722, 308), (690, 308)], 38, "arma", .14); plancha(S, [(515, 238), (624, 238), (592, 302), (532, 428), (455, 386)], 32, "arma", .20)
    plancha(S, [(585, 304), (597, 296), (622, 316), (616, 325)], 14, "arma"); plancha(S, [(616, 316), (692, 312), (692, 321), (616, 325)], 14, "arma"); plancha(S, [(612, 238), (632, 238), (636, 300), (626, 306)], 8, "arma")
    plancha(S, [(736, 304), (839, 286), (854, 372), (746, 396)], 25, "cargador", canto="cargador"); plancha(S, [(746, 396), (854, 372), (888, 466), (778, 513)], 25, "cargador", canto="cargador")
    # asa con el visor dentro y el punto rojo encima
    plancha(S, [(540, 58), (724, 58), (724, 108), (556, 108)], 44, "arma", .12); plancha(S, [(528, 40), (724, 26), (724, 60), (534, 62)], 36, "arma", .10); tubo(S, 72, [(516, 26), (558, 26)], "visor", 10, tapa="lente"); tubo(S, 74, [(722, 20), (742, 20)], "visor", 10, tapa="lente")
    plancha(S, [(560, -6), (692, -6), (698, 30), (556, 30)], 40, "visor", .12, canto="visor"); plancha(S, [(566, -18), (600, -18), (600, -4), (566, -4)], 24, "visor", canto="visor"); plancha(S, [(650, -16), (694, -16), (694, -4), (650, -4)], 24, "visor", canto="visor")
    plancha(S, [(722, 26), (1016, 32), (1026, 50), (722, 46)], 22, "arma", .06); plancha(S, [(1012, 32), (1030, 34), (1122, 110), (1072, 112), (1012, 54)], 26, "arma", .08)
    # guardamanos largo con ranuras, cañon, anillo y apagallamas
    plancha(S, [(888, 214), (913, 150), (1066, 112), (1444, 110), (1462, 132), (1462, 224), (938, 232)], 54, "arma", .26); plancha(S, [(1010, 226), (1450, 222), (1450, 240), (1016, 244)], 26, "arma")
    tubo(S, 176, [(1458, 12), (1650, 12)], "acero", 8, (False, False)); tubo(S, 176, [(1500, 20), (1542, 20)], "acero", 8); tubo(S, 176, [(1560, 15), (1582, 15)], "acero", 8); tubo(S, 176, [(1645, 18), (1733, 18)], "acero", 8, tapa="hueco")
    # machete calado en la boca: empuñadura, guarda y hoja
    plancha(S, [(1560, 190), (1716, 190), (1716, 226), (1572, 230)], 24, "arma", .10); plancha(S, [(1712, 150), (1732, 150), (1732, 232), (1712, 232)], 10, "acero_p", canto="acero_p"); plancha(S, [(1730, 190), (1960, 190), (2014, 206), (1970, 222), (1730, 226)], 7, "hoja", canto="hoja")

def costado_arma(x, y, k, der=True):
    """Dibujo del costado del fusil, en pixeles del perfil."""
    T = np.empty(x.shape + (3,)); T[:] = COLOURS[k]; caja_ = lambda a, b, c, d: (x > a) & (x < c) & (y > b) & (y < d); marco = lambda a, b, c, d, g=2.4: caja_(a - g, b - g, c + g, d + g) & ~caja_(a + g, b + g, c - g, d - g)
    pon_ = lambda m, c: np.where(m[..., None], c if isinstance(c, tuple) else T * c, T)
    if k == "arma":
        T = pon_(caja_(500, 108, 905, 120), 1.35); T = pon_(caja_(500, 196, 905, 200), .5); T = pon_(marco(700, 126, 880, 158), .6); T = pon_(marco(548, 206, 664, 236), .65); T = pon_(np.abs(np.hypot(x - 586, y - 221) - 8) < 2.6, (150, 146, 136))      # ventana de expulsion y mando de tiro
        for cx, cy in ((520, 222), (676, 222), (884, 212), (1094, 100), (556, 92), (706, 92)): T = pon_(np.abs(np.hypot(x - cx, y - cy) - 7) < 2.6, .5)
        for c in np.linspace(1104, 1424, 6): T = pon_(caja_(c - 21, 126, c + 21, 138), (16, 16, 17))                        # las seis ranuras del guardamanos
        T = pon_(caja_(930, 205, 1462, 210), .5); T = pon_(caja_(930, 211, 1462, 214), 1.3); T = pon_((x > 455) & (x < 625) & (y > 250) & ((x * .5 + y) % 9 < 3), .84); T = pon_((x > 24) & (x < 60) & (y % 15 < 5) & (y > 170), .6); T = pon_((x > 1572) & (x < 1714) & (y > 186) & (x % 20 < 6), .6)
    elif k == "cargador":                                         # plastico ahumado con los cartuchos dentro
        t = (y - 300 + (x - 790) * .22) / 210; bala = (t > .04) & (t < .78) & (((t * 21) % 1) < .55) & (np.abs((x - 742 - 40 * t - 26 * t * t) / 96 - .5) < .36); T = pon_(bala, (84, 76, 58)); T = pon_(t > .92, (44, 43, 40))
    elif k == "visor": T = pon_(marco(572, 0, 684, 26), 1.5)
    elif k == "hoja": T = pon_(caja_(1730, 186, 1950, 197), .72); T = pon_(caja_(1730, 216, 2014, 230), 1.18)
    return T

def build():
    NORM.clear(); CAJAS.clear(); S = sg.Ship(); base.soldado = soldado
    try: base.cuerpo(S)
    finally: base.soldado = serie
    b = chapiri(S); borla(S); orejas(S); barboquejo(S, b); avios(S); g36e(S); return S
def normales(verts):
    """Como en boinas.py; el chapiri y sus piezas llevan su propia luz."""
    L = [(v, NORM[k]) for v in verts for k in [base.llave(v["pos"], v["normal"])] if k in NORM and k not in base.ORIG]; fuera = {id(v) for v, _ in L}; base.normales([v for v in verts if id(v) not in fuera])
    for v, n in L: v["normal"] = n

# ------------------------------------------------------------------------------------------------------------------ pintura
CAMISA, PANTALON, CHAPIRI, CUERO, PIEL, PELO = (132, 155, 146), (118, 148, 126), (106, 103, 64), (34, 32, 32), (186, 128, 98), (44, 32, 26)
ROPA = {"chapiri": CHAPIRI, "borla": (176, 26, 32), "cartu": CUERO, "funda": (98, 90, 68), "lona": (92, 82, 58), "contera": (40, 39, 38), "chapa": (186, 152, 78)}      # piezas nuevas que se pintan punto a punto
COLOURS = {"arma": (50, 51, 53), "canto": (68, 69, 72), "canto_o": (41, 42, 45), "acero": (84, 85, 88), "acero_p": (70, 71, 74), "acero_p_o": (70, 71, 74), "hoja": (168, 172, 176), "hoja_o": (190, 194, 198), "hueco": (12, 12, 12), "cargador": (60, 61, 61), "cargador_o": (48, 49, 50), "visor": (44, 45, 48), "visor_o": (40, 41, 44), "lente": (58, 44, 70),
           "vivo": (182, 26, 32), "forro": (58, 56, 38), "laton": (196, 162, 88), "oreja": (186, 126, 97), "oreja_c": (138, 84, 64), "cuero": CUERO, "cuero_c": (22, 21, 21), **ROPA}
PLAIN = set(COLOURS) | base.PLAIN | {"piel_i", "piel_d", "puno_i", "puno_d", "cinto", "trincha", "trincha_l", "cuello_i", "cuello_d", "cuello_i_l", "cuello_d_l", "hombrera_i", "hombrera_d", "hombrera_i_l", "hombrera_d_l"}
PARTES = dict(base.PARTES, pierna="tronco", piel="brazo", puno="brazo", cinto="tronco", trincha="tronco", cuello="tronco", hombrera="tronco", chapiri="cabeza", borla="cabeza", cartu="tronco", funda="tronco", lona="tronco", contera="tronco", chapa="tronco")

def emblema(oro=(214, 170, 66, 255), n=10):
    """Emblema de la Legion, simplificado: alabarda de pie, arcabuz y ballesta cruzados y corona en el centro."""
    im = Image.new("RGBA", (30 * n, 40 * n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = lambda *a: [(x * n, y * n) for x, y in a]; g = int(1.9 * n); d.line(P((15, 3), (15, 38)), fill=oro, width=g); d.line(P((3, 31), (26, 9)), fill=oro, width=g + n // 2); d.line(P((27, 31), (4, 9)), fill=oro, width=g + n // 2)
    d.polygon(P((15, 1), (17.5, 8), (15, 10), (12.5, 8)), fill=oro); d.polygon(P((14, 6), (8, 3), (7, 12), (14, 10)), fill=oro); d.polygon(P((3, 29), (0, 36), (6, 37), (9, 29)), fill=oro); d.arc(P((16, 20), (31, 36))[0] + P((16, 20), (31, 36))[1], -10, 120, fill=oro, width=g); d.polygon(P((9, 15), (21, 15), (20, 22), (10, 22)), fill=oro); return im
def parche_manga():
    """Escudo de la manga derecha: rojo con el emblema dorado."""
    n = 10; im = Image.new("RGBA", (40 * n, 48 * n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = lambda g: [(x * n, y * n) for x, y in ((g, g), (40 - g, g), (40 - g, 28), (36 - g * .6, 38 - g * .4), (20, 47.5 - g), (4 + g * .6, 38 - g * .4), (g, 28))]; d.polygon(f(0), fill=(214, 172, 74, 255)); d.polygon(f(2.4), fill=(158, 24, 30, 255)); e = emblema((232, 196, 96, 255)).resize((25 * n, 33 * n), Image.LANCZOS); im.alpha_composite(e, (7 * n + n // 2, 6 * n)); return im
def parche_pecho():
    """Parche del pecho: fondo negro con la bandera."""
    n = 10; im = Image.new("RGBA", (60 * n, 30 * n), (26, 25, 26, 255)); d = ImageDraw.Draw(im); d.rectangle([5 * n, 5 * n, 55 * n, 25 * n], fill=(184, 28, 34, 255)); d.rectangle([5 * n, 10 * n, 55 * n, 20 * n], fill=(238, 190, 44, 255)); return im
def pepito():
    """Distintivo colgado del bolsillo: cuero con el escudo."""
    n = 10; im = Image.new("RGBA", (20 * n, 32 * n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.polygon([(x * n, y * n) for x, y in ((6, 0), (14, 0), (13, 7), (20, 17), (13, 28), (10, 32), (7, 28), (0, 17), (7, 7))], fill=(150, 78, 38, 255)); d.polygon([(x * n, y * n) for x, y in ((5, 10), (15, 10), (15, 19), (10, 25), (5, 19))], fill=(226, 218, 200, 255)); d.rectangle([5 * n, 10 * n, 10 * n, 16 * n], fill=(176, 34, 36, 255)); d.rectangle([10 * n, 16 * n, 15 * n, 20 * n], fill=(206, 168, 60, 255)); d.rectangle([8 * n, 5 * n, 12 * n, 9 * n], fill=(120, 124, 130, 255)); return im
DIB = {}
def pega(T, k, f, P, c, a, b, ancho, m):
    """Pega un dibujo en el plano (a, b) con centro c."""
    im = DIB.setdefault(k, f()); alto = ancho * im.height / im.width; col, al = muestra(im, ((P - c) @ a) / ancho + .5, .5 - ((P - c) @ b) / alto); return mezcla(T, col, al * m)
def tela(P, color, semilla, e=(6.5, 6.5, 2.6), f=.15): return np.array(color, float) * (1 + f * ruido(P, e, semilla, 3) + .035 * ruido(P, (.45, .45, .45), semilla + 1, 1))[..., None]
def cuero(P, color=CUERO, brillo=.20): return np.array(color, float) * (1 + brillo * np.clip(ruido(P, (2.2, 2.2, 2.2), 71, 2), -.6, 1))[..., None]
def escote(x, z): return 3.25 * np.clip((z - PICO[2]) / 9.0, 0, 1.15) ** .85 - np.abs(x - PICO[0])

def pinta(kind, P, Q, N, luz):
    """Color de cada punto. P: posicion; N: normal suave."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; nx, ny, nz = N[..., 0], N[..., 1], N[..., 2]; k = kind.split("_")[0]; fr, es = np.clip(-ny * 5 + .3, 0, 1), np.clip(ny * 5 + .3, 0, 1)
    if k == "torso":
        T = tela(P, CAMISA, 31); cx = x + .9; an = np.abs(cx); T = oscurece(T, fr * raya(cx, .75, .12) * (z > Z1) * (z < PICO[2] + 1), .42); T = T * np.where(fr * (np.abs(cx) < .75) * (z < PICO[2]) > .5, 1.04, 1.0)[..., None]      # tapeta de la camisa
        for b in np.arange(77.0, 92, 4.6): T = mezcla(T, (70, 104, 92), fr * np.clip((.36 - np.hypot(cx, z - b)) * 7, 0, 1))
        for s in (1, -1):                                         # bolsillos del pecho con tapa de pico y boton
            u = cx * s - 5.2; zp = 91.2; B = fr * (np.abs(u) < 3.1) * (z < zp) * (z > 81.2); pico = zp - 2.5 - .8 * np.clip(1 - np.abs(u) / 3.1, 0, 1); borde_ = np.maximum(raya(np.abs(u), 3.1, .13), raya(z, 81.2, .15)) * (np.abs(u) < 3.25) * (z < zp) * (z > 81.05); T = oscurece(T, fr * borde_, .34); T = T * np.where(B * (z > pico) > .5, 1.06, 1.0)[..., None]; T = oscurece(T, B * raya(z, pico - .1, .17), .52); T = oscurece(T, fr * (np.abs(u) < 3.1) * raya(z, zp, .12), .30); T = oscurece(T, B * raya(np.abs(u), .75, .10) * (z < pico), .2); T = mezcla(T, (70, 104, 92), fr * np.clip((.36 - np.hypot(u, z - pico - .75)) * 7, 0, 1))
        m = fr * np.clip((N @ v3(0, -1, 0) - .1) * 9, 0, 1); T = pega(T, "pecho", parche_pecho, P, v3(4.1, 0, 93.4), v3(1, 0, 0), v3(0, 0, 1), 4.6, m); T = pega(T, "pepito", pepito, P, v3(3.3, 0, 86.3), v3(1, 0, 0), v3(0, 0, 1), 2.3, m)
        T = oscurece(T, es * raya(z, 97.2 + .03 * an ** 2, .15) * (an < 11), .30); T = oscurece(T, es * raya(an, 1.1, .10) * (z < 97) * (z > Z1), .12)                                                 # canesu de la espalda
        d = escote(x, z); piel_ = np.clip(d * 5, 0, 1) * fr * (z < 103.5) * (y < 1.5); S_ = np.array(PIEL, float) * (1 + .05 * ruido(P, (2, 2, 2), 51))[..., None]; S_ = oscurece(S_, raya(x - PICO[0], 0, .35), .18); S_ = oscurece(S_, np.clip(.8 - d, 0, .8), .40); T = mezcla(T, S_, piel_)      # pecho al aire
        pant = np.clip((71.6 - z) * 4, 0, 1); T = mezcla(T, pantalon(P, N), pant); return T
    if k == "pierna": return pantalon(P, N)
    if k == "brazo": T = tela(P, CAMISA, 31, (3.6, 3.6, 3.6), .17); return T
    if k == "puno": l = kind[-1]; H, C = HOM[l], COD[l]; t = (P - H) @ uni(C - H); T = tela(P, CAMISA, 35, (3, 3, 3), .12) * 1.03; L = np.linalg.norm(C - H) * .60; T = oscurece(T, np.clip((L - 3.9 - t) * 3, 0, 1), .22); return oscurece(T, raya(t, L - .85, .10), .22)
    if k == "hombrera":
        T = tela(P, CAMISA, 38, (4, 4, 4), .08) * (.78 if kind.endswith("_l") else 1.05)
        if not kind.endswith("_l"): c, a, b = (v3(11.9, 4.0, 104.3), uni(v3(1, -.1, -.25)), v3(0, 1, 0)) if kind[-1] == "i" else (v3(-15.1, 4.7, 101.6), uni(v3(-1, 0, -.5)), v3(0, -1, 0)); T = pega(T, "hombro", lambda: emblema((224, 180, 66, 255)), P, c, b, a, 2.0, 1.0); T = mezcla(T, (70, 104, 92), np.clip((.36 - np.hypot((P - c) @ a + 3.9, (P - c) @ b)) * 7, 0, 1))
        return T
    if k == "cuello": T = tela(P, CAMISA, 38, (4, 4, 4), .08) * (.80 if kind.endswith("_l") else 1.05); return T
    if k == "piel":
        l = kind[-1]; H, C, M = HOM[l], COD[l], MUN[l]; f = uni(M - C); T = np.array(PIEL, float) * (1 + .07 * ruido(P, (2.6, 2.6, 2.6), 52))[..., None]; t = (P - C) @ f; u = (P - H) @ uni(C - H); lad = uni(np.cross(uni(C - H), f)); w = np.arctan2(N @ lad, N @ np.cross(lad, f))
        T = oscurece(T, raya(u, np.linalg.norm(C - H) * .60 + .2, .9) * np.clip(2 - t, 0, 1), .34); T = oscurece(T, np.clip((1.2 - np.abs(w - .5)) * 1.5, 0, 1) * raya(np.sin(w * 2 + t * .12), .0, .30) * np.clip(t / 3, 0, 1), .10); T = oscurece(T, np.clip((-(N @ v3(0, 0, 1)) - .2) * 1.2, 0, 1), .16); T = mezcla(T, PELO, np.clip(ruido(P, (.35, .35, 1.1), 53, 1) - .25, 0, 1) * np.clip(t / 2, 0, 1) * .22); return T
    if k == "mano":
        T = np.array(PIEL, float) * (.98 + .06 * ruido(P, (1.6, 1.6, 1.6), 54))[..., None]; l = kind[-1]; f = uni(MUN[l] - COD[l]); lad = uni(np.cross(uni(COD[l] - HOM[l]), f)); t = (P - MUN[l]) @ f; u = (P - MUN[l]) @ lad; v = (P - MUN[l]) @ np.cross(lad, f); T = oscurece(T, np.clip((t - 4.6) * 1.2, 0, 1) * raya((v + 20) % 1.75, .87, .10), .20); return oscurece(T, raya(t, 4.4, .3), .10)
    if k == "cinto":
        w = np.degrees(np.arctan2(x - EJE[0], -(y - EJE[1]))); T = cuero(P); T = oscurece(T, raya(np.abs(z - (Z0 + Z1) / 2), (Z1 - Z0) / 2 - .35, .10) * (np.abs(nz) < .6), .35); T = mezcla(T, (86, 84, 84), raya(z, Z1 - .8, .35) * (np.abs(nz) < .6) * .30)
        for g in (34, -34, 98, -98, 176): d = (w - g + 180) % 360 - 180; m = (np.abs(nz) < .7) * np.clip((6.2 - np.abs(d)) * .9, 0, 1); T = mezcla(T, tela(P, PANTALON, 31, f=.1), m); T = oscurece(T, raya(np.abs(d), 6.0, .55) * (np.abs(nz) < .7), .45); T = mezcla(T, (72, 104, 84), np.clip((.34 - np.hypot(d * .16, z - Z0 - .75)) * 7, 0, 1))      # trabillas del pantalon, con su boton
        return T
    if k == "trincha": T = cuero(P); return T * (.8 if kind.endswith("_l") else 1.0)
    if k in ("bota", "cana"): return botas(k, P, N)
    if k == "chapiri": return pinta_chapiri(P, N)
    if k == "borla": a = np.arctan2(x - BORLA[0], -(y - BORLA[1] + .35)); T = np.empty(P.shape); T[:] = ROPA["borla"]; T = oscurece(T, (z < 116.9) * (np.sin(a * 13 + .6 * np.sin(z * 3)) > .25), .36); T = oscurece(T, raya(z, 116.9, .22), .45); return T * (1 + .14 * np.clip((z - 115.4) / 3, -.6, 1))[..., None]
    if k in ("cartu", "funda", "lona", "contera", "chapa", "hebilla"): return pieza(kind, P, N)
    if k == "cabeza": return cabeza(P, N)
    raise KeyError(kind)

def pantalon(P, N):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; nx, ny = N[..., 0], N[..., 1]; T = tela(P, PANTALON, 33, (6.5, 6.5, 2.2), .17); s = np.where(x > -.5, 1, -1); cx = np.where(z > 45, 8.4, 10.4) * s; fr, es = np.clip(-ny * 5 + .3, 0, 1), np.clip(ny * 5 + .3, 0, 1); lat = np.clip((nx * s - .45) * 5, 0, 1)
    T = oscurece(T, lat * raya(y, -.6, .12), .36); T = oscurece(T, lat * raya(y, -.35, .10), -.12)                                                                 # costura del costado
    T = T * (1 + .07 * fr * raya(x - cx * 1.0, 0, .5) * (z < 60))[..., None]                                                                                       # raya planchada
    b = (x * s - 12.2) * .55 + (z - 64.5) * .28; T = oscurece(T, (z > 60.2) * (z < 69.6) * (y < -2) * raya(y + 6.2 + (69.6 - z) * -.42, 0, .22) * (np.abs(x + .5) > 5), .55)                                # boca del bolsillo, en diagonal
    T = oscurece(T, es * (z > 54.5) * (z < 65.6) * np.maximum(np.maximum(raya(np.abs(x + .5), 3.6, .14), raya(np.abs(x + .5), 10.6, .14)), raya(z, 54.6, .15) * (np.abs(np.abs(x + .5) - 7.1) < 3.6)), .30); ta = es * (np.abs(np.abs(x + .5) - 7.1) < 3.6) * (z > 62.2) * (z < 65.6); T = T * np.where(ta > .5, 1.06, 1.0)[..., None]; T = oscurece(T, es * (np.abs(np.abs(x + .5) - 7.1) < 3.6) * np.maximum(raya(z, 62.2, .18), raya(z, 65.6, .14)), .48); T = mezcla(T, (72, 104, 84), es * np.clip((.36 - np.hypot(np.abs(x + .5) - 7.1, z - 63.2)) * 7, 0, 1))      # bolsillos de atras con tapa
    T = oscurece(T, fr * raya(x + .7 - .03 * (70 - z), 0, .13) * (z > 58), .45); T = oscurece(T, es * raya(x, -.3, .13) * (z > 54), .35)                            # bragueta y costura de atras
    ab = np.clip((21.5 - z) / 5, 0, 1); T = oscurece(T, ab * np.clip(.5 + .5 * np.sin((x * 1.2 + y * .9) * 1.9 + 1.5 * ruido(P, (3, 3, 3), 45)), 0, 1), .20); T = oscurece(T, raya(z, 41.5 + .5 * np.sin(x * 1.3), .5) * np.clip(ny, 0, 1), .16); return T      # fruncido en los bajos
def botas(k, P, N):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; nx, ny, nz = N[..., 0], N[..., 1], N[..., 2]; s = np.where(x > 0, 1, -1); T = np.array((40, 38, 38), float) * (1 + .22 * np.clip(ruido(P, (2.4, 2.4, 3.2), 72, 2), -.7, 1))[..., None]; L = (118, 116, 114)
    if k == "cana":
        d = np.clip((-ny - .55) * 6, 0, 1); T = mezcla(T, (20, 19, 19), d * .7); T = mezcla(T, (64, 62, 60), d * (((z + .25 * (x - 11.5 * s)) % 1.9) < .5)); T = oscurece(T, raya(z, 14.6, .22), .5); T = oscurece(T, raya(z, 12.6, .14) * (1 - d), .4); T = mezcla(T, L, np.clip((nx * s - .55) * 1.4, 0, 1) * np.clip(1 - np.abs(z - 8) / 6, 0, 1) * .20)
    else:
        T = mezcla(T, (22, 21, 21), z < .9); T = mezcla(T, (70, 68, 66), raya(z, 1.0, .14)); emp = np.clip((nz - .35) * 5, 0, 1) * (y < 0) * (y > -6); T = mezcla(T, (54, 52, 51), emp * (((y + 20) % 1.9) < .5) * (np.abs(x - (13.6 - y * .12) * s) < 1.7)); T = oscurece(T, raya(y, -7.6, .16) * (z > 1), .4); T = mezcla(T, L, np.clip((-8.6 - y) * .9, 0, 1) * np.clip(nz * 1.6, 0, 1) * .36)      # puntera lustrada
    return T
def pieza(kind, P, N):
    k0 = kind.split("_")[0]; C = {"cartu": ("cartu_i", "cartu_d")}.get(k0, (k0 if k0 != "lona" else "tahali",)); c = min((CAJAS[q] for q in C), key=lambda q: float(np.median(np.linalg.norm(P - q[0], axis=-1)))) if k0 != "hebilla" else None
    if k0 == "hebilla": return np.broadcast_to(np.array((24, 23, 23), float), P.shape).copy()                                                                      # suela
    o, n, a, up, (h, w, al) = c; u, v, f = (P - o) @ a, (P - o) @ up, np.clip((N @ n - .3) * 5, 0, 1)
    if k0 == "cartu":                                             # cartuchera: tapa curva, correilla y pasador
        T = cuero(P, (38, 36, 36)); tap = 1.1 - 1.5 * np.clip(1 - (u / w) ** 2, 0, 1); T = T * np.where(f * (v > tap) > .5, 1.14, 1.0)[..., None]; T = oscurece(T, f * raya(v, tap - .05, .20), .55); T = oscurece(T, f * np.maximum(raya(np.abs(u), w - .75, .12), raya(np.abs(v), al - .75, .12)), .38); T = mezcla(T, (20, 19, 19), f * raya(np.abs(u), .78, .10) * (v < tap + 1) * (v > -4)); T = mezcla(T, (186, 154, 86), f * np.clip((.38 - np.hypot(u, v + 2.5)) * 7, 0, 1)); return mezcla(T, (98, 96, 96), f * raya(v, al - 1.1, .5) * .25)
    if k0 == "chapa": T = np.array(ROPA["chapa"], float) * (1 + .10 * ruido(P, (.9, .9, .9), 73))[..., None]; T = oscurece(T, f * np.maximum(raya(np.abs(u), w - .28, .09), raya(np.abs(v), al - .28, .09)), .45); return pega(T, "chapa", lambda: emblema((96, 66, 26, 255)), P, o, a, up, 2.5, f)
    T = np.array(ROPA[k0], float) * (1 + .08 * ruido(P, (1.4, 1.4, 1.4), 74))[..., None]
    if k0 == "lona": T = oscurece(T, ((v % .5) < .2), .16); T = mezcla(T, (40, 40, 38), f * np.clip((.24 - np.hypot(np.abs(u) - .6, v + al - .6)) * 7, 0, 1))
    if k0 == "funda": T = mezcla(T, (42, 41, 40), v > al - 1.7); T = oscurece(T, raya(v, al - 1.75, .14), .4); T = oscurece(T, f * raya(np.abs(u), w - .28, .08), .28)
    return T
def pinta_chapiri(P, N):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; T = tela(P, CHAPIRI, 37, (4, 4, 3), .09) * (1 + .05 * ruido(P, (.35, .35, .35), 39, 1))[..., None]; w = np.degrees(np.arctan2(x - CB[0], -(y - CB[1]))); a = ceñido(0)[0][1]; b = ceñido(math.pi)[0][1]; g_ = ANG[-1][::-1] + ANG[1][1:]; zb = np.interp(w, np.degrees(g_), [ceñido(t)[0][2] for t in g_]); u = np.clip((y - a) / (b - a), 0, 1); zt = np.interp(u, np.linspace(0, 1, 11), [cima(t)[0] for t in np.linspace(0, 1, 11)]); v = (z - zb) / (zt - zb); par = np.abs(N[..., 2]) < .75
    vu = np.interp(u, np.linspace(0, 1, 11), [vuelta(t) for t in np.linspace(0, 1, 11)]); T = T * np.where(par & (v > vu), .88, 1.0)[..., None]; T = oscurece(T, par * raya(v, vu + .05, .035), .25); T = oscurece(T, par * raya(z - zb, .35, .10), .30)                                     # el gorro asoma, mas hundido, por encima de la vuelta
    T = oscurece(T, (~par) * np.clip(1 - np.abs(x + 1.45) / 1.1, 0, 1), .42)
    g = math.radians(19); d = v3(math.sin(g), -math.cos(g), 0); return pega(T, "gorro", lambda: emblema((224, 178, 62, 255)), P, v3(CB[0], CB[1], 116.5) + d * 6, v3(math.cos(g), math.sin(g), 0), v3(0, 0, 1), 1.95, (N @ d > .35) * (((P - v3(CB[0], CB[1], 0)) @ d) > 3) * 1.0)      # emblema dorado, en el lado izquierdo
base_cara = base.cara
def cabeza(P, N):
    """Cara de boinas.py con la piel tostada, el pelo rapado y barba cerrada."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; T = base_cara(P, N) * (np.array(PIEL, float) / np.array(base.PIEL, float)) ** .9; c = x + 1.75; a = np.abs(c); ny = N[..., 1]
    arr = np.interp(y, [-5.5, -4.0, -1.0, 1.0, 2.0], [108.35, 107.9, 108.9, 110.6, 112.2]); m = np.clip((arr - z) * 2.4, 0, 1) * np.clip((z - 103.9) * 1.6, 0, 1) * np.clip((2.1 - y) * 1.6, 0, 1); big = np.clip((.50 - np.abs(z - 108.05 + .12 * a)) * 5, 0, 1) * (a < 2.3) * (y < -3.5); boca = np.clip((1 - (c / 1.45) ** 2 - ((z - 107.05) / .52) ** 2) * 3, 0, 1) * (y < -3)
    b = np.maximum(m, big) * (1 - boca * .9); T = mezcla(T, PELO, np.clip((.24 - np.abs(z - 113.22 + .16 * np.maximum(0, a - 2.0) ** 2)) * 6, 0, 1) * (a > .7) * (a < 3.0) * np.clip((-ny - .05) * 5, 0, 1) * .85); return mezcla(T, np.array((48, 35, 28), float) * (1 + .35 * ruido(P, (.4, .4, .9), 55, 1))[..., None], b * .90)

def sin_parche(T, P, N, _):
    """La manga izquierda no lleva nada; el parche de la derecha se pinta en extra."""
    return T
@functools.lru_cache(None)
def ejes_manga():
    P, N, W, T, Z = soldado(); H, C = HOM["d"], COD["d"]; e = uni(C - H); m = H + e * 4.6; fuera = v3(-.93, .05, .30); fuera = uni(fuera - e * (fuera @ e)); return fuera, np.cross(-e, fuera), -e, m + fuera * 4
def extra(img, d, charts, density, to_px):
    """La misma pasada que boinas.py, con el soldado, la pintura y los colores de este archivo."""
    def pinta_(kind, P, Q, N, luz):
        T = pinta(kind, P, Q, N, luz)
        if kind == "brazo_d": n, a, b, c = ejes_manga(); T = pega(T, "manga", parche_manga, P, c, a, b, 4.3, (N @ n > .25) * (((P - c) @ n) > -4) * 1.0)
        return T
    cambios = dict(soldado=soldado, pinta=pinta_, costado_arma=costado_arma, COLOURS={k: v for k, v in COLOURS.items() if k not in ROPA}, PARTES=PARTES, pon_bandera=sin_parche, PELO=(112, 80, 62)); antes = {k: getattr(base, k) for k in cambios}
    try: [setattr(base, k, v) for k, v in cambios.items()]; base.extra(img, d, charts, density, to_px)
    finally: [setattr(base, k, v) for k, v in antes.items()]
