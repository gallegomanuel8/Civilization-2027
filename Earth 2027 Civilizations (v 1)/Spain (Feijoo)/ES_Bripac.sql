-- BRIPAC: sustituye al paracaidista para España, con sus mismas caracteristicas. Se copia la fila del propio juego al cargar, asi que hereda tambien
-- lo que le cambia el mod: cuando caduca (InformationEraSpecialForces.xml) y a que se mejora (Units.xml).
INSERT INTO Units (Type, Class, PrereqTech, Combat, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, CombatClass, Domain,
    DefaultUnitAI, Description, Civilopedia, Strategy, Help, MilitarySupport, MilitaryProduction, Pillage, ObsoleteTech, AdvancedStartCost, Conscription,
    XPValueAttack, XPValueDefense, MoveRate, IgnoreBuildingDefense, UnitArtInfo, UnitFlagAtlas, UnitFlagIconOffset, IconAtlas, PortraitIndex)
SELECT 'UNIT_ES_BRIPAC', Class, PrereqTech, Combat, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, CombatClass, Domain,
    DefaultUnitAI, 'TXT_KEY_UNIT_ES_BRIPAC', 'TXT_KEY_CIVILOPEDIA_UNITS_ES_BRIPAC_TEXT', Strategy, 'TXT_KEY_UNIT_HELP_ES_BRIPAC', MilitarySupport, MilitaryProduction,
    Pillage, ObsoleteTech, AdvancedStartCost, Conscription, XPValueAttack, XPValueDefense, MoveRate, IgnoreBuildingDefense,
    'ART_DEF_UNIT_ES_BRIPAC', UnitFlagAtlas, UnitFlagIconOffset, 'MODERN_SPAIN_UNIT_ATLAS', 24
FROM Units WHERE Type = 'UNIT_PARATROOPER';

INSERT INTO Unit_AITypes (UnitType, UnitAIType)
SELECT 'UNIT_ES_BRIPAC', UnitAIType FROM Unit_AITypes WHERE UnitType = 'UNIT_PARATROOPER';
INSERT INTO Unit_Flavors (UnitType, FlavorType, Flavor)
SELECT 'UNIT_ES_BRIPAC', FlavorType, Flavor FROM Unit_Flavors WHERE UnitType = 'UNIT_PARATROOPER';
INSERT INTO Unit_FreePromotions (UnitType, PromotionType)
SELECT 'UNIT_ES_BRIPAC', PromotionType FROM Unit_FreePromotions WHERE UnitType = 'UNIT_PARATROOPER';
INSERT INTO Unit_ResourceQuantityRequirements (UnitType, ResourceType, Cost)
SELECT 'UNIT_ES_BRIPAC', ResourceType, Cost FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_PARATROOPER';
INSERT INTO Unit_ClassUpgrades (UnitType, UnitClassType)
SELECT 'UNIT_ES_BRIPAC', UnitClassType FROM Unit_ClassUpgrades WHERE UnitType = 'UNIT_PARATROOPER';
INSERT INTO UnitGameplay2DScripts (UnitType, SelectionSound, FirstSelectionSound)
SELECT 'UNIT_ES_BRIPAC', SelectionSound, FirstSelectionSound FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_PARATROOPER';

INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType)
VALUES ('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_PARATROOPER', 'UNIT_ES_BRIPAC');
