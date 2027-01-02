#!/usr/bin/env python3
"""Genera "Spain 2027/": un mod independiente que solo añade la España de Feijoo, sus unidades y sus modelos.

Todo sale de "Earth 2027 Civilizations (v 1)": se carga ese mod sobre la base de datos limpia del juego (tools/civdb.py),
se extraen las filas de España y lo que necesitan (clases, promociones, atlas, arte y textos) y se copian solo los ficheros
que usan sus modelos. No cambia ninguna fila del juego base: las demas naciones quedan como estaban.
Lo que el mod grande comparte entre naciones (clases de unidad, promociones...) se renombra con ES para no chocar con otros mods.

Uso: python3 tools/build_spain.py        (tras tools/repaint_units.py, si ha cambiado algun modelo)
La base limpia se guarda en ~/.cache/civ5-base.db; si no existe se copia de la cache del juego, que debe haberse abierto
sin activar ningun mod.
"""
import collections, glob, hashlib, os, re, shutil, sqlite3, sys
from xml.sax.saxutils import escape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import civdb, gr2_retexture as gr2

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = os.path.join(PROJ, "Earth 2027 Civilizations (v 1)"), os.path.join(PROJ, "Spain 2027")
JUEGO = os.path.expanduser("~/.local/share/Steam/steamapps/common/Sid Meier's Civilization V")
DOCS = os.path.expanduser("~/.local/share/Steam/steamapps/compatdata/8930/pfx/drive_c/users/steamuser/Documents/My Games/Sid Meier's Civilization 5")
BASE = os.path.expanduser("~/.cache/civ5-base.db")
MOD_ID, VERSION = "8f0a3b52-6d1e-4c27-9b7a-2e5d20275e5a", 2
CIV, LIDER = "CIVILIZATION_MODERN_SPAIN", "LEADER_FEIJOO"
# mods que definen la misma España o las mismas unidades: no se pueden activar a la vez
BLOQUEOS = [("e54a75c6-8ced-4966-9be0-05707382ea4d", "Earth 2027 Civilizations")]
RENOMBRA = {"UNIT_E22_MODERN_SPAIN_MBT": "UNIT_ES_M60", "UNIT_E22_MODERN_SPAIN_MOBILE_SAM": "UNIT_ES_ROLAND"}
# unidades del juego que el mod grande cambia para todos (cuando caducan y a que se mejoran): aqui España usa una copia con esos cambios
COPIAS = [("UNIT_ARTILLERY", "UNIT_ES_ARTILLERIA"), ("UNIT_ANTI_TANK_GUN", "UNIT_ES_CONTRACARRO"), ("UNIT_BATTLESHIP", "UNIT_ES_ACORAZADO")]
LUA = ["Spain (Feijoo)/NombresBarcos.lua"]
# iconos de la vista estrategica que faltan en el mod grande: los del juego para ese tipo de unidad
VISTA = {"ART_DEF_UNIT_ES_DRAGON": "SV_MechanizedInfantry.dds", "ART_DEF_UNIT_ES_EUROFIGHTER": "SV_JetFighter.dds", "ART_DEF_UNIT_ES_EF18": "SV_JetFighter.dds",
         "ART_DEF_UNIT_ES_F35B": "SV_JetFighter.dds", "ART_DEF_UNIT_ES_TIGRE": "SV_HelicopterGunship.dds", "ART_DEF_UNIT_ES_PREDATOR": "SV_UAV.dds",
         "ART_DEF_UNIT_ES_JCI": "SV_Carrier.dds", "ART_DEF_UNIT_ES_R11": "SV_Carrier.dds", "ART_DEF_UNIT_ES_FCAS": "SV_JetFighter.dds"}
DEL_JUEGO = {"TXT_KEY_UNIT_CARRIER_STRATEGY", "TXT_KEY_UNIT_DESTROYER_STRATEGY", "TXT_KEY_UNIT_MISSILE_CRUISER_STRATEGY"}   # ya estan en el juego, en todos los idiomas
# textos que en el mod grande faltan o hablan de otras naciones: etiqueta original: (ingles o None = el del mod grande, español)
NAVE = ("Aircraft for scouting and light strikes. It can be based in cities or aboard the Juan Carlos I and the Príncipe de Asturias.",
        "Aeronave de exploración y ataque ligero. Puede tener su base en ciudades o a bordo del Juan Carlos I y del Príncipe de Asturias.")
