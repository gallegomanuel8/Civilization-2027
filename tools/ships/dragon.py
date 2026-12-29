"""VCR 8x8 Dragon con torre Guardian 30 (Ejercito de Tierra), para tools/shipgen.py.

Modelo nuevo, hecho de cero: sustituye la malla del Type 08 de la plantilla y conserva su esqueleto y sus animaciones.
Todo se da en metros: x (+ = izquierda del vehiculo), d = distancia al primer eje (negativo hacia el frente) y h = altura sobre el suelo.

Escala: 28,91 unidades por metro. Con ella la primera rueda y el eje de la torre (a 3,455 m del primer eje y 22 cm a la izquierda) caen justo
  sobre los huesos que los hacen girar. Las otras tres ruedas reparten su peso entre dos huesos (H_RUEDA), para que giren sobre su propio eje.
  ES_DRAGON_Art.sql amplia la unidad (Scale .12626) para que quede a la escala de los demas blindados.

Medidas: once fotos de Dragon espanoles resueltas a la vez (error medio de .2 a 2,1 cm). La escala es la anchura publicada (2,99 m) y cuadra con
  el neumatico 16.00 R20 y con el largo publicado (8,0 a 8,3 m). Forma: casco, capo con sus herrajes, faros, espejos, cofres y porton de popa,
  ruedas y torre Guardian 30 con su canon de 30 mm, los doce lanzafumigenos y los dos visores.
  El frente en cuna de la torre, el mantelete, los lanzafumigenos y el visor alto estan triangulados entre dos y cuatro fotos.
Pintura: verde liso con las marcas de los primeros de serie (Viator, enero de 2026): bandera y "VCR 8x8" en los costados y bandera en el frontal.
  La bandera de la antena la pidio el dueno del mod: no sale en ninguna foto."""
import math, random
from PIL import Image, ImageDraw
import shipgen as sg
from centauro import LETRAS
from pizarro import bandera_pinta

M, XC, Y1, RODA = 28.91, -1.57, -69.1, .665              # unidades por metro, centro del casco a lo ancho, hueso de la primera rueda y altura del centro de las ruedas
Z0 = 20.5 - RODA * M
EJES, EJET = (0.0, 1.461, 2.982, 4.48), (.217, 3.455)     # ejes de las ruedas y eje de la torre (x, d)
BODY, TURRET, GUN, REACH = "tank_bone_body", "tank_bone_turret", "tank_bone_gun", "tank_bone_reach"
HUESOS_R = [("tank_bone_Fwheel", -69.1), ("tank_bone_MFwheel", -26.0), ("tank_bone_Mwheel", 25.5), ("tank_bone_MBwheel", 69.1)]
def reparto(d):
    """Pesos de una rueda entre los dos huesos que la rodean."""
    y = Y1 + d * M
    for (a, ya), (b, yb) in zip(HUESOS_R, HUESOS_R[1:]):
        if y <= yb: t = max(0.0, (y - ya) / (yb - ya)); return a if t < .004 else b if t > .996 else ((a, round(1 - t, 4)), (b, round(t, 4)))
H_RUEDA = tuple(reparto(d) for d in EJES)
def Q(x, d, h): return (XC + x * M, Y1 + d * M, Z0 + h * M)
def m3(p): return ((p[0] - XC) / M, (p[1] - Y1) / M, (p[2] - Z0) / M)
HUESO = [BODY]
def cara(s, P, kind, c, chart=None):
    """Poligono plano en metros. c: punto interior, para orientar la cara hacia fuera."""
    P = [Q(*p) for p in P]; L = []
    for p in P:
        if not L or math.dist(p, L[-1]) > 1e-3: L.append(p)
    if len(L) > 2 and math.dist(L[0], L[-1]) < 1e-3: L.pop()
    if len(L) < 3: return
    n = sg.cross(sg.sub(L[1], L[0]), sg.sub(L[2], L[0]))
    if sg.dot(n, n) < 1e-9: return
    s.face(L, kind, Q(*c), chart=chart); s.faces[-1]["bone_name"] = HUESO[0]
def med(P): return tuple(sum(p[i] for p in P) / len(P) for i in range(3))
def cuad(s, A, B, C, D, kind, c, chart=None):
    """Cuatro puntos: una cara si son coplanarios y dos triangulos si no."""
    n = sg.cross(sg.sub(B, A), sg.sub(C, A)); l = math.sqrt(sg.dot(n, n))
    if l > 1e-9 and abs(sg.dot(sg.sub(D, A), n)) / l > .004: cara(s, [A, B, C], kind, c, chart); cara(s, [A, C, D], kind, c, chart)
    else: cara(s, [A, B, C, D], kind, c, chart)
def extr(s, prof, x0, x1, kind, lado=None, kinds=None, charts=None, f=None):
    """Perfil convexo (d, h) extruido a lo ancho. lado: tipo de las tapas; kinds y charts: por cara. f: cambio de coordenadas."""
    f = f or (lambda *p: p); n = len(prof); c = f((x0 + x1) / 2, sum(p[0] for p in prof) / n, sum(p[1] for p in prof) / n)
    for i in range(n):
        k = (kinds or {}).get(i, kind)
        if k: a, b = prof[i], prof[(i + 1) % n]; cara(s, [f(x0, *a), f(x1, *a), f(x1, *b), f(x0, *b)], k, c, (charts or {}).get(i))
    for x in (x0, x1): lado is not False and (lado or kind) and cara(s, [f(x, *p) for p in prof], lado or kind, c, (charts or {}).get("l%d" % (x > (x0 + x1) / 2)))
def caja(s, x0, x1, d0, d1, h0, h1, kind, f=None, **k): extr(s, [(d0, h0), (d1, h0), (d1, h1), (d0, h1)], x0, x1, kind, f=f, **k)
def prisma(s, P, e, kind, canto=None, chart=None, fondo=False):
    """Placa: poligono plano P y grueso e (vector hacia dentro)."""
    R = [sg.add(p, e) for p in P]; c = med(P + R); cara(s, P, kind, c, chart); fondo and cara(s, R, fondo if isinstance(fondo, str) else "bajo", c)
    for a, b, a1, b1 in zip(P, P[1:] + P[:1], R, R[1:] + R[:1]): cara(s, [a, b, b1, a1], canto or kind, c)
def tubo(s, a, b, r, kind, seg=8, r1=None, tapas=True, chart=None, tapa=None):
    ax = sg.norm(sg.sub(b, a)); u = sg.norm(sg.cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0))); v = sg.cross(ax, u); r1 = r if r1 is None else r1; c = med([a, b])
    A, B = [[tuple(p[i] + g * (math.cos(w) * u[i] + math.sin(w) * v[i]) for i in range(3)) for w in (2 * math.pi * k / seg for k in range(seg))] for p, g in ((a, r), (b, r1))]
    for k in range(seg): cuad(s, A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k], kind, c, chart)
    if tapas: r > .004 and cara(s, A, tapa or kind, c); r1 > .004 and cara(s, B, tapa or kind, c)
def tubos(s, L, r, kind, seg=6, chart=None):
    for a, b in zip(L, L[1:]): tubo(s, a, b, r, kind, seg, None, False, chart)
def asa(s, a, b, v, g=.010, kind="verde2"): A, B = sg.add(a, v), sg.add(b, v); tubos(s, [a, A, B, b], g, kind, 5)
def interp(L, x):
    for a, b in zip(L, L[1:]):
        if x <= b[0]: return a[1] + (b[1] - a[1]) * max(0, x - a[0]) / (b[0] - a[0])
    return L[-1][1]

def mez(A, B, t): return tuple(a + (b - a) * t for a, b in zip(A, B))

# ----------------------------------------------------------------------------- casco
def XS(h): return 1.475 - .089 * (h - 1.57)              # semiancho de la chapa del costado
BAJO = [(-.793, 1.543), (.32, 1.578), (1.80, 1.594), (4.28, 1.648), (6.50, 1.689)]                      # canto bajo del costado
ALTO = [(-.946, 1.780 + .3823 * .718), (0.0, 2.372), (.32, 2.402), (1.10, 2.476), (2.00, 2.525), (3.50, 2.545), (5.00, 2.565), (6.05, 2.590), (6.51, 2.582)]      # canto alto
TECHO = [(0.0, 2.416), (.363, 2.436), (.826, 2.500), (1.295, 2.545), (1.98, 2.600), (3.10, 2.625), (4.50, 2.662), (5.75, 2.688), (6.36, 2.700)]
PEND = .3823
ESTAC = sorted({d for d, _ in ALTO[1:-1]} | {d for d, _ in TECHO})
def CA(x, d, o=0.0): return (x, d - o * .357, 1.780 + PEND * (d + 1.664) + o * .934)                  # capo: o hacia fuera
def LA(d, h, o=0.0): return (XS(h) + o, d, h)
def ZT(d): return interp(TECHO, d)
JUNTAS = (.318, 1.113, 2.70, 3.491, 4.278, 5.07)
def casco(s):
    c = (0, 2, 1.4)
    # barcaza: panza en V, costados por dentro de las ruedas y techo de los pasos de rueda
    for sx in (1, -1):
        p = lambda x, d, h, sx=sx: (sx * x, d, h)
        cara(s, [p(0, -.80, .62), p(.55, -.80, .66), p(.55, 4.85, .64), p(0, 4.85, .60)], "bajo", c); cara(s, [p(.55, -.80, .66), p(.90, -.72, .85), p(.90, 4.85, .85), p(.55, 4.85, .64)], "bajo2", c); cara(s, [p(0, 4.85, .60), p(.55, 4.85, .64), p(.55, 5.60, .90), p(0, 5.60, .90)], "bajo", c); cara(s, [p(.55, 4.85, .64), p(.90, 4.85, .85), p(.90, 5.60, .93), p(.55, 5.60, .90)], "bajo2", c)
        cara(s, [p(.90, -.72, .85), p(.90, 4.85, .85), p(.90, 5.60, .93), p(.90, 5.60, 1.24), p(.90, -.72, 1.24)], "costado_b", c); cara(s, [p(.90, -.72, 1.24), p(.90, 5.60, 1.24), p(.84, 5.60, 1.70), p(.84, -.72, 1.60)], "bajo", c)
        L = [(-.50, 1.548)] + BAJO[1:]
        for (a, h), (b, g) in zip(L, L[1:]): cara(s, [p(.84, a, h + .004), p(.84, b, g + .004), p(XS(g) - .002, b, g + .004), p(XS(h) - .002, a, h + .004)], "bajo", (sx, a, 3))
        for d in EJES: tubo(s, p(.80, d, .665), p(1.10, d, .665), .085, "bajo2", 8); tubo(s, p(1.02, d + .10, .70), p(.98, d + .10, 1.56), .075, "bajo2", 8)      # semieje y amortiguador
        for d in (.74, 2.22, 3.73): cara(s, [p(.84, d, .95), p(1.10, d, 1.10), p(1.36, d, 1.56), p(.84, d, 1.56)], "bajo2", (sx, d + 1, 1)); cara(s, [p(.84, d + .012, .95), p(1.10, d + .012, 1.10), p(1.36, d + .012, 1.56), p(.84, d + .012, 1.56)], "bajo2", (sx, d - 1, 1))
        for d, A, B in [(d, *L) for d in (.74, 2.22, 3.73) for L in (((.84, .95), (1.10, 1.10)), ((1.10, 1.10), (1.36, 1.56)))]: cara(s, [p(A[0], d, A[1]), p(B[0], d, B[1]), p(B[0], d + .012, B[1]), p(A[0], d + .012, A[1])], "bajo2", p(.84, d, 1.56))
        cara(s, [p(.945, -.830, .806), p(.55, -.80, .66), p(.90, -.72, .85)], "bajo2", (0, 0, 1.2))
        lateral(s, sx); frente_l(s, sx); popa_l(s, sx); faros(s, sx); espejo(s, sx)
    frente(s); techo(s); popa(s); capo(s)
