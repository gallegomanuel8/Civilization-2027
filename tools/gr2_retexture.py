#!/usr/bin/env python3
# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0.
# If a copy of the MPL was not distributed with this file, You can obtain one at https://mozilla.org/MPL/2.0/.
#
# El descompresor Oodle1 de este fichero es un port a Python del de libopengrn (opengr2,
# https://github.com/arves100/opengr2, MPL-2.0), que a su vez deriva de nwn2mdk
# (https://github.com/Arbos/nwn2mdk). Se conservan sus nombres y la aritmetica de 16/32 bits.
"""Cambia el nombre de las texturas que referencia un modelo Granny (.gr2) de Civilization V.

En Civ V la textura de un modelo va grabada dentro del .gr2 (la lista <Texture> del .fxsxml
no decide cual se usa). Para repintar una unidad sin afectar a las demas hay que crear un
.gr2 propio cuyo material apunte a una textura con otro nombre.

Este modulo descomprime las secciones (Oodle1), sustituye el nombre por otro de LA MISMA
LONGITUD (asi no cambia ningun desplazamiento interno) y guarda el fichero sin comprimir,
con las tablas de reubicacion y el CRC32 recalculados.

Uso:  python3 tools/gr2_retexture.py ORIGEN.gr2 DESTINO.gr2 nombre_viejo.dds nombre_nuevo.dds
      python3 tools/gr2_retexture.py --strings ORIGEN.gr2      (lista los textos del modelo)
"""
import re, struct, sys, zlib

M16, M32 = 0xFFFF, 0xFFFFFFFF

