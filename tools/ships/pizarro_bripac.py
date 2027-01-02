"""Pizarro de la BRIPAC mecanizada, para tools/shipgen.py: la malla y la pintura del Pizarro (pizarro.py) con las marcas de la brigada.

Es una version imaginada para el mod: la BRIPAC va sobre ruedas y no tiene Pizarro. Lleva el escudo de la brigada (paracaidas blanco y aspa de
Borgoña sobre campo negro, sin corona y en tono apagado), la placa RIPAC 5 y un 5 en el circulo del glacis, por el Regimiento "Zaragoza" 5 de
Paracaidistas, que es el de la bandera de infanteria protegida. El numeral 510 es inventado.
"""
import math
import pizarro as base

Q, build, COLOURS, PLAIN, GRIME = base.Q, base.build, base.COLOURS, base.PLAIN, base.GRIME
NEGRO, BLANCO, ORO, GRIS = (30, 31, 31), (180, 182, 172), (158, 129, 58), (104, 106, 101)
def escudo(D, q, z, u, sx):
    """Escudo de la BRIPAC en el sitio del leon del RIMZ 31. a: hacia la popa; b: hacia arriba (metros, desde el centro).
    A la derecha va mas pequeño: los lanzafumigenos quedan mas bajos y lo taparian."""
    k, h0 = (1, .285) if sx > 0 else (.80, .253); f = lambda a, b: q(*z(.095 + a * k, h0 + b * k)); u *= k; poli = lambda L, col: D.polygon([f(*p) for p in L], fill=col); raya = lambda A, B, col, g: D.line([f(*A), f(*B)], fill=col, width=max(1, int(g * u)))
    campo = lambda k: [(-.108 * k, .118 * k), (.108 * k, .118 * k), (.108 * k, -.030 * k)] + [(.108 * k * math.cos(w), -.030 * k - .088 * k * math.sin(w)) for w in (math.pi * j / 12 for j in range(1, 12))] + [(-.108 * k, -.030 * k)]
    poli(campo(1.07), ORO); poli(campo(1), NEGRO)
    for s in (1, -1):                                                                     # aspa de Borgoña: dos troncos con nudos
        A, B = (-.082 * s, .096), (.082 * s, -.086); raya(A, B, ORO, .017); L = math.dist(A, B); d = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
        for t in (.12, .34, .66, .88):
            for e in (1, -1): p = (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t); raya(p, (p[0] + .014 * (d[0] - e * d[1]), p[1] + .014 * (d[1] + e * d[0])), ORO, .009)
    for a in (-.072, -.040, 0, .040, .072): raya((a, .030), (0, -.096), BLANCO, .006)           # cordones
    poli([(.080 * math.cos(w), .026 + .066 * math.sin(w)) for w in (math.pi * j / 16 for j in range(17))] + [(.080 - .032 * j, .026 + (.010 if j % 2 else 0)) for j in range(1, 5)], BLANCO)
    for a in (-.050, -.018, .018, .050): raya((a * .25, .091), (a, .030), GRIS, .0035)
def extra(img, d, charts, density, to_px):
    nuevo = {"UNIDAD": "RIPAC 5", "NUMERAL": "510", "CIRCULO": "5", "ESCUDO": escudo}; antes = {k: getattr(base, k) for k in nuevo}
    for k, v in nuevo.items(): setattr(base, k, v)
    try: base.extra(img, d, charts, density, to_px)
    finally: [setattr(base, k, v) for k, v in antes.items()]
