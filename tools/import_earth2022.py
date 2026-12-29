#!/usr/bin/env python3
"""Importa unidades y modelos 3D del mod "Earth 2022 (v 2)" (Voltrock) en Earth 2027 Civilizations.

No copia el mod entero: Earth 2022 borra civilizaciones y unidades del juego base que
nuestro mod necesita. Este script:
  1. Trasplanta el aspecto (modelo 3D, icono, bandera) de unidades de Earth 2022 a
     unidades de nuestro mod, segun la tabla ASSIGN (pais, clase de unidad).
     - Si la unidad actual de ese pais/clase es exclusiva de ese pais, se le cambia el aspecto
       (y opcionalmente el nombre) con <Update>.
     - Si no, se crea una unidad nueva UNIT_E22_... clonando las estadisticas de nuestra unidad
       (o de una plantilla) y se asigna a ese pais.
     Las estadisticas siempre salen de nuestro mod, para respetar su arbol tecnologico.
  2. Copia solo los ficheros de arte necesarios (cierre de dependencias de los modelos).
     Los ficheros identicos a los nuestros no se copian; los que se llaman igual pero son
     distintos se renombran con el prefijo E22_ (el sistema de ficheros del juego es plano).
  3. Renombra con sufijo _E22 las definiciones de arte y atlas que choquen con las nuestras.

Uso: python3 tools/import_earth2022.py            (desde la carpeta del proyecto)
Genera "Earth 2027 Civilizations (v 1)/Earth 2022 import/" y lo registra en el .modinfo.
"""
import glob, hashlib, os, re, shutil, sys
from xml.sax.saxutils import escape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gr2_retexture as gr2

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD = os.path.join(PROJ, "Earth 2027 Civilizations (v 1)")
SRC = os.path.expanduser("~/.local/share/Steam/steamapps/compatdata/8930/pfx/drive_c/users/steamuser/Documents/"
                         "My Games/Sid Meier's Civilization 5/MODS/Earth 2022 (v 2)")
GAME = os.path.expanduser("~/.local/share/Steam/steamapps/common/Sid Meier's Civilization V/Assets")
OUT_DIR = "Earth 2022 import"
OUT = os.path.join(MOD, OUT_DIR)