def lateral(s, sx):
    p = lambda P: (sx * P[0], P[1], P[2]); c = (0, 3, 2)
    D = sorted({d for d, _ in BAJO[1:-1]} | {d for d, _ in ALTO[1:-1]} | set()); ST = [(ALTO[0], BAJO[0])] + [((d, interp(ALTO, d)), (d, interp(BAJO, d))) for d in D] + [((6.51, 2.582), (6.50, 1.689))]
    for (t0, b0), (t1, b1) in zip(ST, ST[1:]): cara(s, [p(LA(*t0)), p(LA(*t1)), p(LA(*b1)), p(LA(*b0))], "costado", c, "lat_%d" % sx)
    cara(s, [p(LA(6.51, 2.582)), p(LA(6.552, 1.885)), p(LA(6.50, 1.689))], "costado", c, "lat_%d" % sx)
    # canto de abajo y chaflan de arriba, hasta el techo
    for (a, h), (b, g) in zip(BAJO, BAJO[1:]): cara(s, [p(LA(a, h)), p(LA(b, g)), p(LA(b, g, -.030)), p(LA(a, h, -.030))], "canto", (sx, a, 3))
    for a, b in zip(ESTAC, ESTAC[1:]):
        A, B = LA(a, interp(ALTO, a)), LA(b, interp(ALTO, b)); cuad(s, p(A), p(B), p((B[0] - .095, b, ZT(b))), p((A[0] - .095, a, ZT(a))), "chaflan", (0, 3, 1.5), "chl_%d" % sx)
    A, B = LA(*ALTO[0]), LA(*ALTO[1]); cara(s, [p(A), p(B), p((XS(2.372) - .095, 0.0, 2.416))], "chaflan", (0, 0, 1))
    # ganchos de las placas, arriba y abajo
    for d in JUNTAS + (1.72, 5.95):
        h = interp(ALTO, d); x = XS(h); f = lambda a, b, e, x=x, d=d, h=h: (sx * (x + a), d + b, h + e); extr(s, [(-.085, .012), (.085, .012), (.060, -.036), (-.060, -.036)], -.02, .022, "verde2", f=f); caja(s, -.085, .010, -.030, .030, .0, .040, "verde2", f=f)
    for d in JUNTAS + (-.42, 1.62): h = interp(BAJO, d); x = XS(h); caja(s, sx * (x - .11), sx * (x - .015), d - .055, d + .055, h - .030, h + .003, "gris")
    for d in (.987, 3.601): h = interp(BAJO, d); x = XS(h); caja(s, sx * (x - .09), sx * (x - .004), d - .085, d + .085, h - .048, h + .003, "verde2"); caja(s, sx * (x - .012), sx * (x + .008), d - .050, d + .050, h - .042, h - .004, "naranja")
    # luz de costado en su soporte
    f = lambda a, b, e: (sx * (XS(2.12) + a), -.585 + b, 2.118 + e); caja(s, -.01, .055, -.070, .070, -.052, .052, "verde2", f=f); caja(s, .050, .062, -.045, .045, -.030, .030, "luna", f=f)
    if sx > 0:                                                                                      # izquierda: dos estribos
        for a, b, h in ((-.236, .355, 2.236), (-.219, .395, 1.777)):
            x = XS(h); tubo(s, (x + .070, a, h), (x + .070, b, h), .026, "verde2", 6)
            for d in (a, b): extr(s, [(d - .055, h - .050), (d + .055, h - .050), (d + .040, h + .045), (d - .040, h + .045)], x - .005, x + .085, "verde2")
    else:                                                                                           # derecha: toma de aire y bisagras de la puerta
        x = 1.40; q = lambda o, d, h: (-(XS(h) + o), d, h); A, B, C, E_ = (.050, 2.412), (.050, 2.246), (-.387, 2.246), (-.290, 2.350); O = [q(.012, *P) for P in (A, B, C, E_)]; I = [q(.012, *P) for P in ((.022, 2.392), (.022, 2.268), (-.318, 2.268), (-.262, 2.336))]
        for i in range(4): j = (i + 1) % 4; cara(s, [O[i], O[j], I[j], I[i]], "goma", (0, -.1, 2.3)); cara(s, [O[i], O[j], q(-.17, *(A, B, C, E_)[j]), q(-.17, *(A, B, C, E_)[i])], "goma", (-1.38, -.15, 2.31)); cara(s, [I[i], I[j], sg.add(I[j], (.10, 0, 0)), sg.add(I[i], (.10, 0, 0))], "hondo", sg.add(med([O[i], O[j]]), sg.sub(med([O[i], O[j]]), med(O))))
        cara(s, [sg.add(P, (.06, 0, 0)) for P in I], "hondo", (0, -.1, 2.3))
        for h in (2.232, 1.765): caja(s, -XS(h) - .022, -XS(h) + .01, 1.735, 1.835, h - .020, h + .020, "verde2"); tubo(s, (-XS(h) - .022, 1.785, h - .038), (-XS(h) - .022, 1.785, h + .038), .015, "verde2", 6)
def frente_l(s, sx):
    """Chapas laterales del morro."""
    p = lambda P: (sx * P[0], P[1], P[2]); c = (0, 0, 1.5); FT, BT, BB, NC, FB, P0, P1 = LA(*ALTO[0]), (1.160, -1.664, 1.780), (1.156, -1.666, 1.543), (1.263, -1.352, 1.223), LA(*BAJO[0]), (1.470, -.456, 1.550), (.945, -.830, .806)
    for T in ((FT, BT, FB), (BT, BB, NC), (BT, NC, FB)): cara(s, [p(P) for P in T], "chapa_l", c, "fre_%d" % sx)
    cuad(s, p(FB), p(NC), p(P1), p(P0), "chapa_b", c, "frb_%d" % sx); cara(s, [p(P0), p(P1), p((.90, -.72, .85)), p((.84, -.50, 1.55))], "bajo2", (sx * .9, -1.2, 1.2))
    # caja plegada al pie del costado y argolla de remolque
    tubo(s, p((1.02, -1.40, .955)), p((.975, -1.40, .955)), .075, "verde2", 12); tubo(s, p((1.024, -1.40, .955)), p((.971, -1.40, .955)), .036, "hondo", 10); extr(s, [(-1.38, 1.02), (-1.32, .90), (-1.02, .90), (-1.10, 1.06)], sx * .975, sx * 1.02, "verde2")
def frente(s):
    c = (0, 0, 1.5); X = 1.16
    cara(s, [(-X, -1.664, 1.780), (X, -1.664, 1.780), (1.156, -1.666, 1.543), (-1.156, -1.666, 1.543)], "frontal", c, "frontal")
    cara(s, [(-1.156, -1.666, 1.543), (1.156, -1.666, 1.543), (1.263, -1.352, 1.223), (-1.263, -1.352, 1.223)], "bajo_f", c, "bajo_f"); cara(s, [(-1.263, -1.352, 1.223), (1.263, -1.352, 1.223), (.945, -.830, .806), (-.945, -.830, .806)], "bajo_f", c, "bajo_f2"); cara(s, [(-.945, -.830, .806), (.945, -.830, .806), (.55, -.80, .66), (0, -.80, .62), (-.55, -.80, .66)], "bajo2", c)
    # pala: cajon delantero, con su canto de arriba y sus patas
    A, B, C_, D_ = (-1.490, 1.207), (-1.560, .860), (-1.130, .770), (-1.330, 1.215); q = (0, -1.38, 1.0); cara(s, [(-.610, *A), (.610, *A), (.720, *B), (-.720, *B)], "pala", q, "pala"); cara(s, [(-.720, *B), (.720, *B), (.720, *C_), (-.720, *C_)], "pala_b", q); cara(s, [(-.610, *A), (.610, *A), (.610, *D_), (-.610, *D_)], "pala_b", q)
    cara(s, [(-.610, *D_), (.610, *D_), (.720, *C_), (-.720, *C_)], "bajo2", q)
    for sx in (1, -1): cuad(s, (sx * .610, *A), (sx * .720, *B), (sx * .720, *C_), (sx * .610, *D_), "pala_b", q); extr(s, [(-1.46, 1.06), (-1.50, .92), (-1.10, .92), (-1.16, 1.10)], sx * .70, sx * .78, "verde2")
    caja(s, -.13, .22, -1.505, -1.42, 1.200, 1.232, "verde2")
    # nervios y soportes de la chapa de abajo
    f = lambda x, t, o: (x, -1.666 + .314 * t - .714 * o, 1.543 - .320 * t - .700 * o)
    for a, b in ((-1.02, -.86), (-.62, -.42), (.66, .86), (.92, 1.08)): prisma(s, [f(x, t, .030) for x, t in ((a, .22), (b, .22), (b - .03, .92), (a + .03, .92))], (0, .021, .021), "bajo_f", "bajo2")
    for x, h, d in ((-.245, 1.414, -1.60), (-.135, 1.320, -1.52), (.455, 1.407, -1.60), (.560, 1.318, -1.52), (.393, 1.245, -1.60), (-.60, 1.250, -1.55)):
        tubo(s, (x, d + .10, h - .01), (x, d - .055, h + .005), .058, "verde2", 12); tubo(s, (x, d - .054, h + .005), (x, d - .058, h + .005), .040, "hondo", 10); caja(s, x - .072, x + .072, d - .02, d + .02, h - .014, h + .014, "verde2")
    for x in (-.86, -.80, .82, .88): caja(s, x - .013, x + .013, -1.545, -1.530, .98, 1.24, "cincha")
    tubo(s, (-.48, -1.62, 1.36), (-.30, -1.68, 1.40), .045, "goma", 8, .070)                          # bocina
def faros(s, sx):
    c = (0, 0, 1.6); y = -1.666
    for x, r in ((.870, .036), (.978, .045), (1.098, .045)):
        P = [(sx * x + r * math.cos(w), y - .012, 1.656 + r * math.sin(w)) for w in (2 * math.pi * k / 16 for k in range(16))]; tubo(s, (sx * x, y + .01, 1.656), (sx * x, y - .012, 1.656), r + .007, "hondo", 16, tapas=False); cara(s, P, "faro", c, "faro%d_%d" % (round(x * 100), sx))
        for i in range(16): a, b = (2 * math.pi * k / 16 for k in (i, i + 1)); R = r + .007; cara(s, [(sx * x + g * math.cos(w), y - .012, 1.656 + g * math.sin(w)) for g, w in ((r, a), (R, a), (R, b), (r, b))], "hondo", c)
    # chapa de proteccion con patillas y luz de guerra
    caja(s, sx * .93, sx * 1.02, y - .020, y + .01, 1.566, 1.590, "hondo")
def espejo(s, sx):
    """Mastil, brazos, caja del motor y lunas, triangulados en tres fotos."""
    p = lambda x, d, h: (sx * x, d, h); g = "goma"
    tubos(s, [p(1.300, -1.425, 1.985), p(1.450, -1.420, 2.085), p(1.513, -1.420, 2.165), p(1.513, -1.425, 2.750)], .021, "verde2", 7); tubos(s, [p(1.220, -1.410, 2.060), p(1.513, -1.420, 2.314)], .021, "verde2", 7)
    f = lambda a, b, e: p(1.262 + .74 * a + .67 * e, -1.405 + b, 2.000 - .67 * a + .74 * e); caja(s, -.085, .085, -.045, .045, -.045, .045, g, f=f); extr(s, [(-1.470, 1.850), (-1.330, 1.900), (-1.360, 1.990), (-1.450, 1.990)], sx * 1.165, sx * 1.262, "verde2")
    for h in (2.385, 2.705): caja(s, sx * 1.475, sx * 1.545, -1.450, -1.360, h - .050, h + .050, g)
    def luna_(z, d, w, h):
        P = [(-w + .03, -h), (w - .03, -h), (w, -h + .04), (w, h - .04), (w - .03, h), (-w + .03, h), (-w, h - .04), (-w, -h + .04)]; e = sg.norm((sx * .10, 1.0, 0)); u = (e[1], -e[0], 0); O = p(1.503, d, z); q = lambda a, b, o: (O[0] + u[0] * a + e[0] * o, O[1] + u[1] * a + e[1] * o, O[2] + b)
        prisma(s, [q(a, b, .045) for a, b in P], tuple(-.080 * v for v in e), g, g, None, g); cara(s, [q(a * .88, b * .92, .047) for a, b in P], "luna", O)
    luna_(2.385, -1.330, .086, .193); luna_(2.705, -1.320, .105, .095)

