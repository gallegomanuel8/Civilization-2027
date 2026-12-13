#!/usr/bin/env python3
"""Sincroniza la carpeta del mod con \\\\srvmanu01\\Multimedia (sube lo cambiado, borra lo que sobra y verifica).
Credenciales: ~/.smbcredentials-srvmanu01 (las lee smbclient; este script no las ve).
Uso: python3 tools/sync_samba.py
"""
import os, re, subprocess, sys
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = "Earth 2027 Civilizations (v 1)"
SMB = ["smbclient", "-A", os.path.expanduser("~/.smbcredentials-srvmanu01"), "//192.168.3.99/Multimedia"]
os.chdir(PROJ)
def remote():
    out = subprocess.run(SMB + ["-c", f'recurse ON; ls "{ROOT}\\*"'], capture_output=True, text=True, errors="replace").stdout
    files, dirs, cur = {}, set(), ROOT
    for l in out.splitlines():
        if l.startswith("\\"): cur = l.strip().lstrip("\\").replace("\\", "/"); continue
        m = re.match(r'^  (.+?)\s+([A-Z]*)\s+(\d+)\s+\w{3} \w{3}\s+\d+ [\d:]+ \d{4}$', l)
        if not m or m.group(1) in (".", ".."): continue
        p = cur + "/" + m.group(1)
        (dirs.add(p) if "D" in m.group(2) else files.__setitem__(p, int(m.group(3))))
    return files, dirs
def local():
    return {os.path.join(dp, f): os.path.getsize(os.path.join(dp, f)) for dp, _, fn in os.walk(ROOT) for f in fn}
stamp = os.path.join(PROJ, ".sync_samba_stamp")
since = os.path.getmtime(stamp) if os.path.exists(stamp) else 0
rf, rd = remote(); lf = local()
up = [p for p, s in lf.items() if rf.get(p) != s or os.path.getmtime(p) > since]
dele = [p for p in rf if p not in lf]
ldirs = {os.path.dirname(p) for p in lf} | {ROOT}
alld = {"/".join(d.split("/")[:i]) for d in ldirs for i in range(1, len(d.split("/")) + 1)}
mk = sorted((d for d in alld if d not in rd), key=len)
rm = sorted((d for d in rd if d not in alld), key=len, reverse=True)
w = lambda p: p.replace("/", "\\")
cmds = [f'mkdir "{w(d)}"' for d in mk] + [f'del "{w(p)}"' for p in dele] + [f'rmdir "{w(d)}"' for d in rm] + [f'put "{p}" "{w(p)}"' for p in up]
print(f"subir {len(up)} ({sum(lf[p] for p in up)//1048576} MB), borrar {len(dele)}, carpetas +{len(mk)} -{len(rm)}")
if cmds:
    r = subprocess.run(SMB, input="\n".join(cmds) + "\n", capture_output=True, text=True, errors="replace")
    errs = [l for l in (r.stdout + r.stderr).splitlines() if "NT_STATUS" in l and "COLLISION" not in l]
    if errs: print("\n".join(errs[:20]))
rf, _ = remote(); lf = local()
bad = [p for p in lf if rf.get(p) != lf[p]] + [p for p in rf if p not in lf]
print(f"verificacion: local {len(lf)} ficheros / {sum(lf.values())} bytes, remoto {len(rf)} / {sum(rf.values())} bytes, diferencias: {len(bad)}")
if bad: print(bad[:20]); sys.exit(1)
open(stamp, "w").close()