# (civilizacion, clase en NUESTRO mod, unidad de Earth 2022 de la que se toma el aspecto,
#  nombre nuevo o None para conservar el nuestro, opciones)
# opciones: template=<unidad nuestra de la que clonar stats>, set={columna: valor}
ASSIGN = [
    # --- Estados Unidos
    ("AMERICA", "STEALTH_FIGHTER", "F35_LIGHTNING_II55", None, {}),
    ("AMERICA", "TACTICAL_JET_BOMBER", "FIGHTER_F22", None, {}),
    ("AMERICA", "B52", "LANCERB1", None, {}),
    ("AMERICA", "BALLISTIC_MISSILE_SUBMARINE", "OHIO_CLASS_SUBMARINE888", None, {}),
    ("AMERICA", "ADVANCED_JET_FIGHTER", "FIGHTER_F15US", None, {}),
    ("AMERICA", "JET_FIGHTER", "FIGHTER_F16US", None, {}),
    ("AMERICA", "NAVAL_FIGHTER", "FA-18US", "F/A-18F Super Hornet", {}),
    ("AMERICA", "MODERN_ARMOR", "M1ABRAMS_BATTLETANK", None, {}),
    ("AMERICA", "SUPERCARRIER", "NIMITZ", None, {}),
    ("AMERICA", "MISSILE_DESTROYER", "AB_CLASS_DESTROYER888", None, {}),
    ("AMERICA", "MOBILE_SAM", "MODERN_MOBILE_SAM888GREEN", None, {}),
    # --- Australia
    ("AUSTRALIA", "STEALTH_FIGHTER", "F35_LIGHTNING_II55JAP", None, {}),
    ("AUSTRALIA", "JET_FIGHTER", "FA-18", "F/A-18F Super Hornet", {}),
    ("AUSTRALIA", "MODERN_ARMOR", "M1ABRAMS_BATTLETANK", None, {}),
    ("AUSTRALIA", "MISSILE_DESTROYER", "AB_CLASS_DESTROYER888", "Hobart-class Destroyer", {}),
    ("AUSTRALIA", "MOBILE_SAM", "MODERN_MOBILE_SAM888GREEN", "NASAMS", {}),
    # --- Brasil
    ("BRAZIL", "JET_FIGHTER", "FIGHTER_GRIPENBRASIL", "F-39 Gripen", {}),
    ("BRAZIL", "HELICOPTER_GUNSHIP", "MI24BRASIL", None, {}),
    ("BRAZIL", "UTILITY_HELICOPTER", "UH60M_BLACKHAWK888BRASIL", None, {}),
    # --- China
    ("CHINA", "NAVAL_FIGHTER", "SHENYANG_J15", "J-15 Flying Shark", {}),
    ("CHINA", "STEALTH_BOMBER", "FIGHTER_J31", None, {}),
    ("CHINA", "ADVANCED_JET_FIGHTER", "FIGHTER_J16", "J-16", {}),
    ("CHINA", "B52", "H6K", "Xian H-6K", {"template": "UNIT_B52"}),
    ("CHINA", "MECH", "TYPE99_BATTLETANK", None, {}),
    ("CHINA", "MISSILE_DESTROYER", "TYPE052_CLASS_DESTROYER888", "Type 052D Destroyer", {}),
    ("CHINA", "MISSILE_CRUISER", "TYPE054_CLASS", "Type 054A Frigate", {}),
    ("CHINA", "SUPERCARRIER", "KUZNETSOV", "Liaoning (Type 001) Carrier", {}),
    ("CHINA", "BALLISTIC_MISSILE_SUBMARINE", "TYPE094_CLASS_SUBMARINE888", "Type 094 Jin-class Submarine", {}),
    # --- Egipto
    ("EGYPT", "NAVAL_FIGHTER", "EGYPTIANRAFALE", None, {}),
    ("EGYPT", "MISSILE_DESTROYER", "FREMM_CLASS", "FREMM Tahya Misr Frigate", {}),
    ("EGYPT", "MODERN_ARMOR", "M1ABRAMS_BATTLETANK", None, {}),
    ("EGYPT", "HELICOPTER_CARRIER", "LHD_MISTRAL", "Mistral-class (Gamal Abdel Nasser) LHD", {}),
    # --- Reino Unido
    ("ENGLAND", "STEALTH_FIGHTER", "F35_LIGHTNING_II55", None, {}),
    ("ENGLAND", "JET_FIGHTER", "FIGHTER_EUROFIGHTERENGLAND", None, {}),
    ("ENGLAND", "HELICOPTER_GUNSHIP", "ENGLISHAH64", "AH-64E Apache (UK)", {}),
    ("ENGLAND", "MODERN_ARMOR", "CHALLENGER2_BATTLETANK", None, {}),
    ("ENGLAND", "BALLISTIC_MISSILE_SUBMARINE", "VANGUARD_CLASS_SUBMARINE888", None, {}),
    ("ENGLAND", "MISSILE_DESTROYER", "TYPE45_CLASS", "Type 45 Destroyer", {}),
    ("ENGLAND", "SUPERCARRIER", "QUEEN_ELISABETH", None, {}),
    # --- Francia
    ("FRANCE", "JET_FIGHTER", "FRENCHRAFALE", "Rafale B", {}),
    ("FRANCE", "EXTRA_FIGHTER", "FIGHTER_MIRAGE2000", None, {}),
    ("FRANCE", "MISSILE_DESTROYER", "FREMM_CLASS", "FREMM Aquitaine Frigate", {}),
    ("FRANCE", "BALLISTIC_MISSILE_SUBMARINE", "TRIOMPHANT_CLASS_SUBMARINE888", "Triomphant-class Submarine", {}),
    ("FRANCE", "HELICOPTER_CARRIER", "LHD_MISTRAL", "Mistral-class LHD", {}),
    ("FRANCE", "MODERN_ARMOR", "LECLERC_BATTLETANK", None, {}),
    ("FRANCE", "MOBILE_SAM", "MODERN_MOBILE_SAM888ALLIED", "SAMP/T Mamba", {}),
    # --- Alemania
    ("GERMANY", "MODERN_ARMOR", "LEOPARD2A5_BATTLETANK", None, {"art": "ART_DEF_UNIT_LEOPARD2_REAL"}),
    ("GERMANY", "JET_FIGHTER", "FIGHTER_EUROFIGHTERUE", None, {}),
    ("GERMANY", "HELICOPTER_GUNSHIP", "EUROCOPTER_TIGER22", "Tiger UHT", {}),
    # --- Italia
    ("MODERN_ITALY", "MISSILE_DESTROYER", "FREMM_CLASS", "FREMM Bergamini Frigate", {}),
    ("MODERN_ITALY", "JET_FIGHTER", "FIGHTER_EUROFIGHTERUE", None, {}),
    ("MODERN_ITALY", "STEALTH_FIGHTER", "F35_LIGHTNING_II55", None, {}),
    # --- Espana (nuestras unidades propias)
    # (art_only: solo el modelo 3D; se conservan los iconos con fotos reales espanolas)
    ("MODERN_SPAIN", "MODERN_ARMOR", None, None, {"art_only": True, "set": {"UnitArtInfo": "ART_DEF_UNIT_ES_LEOPARDO"}}),   # Leopard 2 real con banderas (tools/repaint_units.py)
    ("MODERN_SPAIN", "JET_FIGHTER", None, None, {"art_only": True, "set": {"UnitArtInfo": "ART_DEF_UNIT_ES_EUROFIGHTER"}}),
    ("MODERN_SPAIN", "HELICOPTER_GUNSHIP", None, None, {"art_only": True, "set": {"UnitArtInfo": "ART_DEF_UNIT_ES_TIGRE"}}),   # Tiger de Earth 2022 repintado como Tigre HAD-E
    ("MODERN_SPAIN", "STEALTH_FIGHTER", None, None, {"art_only": True, "set": {"UnitArtInfo": "ART_DEF_UNIT_ES_F35B"}}),
    ("MODERN_SPAIN", "NAVAL_FIGHTER", None, None, {"art_only": True, "set": {"UnitArtInfo": "ART_DEF_UNIT_ES_HARRIER"}}),
    ("MODERN_SPAIN", "EXTRA_JET_FIGHTER", None, None, {"art_only": True, "set": {"UnitArtInfo": "ART_DEF_UNIT_ES_EF18"}}),
    ("MODERN_SPAIN", "MOBILE_SAM", "MODERN_MOBILE_SAM888ALLIED", None, {"art_only": True, "art": "ART_DEF_UNIT_ES_ROLAND"}),   # unica antiaerea: Patriot con modelo propio (tools/ships/patriot.py)
    ("MODERN_SPAIN", "MBT", None, None, {"art": "ART_DEF_UNIT_ES_M60"}),   # M60 compartido con otras civs: copia espanola con el M60 repintado
    ("MODERN_SPAIN", "MISSILE_DESTROYER", None, None, {"art_only": True, "set": {"UnitArtInfo": "ART_DEF_UNIT_ES_F110"}}),  # F-110: Type 45 repintado (tools/repaint_units.py)
    ("MODERN_SPAIN", "MISSILE_CRUISER", None, None, {"art_only": True, "set": {"UnitArtInfo": "ART_DEF_UNIT_ES_F100"}}),   # F-100: Arleigh Burke repintado (tools/repaint_units.py)
    ("MODERN_SPAIN", "HELICOPTER_CARRIER", None, None, {"art_only": True, "set": {"UnitArtInfo": "ART_DEF_UNIT_ES_JCI"}}),  # Hyuga repintado como L-61
    ("MODERN_SPAIN", "FLEET_CARRIER", None, None, {"art_only": True, "set": {"UnitArtInfo": "ART_DEF_UNIT_ES_R11"}}),  # Principe de Asturias: modelo propio (tools/ships/r11.py)
    # --- India
    ("INDIA", "JET_FIGHTER", "INDIAMIG29", None, {}),
    ("INDIA", "NAVAL_FIGHTER", "INDIANRAFALE", "Rafale M", {}),
    ("INDIA", "MECHANIZED_INFANTRY", "BMP2INDIA", "BMP-2 Sarath", {}),
    ("INDIA", "EXTRA_TANK", "T72INDIA_BATTLETANK", "T-72 Ajeya", {}),
    ("INDIA", "SUPERCARRIER", "KUZNETSOV", "INS Vikramaditya Carrier", {}),
    ("INDIA", "UTILITY_HELICOPTER", "MIL_MI888INDIA", None, {}),
    # --- Israel
    ("ISRAEL", "STEALTH_FIGHTER", "FIGHTER_F35", "F-35I Adir", {}),
    ("ISRAEL", "JET_FIGHTER", "FIGHTER_F16ISRAEL", "F-16I Sufa", {}),
    ("ISRAEL", "ADVANCED_JET_FIGHTER", "FIGHTER_F15ISRAEL", "F-15I Ra'am", {}),
    ("ISRAEL", "HELICOPTER_GUNSHIP", "ISRAELAH64", "AH-64 Saraf", {}),
    ("ISRAEL", "MODERN_ARMOR", "MERKAVA_BATTLETANK", None, {}),
    ("ISRAEL", "MOBILE_SAM", "MODERN_MOBILE_SAM888DESERT", None, {}),
    ("ISRAEL", "BAZOOKA", "M109ISRAEL", "M109 Doher", {}),
    ("ISRAEL", "UTILITY_HELICOPTER", "UH60M_BLACKHAWK888ISRAEL", "UH-60 Yanshuf", {"template": "UNIT_MH60"}),
    # --- Japon
    ("JAPAN", "STEALTH_FIGHTER", "F35_LIGHTNING_II55JAP", None, {}),
    ("JAPAN", "JET_FIGHTER", "FIGHTER_F16JAPAN", None, {}),
    ("JAPAN", "ADVANCED_JET_FIGHTER", "FIGHTER_F15JAPAN", "F-15J Eagle", {}),
    ("JAPAN", "HELICOPTER_GUNSHIP", "JAPAH64", "AH-64DJP Apache", {}),
    ("JAPAN", "DIESELSUB", "SORYU_CLASS_SUBMARINE888", None, {}),
    ("JAPAN", "MISSILE_DESTROYER", "AB_CLASS_DESTROYER888JAPAN", "Atago-class Destroyer", {}),
    ("JAPAN", "HELICOPTER_CARRIER", "DDH_HYUGA", "Hyuga-class Helicopter Destroyer", {}),
    ("JAPAN", "UTILITY_HELICOPTER", "UH60M_BLACKHAWK888JAPAN", "UH-60J Black Hawk", {"template": "UNIT_MH60"}),
    ("JAPAN", "MOBILE_SAM", "MODERN_MOBILE_SAM888GREEN", None, {}),
    # --- Corea del Sur
    ("KOREA", "STEALTH_FIGHTER", "F35_LIGHTNING_II55JAP", None, {}),
    ("KOREA", "EXTRA_JET_FIGHTER", "FIGHTER_KFX", "KF-21 Boramae", {"template": "UNIT_F35_LIGHTNING_II", "set": {"Class": "UNITCLASS_EXTRA_JET_FIGHTER", "Special": "SPECIALUNIT_FIGHTER"}}),
    ("KOREA", "MISSILE_DESTROYER", "AB_CLASS_DESTROYER888", "Sejong the Great-class Destroyer", {}),
    ("KOREA", "UTILITY_HELICOPTER", "UH60M_BLACKHAWK888", "UH-60P Black Hawk", {"template": "UNIT_MH60"}),
    # --- Corea del Norte
    ("NORTH_KOREA", "HELICOPTER_GUNSHIP", "MI24NK", None, {}),
    ("NORTH_KOREA", "JET_FIGHTER", "FIGHTER_MIG29NORTHKOREA", None, {}),
    ("NORTH_KOREA", "ADVANCED_JET_FIGHTER", "FIGHTER_MIG15", None, {}),
    # --- Iran
    ("PERSIA", "ADVANCED_JET_FIGHTER", "FIGHTER_MIG29IRAN", "MiG-29 Fulcrum", {"template": "UNIT_MIG29", "set": {"Class": "UNITCLASS_ADVANCED_JET_FIGHTER"}}),
    ("PERSIA", "MECHANIZED_INFANTRY", "BMP2IRAN", None, {}),
    ("PERSIA", "EXTRA_TANK", "T72IRAN_BATTLETANK", "T-72S", {}),
    ("PERSIA", "HELICOPTER_GUNSHIP", "AH1IRAN", "AH-1J SeaCobra", {}),
    # --- Rusia
    ("RUSSIA", "NAVAL_FIGHTER", "SUKHOI_SU33", None, {}),
    ("RUSSIA", "TACTICAL_JET_BOMBER", "TU160", None, {}),
    ("RUSSIA", "ADVANCED_JET_FIGHTER", "FIGHTER_SU35", None, {}),
    ("RUSSIA", "JET_FIGHTER", "FIGHTER_MIG29RUSSIA", None, {}),
    ("RUSSIA", "HELICOPTER_GUNSHIP", "MI24RUSSIA", None, {}),
    ("RUSSIA", "MECHANIZED_INFANTRY", "BMP2RUSSIA", None, {}),
    ("RUSSIA", "EXTRA_TANK", "T72RUSSIA_BATTLETANK", "T-72B3", {}),
    ("RUSSIA", "BALLISTIC_MISSILE_SUBMARINE", "BOREI_CLASS_SUBMARINE888", "Borei-class Submarine", {}),
    # --- Arabia Saudi
    ("ARABIA", "ADVANCED_JET_FIGHTER", "FIGHTER_F15ARABIA", "F-15SA Eagle", {}),
    ("ARABIA", "JET_FIGHTER", "FIGHTER_EUROFIGHTERENGLAND", None, {}),
    ("ARABIA", "MODERN_ARMOR", "M1ABRAMS_BATTLETANK", None, {}),
    ("ARABIA", "MOBILE_SAM", "MODERN_MOBILE_SAM888DESERT", None, {}),
    ("ARABIA", "BAZOOKA", "M109ARABIA", None, {}),
    ("ARABIA", "MISSILE_DESTROYER", "LAFAYETTE_CLASS_DESTROYER888", "Al Riyadh-class Frigate", {}),
    # --- Turquia
    ("TURKEY", "MODERN_ARMOR", "LEOPARD2A5TURK_BATTLETANK", "Leopard 2A4T", {"art": "ART_DEF_UNIT_LEOPARD2_REAL"}),
    ("TURKEY", "JET_FIGHTER", "FIGHTER_F16TURK", None, {}),
    ("TURKEY", "HELICOPTER_GUNSHIP", "A129_MANGUSTA", "T129 ATAK", {}),
    # --- Ucrania (civilizacion nueva)
    ("MODERN_UKRAINE", "MODERN_ARMOR", "T72UKRAINE_BATTLETANK", "T-64BV / T-72", {"template": "UNIT_T72"}),
    ("MODERN_UKRAINE", "JET_FIGHTER", "FIGHTER_MIG29UKRAINE", "MiG-29 Fulcrum", {"template": "UNIT_MIG29"}),
    ("MODERN_UKRAINE", "ADVANCED_JET_FIGHTER", "FIGHTER_SU27UKRAINE", "Su-27 Flanker", {"template": "UNIT_F15", "set": {"Class": "UNITCLASS_ADVANCED_JET_FIGHTER"}}),
    ("MODERN_UKRAINE", "HELICOPTER_GUNSHIP", "MI24UKRAINE", "Mi-24 Hind", {"template": "UNIT_MI24"}),
    ("MODERN_UKRAINE", "MECHANIZED_INFANTRY", "BMP2UKRAINE", "BMP-2", {"template": "UNIT_BMP2"}),
    ("MODERN_UKRAINE", "UTILITY_HELICOPTER", "MIL_MI888UKRAINE", "Mi-8 Hip", {"template": "UNIT_MI8"}),
    # --- Argelia (civilizacion nueva)
    ("MODERN_ALGERIA", "MODERN_ARMOR", "T72ALGERIA_BATTLETANK", "T-72M1", {"template": "UNIT_T72", "set": {"Class": "UNITCLASS_MODERN_ARMOR"}}),
    ("MODERN_ALGERIA", "JET_FIGHTER", "FIGHTER_SU30ALGERIA", "Su-30MKA Flanker-H", {"template": "UNIT_SU35", "set": {"Class": "UNITCLASS_JET_FIGHTER"}}),
    ("MODERN_ALGERIA", "HELICOPTER_GUNSHIP", "MI24ALGERIA", "Mi-24 Hind", {"template": "UNIT_MI24"}),
    ("MODERN_ALGERIA", "MECHANIZED_INFANTRY", "BMP2ALGERIA", "BMP-2", {"template": "UNIT_BMP2"}),
    ("MODERN_ALGERIA", "DIESELSUB", "KILO_CLASS_SUBMARINE888", "Kilo-class Submarine", {"template": "UNIT_KILO_CLASS"}),
    ("MODERN_ALGERIA", "BAZOOKA", "MOBILE_ARTILLERY2S1ALGERIA", "2S1 Gvozdika", {"template": "UNIT_MSTA"}),
    # --- Sudafrica (civilizacion nueva)
    ("MODERN_SOUTH_AFRICA", "MODERN_ARMOR", "OLIFANT_BATTLETANK", "Olifant Mk2", {"template": "UNIT_LEOPARD1", "set": {"Class": "UNITCLASS_MODERN_ARMOR", "PrereqTech": "TECH_LASERS", "Combat": "100"}}),
    ("MODERN_SOUTH_AFRICA", "JET_FIGHTER", "FIGHTER_GRIPENSOUTH", "JAS 39 Gripen", {"template": "UNIT_EUROFIGHTER"}),
    ("MODERN_SOUTH_AFRICA", "MOBILE_SAM", "MODERN_MOBILE_SAM888GREEN", "Umkhonto SAM", {"template": "UNIT_PATRIOT"}),
]

