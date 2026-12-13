#!/usr/bin/env python3
"""Validacion estatica del mod: claves duplicadas y referencias rotas (simula la carga en orden del .modinfo).
Uso: python3 tools/validate_mod.py "Earth 2027 Civilizations (v 1)"
"""
import glob, os, re, sys, collections
MOD = sys.argv[1] if len(sys.argv) > 1 else "Earth 2027 Civilizations (v 1)"
GAME = os.path.expanduser("~/.local/share/Steam/steamapps/common/Sid Meier's Civilization V/Assets")
os.chdir(MOD)
mi = glob.glob("*.modinfo")[0]; t = open(mi, encoding="utf-8-sig").read()
order = [f for f in re.findall(r"<UpdateDatabase>([^<]+)</UpdateDatabase>", t) if f.lower().endswith(".xml")]
vfs = {os.path.basename(f).lower() for f in re.findall(r'import="1">([^<]+)<', t)}
KEY = {"Units": "Type", "UnitClasses": "Type", "Civilizations": "Type", "Leaders": "Type", "Traits": "Type", "Colors": "Type",
       "PlayerColors": "Type", "UnitPromotions": "Type", "ArtDefine_UnitInfos": "Type", "ArtDefine_UnitMemberInfos": "Type",
       "MinorCivilizations": "Type", "Buildings": "Type", "BuildingClasses": "Type"}
# base game keys (for references only)
base = collections.defaultdict(set)
for f in glob.glob(GAME + "/**/*.xml", recursive=True):
    if "Scenario" in f: continue
    x = open(f, encoding="utf-8", errors="ignore").read()
    for tb in ("Units", "UnitClasses", "Civilizations", "Leaders", "Traits", "Colors", "PlayerColors", "UnitPromotions", "Technologies", "Improvements", "Religions"):
        for blk in re.findall(rf"<{tb}>(.*?)</{tb}>", x, re.S): base[tb] |= set(re.findall(r"<Type>([^<]+)</Type>", blk))
    for blk in re.findall(r"<IconTextureAtlases>(.*?)</IconTextureAtlases>", x, re.S): base["atlas"] |= set(re.findall(r"<Atlas>([^<]+)</Atlas>", blk))
ART_PK = {"ArtDefine_UnitInfoMemberInfos": ("UnitInfoType", "UnitMemberInfoType"), "ArtDefine_StrategicView": ("StrategicViewType", "TileType"),
          "ArtDefine_UnitMemberCombats": ("UnitMemberType",), "ArtDefine_UnitMemberCombatWeapons": ("UnitMemberType", "Index", "SubIndex")}
artkeys = {}
keys = collections.defaultdict(dict); errors = []; text = collections.defaultdict(dict); atl = set(); rows = collections.defaultdict(list)
for f in order:
    x = re.sub(r"<!--.*?-->", "", open(f, encoding="utf-8-sig", errors="ignore").read(), flags=re.S)
    for tb, body in re.findall(r"<(\w+)>(.*?)</\1>", re.sub(r"^.*?<GameData>|</GameData>.*$", "", x, flags=re.S), re.S):
        for d in re.findall(r'<Delete Type="([^"]+)"\s*/>', body): keys[tb].pop(d, None)
        for r in re.findall(r"<Row>.*?</Row>|<Row [^>]*/>|<Row [^>]*[^/]>.*?</Row>", body, re.S):
            d = dict(re.findall(r"<(\w+)>([^<]*)</\1>", r)); d.update(re.findall(r'(\w+)="([^"]*)"', r.split(">", 1)[0]))
            rows[tb].append((d, f))
            if tb in KEY and KEY[tb] in d:
                k = d[KEY[tb]]
                if k in keys[tb]: errors.append(f"DUPLICADO {tb}.{k}: {keys[tb][k]} y {f}")
                keys[tb][k] = f
            if tb in ART_PK:
                k = (tb,) + tuple(d.get(c, "") for c in ART_PK[tb])
                if k in artkeys: errors.append(f"ARTE DUPLICADO {tb} {k[1:]}: {artkeys[k]} y {f}")
                artkeys[k] = f
            if tb.startswith("Language_") and "Tag" in d:
                lang = tb.lower()
                if d["Tag"] in text[lang]: errors.append(f"TEXTO DUPLICADO {tb} {d['Tag']}: {text[lang][d['Tag']]} y {f}")
                text[lang][d["Tag"]] = f
            if tb == "IconTextureAtlases":
                k = (d.get("Atlas"), d.get("IconSize"))
                if k in atl: errors.append(f"ATLAS DUPLICADO {k} en {f}")
                atl.add(k)
                if os.path.basename(d.get("Filename", "").replace("\\", "/")).lower() not in vfs: errors.append(f"ATLAS sin fichero {d.get('Filename')} ({f})")
    for m in re.finditer(r"INSERT INTO IconTextureAtlases.*?VALUES(.*?);", x, re.S | re.I):
        for a, s in re.findall(r"\('([^']+)',\s*(\d+)", m.group(1)): atl.add((a, s))
