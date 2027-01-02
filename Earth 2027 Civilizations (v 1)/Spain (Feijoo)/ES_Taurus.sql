-- Misil Taurus: sustituye al misil guiado para España, con sus mismas caracteristicas. Se copia la fila al cargar, asi que hereda tambien lo que le cambie el mod.
-- Por la clase especial (misil), lo siguen llevando los mismos barcos y submarinos que al generico.
INSERT INTO Units (Type, Description, Civilopedia, Help, UnitArtInfo, IconAtlas, PortraitIndex,
    Class, Special, PrereqTech, ObsoleteTech, Combat, RangedCombat, RangedCombatLimit, CombatLimit, Range, AirUnitCap,
    Cost, Moves, Immobile, CombatClass, Domain, DefaultUnitAI, Strategy, MilitarySupport, MilitaryProduction,
    Mechanized, Suicide, NoMaintenance, AdvancedStartCost, XPValueAttack, XPValueDefense, ShowInPedia, MoveRate, UnitFlagAtlas, UnitFlagIconOffset)
SELECT 'UNIT_ES_TAURUS', 'TXT_KEY_UNIT_ES_TAURUS', 'TXT_KEY_CIVILOPEDIA_UNITS_ES_TAURUS_TEXT', 'TXT_KEY_UNIT_HELP_ES_TAURUS', 'ART_DEF_UNIT_ES_TAURUS', 'MODERN_SPAIN_UNIT_ATLAS', 30,
    Class, Special, PrereqTech, ObsoleteTech, Combat, RangedCombat, RangedCombatLimit, CombatLimit, Range, AirUnitCap,
    Cost, Moves, Immobile, CombatClass, Domain, DefaultUnitAI, Strategy, MilitarySupport, MilitaryProduction,
    Mechanized, Suicide, NoMaintenance, AdvancedStartCost, XPValueAttack, XPValueDefense, ShowInPedia, MoveRate, UnitFlagAtlas, UnitFlagIconOffset
FROM Units WHERE Type = 'UNIT_GUIDED_MISSILE';

INSERT INTO Unit_AITypes (UnitType, UnitAIType)
SELECT 'UNIT_ES_TAURUS', UnitAIType FROM Unit_AITypes WHERE UnitType = 'UNIT_GUIDED_MISSILE';
INSERT INTO Unit_Flavors (UnitType, FlavorType, Flavor)
SELECT 'UNIT_ES_TAURUS', FlavorType, Flavor FROM Unit_Flavors WHERE UnitType = 'UNIT_GUIDED_MISSILE';
INSERT INTO Unit_FreePromotions (UnitType, PromotionType)
SELECT 'UNIT_ES_TAURUS', PromotionType FROM Unit_FreePromotions WHERE UnitType = 'UNIT_GUIDED_MISSILE';
INSERT INTO Unit_ResourceQuantityRequirements (UnitType, ResourceType, Cost)
SELECT 'UNIT_ES_TAURUS', ResourceType, Cost FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_GUIDED_MISSILE';
INSERT INTO Unit_ClassUpgrades (UnitType, UnitClassType)
SELECT 'UNIT_ES_TAURUS', UnitClassType FROM Unit_ClassUpgrades WHERE UnitType = 'UNIT_GUIDED_MISSILE';
INSERT INTO UnitGameplay2DScripts (UnitType, SelectionSound, FirstSelectionSound)
SELECT 'UNIT_ES_TAURUS', SelectionSound, FirstSelectionSound FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_GUIDED_MISSILE';

INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType)
VALUES ('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_GUIDED_MISSILE', 'UNIT_ES_TAURUS');