# ---------------------------------------------------------------- utilidades
def rd(p):
    return open(p, encoding="utf-8-sig", errors="ignore").read()

def strip_comments(t):
    return re.sub(r"<!--.*?-->", "", t, flags=re.S)

def loaded_xml(root, exclude=()):
    mi = glob.glob(glob.escape(root) + "/*.modinfo")[0]
    fs = re.findall(r"<UpdateDatabase>([^<]+)</UpdateDatabase>", rd(mi))
    return [os.path.join(root, f) for f in fs if f.lower().endswith(".xml") and not f.startswith(exclude)]

def rows_of(text, table):
    out = []
    for blk in re.findall(rf"<{table}>(.*?)</{table}>", text, re.S):
        for r in re.findall(r"<Row>.*?</Row>", blk, re.S):
            out.append(dict(re.findall(r"<(\w+)>([^<]*)</\1>", r)))
    return out

def updates_of(text, table):
    out = []
    for blk in re.findall(rf"<{table}>(.*?)</{table}>", text, re.S):
        for m in re.finditer(r'<Update>\s*<Where (\w+)="([^"]+)"\s*/>\s*<Set>(.*?)</Set>\s*</Update>', blk, re.S):
            out.append((m.group(1), m.group(2), dict(re.findall(r"<(\w+)>([^<]*)</\1>", m.group(3)))))
    return out