# ----------------------------------------------------------------------------- Oodle1
class Decoder:
    def __init__(self, stream):
        self.s = stream; self.p = 0
        self.numer = stream[0] >> 1; self.denom = 0x80; self.next_denom = 0

    def decode(self, mx):
        s = self.s
        while self.denom <= 0x800000:
            self.numer = ((self.numer << 8) | ((s[self.p] << 7) & 0x80) | ((s[self.p + 1] >> 1) & 0x7F)) & M32
            self.p += 1
            self.denom = (self.denom << 8) & M32
        self.next_denom = self.denom // mx
        return min(self.numer // self.next_denom, mx - 1) & M16

    def commit(self, mx, val, err):
        self.numer = (self.numer - self.next_denom * val) & M32
        if val + err < mx: self.denom = (self.next_denom * err) & M32
        else: self.denom = (self.denom - self.next_denom * val) & M32
        return val

    def decode_commit(self, mx):
        mx &= M16
        return self.commit(mx, self.decode(mx), 1)

class WeighWindow:
    def __init__(self, max_value, count_cap):
        self.weight_total = 4
        self.count_cap = (count_cap + 1) & M16
        self.ranges = [0, 0x4000]
        self.weights = [4]
        self.values = [0]
        self.thresh_increase = 4
        self.thresh_range_rebuild = 8
        self.thresh_weight_rebuild = max(256, min((32 * max_value) & M32, 15160)) & M16
        if max_value > 64:
            self.thresh_increase_cap = min((2 * max_value) & M32, (self.thresh_weight_rebuild // 2 - 32) & M32) & M16
        else:
            self.thresh_increase_cap = 128

    def rebuild_ranges(self):
        n = len(self.weights)
        self.ranges = [0] * (n + 1)
        range_weight = ((8 * 0x4000) // self.weight_total) & M16 if self.weight_total else 0
        start = 0
        for i in range(n):
            self.ranges[i] = start
            start = (start + (self.weights[i] * range_weight) // 8) & M16
        self.ranges[n] = 0x4000
        if self.thresh_increase > self.thresh_increase_cap // 2:
            self.thresh_range_rebuild = (self.weight_total + self.thresh_increase_cap) & M16
        else:
            self.thresh_increase = (self.thresh_increase * 2) & M16
            self.thresh_range_rebuild = (self.weight_total + self.thresh_increase) & M16

    def rebuild_weights(self):
        w, v = self.weights, self.values
        total = 0
        for i in range(len(w)):
            w[i] //= 2; total = (total + w[i]) & M16
        self.weight_total = total
        i = 1
        while i < len(w):
            while i < len(w) and w[i] == 0:
                w[i] = w[-1]; v[i] = v[-1]
                w.pop(); v.pop()
            i += 1
        best, it = 0, 1                                   # max_element(weights, len, 1)
        for k in range(1, len(w)):
            if w[k] > best: best, it = w[k], k
        if it < len(w):
            w[it], w[-1] = w[-1], w[it]
            v[it], v[-1] = v[-1], v[it]
        if len(w) < self.count_cap and w[0] == 0:
            w[0] = 1; self.weight_total = (self.weight_total + 1) & M16

    def try_decode(self, dec):
        """Devuelve (indice_nuevo | None, valor)."""
        if self.weight_total >= self.thresh_range_rebuild:
            if self.thresh_range_rebuild >= self.thresh_weight_rebuild:
                self.rebuild_weights()
            self.rebuild_ranges()
        value = dec.decode(0x4000)
        r = self.ranges
        idx = len(r) - 1
        for i in range(len(r)):
            if r[i] > value: idx = i; break
        idx -= 1
        dec.commit(0x4000, r[idx], (r[idx + 1] - r[idx]) & M16)
        self.weights[idx] = (self.weights[idx] + 1) & M16
        self.weight_total = (self.weight_total + 1) & M16
        if idx > 0:
            return None, self.values[idx]
        if len(self.weights) >= len(r) and dec.decode_commit(2) == 1:
            index = len(r) + dec.decode_commit(len(self.weights) - len(r) + 1) - 1
            self.weights[index] = (self.weights[index] + 2) & M16
            self.weight_total = (self.weight_total + 2) & M16
            return None, self.values[index]
        self.values.append(0)
        self.weights.append(2)
        self.weight_total = (self.weight_total + 2) & M16
        if len(self.weights) == self.count_cap:
            self.weight_total = (self.weight_total - self.weights[0]) & M16
            self.weights[0] = 0
        return len(self.values) - 1, 0

class Dictionary:
    SIZES = (128, 192, 256, 512)

    def __init__(self, p):
        self.decoded_size = 0; self.backref_size = 0
        self.decoded_value_max = p["decoded_value_max"]
        self.backref_value_max = p["backref_value_max"]
        self.lowbit_value_max = min(self.backref_value_max + 1, 4)
        self.midbit_value_max = min(self.backref_value_max // 4 + 1, 256)
        self.highbit_value_max = self.backref_value_max // 1024 + 1
        self.lowbit = WeighWindow(self.lowbit_value_max - 1, self.lowbit_value_max)
        self.highbit = WeighWindow(self.highbit_value_max - 1, p["highbit_count"] + 1)
        self.midbit = [WeighWindow(self.midbit_value_max - 1, self.midbit_value_max) for _ in range(self.highbit_value_max)]
        self.decoded = [WeighWindow(self.decoded_value_max - 1, p["decoded_count"]) for _ in range(4)]
        self.sizew = [WeighWindow(64, p["sizes_count"][3 - i]) for i in range(4) for _ in range(16)] + [WeighWindow(64, p["sizes_count"][0])]

    @staticmethod
    def _sym(win, dec, mx):
        idx, val = win.try_decode(dec)
        if idx is not None:
            val = win.values[idx] = dec.decode_commit(mx)
        return val

    def block(self, dec, out):
        self.backref_size = self._sym(self.sizew[self.backref_size], dec, 65)
        if self.backref_size > 0:
            size = self.backref_size + 1 if self.backref_size < 61 else self.SIZES[self.backref_size - 61]
            rng = min(self.backref_value_max, self.decoded_size)
            d3 = self._sym(self.lowbit, dec, self.lowbit_value_max)
            d4 = self._sym(self.highbit, dec, rng // 1024 + 1)
            d5 = self._sym(self.midbit[d4], dec, min(rng // 4 + 1, 256))
            off = (d4 << 10) + (d5 << 2) + d3 + 1
            self.decoded_size += size
            src = out[len(out) - off:]
            out += (src * (size // off + 1))[:size]
            return size
        val = self._sym(self.decoded[len(out) % 4], dec, self.decoded_value_max)
        out.append(val & 0xFF)
        self.decoded_size += 1
        return 1

def _params(blob):
    ps = []
    for i in range(3):
        a, b = struct.unpack_from("<II", blob, i * 12)
        ps.append({"decoded_value_max": a & 0x1FF, "backref_value_max": a >> 9,
                   "decoded_count": b & 0x1FF, "highbit_count": b >> 19,
                   "sizes_count": list(blob[i * 12 + 8:i * 12 + 12])})
    return ps

def un_oodle1(comp, dlen, stop0, stop1):
    if not comp: return b""
    params = _params(comp)
    dec = Decoder(comp[36:] + b"\0" * 16)
    out = bytearray()
    for i, step in enumerate((stop0, stop1, dlen)):
        d = Dictionary(params[i])
        while len(out) < step:
            d.block(dec, out)
    return bytes(out[:dlen])

# ----------------------------------------------------------------------------- GR2
HDR, INFO, SEC = 32, 72, 44

def read_gr2(path):
    d = open(path, "rb").read()
    fmt_ver, total, crc, info_size, nsec = struct.unpack_from("<iIIII", d, HDR)
    assert info_size == INFO and len(d) == total, "formato .gr2 no soportado"
    assert zlib.crc32(d[HDR + INFO:]) == crc, "CRC32 del fichero original no coincide"
    secs = []
    for i in range(nsec):
        comp, off, clen, dlen, align, s0, s1, fo, fn, mo, mn = struct.unpack_from("<11I", d, HDR + INFO + i * SEC)
        if comp == 0: data = d[off:off + dlen]
        elif comp == 2: data = un_oodle1(d[off:off + clen], dlen, s0, s1)
        else: raise ValueError(f"compresion {comp} no soportada")
        assert len(data) == dlen
        secs.append(dict(align=align, data=bytearray(data), fixups=d[fo:fo + fn * 12], nfix=fn, marsh=d[mo:mo + mn * 16], nmar=mn))
    return d, secs

def write_gr2(orig, secs, path):
    nsec = len(secs)
    body = bytearray(); table = []
    pos = HDR + INFO + nsec * SEC
    def put(b):
        nonlocal pos
        pad = (-pos) % 4
        body.extend(b"\0" * pad); pos += pad
        o = pos; body.extend(b); pos += len(b); return o
    offs = [put(bytes(s["data"])) for s in secs]
    fix = [put(s["fixups"]) for s in secs]
    mar = [put(s["marsh"]) for s in secs]
    for s, o, fo, mo in zip(secs, offs, fix, mar):
        n = len(s["data"])
        table.append(struct.pack("<11I", 0, o, n, n, s["align"], n, n, fo, s["nfix"], mo, s["nmar"]))
    out = bytearray(orig[:HDR + INFO]) + b"".join(table) + body
    struct.pack_into("<I", out, HDR + 4, len(out))                     # tamano total
    struct.pack_into("<I", out, HDR + 8, zlib.crc32(bytes(out[HDR + INFO:])))
    open(path, "wb").write(out)

def retexture(src, dst, old, new):
    """Copia src en dst cambiando el nombre de textura 'old' por 'new' (misma longitud). Devuelve cuantas veces lo cambio."""
    if len(old) != len(new):
        raise ValueError(f"'{new}' debe tener la misma longitud que '{old}' ({len(old)} caracteres)")
    orig, secs = read_gr2(src)
    pat = re.compile(re.escape(old.encode()), re.I); n = 0
    for s in secs:
        s["data"], k = pat.subn(new.encode(), bytes(s["data"])); s["data"] = bytearray(s["data"]); n += k
    if n == 0:
        raise ValueError(f"'{old}' no aparece en {src}")
    write_gr2(orig, secs, dst)
    _, check = read_gr2(dst)                                            # verificacion: se relee y se compara
    assert [bytes(c["data"]) for c in check] == [bytes(s["data"]) for s in secs]
    return n

def strings(path, minlen=5):
    _, secs = read_gr2(path)
    out = []
    for s in secs:
        out += [m.decode("latin-1") for m in re.findall(rb"[\x20-\x7e]{%d,}" % minlen, bytes(s["data"]))]
    return out

if __name__ == "__main__":
    if sys.argv[1] == "--strings":
        print("\n".join(strings(sys.argv[2])))
    else:
        print(retexture(*sys.argv[1:5]), "sustituciones")