# ----------------------------------------------------------------------------- capo y techo
def capo(s):
    c = (0, 0, 1); x0 = XS(2.372) - .095
    cara(s, [CA(-1.160, -1.664), CA(1.160, -1.664), CA(XS(2.054), -.946), (x0, 0.0, 2.416), (-x0, 0.0, 2.416), CA(-XS(2.054), -.946)], "capo", c, "capo")
    f = lambda x, d: (lambda a, b, e: CA(x + a, d + b, e))                                            # sistema local de una pieza sobre el capo
    def aro(x, d): g = f(x, d); P = [(.115 * math.cos(w), .075 * math.sin(w)) for w in (2 * math.pi * k / 12 for k in range(12))]; prisma(s, [g(a, b, .045) for a, b in P], tuple(u - v for u, v in zip(g(0, 0, -.01), g(0, 0, .045))), "verde2", "verde2"); cara(s, [g(a * .52, b * .50, .047) for a, b in P], "hondo", g(0, 0, 0))
    for x, d in ((.138, -.205), (.135, -.762), (-1.10, -.52), (1.16, -.52)): aro(x, d)
    # visor termico del conductor en su caja
    g = f(-.068, -.42); extr(s, [(-.095, .035), (.13, .035), (.13, .125), (-.095, .145)], -.125, .125, "caja_t", f=g, charts={3: "termica"}); caja(s, -.135, .135, -.10, .14, .0, .035, "hondo", f=g)
    # brazos perforados
    for x, d0, d1 in ((.885, -.73, -.24), (-.310, -.615, .06)):
        g = f(x, 0); P = [(d0, .012), (d0 + .02, .062), (d1 - .08, .125), (d1, .125), (d1, .0), (d1 - .10, .012), (d0 + .05, .004)]; m = med([(0, *q) for q in P]); [cara(s, [g(o, a, b) for a, b in P], "brazo", g(-o * 9, m[1], m[2]), "brz%d_%d" % (round(x * 100), o > 0)) for o in (.012, -.012)]
        for (a, b), (u, v) in zip(P, P[1:] + P[:1]): cara(s, [g(.012, a, b), g(.012, u, v), g(-.012, u, v), g(-.012, a, b)], "verde2", g(0, m[1], m[2]))
        for o in (.03, -.03): caja(s, o - .009, o + .009, d1 - .02, d1 + .06, .0, .15, "verde2", f=f(x, 0))
        tubo(s, f(x, d1 + .02)(-.05, 0, .10), f(x, d1 + .02)(.05, 0, .10), .018, "verde2", 7)
    # muelles de gas de la tapa del motor
    for A, B in (((-.980, -.192), (-.659, -.260)), ((-.956, -.706), (-.673, -.796))): tubo(s, CA(*A, .030), CA(*B, .030), .026, "goma", 7); caja(s, -.035, .035, -.03, .03, 0, .06, "verde2", f=f(*A))
    # asideros
    for A, B in (((.430, -1.06), (.430, -1.22)), ((.415, -1.29), (.415, -1.45)), ((.770, -1.262), (.940, -1.262)), ((-.02, -.60), (-.02, -.70)), ((1.05, -.33), (1.05, -.43))): a, b = CA(*A), CA(*B); v = tuple(u - w for u, w in zip(CA(0, 0, .065), CA(0, 0))); tubos(s, [a, sg.add(a, v), sg.add(b, v), b], .013, "goma", 6)
    # chapas perforadas junto a las esquinas
    for sx in (1, -1): g = f(sx * 1.03, -1.54); caja(s, -.065, .065, -.008, .008, 0, .125, "reja", f=g, charts={0: "rej0_%d" % sx, 2: "rej2_%d" % sx}); caja(s, -.065, .065, 0, .09, 0, .014, "verde2", f=g)
    # bisagras y cierres de las tapas
    for x, d in ((.690, -.80), (1.015, -.80), (.600, -1.09), (.560, -1.33), (-.10, -1.12), (-.13, -1.40), (.30, -.93)): g = f(x, d); caja(s, -.030, .030, -.022, .022, 0, .034, "verde2", f=g)
    for sx in (1, -1): g = f(sx * 1.265, -.66); tubo(s, g(-.09, 0, .045), g(.09, 0, .045), .042, "verde2", 9); caja(s, -.05, .05, -.07, .07, 0, .035, "verde2", f=g)
    # cables junto al espejo
    for sx in (1, -1): tubos(s, [CA(sx * a, b, e) for a, b, e in ((1.17, -1.42, .06), (1.06, -1.34, .13), (.97, -1.38, .08), (1.00, -1.50, .05))], .009, "cable", 5)
def techo(s):
    c = (0, 3, 1.5); w = lambda d: XS(interp(ALTO, d)) - .095
    for a, b in zip(ESTAC, ESTAC[1:]):
        h, g = ZT(a), ZT(b)
        if a < 5.74: cara(s, [(-w(a), a, h), (w(a), a, h), (w(b), b, g), (-w(b), b, g)], "techo", c, "techo%d" % (a < .4))
        else: [cara(s, [(sx * w(a), a, h), (sx * w(b), b, g), (sx * .66, b, g), (sx * .66, a, h)], "techo", c, "techo_p%d" % sx) for sx in (1, -1)]
    z = lambda x, d, e: (x, d, ZT(d) + e)
    # rejillas del motor, a la derecha
    for a, b in ((.10, .86), (.95, 1.72)): prisma(s, [z(x, d, .022) for x, d in ((-1.14, a), (-.16, a), (-.16, b), (-1.14, b))], (0, 0, -.030), "rejilla", "verde2", "rejilla%d" % (a > .5))
    # escotilla del conductor, con tres periscopios
    x0, x1, a, b = .13, .87, .10, .86; P = [(x0 + .06, a), (x1 - .06, a), (x1, a + .06), (x1, b - .06), (x1 - .06, b), (x0 + .06, b), (x0, b - .06), (x0, a + .06)]; prisma(s, [z(x, d, .062) for x, d in P], (0, 0, -.070), "escotilla", "verde2", "esc_c")
    for u, v, gi in ((.50, .185, 0), (.245, .33, .95), (.755, .33, -.95)):
        cg, sg_ = math.cos(gi), math.sin(gi); f = lambda i, j, e, u=u, v=v, cg=cg, sg_=sg_: z(u + i * cg + j * sg_, v - i * sg_ + j * cg, .062 + e); extr(s, [(-.060, 0), (.075, 0), (.065, .078), (-.045, .085)], -.125, .125, "verde2", f=f, kinds={3: None}); cara(s, [f(-.125, -.060, 0), f(.125, -.060, 0), f(.125, -.045, .085), f(-.125, -.045, .085)], "verde2", f(0, 0, .04)); cara(s, [f(i, -.0615 + e * .176, e) for i, e in ((-.105, .014), (.105, .014), (.105, .070), (-.105, .070))], "cristal", f(0, .05, .04))
    asa(s, z(.40, .66, .062), z(.60, .66, .062), (0, 0, .045), .011); [caja(s, u - .035, u + .035, .83, .93, ZT(.88), ZT(.88) + .085, "verde2") for u in (.22, .78)]
    # puesto del jefe: caja del periscopio y tapa
    extr(s, [(.955, ZT(.95)), (1.13, ZT(1.1)), (1.11, ZT(1.1) + .125), (.975, ZT(.95) + .15)], .22, .78, "verde2"); cara(s, [(u, .953 + (e - ZT(.95)) * .133, e) for u, e in ((.27, ZT(.95) + .035), (.73, ZT(.95) + .035), (.73, ZT(.95) + .125), (.27, ZT(.95) + .125))], "cristal", (.5, 1.2, 2.55))
    P = [(.50 + .36 * math.cos(w), 1.52 + .36 * math.sin(w)) for w in (2 * math.pi * (k + .5) / 12 for k in range(12))]; prisma(s, [z(x, d, .070) for x, d in P], (0, 0, -.078), "escotilla", "verde2", "esc_j"); asa(s, z(.42, 1.52, .070), z(.58, 1.52, .070), (0, 0, .040), .010)
    # orejetas de izado y herrajes del techo, detras de la torre
    for sx in (1, -1):
        for d in (1.86, 5.52): prisma(s, [z(sx * (1.18 + a), d, e) for a, e in ((-.075, 0), (.075, 0), (.050, .095), (-.050, .095))], (0, .022, 0), "verde2", "verde2", None, "verde2")
    prisma(s, [z(x, d, .030) for x, d in ((-.60, 4.72), (.60, 4.72), (.60, 5.52), (-.60, 5.52))], (0, 0, -.038), "escotilla", "verde2", "esc_t"); caja(s, .72, .98, 5.05, 5.30, ZT(5.1), ZT(5.1) + .14, "verde2"); tubo(s, z(-.88, 5.45, 0), z(-.88, 5.45, .11), .10, "verde2", 12)
    # antenas altas sobre los cofres, con su soporte
    def alta(x, d, h, l): tubo(s, (x, d, h), (x, d, h + .16), .042, "muelle", 9); tubo(s, (x, d, h + .16), (x, d, h + .34), .026, "muelle", 8); tubo(s, (x, d, h + .34), (x, d + .02, h + l), .015, "antena", 5, .010)
    R = [(-1.03, 6.02), (-1.19, 5.96), (-1.42, 6.56), (-1.36, 6.66), (-1.28, 6.63)]; zr = lambda x, d: 2.700 + .150 * max(0, min(1, (d - 6.0) / .55)); prisma(s, [(x, d, zr(x, d)) for x, d in R], (0, 0, -.045), "verde2", "verde2", None, "verde2"); caja(s, -1.16, -1.03, 5.98, 6.18, 2.68, 2.76, "verde2"); alta(-1.356, 6.592, 2.850, 2.30)
    caja(s, .99, 1.21, 6.10, 6.32, 2.685, 2.735, "verde2"); alta(1.10, 6.21, 2.735, 2.30); tubo(s, (.76, 6.10, 2.70), (.76, 6.10, 2.87), .030, "muelle", 8, .022)
    caja(s, -1.455, -1.255, 4.700, 4.930, 2.615, 2.775, "caja_t", charts={3: "cam_l"}); caja(s, -1.30, -1.15, 4.74, 4.90, 2.59, 2.68, "verde2")

# ----------------------------------------------------------------------------- popa
def popa_l(s, sx):
    """Cofre de popa, luces, paragolpes y caja de abajo."""
    p = lambda x, d, h: (sx * x, d, h); c = p(1.08, 6.0, 2.2); T = lambda h: 6.552 - .063 * (h - 1.88) if h < 2.6 else 6.507 - .30 * (h - 2.60)
    L = [(XS(1.89), 1.885), (XS(2.582), 2.582), (1.130, 2.722), (.810, 2.722), (.660, 2.630), (.690, 1.885)]; F = [p(x, T(h), h) for x, h in L]; cara(s, F, "cofre", c, "cofre_%d" % sx)
    x9 = XS(interp(ALTO, 6.36)) - .095; cuad(s, F[1], F[2], p(1.130, 6.36, 2.7225), p(x9, 6.36, 2.700), "chaflan", c); cara(s, [F[1], p(XS(2.584), 6.36, 2.584), p(x9, 6.36, 2.700)], "chaflan", c); cuad(s, F[2], F[3], p(.810, 6.36, 2.7225), p(1.130, 6.36, 2.7225), "techo", c); cuad(s, F[3], F[4], p(.660, 6.36, 2.700), p(.810, 6.36, 2.7225), "techo", c); cara(s, [p(x9, 6.36, 2.700), p(1.130, 6.36, 2.7225), p(.810, 6.36, 2.7225), p(.660, 6.36, 2.700)], "techo", p(1.0, 6.6, 2.70))
    cara(s, [p(.660, 5.75, 2.688), p(.660, 6.36, 2.700), F[4], F[5], p(.690, 5.75, 1.885)], "cofre_i", c, "cofre_i%d" % sx); cara(s, [p(XS(1.89), T(1.885), 1.885), p(XS(1.690), 6.50, 1.690), p(XS(1.89), 6.40, 1.885)], "verde2", c); cara(s, [p(.700, a, h) for a, h in ((5.10, 1.655), (6.42, 1.655), (6.42, 1.890), (5.10, 1.890))], "cofre_i", c, "cofre_j%d" % sx); cara(s, [p(1.482, 5.10, 1.660), p(1.482, 6.60, 1.690), p(1.430, 6.60, 1.690), p(1.430, 5.10, 1.660)], "verde2", p(1.45, 5.8, 1.2))
    # caja de luces y paragolpes
    extr(s, [(6.40, 1.690), (6.575, 1.690), (6.56, 1.892), (6.40, 1.892)], sx * .690, sx * 1.505, "luces", charts={1: "luces_%d" % sx}); extr(s, [(6.40, 1.575), (6.58, 1.575), (6.6, 1.595), (6.6, 1.678), (6.585, 1.692), (6.40, 1.692)], sx * .690, sx * 1.520, "parag", charts={2: "parag_%d" % sx, "l%d" % (sx > 0): "parag_l%d" % sx})
    for x in (.795, 1.422): caja(s, sx * (x - .078), sx * (x + .078), 6.56, 6.592, 1.716, 1.866, "goma"); cara(s, [(sx * x + a, 6.5925, h) for a, h in ((-.060, 1.733), (.060, 1.733), (.060, 1.849), (-.060, 1.849))], "piloto", c, "pil%d_%d" % (round(x * 100), sx))
    caja(s, sx * .895, sx * 1.27, 6.56, 6.582, 1.700, 1.884, "luces", charts={1: "tapa_l%d" % sx}); caja(s, sx * 1.108, sx * 1.208, 6.58, 6.594, 1.768, 1.820, "rojo"); tubo(s, p(.99, 6.58, 1.795), p(.99, 6.605, 1.795), .022, "goma", 8)
    # caja de abajo
    A, B, C_, D_, E_, G_ = (6.600, 1.575), (5.866, .942), (5.306, .926), (5.275, 1.159), (5.130, 1.364), (5.100, 1.660); X, x = 1.482, .700; q = p(1.1, 5.7, 1.3)
    cara(s, [p(X, *P) for P in (A, B, C_, D_, E_, G_, (6.60, 1.690))], "caja_l", q, "cja_%d" % sx); cara(s, [p(x, *P) for P in (A, B, C_, D_, E_, G_, (6.60, 1.690))], "caja_l", q, "cji_%d" % sx)
    for P, R, k in ((A, B, "caja_p"), (B, C_, "bajo2"), (C_, D_, "bajo2"), (D_, E_, "bajo2"), (E_, G_, "bajo2")): cara(s, [p(X, *P), p(X, *R), p(x, *R), p(x, *P)], k, q, "cjp_%d" % sx if k == "caja_p" else None)
    caja(s, sx * 1.478, sx * 1.500, 6.36, 6.47, 1.606, 1.660, "naranja")