TEXTOS = {
    "TXT_KEY_SPECIALUNIT_UTILITYHELICOPTER": ("Naval aircraft", "Aeronave embarcada"),
    "TXT_KEY_UNIT_EXTRA_JET_FIGHTER": ("Multirole Fighter", "Caza polivalente"),
    "TXT_KEY_UNIT_EXTRA_NAVAL_FIGHTER": ("Naval Drone", "Dron naval"),
    "TXT_KEY_UNIT_JET_BOMBER_STRATEGY": NAVE,
    "TXT_KEY_UNIT_HELP_M60": ("Main battle tank available before the Leopardo 2E.", "Carro de combate disponible antes que el Leopardo 2E."),
    "TXT_KEY_UNIT_HELP_PATRIOT": ("Will intercept enemy aircraft which try to bomb nearby units. Replaces the Mobile SAM.", "Intercepta a los aviones enemigos que intentan bombardear a las unidades cercanas. Sustituye al SAM móvil."),
    "TXT_KEY_PROMOTION_AIRBORNE": (None, "Aerotransportada"),
    "TXT_KEY_PROMOTION_AIRBORNE_HELP": (None, "Puede lanzarse en paracaídas hasta a 18 casillas de distancia."),
    "TXT_KEY_PEDIA_PROMOTION_AIRBORNE": (None, "Puede lanzarse en paracaídas hasta a 18 casillas de distancia."),
    "TXT_KEY_PROMOTION_ANTI_AIR_1": ("Anti-Air I", "Antiaérea I"),
    "TXT_KEY_PROMOTION_ANTI_AIR_1_HELP": (None, "+33% de fuerza contra unidades aéreas."),
    "TXT_KEY_PROMOTION_BONUS_VS_BOMBERS": ("Bonus vs Bombers", "Bonificación contra bombarderos"),
    "TXT_KEY_PROMOTION_BONUS_VS_BOMBERS_HELP": (None, "+50% de fuerza contra bombarderos."),
    "TXT_KEY_UNIT_ARV": (None, "Vehículo de reconocimiento blindado"),
    "TXT_KEY_UNIT_DIESELSUB": (None, "Submarino diésel-eléctrico"),
    "TXT_KEY_UNIT_FLEET_CARRIER": (None, "Portaaviones de flota"),
    "TXT_KEY_UNIT_FLEET_CARRIER_STRATEGY": ("A light aircraft carrier for Harriers, helicopters, drones and F-35Bs. It is weak on defense and should be escorted by frigates and submarines.",
        "Portaaviones ligero para Harrier, helicópteros, drones y F-35B. Se defiende mal: conviene escoltarlo con fragatas y submarinos."),
    "TXT_KEY_UNIT_HELICOPTER_CARRIER": (None, "Portahelicópteros"),
    "TXT_KEY_UNIT_MBT": ("Main Battle Tank", "Carro de combate"),
    "TXT_KEY_UNIT_MISSILE_DESTROYER": (None, "Destructor de misiles"),
    "TXT_KEY_UNIT_MISSILE_DESTROYER_STRATEGY": (None, "El destructor de misiles es un buque rápido de ataque cuerpo a cuerpo, pensado para cazar submarinos y dar apoyo antiaéreo. Suele escoltar a unidades embarcadas, acorazados y portaaviones cuando hay aviones o submarinos enemigos cerca."),
    "TXT_KEY_UNIT_MODERN_INFANTRY": (None, "Infantería moderna"),
    "TXT_KEY_UNIT_NAVAL_FIGHTER": (None, "Caza naval"),
    "TXT_KEY_UNIT_SPECIALFORCES": (None, "Fuerzas especiales"),
    "TXT_KEY_UNIT_SPECIALFORCES_STRATEGY": ("Combines the abilities of Paratroopers and Marines with added mobility. Can be used on or behind the front lines.",
        "Reúne las capacidades de los paracaidistas y de los marines, con más movilidad. Puede actuar en el frente o detrás de las líneas enemigas."),
    "TXT_KEY_UNIT_STEALTH_FIGHTER": (None, "Caza furtivo"),
    "TXT_KEY_UNIT_UAV": (None, "Dron"),
    "TXT_KEY_UNIT_UAV_STRATEGY": (None, "El dron es una unidad moderna de exploración que cruza todo tipo de terreno y puede lanzar un ataque a distancia débil contra unidades y ciudades cercanas. Es relativamente barato y resulta esencial para despejar la niebla de guerra."),
    "TXT_KEY_UNIT_UTILITY_HELICOPTER": (None, "Helicóptero utilitario"),
    "TXT_KEY_UNIT_ADVANCED_JET_FIGHTER": (None, "Caza avanzado"),
    "TXT_KEY_UNIT_AIRBORNE_IFV": (None, "Blindado aerotransportado"),
    "TXT_KEY_UNIT_HELP_BATTLESHIP": (None, "La unidad naval más poderosa de su época, capaz de ahuyentar a los aviones enemigos y de cazar submarinos. Puede llevar 3 misiles."),
    "TXT_KEY_UNIT_HELP_HOWITZER": (None, "Unidad de asedio relativamente barata, con 3 casillas de alcance. Hay que emplazarla antes de disparar."),
    "TXT_KEY_UNIT_HOWITZER": (None, "Obús"),
    "TXT_KEY_UNIT_MODERN_AT_GUN": (None, "Contracarro moderno"),
    "TXT_KEY_UNIT_SUPERCARRIER": (None, "Superportaaviones"),
}
SIN_COPIAR = {"modernarmor_diff.dds", "modernarmor_sref.dds"}   # el mod grande trae copias que pisarian las del juego para todos

