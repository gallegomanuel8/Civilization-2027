-- Infanteria de Marina: sustituye al marine para España, con sus mismas caracteristicas. Se copia la fila del propio juego al cargar, asi que
-- hereda tambien lo que le cambian las fuerzas especiales del mod (InformationEraSpecialForces.xml): cuando caduca y que mejora a ellas, que en España son los Boinas Verdes.
INSERT INTO Units (Type, Class, PrereqTech, Combat, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, CombatClass, Domain,
    DefaultUnitAI, Description, Civilopedia, Strategy, Help, MilitarySupport, MilitaryProduction, Pillage, ObsoleteTech, AdvancedStartCost, Conscription,
    XPValueAttack, XPValueDefense, MoveRate, IgnoreBuildingDefense, UnitArtInfo, UnitFlagAtlas, UnitFlagIconOffset, IconAtlas, PortraitIndex)
SELECT 'UNIT_ES_INFMARINA', Class, PrereqTech, Combat, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, CombatClass, Domain,
    DefaultUnitAI, 'TXT_KEY_UNIT_ES_INFMARINA', 'TXT_KEY_CIVILOPEDIA_UNITS_ES_INFMARINA_TEXT', Strategy, 'TXT_KEY_UNIT_HELP_ES_INFMARINA', MilitarySupport, MilitaryProduction,
    Pillage, ObsoleteTech, AdvancedStartCost, Conscription, XPValueAttack, XPValueDefense, MoveRate, IgnoreBuildingDefense,
    'ART_DEF_UNIT_ES_INFMARINA', UnitFlagAtlas, UnitFlagIconOffset, 'MODERN_SPAIN_UNIT_ATLAS', 23
FROM Units WHERE Type = 'UNIT_MARINE';

INSERT INTO Unit_AITypes (UnitType, UnitAIType)
SELECT 'UNIT_ES_INFMARINA', UnitAIType FROM Unit_AITypes WHERE UnitType = 'UNIT_MARINE';
INSERT INTO Unit_Flavors (UnitType, FlavorType, Flavor)
SELECT 'UNIT_ES_INFMARINA', FlavorType, Flavor FROM Unit_Flavors WHERE UnitType = 'UNIT_MARINE';
INSERT INTO Unit_FreePromotions (UnitType, PromotionType)
SELECT 'UNIT_ES_INFMARINA', PromotionType FROM Unit_FreePromotions WHERE UnitType = 'UNIT_MARINE';
INSERT INTO Unit_ResourceQuantityRequirements (UnitType, ResourceType, Cost)
SELECT 'UNIT_ES_INFMARINA', ResourceType, Cost FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_MARINE';
INSERT INTO Unit_ClassUpgrades (UnitType, UnitClassType)
SELECT 'UNIT_ES_INFMARINA', UnitClassType FROM Unit_ClassUpgrades WHERE UnitType = 'UNIT_MARINE';
INSERT INTO UnitGameplay2DScripts (UnitType, SelectionSound, FirstSelectionSound)
SELECT 'UNIT_ES_INFMARINA', SelectionSound, FirstSelectionSound FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_MARINE';

INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType)
VALUES ('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_MARINE', 'UNIT_ES_INFMARINA');