def popa(s):
    c = (0, 4, 1.8); y = 5.75
    cara(s, [(-.69, y, .92), (.69, y, .92), (.69, y, 2.688), (-.69, y, 2.688)], "popa", c, "porton")
    extr(s, [(y, 2.545), (y + .06, 2.545), (y + .03, 2.690), (y, 2.690)], -.685, .685, "verde2"); extr(s, [(y, 2.480), (y + .10, 2.480), (y + .10, 2.515), (y + .06, 2.545), (y, 2.545)], -.660, .660, "burlete"); prisma(s, [(x, y + .042, h) for x, h in ((-.655, 1.02), (.655, 1.02), (.655, 2.475), (-.655, 2.475))], (0, -.042, 0), "popa", "verde2", "porton2"); prisma(s, [(x, y + .062, h) for x, h in ((-.430, 1.29), (.300, 1.29), (.300, 2.155), (-.430, 2.155))], (0, -.020, 0), "popa", "verde2", "puerta")
    for x in (.471, -.526): prisma(s, [(x + a, y + .20, h) for a, h in ((-.080, 1.005), (.080, 1.005), (.060, 1.35), (.018, 1.630), (-.018, 1.630), (-.060, 1.35))], (0, -.045, 0), "verde2", "verde2", None, "verde2"); tubo(s, (x - .13, y + .13, 1.06), (x + .13, y + .13, 1.06), .040, "verde2", 9); caja(s, x - .03, x + .03, y + .03, y + .17, 1.02, 1.12, "verde2")
    for h in (1.98, 1.44): caja(s, -.52, -.36, y + .055, y + .095, h - .035, h + .035, "verde2"); tubo(s, (-.44, y + .095, h - .05), (-.44, y + .095, h + .05), .020, "verde2", 7)
    tubos(s, [(.34, y + .10, 1.90), (.34, y + .13, 1.70), (.42, y + .13, 1.64)], .020, "goma", 7); caja(s, .28, .37, y + .05, y + .11, 1.66, 1.74, "verde2")
    # camara trasera
    caja(s, -.255, .098, y - .06, y + .16, 2.640, 2.780, "caja_t", charts={1: "camara_t"}); caja(s, -.225, .070, y - .02, y + .12, 2.515, 2.645, "verde2")
    # gancho de remolque
    extr(s, [(5.60, .70), (6.02, .74), (6.02, 1.00), (5.60, 1.02)], -.185, .155, "verde2"); tubo(s, (-.015, 6.02, .86), (-.015, 6.17, .86), .060, "verde2", 10); caja(s, -.085, .055, 6.14, 6.20, .79, .93, "metal"); caja(s, -.70, .70, 5.55, 5.75, .86, .97, "verde2")

# ----------------------------------------------------------------------------- ruedas 16.00 R20
XR, RL = 1.258, .650
def ruedas(s):
    for sx in (1, -1):
        for j, d in enumerate(EJES): HUESO[0] = H_RUEDA[j]; rueda(s, sx, j, d)
    HUESO[0] = BODY
def rueda(s, sx, j, d, seg=32):
    ch = "rue%d_%d" % (j, sx); f = lambda o, r, a: (sx * (XR + o), d + r * math.sin(a), RODA + r * math.cos(a))
    def torno(P, kind, chart=None, n=seg, fase=0.0):
        """Perfil (hacia fuera, radio) dado de fuera adentro del neumatico, girado alrededor del eje."""
        for (o0, r0), (o1, r1) in zip(P, P[1:]):
            m = (o1 - o0, r1 - r0); l = math.hypot(*m); nx, nr = -m[1] / l, m[0] / l
            for k in range(n):
                a, b = 2 * math.pi * (k + fase) / n, 2 * math.pi * (k + 1 + fase) / n; w = (a + b) / 2; mo, mr = (o0 + o1) / 2, (r0 + r1) / 2; cara(s, [f(o0, r0, a), f(o0, r0, b), f(o1, r1, b), f(o1, r1, a)], kind, f(mo - nx * .05, mr - nr * .05, w), chart)
    torno([(.166, .325), (.194, .368), (.207, .455), (.206, .540), (.190, .598), (.166, .622)][::-1], "flanco", ch); torno([(.166, .622), (.134, RL - .014), (-.134, RL - .014), (-.166, .622)][::-1], "banda"); torno([(-.166, .622), (-.206, .540), (-.207, .440), (-.166, .32)][::-1], "bajo", None, 16)
    cara(s, [f(-.166, .32, 2 * math.pi * k / 16) for k in range(16)], "bajo", f(1, 0, 0))
    # llanta negra con su canal, plato verde y buje saliente
    torno([(.166, .325), (.176, .322), (.176, .312)], "llanta_n", ch); torno([(.176, .312), (.140, .300)], "llanta_n"); torno([(.140, .300), (.118, .290), (.118, .266)], "llanta_n", ch); torno([(.118, .266), (.150, .252)], "llanta_b"); torno([(.150, .252), (.176, .242), (.178, .172)], "llanta", ch); torno([(.178, .172), (.203, .164)], "llanta_c"); torno([(.203, .164), (.207, .152)], "llanta", ch); cara(s, [f(.207, .152, 2 * math.pi * k / seg) for k in range(seg)], "llanta", f(0, 0, 0), ch)
    for k in range(3): w = 2 * math.pi * k / 3 + (.5, 1.4, .2, 1.0)[j]; tubo(s, f(.176, .205, w), f(.188, .205, w), .010, "metal", 5)
    # tacos del hombro, contrapeados a los dos lados
    n = 24; q = 2 * math.pi / n
    for lado in (1, -1):
        for k in range(n):
            w = q * (k + (.5 if lado < 0 else 0)); A = [(.040, w - q * .12), (.040, w + q * .44), (.176, w + q * .30), (.176, w - q * .34)]; T = [f(lado * o, RL + (-.014 if o > .1 else .008), a) for o, a in A]; B = [f(lado * (o + (.020 if o > .1 else 0)), RL - (.060 if o > .1 else .032), a) for o, a in A]; c = f(lado * .1, RL - .02, w)
            cara(s, T, "taco", c); [cara(s, [T[i], T[(i + 1) % 4], B[(i + 1) % 4], B[i]], "taco_l", c) for i in range(4)]

# ----------------------------------------------------------------------------- torre Guardian 30
def HT(d): return 3.306 + .030 * (d - 2.40)              # canto alto y bajo: la torre va inclinada como el casco
def HB(d): return 2.790 + .016 * (d - 2.40)
PLANTA = [(-1.021, 2.287), (-1.125, 2.430), (-1.125, 4.120), (-.600, 4.500), (.300, 4.580), (.945, 4.560), (.984, 2.457), (.915, 2.350), (.387, 2.330), (.387, 2.287)]      # tejado
CRESTA = [(-.460, 2.109, 3.104), (-.190, 2.080, 3.098), (.070, 2.045, 3.095), (.387, 2.010, 3.090)]         # filo del frente en cuna, triangulado en cuatro fotos
def baja(P, h): return (P[0], P[1] + (P[2] - h) * .71, h)                                            # chapa de debajo del filo: se mete 71 mm por cada 100 que baja
def pie(P): return baja(P, HB(P[1] + .22))
CI, CD = mez(CRESTA[0], CRESTA[1], .52), mez(CRESTA[2], CRESTA[3], .66)
def torre(s):
    HUESO[0] = TURRET; c = (0, 3.3, 3.05); n = len(PLANTA); ar = lambda P: (*P, HT(P[1])); ab = lambda P: (*P, HB(P[1]))
    K = {1: "tor_d", 2: None, 3: "tor_p", 4: "tor_p2", 5: "tor_i"}
    for i in K: A, B = PLANTA[i], PLANTA[i + 1]; cuad(s, ar(A), ar(B), ab(B), ab(A), "torre", c, K[i])
    cara(s, [ar(PLANTA[i]) for i in (0, 1, 2, 3, 4, 5, 6)], "torre_t", c, "torre_t"); [cara(s, [ar(PLANTA[i]) for i in L], "torre_t", c, "torre_t") for L in ((0, 9, 8), (0, 8, 7), (0, 7, 6))]
    SU = [ab(P) for P in ((-1.125, 2.430), (-1.125, 4.120), (-.600, 4.500), (.300, 4.580), (.945, 4.560), (.984, 2.457))]; SF = [SU[5], ab((.720, 2.070)), ab((.387, 2.070)), pie(CD), pie(CRESTA[2]), pie(CI), pie(CRESTA[0]), ab((-.460, 2.332)), ab((-.977, 2.332)), SU[0]]
    cara(s, SU, "bajo", c); m_ = ab((.360, 2.620)); [cara(s, [a, b_, m_], "bajo", c) for a, b_ in zip(SF, SF[1:])]; cara(s, [SU[0], SU[5], m_], "bajo", c)
    # joroba del centro
    T = [(-.477, 2.420, 3.452), (.075, 2.330, 3.437), (.302, 2.410, 3.442), (.330, 3.050, 3.465), (-.460, 3.050, 3.465)]; q = (0, 2.8, 3.2); r_ = lambda x, d: (x, d, HT(d) - .002)
    cara(s, T, "torre_t", q, "jor_t"); cara(s, [T[0], (-.460, 2.287, 3.313), r_(-.615, 2.420)], "torre", q, "jor0"); cuad(s, T[4], T[0], r_(-.615, 2.420), r_(-.615, 3.240), "torre", q, "jor1"); cuad(s, T[3], T[4], r_(-.615, 3.240), r_(.445, 3.240), "torre", q, "jor2"); cuad(s, T[2], T[3], r_(.445, 3.240), r_(.445, 2.330), "torre", q, "jor3")
    # anillo y cuello
    r = 2 * math.pi / 30; f = lambda g, w, h: (EJET[0] + g * math.sin(w), EJET[1] + g * math.cos(w), h)
    for g0, h0, g1, h1, k in ((.815, 2.585, .815, 2.680, "torre"), (.815, 2.680, .770, 2.700, "torre"), (.770, 2.700, .770, 2.815, "bajo2")):
        for i in range(30): cara(s, [f(g0, i * r, h0), f(g0, i * r + r, h0), f(g1, i * r + r, h1), f(g1, i * r, h1)], k, f(0, 0, h0 - .02))
    bloque(s); hueco_canon(s); lanzas(s); visor_alto(s)
    # costado derecho: registro con marco y caja trasera
    y = lambda d, h, o: (-1.125 - o, d, h); prisma(s, [y(d, h, .010) for d, h in ((2.475, 2.872), (2.945, 2.872), (2.955, 3.272), (2.485, 3.272))], (.012, 0, 0), "torre", "verde2", "reg_d")
    caja(s, -1.185, -1.125, 4.130, 4.185, 3.105, 3.325, "caja_t"); caja(s, -1.18, -1.09, 4.06, 4.13, 3.13, 3.16, "verde2"); caja(s, -1.18, -1.09, 4.06, 4.13, 3.27, 3.30, "verde2")
    # techo: seta, antenas, estacion y tapas
    t = lambda x, d, e: (x, d, HT(d) + e)
    tubo(s, t(-.365, 4.224, 0), t(-.365, 4.224, .185), .026, "verde2", 9); tubo(s, t(-.365, 4.224, .185), t(-.365, 4.224, .235), .085, "verde2", 16, .080)
    tubo(s, t(-.70, 3.30, 0), t(-.70, 3.30, .12), .040, "verde2", 10); tubo(s, t(-.70, 3.30, .12), t(-.70, 3.42, 1.18), .012, "antena", 5, .009); bandera(s)
    tubo(s, t(.700, 4.200, 0), t(.700, 4.200, .27), .036, "verde2", 12); tubo(s, t(.700, 4.200, .27), t(.700, 4.200, .47), .044, "reja_c", 12, chart="cil"); tubo(s, t(.700, 4.200, .47), t(.700, 4.200, .555), .044, "hondo", 12)
    [tubo(s, t(x, 4.33, 0), t(x, 4.33, .22), .018, "verde2", 7) for x in (.80, .86)]
    prisma(s, [t(x, d, .020) for x, d in ((-.98, 3.36), (-.70, 3.36), (-.70, 4.02), (-.98, 4.02))], (0, 0, -.024), "torre_t", "verde2", "tapa_t1"); prisma(s, [t(x, d, .020) for x, d in ((-.40, 3.42), (.52, 3.42), (.52, 4.06), (-.40, 4.06))], (0, 0, -.024), "torre_t", "verde2", "tapa_t2")
    for x, d in ((-.95, 2.62), (-.95, 4.05), (.86, 2.95), (.82, 4.42)): prisma(s, [t(x + a, d, e) for a, e in ((-.050, 0), (.050, 0), (.030, .070), (-.030, .070))], (0, .018, 0), "verde2", "verde2", None, "verde2")
    HUESO[0] = BODY
def tela(u, v):
    """Punto de la bandera: u del asta a la punta, v de abajo arriba. Mide 1,30 x 0,85 m, como la del Pizarro; va en la antena de la torre y ondea hacia atras."""
    h = 3.640 + .85 * v; t = (h - 3.453) / 1.064; w = 2 * math.pi * (1.15 * u - .12 * v); return (-.70 + .060 * math.sqrt(u) * math.sin(w), 3.30 + .12 * t + 1.255 * u, h - .20 * u ** 1.5 + .018 * u * math.cos(w))