def base_limpia():
    if not os.path.exists(BASE):
        o = os.path.join(DOCS, "cache", "Civ5DebugDatabase.db"); c = sqlite3.connect(f"file:{o}?mode=ro&immutable=1", uri=True)
        if c.execute("select count(*) from Units where Type like 'UNIT_ES_%' or Type like 'UNIT_E22_%'").fetchone()[0]:
            sys.exit("La cache del juego tiene mods cargados: abre Civilization V sin activar mods y vuelve a intentarlo")
        os.makedirs(os.path.dirname(BASE), exist_ok=True); shutil.copyfile(o, BASE)
    return BASE

q = lambda db, x, *a: [dict(r) for r in db.execute(x, a)]

def extraer():
    """Filas de España y cierre de sus referencias: {tabla: [filas]}, en el orden de la base de datos."""
    F, textos, _ = civdb.cargar(base_limpia(), SRC); B, _, _ = civdb.cargar(BASE, SRC, [])
    tablas = [r["name"] for r in q(F, "select name from sqlite_master where type='table'")]
    en_base = {r["name"] for r in q(B, "select name from sqlite_master where type='table'")}
    cols = {t: q(F, f'pragma table_info("{t}")') for t in tablas}; nom = {t: [c["name"] for c in cols[t]] for t in tablas}
    fk = {t: {r["from"]: (r["table"], r["to"] or "Type") for r in q(F, f'pragma foreign_key_list("{t}")')} for t in tablas}
    HIJAS = {"Units": ("UnitType", ("Unit_", "UnitGameplay2D")), "UnitPromotions": ("PromotionType", ("UnitPromotions_",)),
             "Civilizations": ("CivilizationType", ("Civilization_",)), "Leaders": ("LeaderType", ("Leader_", "Diplomacy_Responses")),
             "Traits": ("TraitType", ("Trait_",)), "SpecialUnits": ("SpecialUnitType", ("SpecialUnit_",)),
             "Buildings": ("BuildingType", ("Building_",))}
    filas, visto, cambiadas = collections.defaultdict(list), set(), []
    clase_base = {r["Type"] for r in q(B, "select Type from UnitClasses")}
    def meter(t, r):
        if t == "Civilization_UnitClassOverrides" and not r["UnitType"] and r["UnitClassType"] not in clase_base: return   # clase del mod grande que España no usa
        if t == "Units" and r["CombatClass"] == "UNITCOMBAT_MISSILE": r["CombatClass"] = None    # solo la usa el THAAD del mod grande; en el juego los misiles no tienen clase
        if r not in filas[t]: filas[t].append(r)
        for k, (tt, cc) in fk[t].items(): visita(tt, cc, r[k])
    def visita(t, c, v):
        if v is None or (t, c, v) in visto or t not in nom: return
        visto.add((t, c, v)); f = q(F, f'select * from "{t}" where "{c}"=?', v)
        b = q(B, f'select * from "{t}" where "{c}"=?', v) if t in en_base else []
        if b:                                             # ya esta en el juego: no se toca; se avisa si el mod grande la cambiaba
            if [{k: x for k, x in r.items() if k != "ID"} for r in b] != [{k: r[k] for k in b[0] if k != "ID"} for r in f]: cambiadas.append((t, v))
            return
        for r in f:
            meter(t, r)
            if t in HIJAS:
                k, pref = HIJAS[t]
                for t2 in tablas:
                    if t2.startswith(pref) and k in nom[t2] and not (t2 == "UnitPromotions_UnitClasses"):
                        for h in q(F, f'select * from "{t2}" where "{k}"=?', v): meter(t2, h)
    visita("Civilizations", "Type", CIV)
    for u, n in COPIAS:
        o = q(F, "select * from Units where Type=?", u)[0]; c = o["Class"]
        assert not any(r["UnitClassType"] == c for r in filas["Civilization_UnitClassOverrides"]), f"España ya tiene unidad propia de {c}"
        meter("Units", {**o, "Type": n}); meter("Civilization_UnitClassOverrides", {"CivilizationType": CIV, "UnitClassType": c, "UnitType": n})
        for t in tablas:
            if t.startswith(("Unit_", "UnitGameplay2D")) and "UnitType" in nom[t]:
                for h in q(F, f'select * from "{t}" where UnitType=?', u): meter(t, {**h, "UnitType": n})
    clases = {r["Type"] for r in filas["UnitClasses"]} | {r["Type"] for r in q(B, "select Type from UnitClasses")}; nuevas = {r["Type"] for r in filas["UnitClasses"]}
    promos = {r["Type"] for r in filas["UnitPromotions"]}; pbase = {r["Type"] for r in q(B, "select Type from UnitPromotions")}
    for r in q(F, "select * from UnitPromotions_UnitClasses"):      # promociones propias, y las del juego contra las clases nuevas
        if (r["PromotionType"] in promos and r["UnitClassType"] in clases) or (r["PromotionType"] in pbase and r["UnitClassType"] in nuevas): filas["UnitPromotions_UnitClasses"].append(r)
    # arte: definicion -> miembro -> modelo, combate, armas y vista estrategica
    for a in dict.fromkeys(u["UnitArtInfo"] for u in filas["Units"]):
        if q(B, "select 1 from ArtDefine_UnitInfos where Type=?", a): continue      # modelo del propio juego
        filas["ArtDefine_UnitInfos"] += q(F, "select * from ArtDefine_UnitInfos where Type=?", a)
        filas["ArtDefine_StrategicView"] += q(F, "select * from ArtDefine_StrategicView where StrategicViewType=?", a)
        for m in q(F, "select * from ArtDefine_UnitInfoMemberInfos where UnitInfoType=?", a):
            filas["ArtDefine_UnitInfoMemberInfos"].append(m); m = m["UnitMemberInfoType"]
            filas["ArtDefine_UnitMemberInfos"] += q(F, "select * from ArtDefine_UnitMemberInfos where Type=?", m)
            for t in ("ArtDefine_UnitMemberCombats", "ArtDefine_UnitMemberCombatWeapons"): filas[t] += q(F, f"select * from {t} where UnitMemberType=?", m)
    hay = {r["StrategicViewType"] for r in filas["ArtDefine_StrategicView"]}; usa = {r["Type"] for r in filas["ArtDefine_UnitInfos"]}
    filas["ArtDefine_StrategicView"] += [{"StrategicViewType": a, "TileType": "Unit", "Asset": f} for a, f in VISTA.items() if a in usa - hay]
    assert not usa - hay - set(VISTA), f"sin vista estrategica: {usa - hay - set(VISTA)}"
    for c in nuevas:                                                # en el mod nuevo, una clase propia no tiene unidad por defecto: solo la construye España
        next(r for r in filas["UnitClasses"] if r["Type"] == c)["DefaultUnit"] = ""
    return F, B, filas, cols, textos, cambiadas

