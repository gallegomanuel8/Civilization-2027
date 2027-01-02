#!/usr/bin/env python3
"""Comprueba "Spain 2027/" cargandolo sobre la base de datos limpia del juego: errores, referencias, que las unidades sean las
mismas que en el mod grande, y que no cambie nada de las demas naciones. Uso: python3 tools/check_spain.py"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import civdb, build_spain as b
q, base = b.q, b.base_limpia(); mal = []
def ver(ok, t): print("ok   " if ok else "FALLO", t); ok or mal.append(t)
B, _, _ = civdb.cargar(base, b.OUT, []); N, tx, err = civdb.cargar(base, b.OUT); F, _, _ = civdb.cargar(base, b.SRC)
ver(not err, f"carga sin errores {err}")
tablas = [r["name"] for r in q(N, "select name from sqlite_master where type='table' and name<>'sqlite_sequence'")]; filas = lambda db, t: [tuple(r) for r in db.execute(f'select * from "{t}"')]
quita = {t: [r for r in filas(B, t) if r not in set(filas(N, t))] for t in tablas}; quita = {t: v for t, v in quita.items() if v}
ver(not quita, f"todas las filas del juego siguen identicas {quita}"); mete = {t: len(filas(N, t)) - len(filas(B, t)) for t in tablas}; print("      filas nuevas:", {t: n for t, n in mete.items() if n})
def constru(db):                                              # lo que puede construir cada nacion
    ov = {(r["CivilizationType"], r["UnitClassType"]): r["UnitType"] for r in q(db, "select * from Civilization_UnitClassOverrides")}
    return {c["Type"]: {u for k in q(db, "select * from UnitClasses") if (u := ov.get((c["Type"], k["Type"]), k["DefaultUnit"]))} for c in q(db, "select Type from Civilizations")}
cb, cn = constru(B), constru(N); ver(all(cn[c] == cb[c] for c in cb), f"las {len(cb)} naciones del juego construyen exactamente lo mismo que antes")
def mejora(db, c):                                            # a que unidad puede mejorar cada unidad en esa nacion
    ov = {r["UnitClassType"]: r["UnitType"] for r in q(db, "select * from Civilization_UnitClassOverrides where CivilizationType=?", c)}; df = {r["Type"]: r["DefaultUnit"] for r in q(db, "select * from UnitClasses")}
    return {(r["UnitType"], d) for r in q(db, "select * from Unit_ClassUpgrades") if (d := ov.get(r["UnitClassType"], df.get(r["UnitClassType"])))}
propias = {r["Type"] for r in q(N, "select Type from Units")} - {r["Type"] for r in q(B, "select Type from Units")}
ver(all(mejora(B, c) == {m for m in mejora(N, c) if m[0] not in propias} for c in cb), "las demas naciones mejoran sus unidades igual que antes")
print("      mejoras nuevas de España:", sorted(mejora(N, b.CIV) - mejora(B, "CIVILIZATION_ROME")))
us = {r["UnitType"] for r in q(N, "select UnitType from Civilization_UnitClassOverrides where CivilizationType=?", b.CIV)} - {None}; ver(us <= cn[b.CIV] and len(us) == len(q(N, "select 1 from Units")) - len(q(B, "select 1 from Units")), f"España tiene sus {len(us)} unidades")
rotas = [(t, k["from"], r[k["from"]]) for t in tablas for k in q(N, f'pragma foreign_key_list("{t}")') for r in q(N, f'select * from "{t}"')
         if mete[t] and r[k["from"]] not in (None, "", "NULL") and k["table"] in tablas and not q(N, f'select 1 from "{k["table"]}" where "{k["to"] or "Type"}"=?', r[k["from"]])]
viejas = {(t, k["from"], r[k["from"]]) for t in tablas if mete[t] for k in q(B, f'pragma foreign_key_list("{t}")') for r in q(B, f'select * from "{t}"')}; ver(not [x for x in rotas if x not in viejas], f"sin referencias rotas {[x for x in rotas if x not in viejas]}")
# edificios, y evolucion de las unidades: la misma que en el mod grande
def edif(db): return {c["Type"]: {ov.get(k["Type"], k["DefaultBuilding"]) for k in q(db, "select * from BuildingClasses")} for c in q(db, "select Type from Civilizations") for ov in [{r["BuildingClassType"]: r["BuildingType"] for r in q(db, "select * from Civilization_BuildingClassOverrides where CivilizationType=?", c["Type"])}]}
eb, en = edif(B), edif(N); ver(all(en[c] == eb[c] for c in eb), "las demas naciones construyen los mismos edificios"); print("      edificios propios de España:", sorted(en[b.CIV] - eb["CIVILIZATION_ROME"]))
def linea(db):                                                # unidad -> (tecnologia, caducidad, fuerza, coste, mejoras), para lo que puede construir España
    d = {}; puede = constru(db)[b.CIV]; m = mejora(db, b.CIV)
    for r in q(db, "select * from Units"):
        if r["Type"] in puede: d[r["Type"]] = (r["PrereqTech"], r["ObsoleteTech"], r["Combat"], r["RangedCombat"], r["Range"], r["Moves"], r["Cost"], tuple(sorted(x for u, x in m if u == r["Type"])))
    return d
cam = {**b.RENOMBRA, **dict(b.COPIAS)}; lg = {cam.get(u, u): v[:-1] + (tuple(cam.get(x, x) for x in v[-1]),) for u, v in linea(F).items()}; ln = linea(N)
lg.pop("UNIT_NUCLEAR_MISSILE")                               # el mod grande le da mas alcance para todos los paises; aqui no se tocan las unidades del juego
ver(all(lg[u] == ln[u] for u in lg if u in ln), f"las unidades comunes evolucionan igual que en el mod grande {[(u, lg[u], ln[u]) for u in lg if u in ln and lg[u] != ln[u]]}")
print("      solo en el mod grande:", sorted(set(lg) - set(ln)), "| solo aqui:", sorted(set(ln) - set(lg)))
malas = [(u, x) for u, v in ln.items() for x in v[-1] if x not in ln]; ver(not malas, f"toda mejora lleva a una unidad que España puede construir {malas}")
# mismas unidades que en el mod grande, deshaciendo los cambios de nombre
_, _, fil, cols, _, _ = b.extraer(); vuelta = {}
ren = b.renombres(fil)
def norm(r, m=None): return tuple(sorted((k, str((m or {}).get(v, v) or "").replace("TXT_KEY_ES27_", "TXT_KEY_")) for k, v in r.items() if k != "ID" or (v and isinstance(v, str))))
for t in sorted(fil):
    if not fil[t]: continue
    a = {norm(r, ren) for r in fil[t]}; n = {norm(r) for r in q(N, f'select * from "{t}"')}
    if a - n: ver(False, f"{t}: {len(a - n)} filas distintas {[dict(set(x) ) for x in list(a - n)[:1]]}")
ver(True, f"{len(fil)} tablas comparadas con el mod grande")
# textos y ficheros
raiz = b.JUEGO; juego = {f.lower() for d, _, fs in os.walk(raiz) for f in fs}
for p in glob.glob(glob.escape(raiz) + "/Resource/**/*.fpk", recursive=True): juego |= {x.decode().lower() for x in re.findall(rb"[A-Za-z0-9_\-]{2,80}\.(?:dds|gr2|fxsxml|ftsxml|fsmxml|dge)", open(p, "rb").read())}
mi = open(glob.glob(b.OUT + "/*.modinfo")[0], encoding="utf-8-sig").read(); lis = re.findall(r'<File md5="(\w+)" import="(\d)">([^<]+)<', mi); vfs = [os.path.basename(f).lower() for _, i, f in lis if i == "1"]
import hashlib
ver(all(hashlib.md5(open(os.path.join(b.OUT, f), "rb").read()).hexdigest().upper() == m for m, _, f in lis), f"{len(lis)} md5 correctos")
dis = {os.path.relpath(os.path.join(d, f), b.OUT) for d, _, fs in os.walk(b.OUT) for f in fs}; ver({x for x in dis if not x.endswith((".modinfo", ".md"))} == {f for _, _, f in lis}, "el .modinfo lista todos los ficheros")
ver(len(vfs) == len(set(vfs)), "sin nombres repetidos"); ver(not set(vfs) & juego, f"ningun fichero pisa a uno del juego {set(vfs) & juego}")
_, fuera = b.ficheros(fil); print("      citados y sin origen (igual que en el mod grande):", sorted(fuera - juego))
mod = {t: {k for k in tx[t]} for t in tx}; ver(mod["Language_en_US"] == mod["Language_es_ES"], f"mismos textos en español e ingles {mod['Language_en_US'] ^ mod['Language_es_ES']}")
sin = {v for t in tablas if mete[t] for r in q(N, f'select * from "{t}"') for v in r.values() if isinstance(v, str) and v.startswith("TXT_KEY_") and ("ES" in v or "FEIJOO" in v) and v not in mod["Language_en_US"] and tuple(r.values()) not in set(filas(B, t))}
print("      etiquetas nuevas sin texto propio (las del juego son normales):", sorted(sin)[:20])
print("\nRESULTADO:", "todo correcto" if not mal else f"{len(mal)} fallos"); sys.exit(bool(mal))