def bandera(s):
    n, m = 14, 2
    for lado in (1, -1):
        for i in range(n):
            for j in range(m): L = [tela((i + a) / n, (j + b) / m) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; c = med(L); cuad(s, *L, "bandera", (c[0] - lado, c[1], c[2]), "band_%d" % lado)
def bloque(s):
    """Bloque izquierdo: chapa del frente con la ventana del visor del tirador, talud hasta el tejado y bisel."""
    c = (.60, 2.6, 3.0); y = 2.010; X0, X1, h0, h1 = .387, .700, 2.850, 3.200; tz = lambda x, h: (x, y + (h - h1) / .114 * .325, h)
    L = [(.433, 3.200), (.433, 3.035), (.487, 2.966), (.592, 2.966), (.627, 3.033), (.627, 3.200)]; F = lambda x, h: (x, y, h); A, B = (.460, 3.262), (.600, 3.262)
    for P in ([(X0, h0), (X0, h1), L[0], L[1]], [(X0, h0), L[1], L[2]], [(X0, h0), L[2], L[3], (X1, h0)], [(X1, h0), L[3], L[4]], [(X1, h0), L[4], L[5], (X1, h1)]): cara(s, [F(*p) for p in P], "torre", c, "bloque")
    R = [(X0, 2.330, HT(2.33)), (.915, 2.350, HT(2.35))]
    for P in ([F(X0, h1), F(*L[0]), tz(*A), R[0]], [tz(*A), tz(*B), R[1], R[0]], [F(*L[5]), F(X1, h1), R[1], tz(*B)]): cara(s, P, "torre", c, "bloque_t")
    V = [F(*p) for p in L] + [tz(*B), tz(*A)]; m = med(V); o = lambda P: (P[0], 2.24, min(P[2], 3.255))
    for a, b in zip(V, V[1:] + V[:1]): e = med([a, b]); cara(s, [a, b, o(b), o(a)], "hondo", sg.add(e, sg.sub(e, m)))
    cara(s, [o(P) for P in V], "hondo", c); ojo(s, (.541, 2.030, 3.091), .082, .092)
    # faldilla, bisel con su mirilla y costado de dentro
    cuad(s, F(X0, h0), F(X1, h0), (.720, 2.070, HB(2.07)), (X0, 2.070, HB(2.07)), "torre", c)
    cara(s, [F(X1, h1), R[1], (.984, 2.457, HT(2.457)), (.984, 2.457, HB(2.457)), (.720, 2.070, HB(2.07)), F(X1, h0)], "torre", c, "bis_i")
    cara(s, [F(X0, h0), F(X0, h1), R[0], (X0, 2.330, HB(2.33)), (X0, 2.070, HB(2.07))], "torre", c)
    caja(s, .982, 1.047, 2.86, 2.95, 3.140, 3.262, "caja_t")
def ojo(s, C, w, h):
    """Cabeza de un visor: caja redondeada con la ventana ancha arriba y la lente redonda abajo."""
    P = [(-w, h * .15), (-w * .92, h * .80), (-w * .60, h), (w * .60, h), (w * .92, h * .80), (w, h * .15), (w * .78, -h * .72), (w * .36, -h), (-w * .36, -h), (-w * .78, -h * .72)]; F = [(C[0] + a, C[1], C[2] + b) for a, b in P]; B = [(C[0] + a * 1.05, C[1] + .055, C[2] + b * 1.04) for a, b in P]; c = (C[0], C[1] + .08, C[2])
    cara(s, F, "caja_t", c); [cara(s, [F[i], F[(i + 1) % 10], B[(i + 1) % 10], B[i]], "caja_t", c) for i in range(10)]; [cara(s, [B[i], B[(i + 1) % 10], (B[(i + 1) % 10][0], C[1] + .15, B[(i + 1) % 10][2]), (B[i][0], C[1] + .15, B[i][2])], "caja_t", c) for i in range(10)]
    cara(s, [(C[0] + a, C[1] - .003, C[2] + b) for a, b in ((-w * .70, h * .20), (-w * .70, h * .78), (w * .70, h * .78), (w * .70, h * .20))], "visor", c); cara(s, [(C[0] + w * .44 * math.cos(q), C[1] - .003, C[2] - h * .42 + w * .44 * math.sin(q)) for q in (2 * math.pi * k / 12 for k in range(12))], "visor", c)
def visor_alto(s):
    """Visor del jefe: dos chapas de proteccion y la cabeza entre ellas."""
    z0, z1 = 3.300, 3.650
    for k, L in (("a", [(.559, 2.745), (.474, 2.785), (.460, 2.958), (.559, 2.958)]), ("b", [(.710, 2.750), (.816, 2.788), (.834, 2.958), (.710, 2.958)])):
        c = (sum(p[0] for p in L) / 4, 2.87, 3.45); cara(s, [(*p, z1) for p in L], "caja_t", c, "vist_" + k); [cuad(s, (*L[n], z0), (*L[(n + 1) % 4], z0), (*L[(n + 1) % 4], z1), (*L[n], z1), "caja_t", c, "vis%s%d" % (k, n)) for n in range(4)]
    caja(s, .559, .710, 2.80, 2.94, z0, 3.40, "caja_t"); tubo(s, (.634, 2.86, 3.40), (.634, 2.86, 3.45), .060, "verde2", 14); ojo(s, (.634, 2.752, 3.530), .074, .096); caja(s, .555, .715, 2.935, 2.950, z0, 3.60, "verde2")
def hueco_canon(s):
    """Frente en cuna: ventana de los lanzafumigenos a la derecha, talud por el que sale el canon y chapa baja con su ranura."""
    c = (0, 3.0, 3.10); x = -.460; G_ = [(2.287, 3.313), (2.240, 3.255), (2.277, 2.870), (2.332, HB(2.332))]; XE = (-1.021, -.948, -.940, -.977); P = [(a, *g) for a, g in zip(XE, G_)]
    cara(s, [(-1.125, 2.430, HT(2.43)), *P, (-1.125, 2.430, HB(2.43))], "torre", c, "bis_d")
    cuad(s, P[0], (x, *G_[0]), (x, *G_[1]), P[1], "torre", c, "fre_s"); cuad(s, P[2], (x, *G_[2]), (x, *G_[3]), P[3], "torre", c, "fre_b")
    e = .050; cuad(s, (P[1][0], 2.240 + e, 3.255), (x, 2.240 + e, 3.255), (x, 2.277 + .012, 2.870), (P[2][0], 2.277 + .012, 2.870), "torre", c, "lanz_b"); cuad(s, P[1], (x, *G_[1]), (x, 2.240 + e, 3.255), (P[1][0], 2.240 + e, 3.255), "bajo2", (0, 2.3, 3.4)); cuad(s, P[1], P[2], (P[2][0], 2.289, 2.870), (P[1][0], 2.290, 3.255), "bajo2", (-1.2, 2.3, 3.0))
    C0, C1, C2, C3 = CRESTA; cara(s, [(x, *G_[1]), C0, pie(C0), (x, *G_[3]), (x, 2.289, 2.870), (x, 2.290, 3.255)], "torre", (0, 2.25, 3.0))
    T0, T1, T2 = (-.477, 2.420, 3.452), (.075, 2.330, 3.437), (.302, 2.410, 3.442); K = (x, *G_[0])
    for Q_ in ([K, C0, C1], [K, C1, T1, T0], [C1, C2, T1]): cara(s, Q_, "torre", c, "fre_t")
    for Q_ in ([T1, C2, C3], [T1, C3, (.387, 2.100, 3.2316)], [T1, (.387, 2.100, 3.2316), T2], [T2, (.387, 2.100, 3.2316), (.445, 2.330, HT(2.33) - .002)]): cara(s, Q_, "torre", c, "fre_t")
    # chapa baja, metida hacia abajo: 71 mm por cada 100
    b, z, A, D_ = baja, pie, CI, CD
    for Q_ in ([C0, A, z(A), z(C0)], [A, C1, b(C1, 2.885), b(A, 2.885)], [C1, C2, b(C2, 2.885), b(C1, 2.885)], [C2, D_, z(D_), z(C2)]): cara(s, Q_, "torre", c, "fre_i")
    R = [b(A, 2.885), b(C2, 2.885), z(C2), z(A)]; g = lambda P: (P[0], 2.330, P[2]); cara(s, [sg.add(P, (0, 0, .006)) for P in (R[3], R[2], g(R[2]), g(R[3]))], "bajo2", (0, 2.3, 2.0)); cara(s, [g(P) for P in R], "hondo", c); [cara(s, [u, v, g(v), g(u)], "bajo2", w) for u, v, w in ((R[0], R[1], (0, 2.2, 3.0)), (R[1], R[2], (.5, 2.2, 2.85)), (R[3], R[0], (-.8, 2.2, 2.85)))]
    cara(s, [D_, C3, (.387, 2.010, 2.850), (.387, 2.070, HB(2.07)), z(D_)], "torre", (.9, 2.6, 3.0), "fre_l")
    # camara del canon y tapon de la ametralladora
    caja(s, -.338, -.262, 2.043, 2.250, 3.148, 3.234, "caja_t"); cara(s, [(a, 2.0415, h) for a, h in ((-.326, 3.160), (-.274, 3.160), (-.274, 3.222), (-.326, 3.222))], "hondo", c); tubo(s, (-.300, 2.10, 3.190), (-.300, 2.038, 3.190), .020, "visor", 10)
    tubo(s, (-.218, 2.16, 3.047), (-.218, 2.085, 3.047), .026, "tapon", 10); caja(s, -.250, -.186, 2.105, 2.17, 3.018, 3.078, "verde2")
def lanzas(s):
    """Seis lanzafumigenos en el frente derecho y seis en el costado izquierdo, sobre una repisa."""
    def bote(C, e, l):
        A = tuple(C[i] - e[i] * l for i in range(3)); q = lambda t: tuple(A[i] + e[i] * l * t for i in range(3)); tubo(s, A, q(.80), .049, "verde2", 10); tubo(s, q(.76), q(.92), .056, "verde2", 10); tubo(s, q(.92), C, .053, "goma", 12, .048)
    e = sg.norm((-.30, -.62, .62))
    for C in ((-.898, 2.077, 3.198), (-.736, 2.070, 3.203), (-.575, 2.064, 3.206), (-.895, 2.090, 3.020), (-.734, 2.083, 3.025), (-.572, 2.080, 3.029)): bote(C, e, .205); m = tuple(C[i] - e[i] * .165 for i in range(3)); caja(s, m[0] - .055, m[0] + .055, m[1] - .01, 2.29, m[2] - .055, m[2] + .02, "verde2")
    e = sg.norm((.26, -.44, .86))
    for i in range(6): d = 3.250 + .178 * i; bote((1.062, d - .03, 3.195 + .008 * i), e, .190)
    w = lambda d, P: [(1.0 - .026 * (d - 2.44) + a, d, h + .012 * (d - 3.2)) for a, h in P]; R = [(-.01, 3.055), (.125, 3.015), (.140, 2.975), (.070, 2.915), (-.01, 2.915)]; A, B = w(3.13, R), w(4.30, R); c = med(A + B)
    for i in range(4): cuad(s, A[i], A[i + 1], B[i + 1], B[i], "torre" if i < 2 else "verde2", c, "rep_%d" % i)
    cara(s, A, "verde2", c); cara(s, B, "verde2", c)
def canon(s):
    """MK44S de 30 mm: mantelete facetado (sube y baja) y tubo (retrocede)."""
    X, H = -.080, 3.120; HUESO[0] = GUN; c = (X, 1.9, H); y0, y1, y2, y3 = 1.440, 1.655, 1.690, 2.085
    cara(s, [(X + a, y0, h) for a, h in ((-.055, 3.206), (.055, 3.206), (.103, 3.106), (.055, 3.034), (-.055, 3.034), (-.103, 3.106))], "mantel", c, "man_f")
    for k in (1, -1):
        p = lambda a, d, h, k=k: (X + k * a, d, h); TF, R3, BF, R2, R1, R5, TR, SR, IR, BR = p(.055, y0, 3.206), p(.103, y0, 3.106), p(.055, y0, 3.034), p(.122, y1, 3.126), p(.132, y2, 3.172), p(.132, y2, 3.066), p(.054, y3, 3.266), p(.130, y3, 3.178), p(.126, y3, 3.054), p(.045, y3, 2.988)
        cara(s, [TF, R3, R2, R1], "mantel", c, "man%d" % k); cuad(s, TF, R1, SR, TR, "mantel", c, "man%d" % k); cara(s, [R1, R2, R5, IR, SR], "mantel", c, "mam%d" % k); cara(s, [R3, BF, R5, R2], "mantel", c, "mab%d" % k); cuad(s, BF, BR, IR, R5, "mantel", c, "mab%d" % k)
    cara(s, [(X - .055, y0, 3.206), (X + .055, y0, 3.206), (X + .054, y3, 3.266), (X - .054, y3, 3.266)], "mantel", c, "man_t"); cara(s, [(X - .055, y0, 3.034), (X + .055, y0, 3.034), (X + .045, y3, 2.988), (X - .045, y3, 2.988)], "mantel", c, "man_b"); cara(s, [(X + a, y3, h) for a, h in ((-.054, 3.266), (.054, 3.266), (.130, 3.178), (.126, 3.054), (.045, 2.988), (-.045, 2.988), (-.126, 3.054), (-.130, 3.178))], "mantel", c); caja(s, X - .095, X + .095, 2.05, 2.36, 3.010, 3.235, "bajo2")
    HUESO[0] = REACH; f = lambda d, r, a: (X + r * math.sin(a), d, H + r * math.cos(a)); n = 14
    P = [(-.300, .030), (-.296, .050), (-.272, .057), (-.222, .057), (-.200, .046), (-.195, .033), (.350, .034), (.900, .040), (1.395, .046), (1.400, .055), (1.460, .057)]
    for (d0, r0), (d1, r1) in zip(P, P[1:]):
        k_ = "freno" if d1 <= -.19 else "arma" if d0 > 1.3 else "tubo"; m = (d1 - d0, r1 - r0); l = math.hypot(*m)
        for k in range(n): a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; w = (a + b) / 2; mr, md = (r0 + r1) / 2, (d0 + d1) / 2; cara(s, [f(d0, r0, a), f(d0, r0, b), f(d1, r1, b), f(d1, r1, a)], k_, f(md + m[1] / l * .03, mr - m[0] / l * .03, w), "can%d" % (k * 4 // n) if k_ == "tubo" else None)
    cara(s, [f(-.300, .030, 2 * math.pi * k / n) for k in range(n)], "hueco", (X, 0, H))
    for k in range(6): w = 2 * math.pi * (k + .5) / 6; cara(s, [f(d, .0580, w + e) for d, e in ((-.262, -.24), (-.262, .24), (-.232, .24), (-.232, -.24))], "hueco", (X, -.247, H))
    HUESO[0] = BODY

# Resolucion de cada pieza en la textura
ESCALA = {**{k: .20 for k in ("bajo", "bajo2", "bajo_f", "hondo", "hueco", "antena", "muelle", "metal", "cable", "banda", "taco_l", "gris", "cincha")}, **{k: .42 for k in ("goma", "taco", "tubo", "freno", "verde2", "arma", "canto", "chaflan", "costado_b", "llanta_n", "llanta_b", "llanta_c", "mantel")},
          **{k: .66 for k in ("techo", "torre", "torre_t", "cofre", "cofre_i", "caja_l", "caja_p", "caja_t", "popa", "pala", "pala_b", "chapa_b", "rejilla", "escotilla")}, "capo": .80, "costado": .85, "faro": 1.5, "piloto": 1.5, "visor": 1.2, "frontal": 1.25, "luces": 1.0, "parag": 1.25, "reja": 1.1, "brazo": 1.0}
POR_CHART = {"band_1": 1.25, "band_-1": 1.25, "bajo_f": .60, "bajo_f2": .45, "tor_d": .9, "termica": 1.3, "camara_t": 1.3}
def build():
    s = sg.Ship(); HUESO[0] = BODY; casco(s); ruedas(s); torre(s); canon(s)
    for f in s.faces: k = str(f["chart"]); f["esc"] = POR_CHART.get(k) or (.90 if k[:3] == "rue" else ESCALA.get(f["kind"], .9))
    return s

# ----------------------------------------------------------------------------- pintura
VERDE = (84, 94, 66)                                     # el mismo verde del Pizarro, el Centauro y el Leopardo
def tono(k, c=VERDE): return tuple(max(0, min(255, int(v * k))) for v in c)
LISOS = ("verde", "costado", "chaflan", "canto", "chapa_l", "chapa_b", "frontal", "capo", "techo", "escotilla", "torre", "torre_t", "cofre", "cofre_i", "caja_l", "caja_p", "caja_t", "popa", "pala", "pala_b", "luces", "parag", "brazo", "reja", "llanta", "mantel")
COLOURS = {k: VERDE for k in LISOS}
COLOURS.update({"verde2": tono(.90), "costado_b": tono(.62), "bajo": tono(.34), "bajo2": tono(.46), "bajo_f": tono(.72), "hondo": (26, 28, 24), "hueco": (16, 17, 16), "rejilla": tono(.55), "reja_c": tono(.70), "gris": (116, 120, 106), "goma": (34, 35, 37), "flanco": (57, 54, 51), "banda": (32, 32, 33), "taco": (52, 52, 52), "taco_l": (38, 38, 38), "llanta_n": (30, 32, 35), "llanta_b": tono(.62), "llanta_c": tono(.86),
                "metal": (128, 130, 122), "cristal": (34, 44, 52), "visor": (24, 30, 38), "luna": (92, 100, 104), "faro": (190, 192, 186), "naranja": (206, 104, 34), "piloto": (70, 34, 32), "rojo": (186, 44, 38), "cable": (40, 41, 42), "cincha": (170, 168, 150), "burlete": (70, 50, 42), "tapon": (30, 120, 112), "arma": (36, 38, 42), "tubo": (46, 49, 54), "freno": (92, 90, 82), "antena": (44, 46, 42), "muelle": (40, 42, 40), "bandera": (172, 26, 32)})
PLAIN, GRIME = set(COLOURS), 0.3
def extra(img, d, charts, density, to_px):
    """Detalle pintado a tres veces el tamano y reducido: juntas, pernos, antideslizante, ruedas, luces y marcas."""
    import numpy as np
    K = 3; A = np.asarray(img.convert("RGB")).astype(np.float32); rng = np.random.default_rng(21); g = np.zeros(A.shape[:2], np.float32)
    for n, p in ((90, .040), (340, .030)): g += p * (np.asarray(Image.fromarray(rng.random((n, n)).astype(np.float32)).resize(img.size, Image.BICUBIC)) * 2 - 1)
    lona_ = Image.fromarray(np.clip(A * (1 + g[..., None]), 0, 255).astype(np.uint8)).resize((img.width * K, img.height * K), Image.NEAREST)
    pinta(ImageDraw.Draw(lona_), charts, density * K, lambda c, p: tuple(v * K for v in to_px(c, p))); img.paste(lona_.resize(img.size, Image.BOX))
ROJO, GUALDA, BLANCO = (204, 28, 32), (254, 206, 26), (232, 232, 226)
LETRAS_ = {**LETRAS, "x": [[(.02, 0), (.44, .66)], [(.02, .66), (.44, 0)]]}
def rotulo(D, q, t, alto, ancho, col, w):
    """Letra gruesa y estrecha, encajada en su ancho real."""
    A = {" ": .22, "x": .46}; n = sum(A.get(c, .52) for c in t) + .24 * (len(t) - 1); e = (ancho - w) / n; x = 0
    for c in t:
        for L in LETRAS_[c]:
            P = [q((x + a) * e, b * alto) for a, b in L]; g = max(1, int(w * rotulo.u)); D.line(P, fill=col, width=g, joint="curve"); [D.ellipse((p[0] - g / 2, p[1] - g / 2, p[0] + g / 2, p[1] + g / 2), fill=col) for p in P]
        x += A.get(c, .52) + .24
CAPO_L = [((-.91, -.83), (-.77, -.96)), ((-.77, -.96), (-.09, -.94)), ((-.09, -.94), (.10, -.68)), ((.10, -.68), (.11, -.34)), ((.11, -.34), (.16, .01)), ((-.91, -.83), (-1.02, -.45)), ((-.27, -.96), (-.26, -1.66)), ((-.07, -1.0), (.55, -1.01)), ((.55, -1.01), (.56, -1.49)), ((.56, -1.49), (-.26, -1.50)), ((-.09, -.94), (-.07, -1.0)), ((.63, -.82), (1.08, -.81)), ((1.08, -.81), (1.10, -1.31)), ((1.10, -1.31), (.63, -1.33)), ((.63, -1.33), (.63, -.82)), ((.10, -.72), (1.20, -.72))]
CAPO_P = [(-1.04, -1.05), (-.43, -1.04), (-.15, -1.09), (.17, -1.09), (.49, -1.06), (-.80, -.86), (-.43, -1.57), (-.15, -1.57), (-.15, -1.40), (.17, -1.39), (.12, -1.57), (.51, -1.57), (.50, -1.42), (.67, -1.40), (.72, -1.27), (.72, -.91), (.51, -.87), (.04, -.91), (-.07, -.86), (.23, -.75), (.23, -.65), (.51, -.39), (.80, -.75), (.79, -.64), (1.0, -.91), (1.02, -1.58), (1.03, -.63), (.23, -.14), (-.55, -.45), (-.55, -.10), (.70, -.14)]
LAT_P = [(1.89, 2.42), (1.20, 2.39), (1.02, 2.39), (.42, 2.33), (.23, 2.30), (2.35, 1.67), (1.73, 1.66), (-.72, 1.62), (-.84, 2.02)]
BANDERA_L = {-1: ((3.05, 3.32), (3.03, 2.43)), 1: ((2.09, 2.38), (2.40, 2.93))}                       # bandera y letrero de cada costado, medidos en las fotos
def pinta(D, charts, density, to_px):
    JU, TO, LU = tono(.44), tono(.62), tono(1.22); rnd = random.Random(8); ch = {}
    BORDES = {"torre", "caja_t", "caja_l", "caja_p", "cofre", "popa", "escotilla", "luces", "parag", "frontal", "chapa_l", "chapa_b", "mantel", "pala", "reja"}
    for c in charts:
        key = str(c["key"]); ch[key] = c; u = density * M * c["k"]; lw = max(2, round(.009 * u)); q = lambda x, d, h, c=c: to_px(c, Q(x, d, h)); sx = -1 if key.endswith("_-1") or key.endswith("-1") else 1
        def linea(a, b, col=JU, w=1.0): D.line([q(*a), q(*b)], fill=col, width=max(1, int(lw * w)))
        def poli(L, col): D.polygon([q(*p) for p in L], fill=col)
        def punto(p, r=.010, col=TO): a = q(*p); g = r * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=col)
        def perno(p, r=.013, claro=False): punto(p, r * 1.7, tono(.80)); punto(p, r * 1.15, tono(.50)); a = q(*p); g = r * .75 * u; D.ellipse((a[0] - g * 1.2, a[1] - g * 1.4, a[0] + g * .8, a[1] + g * .6), fill=(176, 178, 170) if claro else tono(1.18))
        for f in c["faces"]:
            k = f["kind"]; n = f["n"]; W = [m3(p) for p in f["pts"]]; P = [to_px(c, p) for p in f["pts"]]; mn = [min(w[i] for w in W) for i in range(3)]; mx = [max(w[i] for w in W) for i in range(3)]; md = [(a + b) / 2 for a, b in zip(mn, mx)]
            if k in BORDES and key not in ("torre_t", "bloque", "bloque_t", "fre_t", "fre_i", "fre_1", "fre_-1", "bajo_f"): D.line(P + P[:1], fill=tono(.76), width=lw)
            if k == "banda": a, b, e, g_ = W[:4]; [linea(mez(a, g_, t), mez(b, e, t), (22, 22, 23), 1.5) for t in (.36, .64)]; linea(mez(a, b, .5), mez(g_, e, .5), (22, 22, 23), 1.8)
            elif k == "taco":
                for _ in range(2): punto(mez(mez(W[0], W[1], rnd.uniform(.2, .8)), mez(W[3], W[2], rnd.uniform(.2, .8)), rnd.uniform(.2, .8)), rnd.uniform(.006, .013), (64, 62, 60))
            elif k == "rejilla" and n[2] > .8:
                y = mn[1] + .03
                while y < mx[1] - .02: linea((mn[0] + .02, y, md[2]), (mx[0] - .02, y, md[2]), tono(.92), 1.1); y += .030
                x = mn[0] + .02
                while x < mx[0]: linea((x, mn[1] + .02, md[2]), (x, mx[1] - .02, md[2]), tono(.80), .8); x += .12
                D.line(P + P[:1], fill=tono(.92), width=lw * 3)
            elif k == "reja" and abs(n[2]) < .6: [punto(mez(mez(W[0], W[1], a), mez(W[3], W[2], a), b), .010, (24, 26, 22)) for a in (.2, .5, .8) for b in (.2, .5, .8)]
            elif k == "faro" and n[1] < -.9:
                a = q(*md); r = (mx[0] - mn[0]) / 2; [D.ellipse((a[0] - g * r * u, a[1] - g * r * u, a[0] + g * r * u, a[1] + g * r * u), fill=col) for g, col in ((1.02, (30, 32, 32)), (.92, (72, 76, 78)), (.78, (38, 42, 46)), (.52, (104, 110, 112)), (.30, (196, 198, 192)))]
                g = r * u; D.ellipse((a[0] - g * .55, a[1] - g * .62, a[0] - g * .15, a[1] - g * .28), fill=(224, 226, 222))
            elif k == "visor": D.polygon([tuple(v + (w - v) * .22 for v, w in zip(p, q(*md))) for p in P], fill=(16, 20, 26)); a = q(*md); g = (mx[0] - mn[0]) * .16 * u; D.ellipse((a[0] - g * 1.6, a[1] - g * 1.2, a[0] - g * .4, a[1] - g * .2), fill=(84, 98, 108))
            elif k == "cristal" and len(W) == 4: a = [q(*mez(mez(W[0], W[1], i), mez(W[3], W[2], i), j)) for i, j in ((.55, .15), (.80, .15), (.66, .85), (.41, .85))]; D.polygon(a, fill=(58, 74, 84))
            elif k == "piloto" and n[1] > .9:                                                       # leds: blancos arriba y rojos abajo
                h = lambda a, b: (mn[0] + (mx[0] - mn[0]) * a, md[1], mn[2] + (mx[2] - mn[2]) * b); poli([h(a, b) for a, b in ((.08, .06), (.92, .06), (.92, .94), (.08, .94))], (74, 44, 42)); poli([h(a, b) for a, b in ((.08, .52), (.92, .52), (.92, .94), (.08, .94))], (96, 98, 102))
                [punto(h(a, b), .011, (206, 208, 212) if b > .5 else (150, 56, 50)) for a in (.20, .40, .60, .80) for b in (.16, .36, .62, .82)]
            elif k == "naranja" and abs(n[0]) > .9: D.line(P + P[:1], fill=tono(.45), width=lw * 2); linea((md[0], mn[1] + .02, md[2]), (md[0], mx[1] - .02, md[2]), (238, 178, 104), 1.4)
            elif k == "caja_t" and max(abs(v) for v in n) > .9 and key[:2] != "te": pass
        # ---- piezas grandes
        if key in ("lat_1", "lat_-1"):
            F = lambda d, h: (sx * XS(h), d, h); L = lambda a, b, col=JU, w=1.0: linea(F(*a), F(*b), col, w)
            for d in (.318, 1.113, 2.70, 3.491, 4.278, 5.07): L((d, interp(BAJO, d)), (d, interp(ALTO, d)), JU, 1.1); L((d - .012, interp(BAJO, d)), (d - .012, interp(ALTO, d)), tono(1.12), .7)
            L((6.05, 2.590), (5.850, 1.685), tono(.24), 2.8); L((5.87, 1.730), (6.44, 1.745), TO, 1.0); L((6.44, 1.745), (6.44, 1.890), TO, 1.0); L((6.44, 1.890), (6.53, 1.892), TO, 1.0)
            [perno(F(*p)) for p in LAT_P]; [perno(F(d, h), .008) for d, h in ((5.96, 1.72), (6.10, 1.72), (6.36, 1.73), (6.47, 1.83), (6.47, 1.72))]
            if sx < 0:                                                                              # puerta de acceso
                PU = [(2.255, 1.598), (2.240, 2.365), (1.800, 2.355), (1.805, 1.592)]; [L(a, b, tono(.36), 1.5) for a, b in zip(PU, PU[1:])]; [perno(F(d, h)) for d, h in ((2.15, 2.26), (1.88, 1.97), (2.16, 1.70))]; [punto(F(d, h), .018, tono(.42)) for d, h in ((2.235, 2.11), (2.240, 1.86))]
                [L((1.80, h), (1.905, h), tono(.60), 3.0) for h in (2.232, 1.765)]; [L((1.735, h), (1.70, h), tono(.60), 1.0) for h in (2.232, 1.765)]
            else: PU = [(1.570, 1.592), (1.570, 1.995), (2.040, 2.000), (2.060, 1.600)]; [L(a, b, tono(.36), 1.4) for a, b in zip(PU, PU[1:])]; [punto(F(d, h), .016, tono(.42)) for d, h in ((1.63, 1.93), (1.98, 1.94), (1.80, 1.66))]; [L((d, 1.945), (d, 2.040), tono(.50), 2.0) for d in (1.70, 1.90)]
            (a, b), (e, g) = BANDERA_L[sx]; r = lambda h0, h1, col: poli([F(a, h0), F(b, h0), F(b, h1), F(a, h1)], col); r(2.10, 2.31, ROJO); r(2.1525, 2.2575, GUALDA)
            rotulo.u = u; w = .034; s_ = 1 if g > e else -1; rotulo(D, lambda i, j: q(*F(e + s_ * (.035 + w / 2 + i), 2.10 + w / 2 + j)), "VCR 8x8", .21 - w, abs(g - e) - .035, BLANCO, w)
        elif key in ("fre_1", "fre_-1"):
            FT, BT, FB = LA(*ALTO[0]), (1.160, -1.664, 1.780), LA(*BAJO[0]); n = sg.cross(sg.sub(BT, FT), sg.sub(FB, FT)); X = lambda d, h: (sx * (FT[0] - (n[1] * (d - FT[1]) + n[2] * (h - FT[2])) / n[0]), d, h)
            [perno(X(*p), .014) for p in ((-1.0, 1.95), (-1.33, 1.81), (-.91, 1.59), (-1.40, 1.38))]; [linea(X(*a), X(*b), TO, 1.2) for a, b in (((-1.42, 1.765), (-1.40, 1.525)), ((-1.40, 1.525), (-1.62, 1.520)), ((-1.42, 1.765), (-1.48, 1.780)), ((-1.48, 1.780), (-1.65, 1.780)))]
        elif key in ("frb_1", "frb_-1"): F = lambda t, v: tuple(a * (sx if i == 0 else 1) for i, a in enumerate(mez(mez(LA(*BAJO[0]), (1.263, -1.352, 1.223), t), mez((1.470, -.456, 1.550), (.945, -.830, .806), t), v))); perno(F(.10, .5), .014); D.polygon([q(*F(*p)) for p in ((.30, .15), (.30, .60), (.62, .70), (.55, .25))], outline=tono(.45), width=lw * 2); D.polygon([q(*F(*p)) for p in ((.66, .25), (.66, .75), (.92, .75), (.90, .28))], fill=(30, 32, 30), outline=tono(.70), width=lw * 2)
        elif key == "frontal":
            y = -1.665; F = lambda x, h: (x, y, h); [perno(F(*p), .012, True) for p in ((-.48, 1.738), (-.48, 1.620), (-.01, 1.678), (.46, 1.732), (.46, 1.618))]
            for s_ in (1, -1):
                linea(F(s_ * .742, 1.545), F(s_ * .742, 1.778), tono(.36), 1.4); L = [(.805, 1.575), (.762, 1.672), (.790, 1.702), (1.095, 1.748), (1.158, 1.752)]; [linea(F(s_ * a[0], a[1]), F(s_ * b[0], b[1]), tono(.48), 1.8) for a, b in zip(L, L[1:])]; [linea(F(s_ * a[0], a[1] - .007), F(s_ * b[0], b[1] - .007), tono(1.12), .8) for a, b in zip(L, L[1:])]
                [perno(F(s_ * a, h), .011, True) for a, h in ((.770, 1.742), (.770, 1.560), (1.128, 1.728), (1.110, 1.560))]; [punto(F(s_ * a, h), .006, (24, 26, 24)) for a, h in ((.870, 1.708), (.930, 1.708), (1.012, 1.708), (.93, 1.61), (1.05, 1.61))]
                poli([F(s_ * a, h) for a, h in ((.985, 1.722), (1.090, 1.732), (1.090, 1.758), (.985, 1.748))], (38, 42, 40)); punto(F(s_ * .970, 1.590), .010, BLANCO)
            a, b, h0, h1 = -.690, -.580, 1.645, 1.712; poli([F(a, h0), F(b, h0), F(b, h1), F(a, h1)], ROJO); t = (h1 - h0) / 4; poli([F(a, h0 + t), F(b, h0 + t), F(b, h1 - t), F(a, h1 - t)], GUALDA)
        elif key in ("bajo_f", "bajo_f2"):
            F = lambda X, Y: (lambda x, h: (x, -1.666 + (1.543 - h) * .98, h))((X - 1062) / 731, 1.543 - (Y - 45) * .00127)
            if key == "bajo_f":
                L = [(120, 285), (270, 145), (690, 98), (820, 120), (890, 95), (985, 95), (1060, 122), (1350, 102), (1420, 82), (1830, 108), (1880, 280)]; [linea(F(*a), F(*b), tono(1.05), 1.6) for a, b in zip(L, L[1:])]
                for T in ([(280, 200), (375, 245), (335, 280), (250, 280)], [(360, 172), (485, 172), (420, 218)], [(795, 160), (900, 160), (880, 200), (800, 255)], [(1070, 190), (1140, 270), (1030, 270)], [(1115, 150), (1305, 150), (1190, 247)], [(1310, 205), (1330, 270), (1240, 270)], [(1600, 145), (1715, 140), (1640, 187)], [(1760, 165), (1730, 235), (1640, 240)], [(215, 240), (205, 285), (145, 287)], [(400, 265), (455, 288), (375, 288)]): poli([F(*p) for p in T], tono(.40)); m = F(sum(p[0] for p in T) / len(T), sum(p[1] for p in T) / len(T)); [linea(F(*a), F(*b), tono(1.0) if (a[1] + b[1]) / 2 > sum(p[1] for p in T) / len(T) else tono(.55), 1.2) for a, b in zip(T, T[1:] + T[:1])]
                [perno(F(*p), .012) for p in ((268, 165), (1062, 140), (1368, 133), (1812, 122))]
        elif key == "capo":
            for _ in range(9000):                                                                   # pintura antideslizante
                x, d = rnd.uniform(-1.38, 1.38), rnd.uniform(-1.655, 0); punto(CA(x, d), rnd.uniform(.0025, .0050), tono(rnd.choice((.82, .88, 1.10, 1.16))))
            for a, b in CAPO_L: linea(CA(*a), CA(*b), tono(1.10), 5.0)
            for a, b in CAPO_L: linea(CA(*a), CA(*b), JU, 1.3)
            for x, d in CAPO_P: poli([CA(x + a, d + b) for a, b in ((-.034, -.030), (.030, -.034), (.034, .030), (-.030, .034))], tono(1.06)); perno(CA(x, d), .010, True)
            T = [(-1.04, -.44), (-.86, -.44), (-.83, -.58), (-1.01, -.58)]; poli([CA(*p) for p in T], tono(.40)); D.line([q(*CA(*p)) for p in T + T[:1]], fill=tono(1.12), width=lw * 2)
        elif key[:3] == "brz":
            xs = [p for f in c["faces"] for p in map(m3, f["pts"])]; a, b = min(p[1] for p in xs), max(p[1] for p in xs); x = xs[0][0]
            for k in range(6): t = .16 + .125 * k; d = a + (b - a) * t; punto(CA(x, d, .040 + .052 * t), .011 + .008 * t, (26, 28, 24))
        elif key == "termica": F = lambda a, b: CA(-.068 + a, -.42 - .095, b); pass
        elif key in ("esc_c", "esc_j", "esc_t"):
            xs = [m3(p) for f in c["faces"] for p in f["pts"]]; m = [sum(p[i] for p in xs) / len(xs) for i in range(3)]; D.line([q(*mez(p, m, .10)) for p in xs + xs[:1]], fill=TO, width=lw * 2); [perno(mez(p, m, .045), .009) for p in xs]
        elif key in ("techo0", "techo1"):
            z = lambda x, d: (x, d, ZT(d))
            if key == "techo1": [linea(z(*a), z(*b), JU, 1.3) for a, b in (((-1.24, .02), (-.08, .02)), ((-.08, .02), (-.08, 1.80)), ((-.08, 1.80), (-1.24, 1.80)), ((-.08, .02), (1.24, .02)))]
            else: [linea(z(*a), z(*b), JU, 1.3) for a, b in (((-.08, .45), (-.08, 1.80)), ((-.08, 1.80), (-1.24, 1.80)), ((-1.22, 4.62), (1.22, 4.62)), ((-.66, 4.62), (-.66, 5.74)), ((.66, 4.62), (.66, 5.74)))]; [perno(z(sx_ * x, d), .012) for sx_ in (1, -1) for x, d in ((1.24, .60), (1.24, 1.40), (1.24, 2.20), (1.24, 3.00), (1.24, 3.80), (1.24, 4.50), (1.20, 5.20), (.72, 5.68))]
        elif key in ("cofre_1", "cofre_-1"):
            F = lambda x, h: (sx * x, 6.552 - .063 * (h - 1.88), h)
            if sx < 0:
                L = [(.715, 1.950), (.690, 2.560), (.715, 2.640), (.800, 2.695), (1.110, 2.695), (1.270, 2.610), (1.310, 2.545), (1.365, 1.990), (1.335, 1.925), (.745, 1.920), (.715, 1.950)]; [linea(F(*a), F(*b), tono(.36), 2.0) for a, b in zip(L, L[1:])]; [linea(F(*mez(a, m_, .02)), F(*mez(b, m_, .02)), tono(1.12), .9) for m_ in ((1.0, 2.3),) for a, b in zip(L, L[1:])]
                [linea(F(x - .070, h), F(x + .035, h), tono(.58), 4.0) for x, h in ((1.318, 2.455), (1.352, 2.060))]; punto(F(.790, 1.985), .034, tono(.50)); punto(F(.790, 1.985), .017, (28, 30, 26))
            else:
                for R in ([(1.345, 2.187), (1.300, 2.570), (1.180, 2.630), (1.200, 2.187)], [(1.105, 2.187), (1.090, 2.660), (.935, 2.660), (.950, 2.187)], [(.865, 2.050), (.850, 2.650), (.708, 2.580), (.722, 2.045)]):
                    D.polygon([q(*F(*p)) for p in R], fill=tono(1.05)); [linea(F(*a), F(*b), tono(k_), 1.5) for (a, b), k_ in zip(zip(R, R[1:] + R[:1]), (.66, 1.16, 1.14, .62))]
                poli([F(a, h) for a, h in ((1.060, 1.968), (1.260, 1.968), (1.260, 2.088), (1.060, 2.088))], (40, 43, 36)); [punto(F(1.08 + .04 * k_, 1.978), .006, (150, 152, 140)) for k_ in range(5)]; linea(F(.69, 1.955), F(1.46, 1.955), tono(.56), 1.2); [linea(F(x, 1.93), F(x, 2.005), tono(.40), 3.0) for x in (1.425, .720)]
        elif key in ("parag_1", "parag_-1"):
            F = lambda x, h: (x, 6.600, h)
            for x in (1.440, 1.330, 1.230, 1.120): punto(F(sx * x, 1.638), .038, tono(.66)); punto(F(sx * x, 1.638), .034, tono(1.10)); punto(F(sx * x, 1.638), .012, (150, 152, 142))
            if sx > 0: a, b, h0, h1 = .770, .890, 1.606, 1.668; t = (h1 - h0) / 4; poli([F(a, h0), F(b, h0), F(b, h1), F(a, h1)], ROJO); poli([F(a, h0 + t), F(b, h0 + t), F(b, h1 - t), F(a, h1 - t)], GUALDA)
        elif key[:6] == "tapa_l": [perno((sx * x, 6.582, h), .008) for x in (.915, 1.25) for h in (1.72, 1.865)]
        elif key[:4] in ("cja_", "cji_"): x = sx * (1.482 if key[:4] == "cja_" else .700); [perno((x, d, h), .012) for d, h in ((6.09, 1.40), (5.73, 1.40), (5.37, 1.39), (5.77, 1.14), (5.50, 1.14))]; linea((x, 5.11, 1.655), (x, 6.60, 1.690), tono(.36), 1.6)
        elif key[:4] == "cjp_": F = lambda x, h: (sx * x, 5.866 + (h - .942) * 1.1595, h); [([punto(F(x, h), .026, tono(.50))], punto(F(x, h - .004), .015, (34, 36, 30))) for x, h in ((.86, 1.40), (1.28, 1.40), (.86, 1.20), (1.28, 1.20), (.86, 1.01), (1.28, 1.01))]
        elif key == "porton2":                                                                    # H: de pixeles de la foto de popa a metros
            y = 5.792; H_ = lambda X, Y: ((562 - X) / 318, y, 2.475 - (Y - 285) / 316); [(punto(H_(*p), .030, tono(.62)), punto(H_(*p), .026, tono(1.06)), punto(H_(*p), .011, (150, 152, 142))) for p in ((384, 295), (543, 295), (592, 295), (745, 295), (541, 338), (591, 338), (404, 449), (719, 450), (367, 500), (683, 500), (366, 600), (437, 600), (749, 602), (466, 660), (647, 660))]; linea(H_(566, 285), H_(566, 360), tono(.50), 1.4); linea(H_(435, 634), H_(690, 634), tono(.50), 1.4); linea(H_(672, 478), H_(768, 478), tono(.60), 1.2)
        elif key == "puerta": y = 5.812; [(punto((x, y, h), .030, tono(.62)), punto((x, y, h), .026, tono(1.06)), punto((x, y, h), .011, (150, 152, 142))) for x, h in ((.215, 2.060), (-.345, 2.060), (.215, 1.385), (-.345, 1.385))]
        elif key == "cam_l": punto((-1.355, 4.70, 2.70), .040, tono(.60)); punto((-1.355, 4.70, 2.70), .030, (26, 28, 30))
        elif key == "camara_t": punto((-.078, 5.91, 2.712), .034, (30, 32, 30)); punto((-.078, 5.91, 2.712), .020, (70, 82, 92))
        elif key == "tor_d":
            F = lambda d, h: (-1.125, d, h)
            for d in (3.00, 3.50): linea(F(d, HB(d)), F(d, HT(d)), tono(.40), 1.3)
            for d in (2.46, 2.98, 3.04, 3.46, 3.54, 4.08): [perno(F(d, h), .010) for h in (HB(d) + .045, HT(d) - .045)]
            for d in (3.27, 3.80): [perno(F(d, h), .010) for h in (HB(d) + .045, HT(d) - .045)]
        elif key == "reg_d":
            F = lambda d, h: (-1.135, d, h); R = [(2.490, 2.888), (2.930, 2.888), (2.940, 3.256), (2.500, 3.256)]; [linea(F(*a), F(*b), tono(.44), 1.5) for a, b in zip(R, R[1:] + R[:1])]; [punto(F(d, h), .013, tono(.42)) for d, h in ((2.525, 2.99), (2.525, 3.15), (2.90, 2.93), (2.90, 3.21))]
        elif key == "bis_d": z = lambda a, h: mez((-1.000, 2.298, h), (-1.125, 2.430, h), a); linea(z(-.35, 3.03), z(1, 3.03), tono(.55), 1.2); [perno(z(a, h), .010) for a in (.02, .86) for h in (2.85, 3.00, 3.07, 3.24)]; poli([z(a, h) for a, h in ((.34, 3.105), (.68, 3.105), (.68, 3.185), (.34, 3.185))], (26, 28, 24))
        elif key in ("tor_i",):
            A, B = PLANTA[6], PLANTA[5]; X = lambda d: A[0] + (B[0] - A[0]) * (d - A[1]) / (B[1] - A[1]); F = lambda d, h: (X(d), d, h)
            for d in (3.05, 3.70): linea(F(d, HB(d)), F(d, HT(d)), tono(.40), 1.3)
            for d in (2.50, 3.00, 3.10, 3.64, 3.76, 4.48): [perno(F(d, h), .010) for h in (HB(d) + .045, HT(d) - .045)]
        elif key == "bis_i":
            z = lambda d, h: (.700 + .284 * (d - 2.010) / .447, d, h); linea(z(2.250, 2.80), z(2.250, 3.28), tono(.42), 1.2); [perno(z(d, h), .010) for d, h in ((2.05, 2.89), (2.05, 3.14), (2.215, 2.86), (2.215, 3.22), (2.285, 2.85), (2.285, 3.24), (2.430, 2.85), (2.430, 3.05), (2.430, 3.26))]; poli([z(d, h) for d, h in ((2.350, 3.140), (2.420, 3.140), (2.420, 3.225), (2.350, 3.225))], (26, 28, 24))
        elif key in ("tor_p", "tor_p2"):
            A, B = (PLANTA[3], PLANTA[4]) if key == "tor_p" else (PLANTA[4], PLANTA[5]); [perno((*mez(A, B, t), h), .010) for t in (.06, .35, .65, .94) for h in (2.87, 3.32)]
        elif key == "bloque": [perno((x, 2.01, h), .010) for x, h in ((.412, 3.050), (.412, 2.880), (.412, 3.170), (.665, 3.050), (.665, 2.880), (.665, 3.170))]; linea((.387, 2.01, 2.856), (.70, 2.01, 2.856), tono(.44), 1.4); poli([(x, 2.01, h) for x, h in ((.520, 2.895), (.560, 2.895), (.540, 2.930))], (30, 32, 28))
        elif key == "bloque_t": [perno((x, 2.10, 3.231), .009) for x in (.41, .70)]
        elif key == "fre_t":
            t = lambda a, b, k_: mez(a, b, k_); J1, J2 = ((-.333, 2.397, 3.448), (-.340, 2.096, 3.101)), ((.075, 2.330, 3.437), (.070, 2.045, 3.095)); [linea(*J, tono(.40), 1.6) for J in (J1, J2)]; linea(CRESTA[0], CRESTA[1], tono(1.10), 1.2); linea(CRESTA[1], CRESTA[3], tono(1.10), 1.2)
            [perno(p, .011) for p in ((-.440, 2.150, 3.152), (-.375, 2.140, 3.152), (-.440, 2.350, 3.375), (-.375, 2.350, 3.394), (-.290, 2.360, 3.406), (-.290, 2.130, 3.147), (.020, 2.300, 3.392), (.120, 2.270, 3.380), (.125, 2.085, 3.153), (.310, 2.055, 3.160))]
        elif key == "fre_i": b = lambda x, h: (x, 2.080 - .125 * (x + .19) / .55 + (3.095 - h) * .71, h); [perno(b(x, h), .012) for x, h in ((-.400, 3.055), (-.400, 2.845), (-.305, 3.055), (-.305, 2.920), (.045, 3.055), (.105, 3.055), (.105, 2.840), (.225, 2.840), (.045, 2.920))]; [linea(b(x, 3.095), b(x, h), tono(.40), 1.4) for x, h in ((-.345, 2.80), (.070, 2.885))]
        elif key == "fre_l": perno((.330, 2.040, 3.040), .011); perno((.340, 2.090, 2.850), .011)
        elif key in ("fre_s", "fre_b"): [perno((x, 2.264 if key == "fre_s" else 2.303, 3.284 if key == "fre_s" else 2.832), .010) for x in (-.930, -.720, -.510)]
        elif key == "lanz_b": linea((-.94, 2.29, 3.25), (-.465, 2.29, 3.25), tono(.45), 2.0); [perno((x, 2.29, h), .010) for x in (-.925, -.815, -.655, -.490) for h in (2.890, 3.110, 3.225)]
        elif key == "torre_t":
            t = lambda x, d: (x, d, HT(d)); [linea(t(*a), t(*b), JU, 1.2) for a, b in (((-1.10, 3.00), (-.62, 3.00)), ((-1.10, 3.30), (.98, 3.30)), ((-.55, 3.30), (-.55, 4.48)), ((.60, 3.30), (.60, 4.55)))]; [perno(t(x, d), .010) for x, d in [(-1.08, d) for d in (2.6, 3.05, 3.5, 3.95)] + [(.93, d) for d in (2.5, 3.0, 3.5, 4.0, 4.5)] + [(-.5, 4.45), (0, 4.48), (.4, 4.50), (-.80, 2.32)]]
        elif key == "jor_t": [linea((x, 2.40, 3.455), (x, 3.05, 3.465), JU, 1.3) for x in (-.24, .12)]; [perno((x, d, 3.456), .010) for x in (-.42, -.20, .08, .30) for d in (2.44, 2.72, 3.00)]
        elif key[:3] == "vis": xs = [m3(p) for f in c["faces"] for p in f["pts"]]; m = [sum(p[i] for p in xs) / len(xs) for i in range(3)]; [perno(mez(p, m, .14), .008) for p in xs]
        elif key == "pala": F = lambda x, t: mez((x * .610, -1.490, 1.207), (x * .720, -1.560, .860), t); linea(F(-1, .13), F(1, .13), tono(1.14), 2.0); linea(F(-1, .90), F(1, .90), tono(.70), 2.0); [punto(F(x, .86), .012, (120, 84, 56)) for x in (-.62, .56)]
        elif key == "cil":
            for f in c["faces"]:
                W = [m3(p) for p in f["pts"]]
                if len(W) == 4: [linea(mez(W[0], W[3], t), mez(W[1], W[2], t), (30, 32, 28), 1.6) for t in (.15, .35, .55, .75, .92)]
    ruedas_pinta(D, ch, to_px, density * M); bandera_pinta(D, ch, to_px, lambda u, v: Q(*tela(u, v)))
def ruedas_pinta(D, ch, to_px, u0):
    """Cara de fuera: flanco con aros y polvo, llanta negra, plato verde con su reborde y buje con el punto del centro."""
    rnd = random.Random(5)
    for sx in (1, -1):
        for j, d in enumerate(EJES):
            c = ch["rue%d_%d" % (j, sx)]; u = u0 * c["k"]; lw = max(2, round(.009 * u)); q = lambda r, w: to_px(c, Q(sx * 1.4, d + r * math.sin(w), RODA + r * math.cos(w))); o = q(0, 0); aro = lambda r, col, w: D.ellipse((o[0] - r * u, o[1] - r * u, o[0] + r * u, o[1] + r * u), outline=col, width=max(1, int(lw * w)))
            for _ in range(500): r, w = rnd.uniform(.35, .60), rnd.uniform(0, 2 * math.pi); k = rnd.choice(((60, 56, 52), (66, 60, 54), (46, 46, 46))); P = [q(r, w + .02 * i) for i in range(rnd.randint(3, 9))]; D.line(P, fill=k, width=max(1, int(lw * rnd.uniform(.5, 1.6))))
            for r, col, w in ((.572, (64, 62, 60), 1.0), (.560, (40, 40, 40), 1.2), (.470, (64, 62, 60), .9), (.390, (62, 60, 58), 1.0), (.372, (36, 36, 37), 1.4), (.322, (22, 23, 25), 2.6), (.300, (58, 62, 64), 1.0), (.236, tono(1.10), .9), (.150, tono(1.12), .9)): aro(r, col, w)
            for k in range(28):                                                                     # letras en relieve del flanco: solo su mancha
                if k % 14 < 5: w = 2 * math.pi * k / 28 + j; D.line([q(.515, w), q(.515, w + .10)], fill=(66, 65, 63), width=lw * 3)
            a = q(0, 0); g = .013 * u; D.ellipse((a[0] - g, a[1] - g, a[0] + g, a[1] + g), fill=(26, 28, 24))