def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()

UNIT_TABLES = ["Unit_AITypes", "Unit_Flavors", "Unit_FreePromotions", "Unit_ResourceQuantityRequirements",
               "Unit_ClassUpgrades", "Unit_UniqueNames", "Unit_Builds", "Unit_BuildingClassRequireds",
               "Unit_ProductionModifierBuildings", "Unit_YieldFromKills", "Unit_NotAITypes", "UnitGameplay2DScripts"]
ART_TABLES = ["ArtDefine_UnitInfos", "ArtDefine_UnitInfoMemberInfos", "ArtDefine_UnitMemberInfos",
              "ArtDefine_UnitMemberCombats", "ArtDefine_UnitMemberCombatWeapons", "ArtDefine_StrategicView"]

class DB:
    def __init__(self, files):
        self.units, self.rel, self.art, self.atlas, self.text, self.classes, self.ov = {}, {}, {t: [] for t in ART_TABLES}, {}, {}, {}, {}
        for f in files:
            t = strip_comments(rd(f))
            for d in rows_of(t, "Units"):
                if "Type" in d: self.units[d["Type"]] = d
            for key, val, s in updates_of(t, "Units"):
                if key == "Type" and val in self.units: self.units[val].update(s)
            for tb in UNIT_TABLES:
                for d in rows_of(t, tb):
                    if "UnitType" in d: self.rel.setdefault(d["UnitType"], []).append((tb, d))
            for tb in ART_TABLES:
                self.art[tb] += rows_of(t, tb)
            for d in rows_of(t, "IconTextureAtlases"):
                self.atlas.setdefault(d["Atlas"], []).append(d)
            for d in rows_of(t, "UnitClasses"):
                self.classes[d["Type"]] = d
            for lang in re.findall(r"<(Language_\w+)>", t):
                for k, v in re.findall(r'<Row Tag="([^"]+)">\s*<Text>(.*?)</Text>', "".join(re.findall(rf"<{lang}>(.*?)</{lang}>", t, re.S)), re.S):
                    self.text.setdefault(lang.lower(), {})[k] = v.strip()
            for blk in re.findall(r"<Civilization_UnitClassOverrides>(.*?)</Civilization_UnitClassOverrides>", t, re.S):
                for civ in re.findall(r'<Delete CivilizationType="(\w+)"\s*/>', blk):
                    self.ov[civ] = {}
                for r in re.findall(r"<Row>.*?</Row>", blk, re.S):
                    d = dict(re.findall(r"<(\w+)>([^<]*)</\1>", r)); d.update({k: "" for k in re.findall(r"<(\w+)\s*/>", r)})
                    if "CivilizationType" in d: self.ov.setdefault(d["CivilizationType"], {})[d["UnitClassType"]] = d.get("UnitType", "")

