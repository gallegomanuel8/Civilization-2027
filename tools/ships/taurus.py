"""Misil de crucero Taurus KEPD 350 del Ejercito del Aire y del Espacio, para tools/shipgen.py.

Modelo nuevo, hecho de cero, en configuracion de vuelo: alas abiertas y tomas de aire sin tapa, como en las fotos de lanzamientos reales.
El misil guiado del juego base no esta en el mod, asi que no se puede copiar su esqueleto: este modelo usa el del F-35 de la plantilla (todo el misil va a
  bone_BODY) con sus animaciones de vuelo nivelado, y los efectos y la maquina de estados del misil guiado de serie (ver repaint_units.py).

Todo se da en metros: x (+ = izquierda del misil), d = distancia hacia atras desde la punta del morro y h = altura sobre el vientre.
Escala: 41,4 unidades por metro con Scale .09. Con ella la tobera queda donde el juego pone la estela del misil guiado (10 unidades detras del hueso y 1 por encima).
Medidas: diez fotos resueltas a la vez (error medio de 0,5 a 1,4 cm), con la longitud (5,1 m), la anchura (1,08 m, entre puntas de aletas), la altura (0,805 m) y
  la envergadura (2,06 m) publicadas por la Bundeswehr. El ala abierta sale de una sola foto en vuelo y de la flecha publicada (60 grados).
Pintura: la del misil de combate del Ala 12 (gris claro, banda amarilla de cabeza de guerra real y rotulos ocres). Los de pruebas van en verde.
"""
import math
from PIL import Image, ImageDraw, ImageFont
import shipgen as sg
from scaneagle import Capa

M, MORRO, Z0 = 41.4, -107.1, 37.6
def Q(x, d, h): return (x * M, MORRO + d * M, Z0 + h * M)
def m3(p): return (p[0] / M, (p[1] - MORRO) / M, (p[2] - Z0) / M)
def cara(S, P, kind, c, chart=None, liso=False):
    """Poligono plano en metros. c: punto interior (para orientar la cara hacia fuera)."""
    P = [Q(*p) for p in P]; L = []
    for p in P:
        if not L or math.dist(p, L[-1]) > 1e-3: L.append(p)
    if len(L) > 2 and math.dist(L[0], L[-1]) < 1e-3: L.pop()
    if len(L) < 3: return
    n = sg.cross(sg.sub(L[1], L[0]), sg.sub(L[2], L[0]))
    if sg.dot(n, n) < 1e-9: return
    S.face(L, kind, Q(*c), chart=chart); S.faces[-1]["bone_name"] = "bone_BODY"
    if liso: S.faces[-1]["liso"] = True
def med(P): return tuple(sum(p[i] for p in P) / len(P) for i in range(3))
def interp(T, d):
    if d <= T[0][0]: return T[0][1]
    for a, b in zip(T, T[1:]):
        if d <= b[0]: return a[1] + (b[1] - a[1]) * (d - a[0]) / (b[0] - a[0])
    return T[-1][1]
def curva(T, d):
    """Interpolacion suave (Hermite monotona) de una tabla."""
    if d <= T[0][0]: return T[0][1]
    if d >= T[-1][0]: return T[-1][1]
    k = next(i for i in range(len(T) - 1) if d <= T[i + 1][0]); s = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(T, T[1:])]
    m = lambda i: s[0] if i == 0 else s[-1] if i == len(T) - 1 else 0 if s[i - 1] * s[i] <= 0 else 2 * s[i - 1] * s[i] / (s[i - 1] + s[i])
    H = T[k + 1][0] - T[k][0]; t = (d - T[k][0]) / H; return T[k][1] * (2 * t ** 3 - 3 * t * t + 1) + m(k) * H * (t ** 3 - 2 * t * t + t) + T[k + 1][1] * (3 * t * t - 2 * t ** 3) + m(k + 1) * H * (t ** 3 - t * t)
def tubo(S, a, b, r, kind, seg=8, r1=None, tapas=True):
    ax = sg.norm(sg.sub(b, a)); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); r1 = r if r1 is None else r1; c = med([a, b])
    A, B = [[tuple(p[i] + g * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / seg for k in range(seg))] for p, g in ((a, r), (b, r1))]
    for k in range(seg): cara(S, [A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k]], kind, c, None, True)
    if tapas: r > .002 and cara(S, A, kind, c, None, True); r1 > .002 and cara(S, B, kind, c, None, True)

# ----------------------------------------------------------------------------- cuerpo
XS = [(0, .004), (.012, .030), (.03, .056), (.05, .078), (.10, .117), (.15, .148), (.23, .187), (.30, .218), (.46, .274), (.60, .316), (.75, .348), (.93, .374), (1.1, .382), (3.36, .382), (3.60, .345), (3.90, .305), (4.10, .295), (4.40, .290), (4.60, .272),
      (4.80, .238), (4.95, .202), (5.04, .174), (5.09, .155)]                            # semiancho mayor (arista alta del costado)
