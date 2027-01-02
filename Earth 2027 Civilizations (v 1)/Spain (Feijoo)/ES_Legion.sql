-- La Legion: sustituye a la infanteria para España, con sus mismas caracteristicas. Se copia la fila del propio juego al cargar, asi que hereda
-- tambien lo que le cambie el mod. Por la clase, la infanteria de la Gran Guerra se mejora a La Legion, y La Legion al Pizarro.
INSERT INTO Units (Type, Class, PrereqTech, Combat, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, CombatClass, Domain,
    DefaultUnitAI, Description, Civilopedia, Strategy, Help, MilitarySupport, MilitaryProduction, Pillage, ObsoleteTech, AdvancedStartCost, Conscription,
    XPValueAttack, XPValueDefense, MoveRate, IgnoreBuildingDefense, GoodyHutUpgradeUnitClass, UnitArtInfo, UnitFlagAtlas, UnitFlagIconOffset, IconAtlas, PortraitIndex)
SELECT 'UNIT_ES_LEGION', Class, PrereqTech, Combat, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, CombatClass, Domain,
    DefaultUnitAI, 'TXT_KEY_UNIT_ES_LEGION', 'TXT_KEY_CIVILOPEDIA_UNITS_ES_LEGION_TEXT', Strategy, 'TXT_KEY_UNIT_HELP_ES_LEGION', MilitarySupport, MilitaryProduction,
    Pillage, ObsoleteTech, AdvancedStartCost, Conscription, XPValueAttack, XPValueDefense, MoveRate, IgnoreBuildingDefense,
    GoodyHutUpgradeUnitClass, 'ART_DEF_UNIT_ES_LEGION', UnitFlagAtlas, UnitFlagIconOffset, 'MODERN_SPAIN_UNIT_ATLAS', 28
FROM Units WHERE Type = 'UNIT_INFANTRY';

INSERT INTO Unit_AITypes (UnitType, UnitAIType)
SELECT 'UNIT_ES_LEGION', UnitAIType FROM Unit_AITypes WHERE UnitType = 'UNIT_INFANTRY';
INSERT INTO Unit_Flavors (UnitType, FlavorType, Flavor)
SELECT 'UNIT_ES_LEGION', FlavorType, Flavor FROM Unit_Flavors WHERE UnitType = 'UNIT_INFANTRY';
INSERT INTO Unit_FreePromotions (UnitType, PromotionType)
SELECT 'UNIT_ES_LEGION', PromotionType FROM Unit_FreePromotions WHERE UnitType = 'UNIT_INFANTRY';
INSERT INTO Unit_ResourceQuantityRequirements (UnitType, ResourceType, Cost)
SELECT 'UNIT_ES_LEGION', ResourceType, Cost FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_INFANTRY';
INSERT INTO Unit_ClassUpgrades (UnitType, UnitClassType)
SELECT 'UNIT_ES_LEGION', UnitClassType FROM Unit_ClassUpgrades WHERE UnitType = 'UNIT_INFANTRY';
INSERT INTO UnitGameplay2DScripts (UnitType, SelectionSound, FirstSelectionSound)
SELECT 'UNIT_ES_LEGION', SelectionSound, FirstSelectionSound FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_INFANTRY';

INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType)
VALUES ('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_INFANTRY', 'UNIT_ES_LEGION');
