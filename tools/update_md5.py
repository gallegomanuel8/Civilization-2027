#!/usr/bin/env python3
"""Recalcula los md5 de todos los <File> del .modinfo del mod.

Uso: python3 tools/update_md5.py "Earth 2027 Civilizations (v 1)"
Avisa si el .modinfo cita archivos que no existen.
"""
import glob, hashlib, os, re, sys

mod_dir = sys.argv[1] if len(sys.argv) > 1 else "Earth 2027 Civilizations (v 1)"
modinfo = glob.glob(os.path.join(glob.escape(mod_dir), "*.modinfo"))[0]
raw = open(modinfo, "rb").read()
bom = raw.startswith(b"\xef\xbb\xbf")
text = raw.decode("utf-8-sig")
changed, missing = 0, []

def fix(m):
    global changed
    old, attrs, path = m.group(1), m.group(2), m.group(3)
    full = os.path.join(mod_dir, path.replace("&amp;", "&"))
    if not os.path.isfile(full):
        missing.append(path)
        return m.group(0)
    new = hashlib.md5(open(full, "rb").read()).hexdigest().upper()
    if new != old:
        changed += 1
    return f'<File md5="{new}"{attrs}>{path}</File>'

text = re.sub(r'<File md5="([0-9A-Fa-f]*)"([^>]*)>([^<]+)</File>', fix, text)
open(modinfo, "w", encoding="utf-8-sig" if bom else "utf-8", newline="").write(text)
print(f"{changed} md5 actualizados en {os.path.basename(modinfo)}")
for p in missing:
    print("FALTA:", p)