XB = [(0, .004), (.03, .046), (.05, .064), (.15, .118), (.30, .174), (.46, .218), (.60, .250), (.75, .275), (.93, .295), (1.1, .300), (3.36, .300), (3.60, .285), (3.90, .262), (4.10, .255), (4.40, .250), (4.60, .232), (4.80, .200), (4.95, .168), (5.04, .146), (5.09, .130)]
HC = [(0, .352), (.02, .361), (.05, .372), (.17, .400), (.28, .427), (.33, .438), (.48, .461), (.62, .472), (.80, .476), (.945, .477), (3.35, .477), (3.75, .474), (4.17, .460), (4.57, .438), (4.72, .417), (4.85, .391), (4.97, .364), (5.04, .347), (5.09, .334)]     # lomo
CAE = [(0, .004), (.02, .014), (.06, .034), (.13, .050), (.20, .046), (.35, .033), (.60, .018), (.95, .005), (3.4, .004), (4.1, .008), (4.6, .016), (5.09, .010)]       # lo que baja el lomo hasta la arista
HB = [(0, .112), (.02, .088), (.05, .077), (.10, .077), (.16, .083), (.24, .079), (.35, .063), (.50, .041), (.70, .013), (.84, .003), (.945, 0), (4.25, .002), (4.42, .014), (4.57, .044), (4.76, .084), (4.90, .118), (5.02, .150), (5.09, .164)]      # vientre
CX = [(0, .001), (.05, .022), (.15, .045), (.35, .062), (.60, .058), (.95, .036), (3.35, .036), (3.62, .062), (3.90, .088), (4.05, .080), (4.44, .040), (4.67, .030), (5.09, .040)]       # esquina alta: redondeo en el deposito y chaflan en la cola
CH = [(0, .010), (.05, .050), (.15, .060), (.35, .060), (.60, .052), (.95, .036), (3.35, .036), (3.62, .070), (3.90, .092), (4.05, .072), (4.44, .026), (4.67, .020), (5.09, .040)]
BX = [(0, .001), (.05, .020), (.30, .034), (3.36, .034), (3.62, .060), (3.90, .084), (4.10, .070), (4.35, .040), (5.09, .040)]       # esquina baja
BH = [(0, .008), (.05, .022), (.30, .034), (3.36, .030), (3.62, .062), (3.90, .088), (4.10, .070), (4.35, .034), (5.09, .038)]
RECTO = [(0, 0), (3.40, 0), (3.62, 1), (4.20, 1), (4.50, .3), (5.09, 0)]                # 0 = esquina redonda, 1 = chaflan plano
def cola(T): return [(d if d <= 4.3 else 4.3 + (d - 4.3) * .968,) + tuple(v) for d, *v in T]       # la cola acaba en 5,065: asi cuadra con las dos fotos de perfil
XS, XB, HC, CAE, HB, CX, CH, BX, BH = [cola(T) for T in (XS, XB, HC, CAE, HB, CX, CH, BX, BH)]; FIN = 5.065
NE = 5
def esquina(a, c, b, rec):
    """Del punto a al b pasando cerca de la esquina c: arco (Bezier) o chaflan recto."""
    o = []
    for k in range(NE):
        t = k / (NE - 1); q = tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * c[i] + t * t * b[i] for i in (0, 1)); r = tuple(a[i] + (b[i] - a[i]) * t for i in (0, 1)); o.append(tuple(q[i] * (1 - rec) + r[i] * rec for i in (0, 1)))
    return o
def media(d):
    """Mitad izquierda de la seccion, del centro del lomo al centro del vientre: (x, h)."""
    xs, xb, hc, hb = curva(XS, d), curva(XB, d), curva(HC, d), curva(HB, d); hs = hc - curva(CAE, d); cx, ch, bx, bh = min(curva(CX, d), xs * .8), curva(CH, d), min(curva(BX, d), xb * .8), curva(BH, d); r = interp(RECTO, d)
    lado = lambda h: xb + (xs - xb) * (h - hb) / (hs - hb)
    alta = esquina((xs - cx, hs + (hc - hs) * (cx / xs) * .5), (xs, hs), (lado(hs - ch), hs - ch), r); baja = esquina((lado(hb + bh), hb + bh), (xb, hb), (xb - bx, hb), r)
    a, b = alta[-1], baja[0]; x0, h0 = alta[0]
    return [(0, hc), (x0 * .34, hc + (h0 - hc) * .20), (x0 * .68, hc + (h0 - hc) * .55)] + alta + [tuple(a[i] + (b[i] - a[i]) * t for i in (0, 1)) for t in (.125, .25, .375, .5, .625, .75, .875)] + baja + [(baja[-1][0] * .5, hb), (0, hb)]
HD = .152; RD = .060                                                                    # buscador infrarrojo: altura del centro y radio
DP = .078                                                                               # donde la proa empalma con el resto del cuerpo
def anillo(d): P = media(d); return [(x, d, h) for x, h in P] + [(-x, d, h) for x, h in P[-2:0:-1]]
def quilla(x, h):
    """Profundidad de la proa en cuña, sin el buscador: cuanto retrocede la piel en (x, h)."""
    inv = lambda T, v: interp(sorted((b, a) for a, b in T if a <= .16), v)
    x = abs(x); t = inv(HC, h + .55 * x) if h > .30 else 0; v = inv([(a, -b) for a, b in HB if a < .06], -h) if h < .112 else 0
    return max(inv(XS, x), t, v)
def proa(S):
    """Piel de la proa: del cerco del buscador, hundido, al filo en cuña. Va en abanico alrededor del buscador."""
    R = anillo(DP); n = len(R); TS = (0, .10, .22, .36, .52, .68, .84, 1); L = []
    for x, _, h in R:
        w = math.atan2(h - HD, x); cx, ch = RD * 1.06 * math.cos(w), HD + RD * 1.06 * math.sin(w); dc = .047 + .010 * math.sin(w); g1 = max(quilla(x, h), 1e-3); l = []
        for t in TS:
            a, b = cx + (x - cx) * t, ch + (h - ch) * t; s = min(1, math.hypot(a - cx, b - ch) / (.030 + .018 * max(0, math.sin(w)))); s = s * s * (3 - 2 * s)
            g = quilla(a, b) * (1 + (DP / g1 - 1) * t ** 3); l.append((a, DP if t == 1 else dc + (min(g, DP) - dc) * s, b))
        L.append(l)
    for i in range(n):
        A, B = L[i], L[(i + 1) % n]
        for k in range(len(TS) - 1): [cara(S, t, "gris", (0, .6, .24), "proa") for t in ([A[k], A[k + 1], B[k + 1]], [A[k], B[k + 1], B[k]])]
