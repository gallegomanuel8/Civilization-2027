-- F-75 Extremadura: sustituye al destructor para España
INSERT INTO Units (Type, Class, PrereqTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, CombatClass, Domain,
    DefaultUnitAI, Description, Civilopedia, Strategy, Help, MilitarySupport, MilitaryProduction, Pillage, ObsoleteTech, AdvancedStartCost, MinAreaSize,
    XPValueAttack, XPValueDefense, Mechanized, MoveRate, IgnoreBuildingDefense, AirInterceptRange, UnitArtInfo, UnitFlagAtlas, UnitFlagIconOffset, IconAtlas, PortraitIndex)
SELECT 'UNIT_ES_F75', Class, PrereqTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, CombatClass, Domain,
    DefaultUnitAI, 'TXT_KEY_UNIT_ES_F75', 'TXT_KEY_CIVILOPEDIA_UNITS_ES_F75_TEXT', Strategy, 'TXT_KEY_UNIT_HELP_ES_F75', MilitarySupport, MilitaryProduction,
    Pillage, ObsoleteTech, AdvancedStartCost, MinAreaSize, XPValueAttack, XPValueDefense, Mechanized, MoveRate, IgnoreBuildingDefense, AirInterceptRange,
    'ART_DEF_UNIT_ES_F75', UnitFlagAtlas, UnitFlagIconOffset, 'MODERN_SPAIN_UNIT_ATLAS', 19
FROM Units WHERE Type = 'UNIT_DESTROYER';

INSERT INTO Unit_AITypes (UnitType, UnitAIType)
SELECT 'UNIT_ES_F75', UnitAIType FROM Unit_AITypes WHERE UnitType = 'UNIT_DESTROYER';
INSERT INTO Unit_Flavors (UnitType, FlavorType, Flavor)
SELECT 'UNIT_ES_F75', FlavorType, Flavor FROM Unit_Flavors WHERE UnitType = 'UNIT_DESTROYER';
INSERT INTO Unit_FreePromotions (UnitType, PromotionType)
SELECT 'UNIT_ES_F75', PromotionType FROM Unit_FreePromotions WHERE UnitType = 'UNIT_DESTROYER';
INSERT INTO Unit_ResourceQuantityRequirements (UnitType, ResourceType, Cost)
SELECT 'UNIT_ES_F75', ResourceType, Cost FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_DESTROYER';
INSERT INTO Unit_ClassUpgrades (UnitType, UnitClassType)
SELECT 'UNIT_ES_F75', UnitClassType FROM Unit_ClassUpgrades WHERE UnitType = 'UNIT_DESTROYER';
INSERT INTO UnitGameplay2DScripts (UnitType, SelectionSound, FirstSelectionSound)
SELECT 'UNIT_ES_F75', SelectionSound, FirstSelectionSound FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_DESTROYER';

-- Propio de la F-75 (confirmado por el usuario): especialista antisubmarino, sin cambiar la fuerza.
-- Solo se añade si el destructor no la trae ya, para no duplicarla.
INSERT INTO Unit_FreePromotions (UnitType, PromotionType)
SELECT 'UNIT_ES_F75', 'PROMOTION_ANTI_SUBMARINE_I'
WHERE NOT EXISTS (SELECT 1 FROM Unit_FreePromotions WHERE UnitType = 'UNIT_ES_F75' AND PromotionType = 'PROMOTION_ANTI_SUBMARINE_I');

INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType)
VALUES ('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_DESTROYER', 'UNIT_ES_F75');