allkeys = lambda tb: set(keys[tb]) | base[tb]
atlases = {a for a, s in atl} | base["atlas"]
def chk(tb, col, target, only_new=True):
    for d, f in rows[tb]:
        v = d.get(col)
        if v and v not in target and (not only_new or any(s in f for s in ("Spain", "Nuevas", "Earth 2022", "Italy", "Leaders2027"))):
            errors.append(f"REF ROTA {tb}.{col}={v} ({f})")
chk("Units", "Class", allkeys("UnitClasses")); chk("Units", "IconAtlas", atlases); chk("Units", "UnitFlagAtlas", atlases)
used_art = {d.get("UnitArtInfo") for d, f in rows["Units"] if not any(s in f for s in ("Spain", "Nuevas", "Earth 2022"))}
chk("Units", "UnitArtInfo", allkeys("ArtDefine_UnitInfos") | used_art | {"ART_DEF_UNIT_MECHANIZED_INFANTRY","ART_DEF_UNIT_MISSILE_CRUISER","ART_DEF_UNIT_MODERN_ARMOR","ART_DEF_UNIT_PARATROOPER"}, only_new=True)
chk("Civilizations", "IconAtlas", atlases); chk("Civilizations", "DefaultPlayerColor", allkeys("PlayerColors"))
chk("Leaders", "IconAtlas", atlases); chk("Leader_Traits", "TraitType", allkeys("Traits")); chk("Leader_Traits", "LeaderType", allkeys("Leaders"))
chk("Civilization_Leaders", "LeaderheadType", allkeys("Leaders")); chk("Civilization_UnitClassOverrides", "UnitType", allkeys("Units") | {""})
chk("Civilization_UnitClassOverrides", "UnitClassType", allkeys("UnitClasses")); chk("Unit_FreePromotions", "PromotionType", allkeys("UnitPromotions"))
chk("PlayerColors", "PrimaryColor", allkeys("Colors")); chk("PlayerColors", "SecondaryColor", allkeys("Colors"))
for d, f in rows["Civilizations"]:
    if d.get("MapImage") and d["MapImage"].lower() not in vfs and any(s in f for s in ("Spain", "Nuevas")): errors.append(f"MAPA sin fichero {d['MapImage']}")
    if d.get("DawnOfManImage") and d["DawnOfManImage"].lower() not in vfs: errors.append(f"DOM sin fichero {d['DawnOfManImage']} ({f})")
# texts referenced by new units/civs
en = text["language_en_us"]
for tb, cols in (("Units", ("Description",)), ("Civilizations", ("Description", "ShortDescription", "Adjective")), ("Leaders", ("Description",)), ("Traits", ("Description", "ShortDescription"))):
    for d, f in rows[tb]:
        for c in cols:
            v = d.get(c)
            if v and v.startswith("TXT_KEY") and v not in en and any(s in f for s in ("Spain", "Nuevas", "Earth 2022")): errors.append(f"TEXTO FALTA {v} ({tb}, {f})")
# VFS filename collisions
names = collections.Counter(os.path.basename(f).lower() for f in re.findall(r'import="1">([^<]+)<', t))
errors += [f"FICHERO VFS DUPLICADO {n} x{c}" for n, c in names.items() if c > 1]
print(f"{len(order)} ficheros XML, {sum(len(v) for v in keys.values())} claves; problemas: {len(errors)}")
print("\n".join(errors))