def renombres(filas):
    """Nombres que cambian respecto al mod grande: lo que alli comparten varias naciones lleva aqui ES."""
    ren = dict(RENOMBRA)
    for t in ("UnitClasses", "UnitPromotions", "SpecialUnits"):
        for r in filas[t]: ren[r["Type"]] = re.sub(r"^([A-Z]+_)(?!ES_)", r"\1ES_", r["Type"], count=1)
    for r in filas["IconTextureAtlases"]:
        if "MODERN_SPAIN" not in r["Atlas"]: ren[r["Atlas"]] = "ES_" + r["Atlas"]
    return ren

def ficheros(filas):
    """Cierre de ficheros a partir de modelos, atlas e imagenes. Devuelve ({nombre: ruta}, nombres sin origen)."""
    mi = open(glob.glob(glob.escape(SRC) + "/*.modinfo")[0], encoding="utf-8-sig").read(); vfs = {}
    for f in re.findall(r'import="1">([^<]+)<', mi): vfs.setdefault(os.path.basename(f).lower(), f.replace("&amp;", "&"))
    todo = [r["Model"] for r in filas["ArtDefine_UnitMemberInfos"]] + [r["Asset"] for r in filas["ArtDefine_StrategicView"]] + [r["Filename"] for r in filas["IconTextureAtlases"]]
    for r in filas["Civilizations"]: todo += [r["MapImage"], r["DawnOfManImage"]]
    todo += [r["ArtDefineTag"] for r in filas["Leaders"]]
    usados, fuera, visto = {}, set(), set()
    while todo:
        k = os.path.basename(todo.pop().replace("\\", "/")).strip().lower()
        if k in visto: continue
        visto.add(k)
        if k not in vfs or k in SIN_COPIAR: fuera.add(k); continue
        p = os.path.join(SRC, vfs[k]); usados[k] = p
        if k.endswith((".fxsxml", ".ftsxml", ".fsmxml", ".dge", ".xml")):
            todo += re.findall(r"[\w\-. /\\]+?\.(?:gr2|dds|fxsxml|ftsxml|fsmxml|dge|tga)", open(p, "rb").read().decode("latin1"), re.I)
        elif k.endswith(".gr2"): todo += [s for s in gr2.strings(p) if s.lower().endswith(".dds")]
    return usados, fuera