EST = [q[0] for q in cola([(d,) for d in (.078, .092, .115, .145, .18, .22, .26, .30, .35, .40, .46, .53, .60, .68, .76, .85, .945, 1.1, 1.5, 2.1, 2.7, 3.2, 3.36, 3.46, 3.54, 3.62, 3.72, 3.82, 3.90, 3.98, 4.06, 4.15, 4.25, 4.35, 4.44, 4.52, 4.60, 4.68, 4.76, 4.83, 4.90, 4.96, 5.01, 5.05, 5.075, 5.09)])]; EST[-1] = FIN
def zona(t, c, n=None):
    n = sg.cross(sg.sub(t[1], t[0]), sg.sub(t[2], t[0])); n = sg.norm(n) if sg.dot(n, n) > 1e-16 else (0, 0, 1); n = n if sg.dot(n, sg.sub(med(t), c)) >= 0 else sg.mul(n, -1)
    return "s" if n[2] > .70 else "b" if n[2] < -.75 else "i" if n[0] > 0 else "d"
def cuerpo(S):
    R = [anillo(d) for d in EST]; n = len(R[0])
    for A, B in zip(R, R[1:]):
        c = (0, (A[0][1] + B[0][1]) / 2, (A[0][2] + B[n // 2][2]) / 2 if A[0][1] > .1 else .24); c = (0, c[1] + (.20 if c[1] < .2 else 0), c[2])
        for k in range(n):
            j = (k + 1) % n
            for t in ([A[k], A[j], B[j]], [A[k], B[j], B[k]]): cara(S, t, "gris", c, "fus_" + zona(t, c))
def tobera(S):
    """Labio y conducto de salida del turborreactor."""
    A = anillo(FIN); c0 = med(A); k0 = .90; n = len(A); mete = lambda P, kx, kh, d: [(p[0] * kx, d, c0[2] + (p[2] - c0[2]) * kh) for p in P]; B = mete(A, .90, .86, FIN - .002)
    fuera = lambda t, kind, ch: cara(S, t, kind, (med(t)[0] * 3, med(t)[1] - .5, c0[2] + (med(t)[2] - c0[2]) * 3), ch)
    for k in range(n): j = (k + 1) % n; cara(S, [A[k], A[j], B[j], B[k]], "labio", (c0[0], 4.9, c0[2]), None, True)
    R = [B]
    for d, t in ((5.01, .15), (4.94, .5), (4.86, .9), (4.79, 1)):
        o = []
        for p in B: w = math.atan2(p[2] - c0[2], p[0]); q = (.078 * math.cos(w), d, c0[2] + .078 * math.sin(w)); o.append((p[0] * .96 * (1 - t) + q[0] * t, d, c0[2] + (p[2] - c0[2]) * .96 * (1 - t) + (q[2] - c0[2]) * t))
        R.append(o)
    for i, (P, T) in enumerate(zip(R, R[1:])):
        for k in range(n):
            j = (k + 1) % n; q = med([P[k], P[j], T[j], T[k]]); [cara(S, t, "conducto%d" % min(i, 2), (q[0] * 2.2, q[1], c0[2] + (q[2] - c0[2]) * 2.2), None, True) for t in ([P[k], P[j], T[j]], [P[k], T[j], T[k]])]
    cara(S, R[-1], "fondo", (0, 4.5, c0[2]), None, True); cono = [(.034 * math.cos(w), 4.791, c0[2] + .034 * math.sin(w)) for w in (2 * math.pi * k / 10 for k in range(10))]
    for k in range(10): cara(S, [cono[k], cono[(k + 1) % 10], (0, 4.86, c0[2])], "conducto0", (0, 4.78, c0[2]), None, True)
def buscador(S):
    """Cupula del buscador infrarrojo en la proa, con su aro."""
    c = (0, .064, HD); nv, nw = 6, 16; R = []
    for i in range(nv + 1):
        a = math.pi / 2 * i / nv * 1.08; R.append([(RD * math.sin(a) * math.cos(w), c[1] - RD * math.cos(a), HD + RD * math.sin(a) * math.sin(w)) for w in (2 * math.pi * k / nw for k in range(nw))])
    for A, B in zip(R, R[1:]):
        for k in range(nw): j = (k + 1) % nw; [cara(S, t, "cupula", c, None, True) for t in ([A[k], A[j], B[j]], [A[k], B[j], B[k]])]
    aro = [[(g * math.cos(w), (.047 + .010 * math.sin(w)) if d else .060, HD + g * math.sin(w)) for w in (2 * math.pi * k / nw for k in range(nw))] for g, d in ((RD * .985, 0), (RD * 1.06, 1))]
    for A, B in zip(aro, aro[1:]):
        for k in range(nw): j = (k + 1) % nw; q = med([A[k], A[j], B[j], B[k]]); cara(S, [A[k], A[j], B[j], B[k]], "aro", (q[0], 1.0, q[2]), None, True)

    for s in (1, -1):                                                                   # las dos ventanas del telemetro laser, una a cada lado de la proa
        p, e = (s * .050, .0268, .290), sg.norm((s * .60, -.80, 0)); tubo(S, tuple(p[i] - e[i] * .010 for i in range(3)), tuple(p[i] + e[i] * .0030 for i in range(3)), .0150, "aro", 14); tubo(S, p, tuple(p[i] + e[i] * .0040 for i in range(3)), .0115, "cristal", 14)
        for g, z, kind in ((1, .0030, "aviso0"), (.74, .0036, "aviso")):                # triangulo de aviso del laser
            T = [(.0375, .316), (.0665, .316), (.0520, .342)]; c = (sum(p[0] for p in T) / 3, sum(p[1] for p in T) / 3); T = [(c[0] + (p[0] - c[0]) * g, c[1] + (p[1] - c[1]) * g) for p in T]
            cara(S, [(s * (x + .6 * z), quilla(x, h) - .8 * z, h) for x, h in T], kind, (0, .3, .3), None, True)

# ----------------------------------------------------------------------------- silla de enganche, lomo y alas
SILLA = dict(A=(0, 1.342, .476), T0=(0, 1.600, .546), K=(.165, 1.890, .543), T=(.344, 2.104, .529), B=(.362, 1.960, .470), E=(.345, 2.320, .525), EB=(.366, 2.320, .470))
TRAS = [(.310, 2.47, .533), (.305, 2.68, .533), (.300, 2.95, .529), (.297, 3.25, .510), (.282, 3.50, .495), (.243, 3.72, .483), (.203, 3.90, .470)]       # borde de la tapa del lomo, que baja en rampa hacia la cola
def viva(P, i): return [(x, d, h + i * 3e-4) for x, d, h in P]        # tres decimas de milimetro: separa las facetas para que la luz no se funda de una a otra
def silla(S):
    for s in (1, -1):
        g = lambda p: (s * p[0], p[1], p[2]); P = {k: g(v) for k, v in SILLA.items()}; c = (0, 2.2, .40); z = "_i" if s > 0 else "_d"
        cara(S, viva([P["A"], P["T0"], P["K"]], 1), "faceta", c, "silla" + z); cara(S, viva([P["A"], P["K"], P["B"]], 1), "faceta", c, "silla" + z); cara(S, viva([P["K"], P["T"], P["B"]], 1), "faceta", c, "silla" + z)
        for t in ([P["B"], P["T"], P["E"]], [P["B"], P["E"], P["EB"]]): cara(S, viva(t, 2), "gris", (0, 2.1, .5), "sillal" + z)
        cara(S, viva([P["E"], P["EB"], g((.31, 2.47, .470)), g(TRAS[0])], 3), "gris", (0, 2.2, .5), "sillal" + z)
        BO = [P["T0"], P["K"], P["T"], P["E"]] + [g(p) for p in TRAS]; EJ = [(0, 1.600, .546), (0, 1.890, .546), (0, 2.104, .546), (0, 2.320, .545), (0, 2.47, .544), (0, 2.68, .543), (0, 2.95, .537), (0, 3.25, .516), (0, 3.50, .500), (0, 3.72, .486), (0, 3.90, .473)]
        for i in range(len(BO) - 1):
            for t in ([EJ[i], EJ[i + 1], BO[i + 1]], [EJ[i], BO[i + 1], BO[i]]): cara(S, t, "gris", (0, 2.5, 0), "chapa")
        for a, b in zip(BO[4:], BO[5:]): cara(S, viva([a, b, (b[0], b[1], .440), (a[0], a[1], .440)], 2), "gris", (0, 3.0, .45), "sillal" + z)
def enganches(S):
    """Dos argollas de cuelgue y el perno de delante."""
    tubo(S, (0, 1.697, .535), (0, 1.697, .583), .013, "acero", 8); tubo(S, (0, 1.697, .545), (0, 1.697, .556), .022, "acero", 8)
    for d in (2.158, 2.980):
        L = [(-.030, d, .535), (-.030, d, .592), (-.018, d, .607), (.018, d, .607), (.030, d, .592), (.030, d, .535)]
        for a, b in zip(L, L[1:]): tubo(S, a, b, .0095, "acero", 6)
U = (.4804, .8771); NL = (-.8771, .4804)                       # borde de ataque (flecha de 61 grados) y perpendicular, hacia atras y adentro
W2 = (1.032, 3.575); CU = .46                                  # punta del ala abierta (media envergadura publicada) y cuerda
def ala(S, s):
    def p(l, c, h): return (s * (W2[0] - U[0] * l + NL[0] * c), W2[1] - U[1] * l + NL[1] * c, h)        # l: metros desde la punta; c: desde el borde de ataque
    PERF = [(0, .5130, .5130), (.045, .5235, .5035), (.30, .5260, .5010), (.43, .5190, .5070), (CU, .5130, .5130)]; LS = [0, .35, .75, 1.15, 1.50]
    fin = lambda c, l: l if l < 1.49 else 1.50 + .36 * c / CU   # la raiz va recta, bajo la tapa del lomo
    for l0, l1 in zip(LS, LS[1:]):
        for (c0, a0, b0), (c1, a1, b1) in zip(PERF, PERF[1:]):
            for i, z in ((1, "alas"), (2, "alab")):
                A, B = (a0, a1) if i == 1 else (b0, b1); q = [p(fin(c0, l0), c0, A), p(fin(c1, l0), c1, B), p(fin(c1, l1), c1, B), p(fin(c0, l1), c0, A)]; m = med(q); [cara(S, t, "gris", (m[0], m[1], m[2] - (.5 if i == 1 else -.5)), z + ("_i" if s > 0 else "_d")) for t in (q[:3], [q[0], q[2], q[3]])]
    for (c0, a0, b0), (c1, a1, b1) in zip(PERF, PERF[1:]): cara(S, [p(0, c0, a0), p(0, c1, a1), p(0, c1, b1), p(0, c0, b0)], "canto", p(.2, .2, .513), None, True)
RAIZ = {1: [(.255, 3.865, .404), (.260, 4.365, .404)], -1: [(.232, 3.850, .074), (.230, 4.365, .054)]}; PUNTA = {1: [(.540, 4.045, .668), (.540, 4.307, .668)], -1: [(.540, 4.050, -.120), (.540, 4.307, -.120)]}
def aletas(S, s, v):
    """Aletas de cola en aspa, de fibra oscura: seccion en rombo alargado."""
    (ra, rb), (pa, pb) = RAIZ[v], PUNTA[v]; g = lambda p: (s * p[0], p[1], p[2]); e = sg.norm(sg.sub(pa, (ra[0], pa[1], ra[2]))); n = (e[2], 0, -e[0])      # normal de la aleta
    F = [(0, 0), (.16, 1), (.84, 1), (1, .12)]
    def sec(a, b, gr, lado): return [g(tuple(a[i] + (b[i] - a[i]) * f + n[i] * gr * k * lado for i in range(3))) for f, k in F]
    nom = "aleta%s_%s" % ("a" if v > 0 else "b", "i" if s > 0 else "d")
    for lado in (1, -1):
        A, B = sec(ra, rb, .015, lado), sec(pa, pb, .008, lado)
        for k in range(3): q = [A[k], A[k + 1], B[k + 1], B[k]]; m = med(q); o = g(tuple(m[0] * s * (1 if i == 0 else 0) if i == 0 else m[i] for i in range(3))); [cara(S, t, "aleta", tuple(m[i] - g(n)[i] * lado * .5 for i in range(3)), nom + ("f" if lado > 0 else "g")) for t in (q[:3], [q[0], q[2], q[3]])]
    P1, P2 = sec(pa, pb, .008, 1), sec(pa, pb, .008, -1); cara(S, P1 + P2[::-1][1:-1], "canto_a", g(ra), None, True); cara(S, [sec(ra, rb, .015, 1)[3], sec(ra, rb, .015, -1)[3], P2[3], P1[3]], "canto_a", g(med([ra, pa])), None, True)
    c = g(tuple(ra[i] + (rb[i] - ra[i]) * .55 for i in range(3))); eje = g(sg.mul(e, 1)); tubo(S, c, tuple(c[i] + eje[i] * .024 for i in range(3)), .022, "aro", 8)

# ----------------------------------------------------------------------------- tomas de aire
POD = [(3.20, .525, .367, .114), (3.28, .531, .369, .110), (3.40, .534, .368, .113), (3.50, .524, .361, .130), (3.60, .503, .352, .148), (3.70, .474, .339, .170), (3.80, .438, .322, .197), (3.90, .398, .302, .224), (4.00, .346, .281, .240), (4.10, .270, .258, .252)]      # d, borde de fuera, techo y suelo
NP = 11
def boca(d, mete=0.0):
    """Contorno de la gondola: media superelipse apoyada en el costado."""
    xo, a, b = [curva([(q[0], q[i]) for q in POD], d) for i in (1, 2, 3)]; hm, ry = (a + b) / 2, (a - b) / 2 - mete; xi = interp([(d_, x) for d_, x in XS], d) - .060; rx = xo - xi - mete; o = []
    for k in range(NP): w = -math.pi / 2 + math.pi * k / (NP - 1); c, q = math.cos(w), math.sin(w); o.append((xi + rx * abs(c) ** (2 / 3.0), hm + ry * math.copysign(abs(q) ** (2 / 2.4), q)))
    return o
def tomas(S, s):
    D = [q[0] for q in POD]; R = [[(s * x, d, h) for x, h in boca(d)] for d in D]; z = "pod_" + ("i" if s > 0 else "d")
    for A, B in zip(R, R[1:]):
        c = (s * .30, A[0][1], (A[0][2] + A[-1][2]) / 2)
        for k in range(NP - 1): [cara(S, t, "gris", c, z) for t in ([A[k], A[k + 1], B[k + 1]], [A[k], B[k + 1], B[k]])]
    A = R[0]; I = [(s * x, 3.203, h) for x, h in boca(3.20, .010)]
    for k in range(NP - 1): cara(S, [A[k], A[k + 1], I[k + 1], I[k]], "labio", (s * .45, 3.6, .24), None, True)
    J = [I] + [[(s * (abs(x) - t), d, h) for x, _, h in I] for d, t in ((3.31, .035), (3.45, .110))]
    for q, (A, B) in enumerate(zip(J, J[1:])):
        for k in range(NP - 1): m = med([A[k], A[k + 1], B[k + 1], B[k]]); [cara(S, t, "toma%d" % q, (m[0] + (m[0] - s * .38) * 3, m[1], .24 + (m[2] - .24) * 3), None, True) for t in ([A[k], A[k + 1], B[k + 1]], [A[k], B[k + 1], B[k]])]
    cara(S, J[-1], "toma2", (s * .4, 3.9, .24), None, True)
def antena(S):
    """Antena redonda blanca del lomo del morro."""
    d0, r = .279, .047; n = 18; b = math.atan2(.427 - .405, .28 - .19); R = [[(g * math.cos(w), d0 + g * math.sin(w) * math.cos(b), .4255 + z + g * math.sin(w) * math.sin(b)) for w in (2 * math.pi * k / n for k in range(n))] for g, z in ((r, -.010), (r, .002), (r * .85, .0055), (r * .4, .008))]
    for A, B in zip(R, R[1:]):
        for k in range(n): j = (k + 1) % n; cara(S, [A[k], A[j], B[j], B[k]], "blanco", (0, d0, .38), None, True)
    cara(S, R[-1], "blanco", (0, d0, .38), None, True)
def build():
    S = sg.Ship(); proa(S); cuerpo(S); tobera(S); buscador(S); silla(S); enganches(S); antena(S)
    for s in (1, -1): ala(S, s); tomas(S, s); aletas(S, s, 1); aletas(S, s, -1)
    return S
def normales(verts, corte=.80):
    """Luz suave: cada vertice promedia las caras vecinas que forman poco angulo con la suya."""
    G = {}
    for v in verts: G.setdefault(tuple(round(c, 2) for c in v["pos"]), []).append(v)
    for g in G.values():
        N = list({tuple(round(c, 4) for c in v["normal"]) for v in g})
        for v in g: n = v["normal"]; v["_n"] = sg.norm(tuple(map(sum, zip(*[m for m in N if sg.dot(m, n) > corte])))) if len(N) > 1 else n
    for v in verts: v["normal"] = v.pop("_n")

# ----------------------------------------------------------------------------- pintura
GRIS = (168, 175, 180); AMARILLO = (240, 196, 40); OCRE = (176, 128, 52); JUNTA = (84, 90, 96, 190); NEGRO, BLANCO = (28, 29, 31), (226, 228, 226)
COLOURS = {"gris": GRIS, "faceta": GRIS, "canto": (150, 156, 160), "labio": (132, 138, 142), "aleta": (58, 61, 65), "canto_a": (82, 86, 90), "cupula": (24, 25, 34), "cristal": (38, 46, 72), "aviso": (238, 192, 40), "aviso0": (60, 54, 34), "aro": (120, 125, 129), "acero": (142, 140, 130), "hueco": (74, 78, 82), "blanco": (232, 233, 230),
           "conducto0": (96, 92, 86), "conducto1": (62, 59, 56), "conducto2": (40, 38, 37), "fondo": (26, 25, 25), "toma0": (88, 92, 96), "toma1": (48, 50, 53), "toma2": (22, 23, 25)}
PLAIN = set(COLOURS); GRIME = .2
BANDA = (1.246, 1.350)
def letrero(C, lineas, d0, h0, alto, largo, s):
    """Rotulo en el costado: d0 es donde empieza a leerse (de morro a cola en la izquierda y al reves en la derecha)."""
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60)
    for i, t in enumerate(lineas):
        w = f.getlength(t); im = Image.new("L", (int(w) + 8, 80), 0); ImageDraw.Draw(im).text((4, 2), t, 255, font=f); k = largo[i] / w; L, H = largo[i], alto * 80 / 44
        im = im.resize((max(1, int(L * C.E)), max(1, int(H * C.E))), Image.LANCZOS)
        if s < 0: im = im.transpose(Image.FLIP_LEFT_RIGHT)      # la capa se dibuja con d hacia la derecha; en el costado derecho se ve al reves
        a = d0 if s > 0 else d0 - L; im = im.transpose(Image.FLIP_TOP_BOTTOM); x, y = C.q((a, h0 - i * alto * 1.62 - alto * .25)); C.im.paste(Image.new("RGBA", im.size, OCRE + (255,)), (int(x), int(y)), im)
def capas():
    """Dibujos planos en metros: costados (d, h), lomo y vientre (x, d), gondolas (d, h) y alas (x, d)."""
    C = {}
    for s in (1, -1):
        L = C["lado", s] = Capa(0, 5.1, -.05, .56, 1500)
        L.poli([(BANDA[0], -.05), (BANDA[1], -.05), (BANDA[1], .56), (BANDA[0], .56)], AMARILLO)
        L.linea([(.129, .07), (.129, .36)], .0035); L.linea([(.946, -.05), (.946, .48)], .0045, (66, 71, 77, 220)); L.linea([(1.512, .0), (1.512, .412)], .0030); L.linea([(.946, .408), (1.512, .400)], .0030)
        L.linea([(2.130, .0), (2.126, .44)], .0028, (92, 98, 104, 150)); L.linea([(2.738, .0), (2.748, .44)], .0028, (92, 98, 104, 170)); L.linea([(3.36, .0), (3.36, .44)], .0030, (80, 86, 92, 170)); L.linea([(4.115, .05), (4.13, .43)], .0026, (92, 98, 104, 170)); L.linea([(4.445, .05), (4.455, .40)], .0026, (92, 98, 104, 120))
        L.remaches([(.958, .395), (1.50, .386)], .078, .0055, (62, 66, 70, 210)); L.remaches([(.960, .36), (.960, .04)], .088, .0055, (62, 66, 70, 210)); L.remaches([(1.498, .36), (1.498, .04)], .088, .0055, (62, 66, 70, 210)); L.remaches([(1.02, .120), (1.45, .118)], .105, .0055, (62, 66, 70, 200)); L.remaches([(1.0, .035), (1.46, .035)], .105, .0055, (62, 66, 70, 190))
        L.linea([(.241, .317), (.390, .313), (.388, .120), (.239, .127)], .0030, (96, 102, 108, 190), True); [L.disco(q, .0080, (96, 100, 102, 235)) for q in ((.250, .308), (.381, .304), (.379, .129), (.248, .136))]
        L.linea([(.865, .172), (.865, .092)], .0042, OCRE + (255,)); L.linea([(.836, .091), (.894, .091)], .0042, OCRE + (255,)); L.linea([(.846, .079), (.884, .079)], .0042, OCRE + (255,)); L.linea([(.856, .067), (.874, .067)], .0042, OCRE + (255,))
        letrero(L, ["GUIDED MISSILE, GROUND TARGET", "KEPD 350, TAURUS", "SER. NR."], 1.567 if s > 0 else 2.058, .362, .024, [.49, .255, .125], s)
        dc = 2.008 if s > 0 else 1.620; L.disco((dc, .259), .0530, OCRE); L.disco((dc, .259), .0460, GRIS); [L.linea([(dc - a, .259 + b), (dc + a, .259 + b)], .0060, OCRE + (190,)) for a, b in ((.017, .014), (.026, -.006))]
        c, r = (2.403, .282), .0520
        for k in range(4):
            col = NEGRO if (k % 2 == 0) == (s > 0) else BLANCO; L.poli([c] + [(c[0] + r * math.cos(w), c[1] + r * math.sin(w)) for w in (math.pi / 2 * (k + q / 10) for q in range(11))], col)
        # cola: registros, tapa y cierres
        L.linea([(4.605, .31), (4.74, .335), (4.755, .165), (4.625, .175)], .0026, (92, 98, 104, 170), True); L.linea([(4.145, .300), (4.255, .297), (4.25, .165), (4.14, .168)], .0026, (92, 98, 104, 170), True)
        for d, h in ((4.375, .355), (4.335, .120)): L.poli([(d - .022, h - .010), (d + .022, h - .010), (d + .022, h + .012), (d - .022, h + .012)], (70, 74, 78)); L.linea([(d - .018, h + .008), (d + .016, h + .008)], .004, (150, 154, 156, 255))
        G = C["pod", s] = Capa(3.15, 4.2, .05, .45, 1500); G.linea([(3.335, .05), (3.335, .45)], .0030, (90, 96, 102, 190)); G.linea([(3.62, .05), (3.62, .45)], .0026, (92, 98, 104, 120)); G.poli([(3.20, 0), (3.212, 0), (3.212, .5), (3.20, .5)], (196, 198, 196))
    T = C["lomo"] = Capa(-.45, .45, 0, 5.1, 1500)
    T.poli([(-.45, BANDA[0]), (.45, BANDA[0]), (.45, BANDA[1]), (-.45, BANDA[1])], AMARILLO); T.linea([(-.45, .946), (.45, .946)], .0045, (66, 71, 77, 220)); T.linea([(-.45, 4.50), (.45, 4.50)], .0026, (92, 98, 104, 140))
    for s in (1, -1):
        T.linea([(s * x, d) for x, d in ((.277, .946), (.209, .600), (.192, .440), (.188, .334), (.168, .283), (.140, .249), (.105, .238), (.060, .226), (0, .213))], .0030, (84, 90, 96, 200)); T.linea([(0, .140), (s * .05, .150), (s * .085, .156), (s * .12, .150), (s * .15, .129)], .0032, (84, 90, 96, 200))
        T.remaches([(s * x, d) for x, d in ((.265, .936), (.197, .600), (.180, .440), (.172, .334), (.150, .290), (.100, .252))], .060, .0042, (90, 95, 100, 190))
        for x, d in ((.314, .962), (.224, .962), (.316, 1.524), (.316, 1.480), (.226, 1.486), (.142, 1.528)): T.disco((s * x, d), .0135, (84, 88, 92)); T.disco((s * x, d), .0070, (40, 42, 44))
        T.disco((s * .280, 1.652), .030, (150, 156, 160)); T.disco((s * .280, 1.652), .027, GRIS)
        for x, d in ((.13, 4.30), (.19, 4.42)): T.disco((s * x, d), .0070, (72, 76, 80))
    B = C["vientre"] = Capa(-.45, .45, 0, 5.1, 1200); B.poli([(-.45, BANDA[0]), (.45, BANDA[0]), (.45, BANDA[1]), (-.45, BANDA[1])], AMARILLO)
    for d, e in ((.946, .0045), (1.512, .003), (2.13, .003), (2.742, .003), (3.36, .003), (4.45, .003)): B.linea([(-.45, d), (.45, d)], e)
    for d in (1.02, 1.48, 2.09, 2.17, 2.70, 2.78, 3.32): [B.disco((x, d), .0080, (70, 74, 78)) for x in (-.24, -.20, -.02, .02, .20, .24)]
    B.disco((0, .78), .070, (118, 124, 128)); B.disco((0, .78), .062, (136, 141, 145))                                  # radioaltimetro, visto en la foto desde abajo
    P = C["chapa"] = Capa(-.45, .45, 1.2, 3.9, 1300); P.linea([(-.11, 1.99), (-.13, 2.95)], .003); P.linea([(.11, 1.99), (.13, 2.95)], .003); [P.linea([(-.40, d), (.40, d)], .003, (88, 94, 100, 170)) for d in (2.93, 3.61)]
    for s in (1, -1): [P.disco((s * x, d), .0070, (74, 78, 82)) for x, d in ((.27, 2.10), (.31, 2.25), (.27, 2.62), (.17, 2.98), (.19, 3.45))]
    for d in (2.215, 2.780):                                        # rebajes en rombo para el brazo del lanzador: mitad en sombra y mitad al sol
        for s in (1, -1): a, b, c, e = (s * .215, d), (s * .190, d + .165), (s * .060, d + .165), (s * .085, d); P.poli([a, b, c, e], (130, 136, 140)); P.poli([a, b, (s * .140, d + .095)], (184, 190, 193)); P.linea([a, b, c, e], .003, (92, 98, 104, 220), True)
    for s in (1, -1): P.linea([(s * .292, 2.72), (s * .245, 2.99), (s * .215, 3.30)], .012, (58, 62, 66, 255)); P.linea([(s * .215, 3.30), (s * .250, 3.34)], .004, (70, 74, 78, 255))
    for z in ("alas", "alab"):
        A = C[z] = Capa(-1.1, 1.1, 2.2, 4.0, 1000)
        for s in (1, -1): q = lambda l, c: (s * (W2[0] - U[0] * l + NL[0] * c), W2[1] - U[1] * l + NL[1] * c); A.linea([q(0, .05), q(1.5, .05)], .003, (110, 116, 120, 200)); A.linea([q(0, .415), q(1.5, .415)], .003, (110, 116, 120, 200)); A.linea([q(.05, 0), q(.05, .46)], .003, (110, 116, 120, 160)); A.linea([q(1.02, .01), q(1.02, .45)], .003, (110, 116, 120, 130))
    return {k: v.lista() for k, v in C.items()}
def extra(img, d, charts, density, to_px):
    """Cada punto de la textura se lleva a su sitio en el misil y recoge alli el color base, un moteado muy suave y lo que diga el dibujo plano que le toca."""
    import numpy as np
    K = 2; C = capas(); rng = np.random.default_rng(23)
    ruido = [np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize((1024, 1024), Image.BICUBIC)) * 2 - 1 for n in (24, 90, 300)]
    for c in charts:
        if c.get("liso"): continue
        k = str(c["key"]); e = density * c["k"] * K; w, h = int(math.ceil(c["w"])) * K + 4, int(math.ceil(c["h"])) * K + 4; P = np.zeros((h, w, 3), np.float32); N = np.zeros((h, w, 3), np.float32); T = np.zeros((h, w, 3), np.float32); T[:] = COLOURS[c["faces"][0]["kind"]]; hay = np.zeros((h, w), bool); R, U_ = np.array(c["R"]), np.array(c["U"])
        for f in c["faces"]:
            X = np.array(f["pts"], float); q = np.stack([(X @ R - c["x0"]) * e + 2, (c["y1"] - X @ U_) * e + 2], 1); x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.ceil(q.max(0)).astype(int) + 2; x1, y1 = min(x1, w), min(y1, h)
            if x1 <= x0 or y1 <= y0: continue
            m = Image.new("L", (int(x1 - x0), int(y1 - y0)), 0); ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in q], fill=255, outline=255); m = np.asarray(m) > 0; yy, xx = np.nonzero(m)
            A = np.c_[q, np.ones(len(q))]; S_, *_ = np.linalg.lstsq(A, X, rcond=None); P[yy + y0, xx + x0] = np.c_[xx + x0 + .5, yy + y0 + .5, np.ones(len(xx))] @ S_; N[yy + y0, xx + x0] = f["n"]; T[yy + y0, xx + x0] = COLOURS[f["kind"]]; hay[yy + y0, xx + x0] = True
        x, dd, hh = P[..., 0] / M, (P[..., 1] - MORRO) / M, (P[..., 2] - Z0) / M; nx, nz = N[..., 0], N[..., 2]
        g = sum(p * ruido[i][(dd * 260 + hh * 190 * (i + 1)).astype(int) % 1024, (x * 260 + hh * 210).astype(int) % 1024] for i, p in enumerate((.014, .012, .010))); T = T * (1 + g[..., None])
        def pon(cap, a, b, donde=None):
            nonlocal T
            s = cap.muestra(a, b); s = s if donde is None else s * donde[..., None]; T = T * (1 - s[..., 3:]) + s[..., :3] * 255
        s = 1 if k.endswith("_i") else -1
        if k in ("fus_i", "fus_d"):
            T = T * (1 - .10 * np.clip((.10 - hh) / .10, 0, 1))[..., None]; pon(C["lado", s], dd, hh)                     # algo mas oscuro junto al vientre
        elif k == "fus_s": pon(C["lomo"], x, dd)
        elif k == "fus_b": T = T * .93; pon(C["vientre"], x, dd)
        elif k == "chapa" or k[:5] == "silla": pon(C["chapa"], x, dd, None if k == "chapa" else nz > .5)
        elif k[:4] in ("alas", "alab"): pon(C[k[:4]], x, dd)
        elif k[:4] == "pod_": pon(C["pod", s], dd, hh)
        elif k[:5] == "aleta":
            f = np.clip((ruido[1][(dd * 300).astype(int) % 1024, (hh * 300).astype(int) % 1024]), -1, 1); T = T * (1 + .05 * f)[..., None]
        xx0, yy0 = int(c["px"]), int(c["py"]); W_, H_ = w // K, h // K; im = Image.fromarray(np.clip(T, 0, 255).astype(np.uint8)).crop((2, 2, w - 2, h - 2)); mk = Image.fromarray((hay * 255).astype(np.uint8)).crop((2, 2, w - 2, h - 2))
        im = im.resize((max(1, (w - 4) // K), max(1, (h - 4) // K)), Image.BOX); mk = mk.resize(im.size, Image.BOX).point(lambda v: 255 if v > 0 else 0); img.paste(im, (xx0, yy0), mk)
