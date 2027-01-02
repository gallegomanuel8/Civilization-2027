-- Submarino de España: el submarino del juego sin ningun cambio, salvo que al mejorarlo pasa a ser el S-80 (UNITCLASS_DIESELSUB) y no el S-90.
-- La mejora es de la unidad, no del pais: por eso España necesita la suya propia y los demas paises siguen igual.
INSERT INTO Units (Type, Class, PrereqTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, CombatClass, Domain,
    DefaultUnitAI, Description, Civilopedia, Strategy, Help, MilitarySupport, MilitaryProduction, Pillage, ObsoleteTech, AdvancedStartCost, MinAreaSize,
    RangeAttackOnlyInDomain, XPValueAttack, XPValueDefense, Mechanized, MoveRate, IgnoreBuildingDefense, UnitArtInfo, UnitFlagAtlas, UnitFlagIconOffset, IconAtlas, PortraitIndex)
SELECT 'UNIT_ES_SUBMARINE', Class, PrereqTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, CombatClass, Domain,
    DefaultUnitAI, Description, Civilopedia, Strategy, Help, MilitarySupport, MilitaryProduction, Pillage, ObsoleteTech, AdvancedStartCost, MinAreaSize,
    RangeAttackOnlyInDomain, XPValueAttack, XPValueDefense, Mechanized, MoveRate, IgnoreBuildingDefense, UnitArtInfo, UnitFlagAtlas, UnitFlagIconOffset, IconAtlas, PortraitIndex
FROM Units WHERE Type = 'UNIT_SUBMARINE';

INSERT INTO Unit_AITypes (UnitType, UnitAIType)
SELECT 'UNIT_ES_SUBMARINE', UnitAIType FROM Unit_AITypes WHERE UnitType = 'UNIT_SUBMARINE';
INSERT INTO Unit_Flavors (UnitType, FlavorType, Flavor)
SELECT 'UNIT_ES_SUBMARINE', FlavorType, Flavor FROM Unit_Flavors WHERE UnitType = 'UNIT_SUBMARINE';
INSERT INTO Unit_FreePromotions (UnitType, PromotionType)
SELECT 'UNIT_ES_SUBMARINE', PromotionType FROM Unit_FreePromotions WHERE UnitType = 'UNIT_SUBMARINE';
INSERT INTO Unit_ResourceQuantityRequirements (UnitType, ResourceType, Cost)
SELECT 'UNIT_ES_SUBMARINE', ResourceType, Cost FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_SUBMARINE';
INSERT INTO UnitGameplay2DScripts (UnitType, SelectionSound, FirstSelectionSound)
SELECT 'UNIT_ES_SUBMARINE', SelectionSound, FirstSelectionSound FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_SUBMARINE';

INSERT INTO Unit_ClassUpgrades (UnitType, UnitClassType)
VALUES ('UNIT_ES_SUBMARINE', 'UNITCLASS_DIESELSUB');

INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType)
VALUES ('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_SUBMARINE', 'UNIT_ES_SUBMARINE');