def main():
    F, B, filas, cols, textos, cambiadas = extraer()
    ren = renombres(filas)
    # --- textos: los de España y los que citan las filas
    citados = {v for rs in filas.values() for r in rs for v in r.values() if isinstance(v, str) and v.startswith("TXT_KEY_")}
    propios = {}
    for f in ("Spain (Feijoo)/Text.xml", "Spain (Feijoo)/UnitText.xml"): civdb.cargar_xml(None, os.path.join(SRC, f), propios)
    tag = {}                                                        # etiquetas compartidas con otras naciones: con ES
    for k in sorted(citados - DEL_JUEGO):
        if k not in propios["Language_en_US"] and (k in TEXTOS or k in textos["Language_en_US"]): tag[k] = re.sub("^TXT_KEY_", "TXT_KEY_ES27_", k)
    ren.update(tag); out_txt = {}; faltan = []
    for i, l in enumerate(("Language_en_US", "Language_es_ES")):
        out_txt[l] = dict(propios[l])
        for k, n in tag.items():
            t = TEXTOS.get(k, (None, None))[i] or textos[l].get(k, {}).get("Text")
            if not t: faltan.append((l, k)); t = textos["Language_en_US"][k]["Text"]
            out_txt[l][n] = {"Tag": n, "Text": t}
    cambia = lambda v: ren.get(v, v) if isinstance(v, str) else v
    # --- ficheros
    usados, fuera = ficheros(filas)
    if os.path.isdir(OUT):
        for e in os.listdir(OUT): p = os.path.join(OUT, e); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    destino = {}
    for k, p in sorted(usados.items()):
        sub = "Modelos" if k.endswith((".gr2", ".fxsxml")) else "Animacion" if k.endswith((".dge", ".ftsxml", ".fsmxml")) else "Interfaz" if "Spain (Feijoo)" in p or any((r["Filename"] or "").lower() == k for r in filas["IconTextureAtlases"]) else "Texturas"
        d = f"Arte/{sub}/{os.path.basename(p)}"; os.makedirs(os.path.dirname(os.path.join(OUT, d)), exist_ok=True); shutil.copyfile(p, os.path.join(OUT, d)); destino[k] = d
    # --- XML
    def xml(nombre, tablas, nota):
        x = ['<?xml version="1.0" encoding="utf-8"?>', f"<!-- Spain 2027. {nota}. Generado por tools/build_spain.py: no editar a mano -->", "<GameData>"]
        for t in tablas:
            if not filas.get(t): continue
            x.append(f"\t<{t}>")
            for r in filas[t]:
                x.append("\t\t<Row>")
                for c in cols[t]:
                    n, v, df = c["name"], cambia(r[c["name"]]), c["dflt_value"]
                    if (n == "ID" and c["pk"]) or (v is None and df in (None, "NULL", "null")): continue
                    if v != "" and df is not None and str(v) == {"false": "0", "true": "1"}.get(df.strip("'\"").lower(), df.strip("'\"")): continue
                    x.append(f"\t\t\t<{n}>{escape('' if v is None else str(v))}</{n}>")
                x.append("\t\t</Row>")
            x.append(f"\t</{t}>")
        x.append("</GameData>\n"); os.makedirs(OUT + "/XML", exist_ok=True); open(f"{OUT}/XML/{nombre}", "w", encoding="utf-8").write("\n".join(x)); hechas.update(tablas); bd.append(f"XML/{nombre}")
    bd, hechas = [], set(); pre = lambda p: sorted(t for t in filas if t.startswith(p))
    xml("Atlas.xml", ["IconTextureAtlases"], "Iconos")
    xml("Clases.xml", ["SpecialUnits"] + pre("SpecialUnit_") + ["UnitClasses", "UnitPromotions"] + pre("UnitPromotions_"), "Clases de unidad y promociones propias")
    xml("Arte.xml", pre("ArtDefine_"), "Modelos de las unidades")
    xml("Unidades.xml", ["Units"] + pre("Unit_") + ["UnitGameplay2DScripts"], "Unidades de España")
    xml("Edificios.xml", ["Buildings"] + pre("Building_"), "Edificios de España")
    xml("Civilizacion.xml", ["Colors", "PlayerColors", "Civilizations"] + pre("Civilization_"), "Civilizacion")
    xml("Lider.xml", ["Traits"] + pre("Trait_") + ["Leaders"] + pre("Leader_") + ["Diplomacy_Responses"], "Alberto Nuñez Feijoo")
    assert not [t for t in filas if filas[t] and t not in hechas], [t for t in filas if t not in hechas]
    for l, n in (("Language_en_US", "Textos_en.xml"), ("Language_es_ES", "Textos_es.xml")):
        x = ['<?xml version="1.0" encoding="utf-8"?>', "<GameData>", f"\t<{l}>"]
        for k, d in out_txt[l].items():
            x.append(f'\t\t<Row Tag="{k}">'); x += [f"\t\t\t<{c}>{escape(str(v))}</{c}>" for c, v in d.items() if c != "Tag" and v is not None]; x.append("\t\t</Row>")
        open(f"{OUT}/XML/{n}", "w", encoding="utf-8").write("\n".join(x + [f"\t</{l}>", "</GameData>\n"])); bd.append(f"XML/{n}")
    shutil.copyfile(os.path.join(SRC, "Spain (Feijoo)/CREDITOS.md"), OUT + "/CREDITOS.md")
    lua = []
    for f in LUA:
        d = "Lua/" + os.path.basename(f); os.makedirs(OUT + "/Lua", exist_ok=True); x = open(os.path.join(SRC, f), encoding="utf-8").read()
        for a, n in ren.items(): x = re.sub(rf"\b{a}\b", n, x)
        open(os.path.join(OUT, d), "w", encoding="utf-8").write(x); lua.append(d)
    # --- .modinfo
    md5 = lambda f: hashlib.md5(open(os.path.join(OUT, f), "rb").read()).hexdigest().upper()
    nl = "\n"; bl = nl.join(f'    <Mod id="{i}" minversion="0" maxversion="999" title="{escape(t)}" />' for i, t in BLOQUEOS)
    open(OUT + f"/Spain 2027 (v {VERSION}).modinfo", "w", encoding="utf-8-sig").write(f'''<?xml version="1.0" encoding="utf-8"?>
<Mod id="{MOD_ID}" version="{VERSION}">
  <Properties>
    <Name>Spain 2027</Name>
    <Stability>Beta</Stability>
    <Teaser>España de Alberto Núñez Feijóo, con sus Fuerzas Armadas y modelos 3D propios.</Teaser>
    <Description>Añade la España actual, liderada por Alberto Núñez Feijóo, con {len(filas["Units"])} unidades y {len(filas["Buildings"])} edificios propios. Solo afecta a España: el resto de naciones no cambia. No se puede activar a la vez que Earth 2027 Civilizations, que ya la incluye.</Description>
    <Authors>Manu</Authors>
    <HideSetupGame>0</HideSetupGame>
    <AffectsSavedGames>1</AffectsSavedGames>
    <MinCompatibleSaveVersion>0</MinCompatibleSaveVersion>
    <SupportsSinglePlayer>1</SupportsSinglePlayer>
    <SupportsMultiplayer>1</SupportsMultiplayer>
    <SupportsHotSeat>1</SupportsHotSeat>
    <SupportsMac>1</SupportsMac>
    <ReloadAudioSystem>0</ReloadAudioSystem>
    <ReloadLandmarkSystem>0</ReloadLandmarkSystem>
    <ReloadStrategicViewSystem>1</ReloadStrategicViewSystem>
    <ReloadUnitSystem>1</ReloadUnitSystem>
  </Properties>
  <Dependencies />
  <References />
  <Blocks>
{bl}
  </Blocks>
  <Files>
{nl.join(f'    <File md5="{md5(f)}" import="1">{escape(f)}</File>' for f in sorted(destino.values()))}
{nl.join(f'    <File md5="{md5(f)}" import="0">{escape(f)}</File>' for f in bd + lua)}
  </Files>
  <Actions>
    <OnModActivated>
{nl.join(f"      <UpdateDatabase>{f}</UpdateDatabase>" for f in bd)}
    </OnModActivated>
  </Actions>
  <EntryPoints>
{nl.join(f'    <EntryPoint type="InGameUIAddin" file="{f}"><Name>{os.path.basename(f)[:-4]}</Name><Description></Description></EntryPoint>' for f in lua)}
  </EntryPoints>
</Mod>
''')
    print(f"{len(filas['Units'])} unidades, {len(filas['UnitClasses'])} clases propias, {len(destino)} ficheros de arte ({sum(os.path.getsize(p) for p in usados.values()) >> 20} MB)")
    if cambiadas: print("AVISO, filas del juego que el mod grande cambia y aqui no:", cambiadas)
    for f in faltan: print("SIN TRADUCIR", *f)
    return filas, ren, destino, fuera

if __name__ == "__main__": main()
