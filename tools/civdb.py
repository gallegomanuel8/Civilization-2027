"""Carga los .xml y .sql de un mod sobre una copia de la base de datos del juego, como hace Civilization V al activarlo.

La base limpia (sin mods) es cache/Civ5DebugDatabase.db tras abrir el juego sin activar ningun mod. Si una sentencia
falla, el juego deshace el archivo entero; aqui se hace lo mismo y el fallo se anota en 'errores'.
Uso: db, textos, errores = cargar(base, carpeta_del_mod)
"""
import glob, os, re, sqlite3
import xml.etree.ElementTree as E

def valor(t):
    if t is None or t == "": return None
    return {"true": 1, "false": 0}.get(t.strip().lower(), t)

def campos(e):
    d = {k: valor(v) for k, v in e.attrib.items()}
    d.update({c.tag: valor(c.text) for c in e if isinstance(c.tag, str)}); return d

def orden(mod):
    mi = glob.glob(glob.escape(mod) + "/*.modinfo")[0]
    return re.findall(r"<UpdateDatabase>([^<]+)</UpdateDatabase>", open(mi, encoding="utf-8-sig").read().replace("&amp;", "&"))

def cargar_xml(db, ruta, textos):
    raiz = E.fromstring(open(ruta, "rb").read())
    for tb in raiz:
        if not isinstance(tb.tag, str) or raiz.tag != "GameData": continue
        n = tb.tag
        if n == "Table":
            cols = [f'"{c.get("name")}" {c.get("type", "text")}' + (f" default {c.get('default')!r}" if c.get("default") else "") for c in tb if c.tag == "Column"]
            db.execute(f'CREATE TABLE IF NOT EXISTS "{tb.get("name")}" ({", ".join(cols)})'); continue
        for r in tb:
            if not isinstance(r.tag, str): continue
            if n.startswith("Language_"):
                d = campos(r); idioma = textos.setdefault(n, {})
                if r.tag in ("Row", "Replace"): idioma[d["Tag"]] = d
                elif r.tag == "Update": idioma.setdefault(campos(r.find("Where"))["Tag"], {}).update(campos(r.find("Set")))
                elif r.tag == "Delete": idioma.pop(d.get("Tag"), None)
                continue
            cond = lambda d: (" AND ".join(f'"{k}" IS ?' for k in d) or "1", list(d.values()))
            if r.tag in ("Row", "Replace", "InsertOrAbort"):
                d = campos(r); modo = "INSERT OR REPLACE" if r.tag == "Replace" else "INSERT"
                if d: db.execute(f'{modo} INTO "{n}" ({", ".join(chr(34) + k + chr(34) for k in d)}) VALUES ({", ".join("?" * len(d))})', list(d.values()))
                else: db.execute(f'INSERT INTO "{n}" DEFAULT VALUES')
            elif r.tag == "Update":
                st, (w, wv) = campos(r.find("Set")), cond(campos(r.find("Where")) if r.find("Where") is not None else {})
                db.execute(f'UPDATE "{n}" SET ' + ", ".join(f'"{k}"=?' for k in st) + f" WHERE {w}", list(st.values()) + wv)
            elif r.tag == "Delete":
                w, wv = cond(campos(r)); db.execute(f'DELETE FROM "{n}" WHERE {w}', wv)
            else: raise ValueError(f"etiqueta {r.tag} en {n}")

def cargar(base, mod, archivos=None):
    src = sqlite3.connect(f"file:{base}?mode=ro&immutable=1", uri=True); db = sqlite3.connect(":memory:", isolation_level=None); src.backup(db)
    db.row_factory = sqlite3.Row; db.create_function("REVERSE", 1, lambda s: s[::-1]); textos, errores = {}, []
    for f in (orden(mod) if archivos is None else archivos):
        p = os.path.join(mod, f); db.execute("BEGIN")
        try:
            if f.lower().endswith(".sql"):
                s = open(p, encoding="utf-8-sig", errors="replace").read(); buf = ""
                for ln in s.splitlines(True):
                    buf += ln
                    if sqlite3.complete_statement(buf): db.execute(buf); buf = ""
                if buf.strip(): db.execute(buf)
            else: cargar_xml(db, p, textos)
            db.execute("COMMIT")
        except Exception as e:
            if db.in_transaction: db.execute("ROLLBACK")
            errores.append((f, str(e)))
    return db, textos, errores