def main():
    ours = DB([GAME + "/Gameplay/XML/Units/CIV5Units.xml", GAME + "/Gameplay/XML/Units/CIV5UnitClasses.xml",
               GAME + "/DLC/Expansion2/Gameplay/XML/Units/CIV5Units_Expansion2.xml",
               GAME + "/DLC/Expansion2/Gameplay/XML/Units/CIV5UnitClasses_Expansion2.xml"]
              + loaded_xml(MOD, exclude=(OUT_DIR,)))
    e22 = DB(loaded_xml(SRC))
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT + "/Art")

    # --- 1. arte necesario
    need_art = {e22.units["UNIT_" + a[2]]["UnitArtInfo"] for a in ASSIGN if a[2]}
    uinfo = {d["Type"]: d for d in e22.art["ArtDefine_UnitInfos"]}
    our_art = {d.get("Type") for tb in ART_TABLES for d in ours.art[tb]}
    need_art = {a for a in need_art if a in uinfo}           # las que no define Earth 2022 son del juego base
    members = {d["UnitMemberInfoType"] for d in e22.art["ArtDefine_UnitInfoMemberInfos"] if d["UnitInfoType"] in need_art}
    rename_art = {t: t + "_E22" for t in need_art | members if t in our_art}

    # --- 2. ficheros: cierre de dependencias a partir de los modelos
    src_files = {}
    for p in glob.glob(glob.escape(SRC) + "/**/*.*", recursive=True):
        if os.path.isfile(p) and "/Addon wonders/" not in p: src_files.setdefault(os.path.basename(p).lower(), p)
    our_files = {}
    for p in glob.glob(glob.escape(MOD) + "/**/*.*", recursive=True):
        if os.path.isfile(p) and OUT_DIR not in p: our_files.setdefault(os.path.basename(p).lower(), p)
    todo = [os.path.basename(d["Model"]) for d in e22.art["ArtDefine_UnitMemberInfos"] if d["Type"] in members and d.get("Model")]
    need_atlas = {e22.units["UNIT_" + a[2]].get(k) for a in ASSIGN if a[2] and not a[4].get("art_only") for k in ("IconAtlas", "UnitFlagAtlas")}
    need_atlas = {a for a in need_atlas if a in e22.atlas}
    todo += [d["Filename"] for a in need_atlas for d in e22.atlas[a]]
    files, seen = {}, set()
    while todo:
        n = todo.pop(); k = n.lower()
        if k in seen: continue
        seen.add(k)
        if k not in src_files:
            continue                                            # fichero del juego base
        p = src_files[k]; files[k] = p
        if k.endswith((".fxsxml", ".ftsxml", ".fsmxml", ".xml")):
            for ref in re.findall(r'[\w\-. /\\]+?\.(?:gr2|dds|fxsxml|ftsxml|fsmxml|dge|tga)', rd(p), re.I):
                todo.append(os.path.basename(ref.replace("\\", "/")).strip())
        elif k.endswith(".gr2"):                                # texturas que nombra el propio modelo (p. ej. la del
            for s in gr2.strings(p):                            # modelo danado, *_dmg_diff.dds, que el .fxsxml no lista)
                if s.lower().endswith(".dds"): todo.append(os.path.basename(s.replace("\\", "/")).strip())
    rename_file = {}
    for k, p in files.items():
        if k in our_files and md5(our_files[k]) != md5(p):
            rename_file[k] = "E22_" + os.path.basename(p)
    # una textura renombrada que nombra un .gr2 por dentro: el nombre nuevo debe tener la misma longitud
    # (el .gr2 no admite cambiar la longitud) y se reescribe el .gr2 con tools/gr2_retexture.py
    gr2_names = {f: {os.path.basename(s.replace("\\", "/")) for s in gr2.strings(q) if s.lower().endswith(".dds")}
                 for f, q in files.items() if f.endswith(".gr2")}
    taken = set(our_files) | set(files) | {v.lower() for v in rename_file.values()}
    gr2_fix = {}                                               # gr2 -> [(nombre interno, nombre nuevo)]
    for k in list(rename_file):
        users = [f for f, ns in gr2_names.items() if k in {n.lower() for n in ns}]
        if not k.endswith(".dds") or not users: continue
        stem = os.path.basename(files[k])[:-4]
        for i in range(100):
            new = (stem[:-3] + "E%02d" % (22 + i) if len(stem) > 3 else stem) + ".dds"
            if new.lower() not in taken: break
        taken.add(new.lower()); rename_file[k] = new
        for f in users:
            inner = next(n for n in gr2_names[f] if n.lower() == k)
            gr2_fix.setdefault(f, []).append((inner, new))
            if f in our_files and f not in rename_file: rename_file[f] = "E22_" + os.path.basename(files[f])   # el modelo cambia: copia propia
    def fix_refs(t):
        for k, new in rename_file.items():
            t = re.sub(r'(?<![\w\-.])' + re.escape(k) + r'(?![\w])', new, t, flags=re.I)
        return t
    copied = []
    for k, p in sorted(files.items()):
        if k in our_files and k not in rename_file: continue    # identico al nuestro
        dst = os.path.join(OUT, "Art", rename_file.get(k, os.path.basename(p)))
        if k.endswith((".fxsxml", ".ftsxml", ".fsmxml")):
            open(dst, "w", encoding="utf-8", newline="").write(fix_refs(open(p, encoding="utf-8", errors="ignore", newline="").read()))
        else:
            shutil.copyfile(p, dst)
        for inner, new in gr2_fix.get(k, []):
            gr2.retexture(dst, dst, inner, new)
        copied.append(dst)

    # --- 3. XML de arte y atlas
    our_atlas = set(ours.atlas)
    rename_atlas = {a: "E22_" + a for a in need_atlas if a in our_atlas}
    def ren(v):
        return rename_art.get(v, rename_atlas.get(v, v))
    x = ['<?xml version="1.0" encoding="utf-8"?>', "<!-- Generado por tools/import_earth2022.py: arte de Earth 2022 (Voltrock) -->", "<GameData>"]
    keyfields = {"ArtDefine_UnitInfos": "Type", "ArtDefine_UnitInfoMemberInfos": "UnitInfoType", "ArtDefine_UnitMemberInfos": "Type",
                 "ArtDefine_UnitMemberCombats": "UnitMemberType", "ArtDefine_UnitMemberCombatWeapons": "UnitMemberType",
                 "ArtDefine_StrategicView": "StrategicViewType"}
    for tb in ART_TABLES:
        sel = [d for d in e22.art[tb] if d.get(keyfields[tb]) in (need_art if tb in ("ArtDefine_UnitInfos", "ArtDefine_UnitInfoMemberInfos", "ArtDefine_StrategicView") else members)]
        if not sel: continue
        x.append(f"\t<{tb}>")
        for d in sel:
            x.append("\t\t<Row>")
            for c, v in d.items():
                if c in ("Type", "UnitInfoType", "UnitMemberInfoType", "UnitMemberType", "StrategicViewType"): v = ren(v)
                if c == "Model": v = rename_file.get(os.path.basename(v).lower(), os.path.basename(v))
                if c == "Asset": v = rename_file.get(os.path.basename(v).lower(), os.path.basename(v))
                x.append(f"\t\t\t<{c}>{escape(v)}</{c}>")
            x.append("\t\t</Row>")
        x.append(f"\t</{tb}>")
    x.append("\t<IconTextureAtlases>")
    for a in sorted(need_atlas):
        for d in e22.atlas[a]:
            x.append("\t\t<Row>" + "".join(f"<{c}>{escape(rename_atlas.get(v, v) if c == 'Atlas' else rename_file.get(v.lower(), v) if c == 'Filename' else v)}</{c}>" for c, v in d.items()) + "</Row>")
    x.append("\t</IconTextureAtlases>\n</GameData>\n")
    open(OUT + "/E22_Art.xml", "w", encoding="utf-8").write("\n".join(x))

    # --- 4. unidades y asignaciones
    owners = {}
    for civ, m in ours.ov.items():
        for c, u in m.items():
            if u: owners.setdefault(u, set()).add(civ)
    defaults = {u.get("DefaultUnit") for u in ours.classes.values()}
    texts, upd, newunits, ovr, log = {}, [], [], [], []
    for civ, cls, src, name, opt in ASSIGN:
        CIV, CLS = "CIVILIZATION_" + civ, "UNITCLASS_" + cls
        s = e22.units["UNIT_" + src] if src else {}   # src=None: solo cambios de "set" (p. ej. un modelo del juego base)
        look = {} if not src else {"UnitArtInfo": ren(s["UnitArtInfo"]), "IconAtlas": ren(s["IconAtlas"]), "PortraitIndex": s["PortraitIndex"]}
        if src and s.get("UnitFlagAtlas"): look.update(UnitFlagAtlas=ren(s["UnitFlagAtlas"]), UnitFlagIconOffset=s.get("UnitFlagIconOffset", "0"))
        if opt.get("art_only"):
            look = {"UnitArtInfo": ren(s["UnitArtInfo"])} if src else {}
        if opt.get("art"):                       # modelo propio (tools/repaint_units.py) conservando iconos de Earth 2022
            look["UnitArtInfo"] = opt["art"]
        cur = ours.ov.get(CIV, {}).get(CLS) or None
        base = opt.get("template") or cur or ours.classes.get(CLS, {}).get("DefaultUnit")
        assert base and base in ours.units, (civ, cls, base)
        exclusive = cur and not opt.get("template") and owners.get(cur) == {CIV} and cur not in defaults
        if exclusive:
            st = dict(look); st.update(opt.get("set", {}))
            if name:
                key = f"TXT_KEY_{cur}_E22"; texts[key] = name; st["Description"] = key
            upd.append((cur, st)); log.append(f"{civ:13} {cls:28} {cur} -> aspecto de {src or opt.get("set", {}).get("UnitArtInfo")}" + (f" ({name})" if name else ""))
        else:
            new = f"UNIT_E22_{civ}_{cls}"
            row = dict(ours.units[base]); row.pop("ID", None); row.update(look); row.update(opt.get("set", {}))
            row["Type"] = new; row["Class"] = row.get("Class", CLS) if opt.get("set", {}).get("Class") else CLS
            nm = name or ours.text.get("language_en_us", {}).get(ours.units[base].get("Description", ""), e22.text.get("language_en_us", {}).get(s.get("Description", ""), src))
            texts[f"TXT_KEY_{new}"] = nm; row["Description"] = f"TXT_KEY_{new}"
            rels = [(tb, dict(d, UnitType=new)) for tb, d in ours.rel.get(base, []) if tb not in ("UnitGameplay2DScripts", "Unit_ClassUpgrades")]
            # la ruta de mejora debe ser la de la clase de destino, no la de la plantilla
            if ours.units[base].get("Class") == row["Class"]:
                up_src = base
            else:
                up_src = ours.classes.get(row["Class"], {}).get("DefaultUnit")
            rels += [("Unit_ClassUpgrades", dict(d, UnitType=new)) for tb, d in ours.rel.get(up_src or "", []) if tb == "Unit_ClassUpgrades"
                     and d.get("UnitClassType") != row["Class"]]
            snd = [d for tb, d in e22.rel.get("UNIT_" + (src or ""), []) if tb == "UnitGameplay2DScripts"] or [d for tb, d in ours.rel.get(base, []) if tb == "UnitGameplay2DScripts"]
            rels += [("UnitGameplay2DScripts", dict(snd[0], UnitType=new))] if snd else []
            newunits.append((row, rels)); ovr.append((CIV, CLS, new))
            log.append(f"{civ:13} {cls:28} NUEVA {new} (stats de {base}, aspecto de {src}) = {nm}")

    x = ['<?xml version="1.0" encoding="utf-8"?>', "<!-- Generado por tools/import_earth2022.py: unidades con aspecto de Earth 2022 -->", "<GameData>", "\t<Units>"]
    for typ, st in upd:
        x.append(f'\t\t<Update>\n\t\t\t<Where Type="{typ}"/>\n\t\t\t<Set>' + "".join(f"<{c}>{escape(v)}</{c}>" for c, v in st.items()) + "</Set>\n\t\t</Update>")
    for row, _ in newunits:
        x.append("\t\t<Row>" + "".join(f"<{c}>{escape(str(v))}</{c}>" for c, v in row.items()) + "</Row>")
    x.append("\t</Units>")
    by = {}
    for _, rels in newunits:
        for tb, d in rels: by.setdefault(tb, []).append(d)
    for tb, ds in by.items():
        x.append(f"\t<{tb}>")
        for d in ds: x.append("\t\t<Row>" + "".join(f"<{c}>{escape(v)}</{c}>" for c, v in d.items()) + "</Row>")
        x.append(f"\t</{tb}>")
    x.append("\t<Civilization_UnitClassOverrides>")
    for civ, cls, new in ovr:
        x.append(f'\t\t<Delete CivilizationType="{civ}" UnitClassType="{cls}"/>')
        x.append(f"\t\t<Row><CivilizationType>{civ}</CivilizationType><UnitClassType>{cls}</UnitClassType><UnitType>{new}</UnitType></Row>")
    x.append("\t</Civilization_UnitClassOverrides>")
    for lang in ("Language_en_US", "Language_es_ES"):
        x.append(f"\t<{lang}>")
        for k, v in texts.items(): x.append(f'\t\t<Row Tag="{k}"><Text>{escape(v)}</Text></Row>')
        x.append(f"\t</{lang}>")
    x.append("</GameData>\n")
    open(OUT + "/E22_Units.xml", "w", encoding="utf-8").write("\n".join(x))
    open(OUT + "/LEEME.md", "w", encoding="utf-8").write(
        "# Importacion de Earth 2022 (Voltrock)\n\nGenerado por `tools/import_earth2022.py`. No editar a mano: modificar la tabla ASSIGN del script y volver a ejecutarlo.\n\n"
        "Modelos 3D, texturas, iconos y banderas de unidades: mod *Earth 2022* (v 2) de Voltrock.\n\n## Cambios\n\n```\n" + "\n".join(log) + "\n```\n")

    # --- 5. registrar en el .modinfo
    mi = glob.glob(glob.escape(MOD) + "/*.modinfo")[0]
    t = open(mi, encoding="utf-8-sig", newline="").read(); nl = "\r\n" if "\r\n" in t else "\n"
    t = re.sub(r'[ \t]*<File md5="[^"]*" import="\d">' + re.escape(OUT_DIR) + r'/[^<]*</File>\r?\n', "", t)
    t = re.sub(r'[ \t]*<UpdateDatabase>' + re.escape(OUT_DIR) + r'/[^<]*</UpdateDatabase>\r?\n', "", t)
    rel = lambda p: os.path.relpath(p, MOD).replace(os.sep, "/")
    ent = "".join(f'    <File md5="" import="1">{escape(rel(p))}</File>{nl}' for p in sorted(copied))
    ent += "".join(f'    <File md5="" import="0">{OUT_DIR}/{f}</File>{nl}' for f in ("E22_Art.xml", "E22_Units.xml"))
    t = t.replace("  </Files>", ent + "  </Files>", 1)
    t = t.replace("    </OnModActivated>", "".join(f"      <UpdateDatabase>{OUT_DIR}/{f}</UpdateDatabase>{nl}" for f in ("E22_Art.xml", "E22_Units.xml")) + "    </OnModActivated>", 1)
    open(mi, "w", encoding="utf-8-sig", newline="").write(t)
    print(f"ficheros copiados: {len(copied)} ({sum(os.path.getsize(p) for p in copied)//1048576} MB), renombrados: {len(rename_file)}, "
          f"arte renombrado: {len(rename_art)}, atlas renombrados: {len(rename_atlas)}")
    print(f"unidades re-skin: {len(upd)}, unidades nuevas: {len(newunits)}")
    print("\n".join(log))

if __name__ == "__main__":
    main()
