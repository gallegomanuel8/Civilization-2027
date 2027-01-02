-- VAMTAC con misil Spike: sustituye al cañon contracarro moderno para España, con sus mismas caracteristicas. Se copia la fila al cargar, asi que hereda
-- tambien lo que le cambie el mod. Por la clase, el cañon contracarro se mejora al VAMTAC Spike.
INSERT INTO Units (Type, Description, Civilopedia, Help, UnitArtInfo, IconAtlas, PortraitIndex,
    Class, PrereqTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves,
    BaseSightRange, CombatClass, Domain, DefaultUnitAI, Strategy, ObsoleteTech, AdvancedStartCost,
    MinAreaSize, NukeDamageLevel, CombatLimit, Conscription, XPValueAttack, XPValueDefense, ShowInPedia,
    MoveRate, UnitFlagAtlas, UnitFlagIconOffset)
SELECT 'UNIT_ES_SPIKE', 'TXT_KEY_UNIT_ES_SPIKE', 'TXT_KEY_CIVILOPEDIA_UNITS_ES_SPIKE_TEXT', 'TXT_KEY_UNIT_HELP_ES_SPIKE', 'ART_DEF_UNIT_ES_SPIKE', 'MODERN_SPAIN_UNIT_ATLAS', 29,
    Class, PrereqTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves,
    BaseSightRange, CombatClass, Domain, DefaultUnitAI, Strategy, ObsoleteTech, AdvancedStartCost,
    MinAreaSize, NukeDamageLevel, CombatLimit, Conscription, XPValueAttack, XPValueDefense, ShowInPedia,
    MoveRate, UnitFlagAtlas, UnitFlagIconOffset
FROM Units WHERE Type = 'UNIT_MODERN_AT_GUN';

INSERT INTO Unit_AITypes (UnitType, UnitAIType)
SELECT 'UNIT_ES_SPIKE', UnitAIType FROM Unit_AITypes WHERE UnitType = 'UNIT_MODERN_AT_GUN';
INSERT INTO Unit_Flavors (UnitType, FlavorType, Flavor)
SELECT 'UNIT_ES_SPIKE', FlavorType, Flavor FROM Unit_Flavors WHERE UnitType = 'UNIT_MODERN_AT_GUN';
INSERT INTO Unit_FreePromotions (UnitType, PromotionType)
SELECT 'UNIT_ES_SPIKE', PromotionType FROM Unit_FreePromotions WHERE UnitType = 'UNIT_MODERN_AT_GUN';
INSERT INTO Unit_ResourceQuantityRequirements (UnitType, ResourceType, Cost)
SELECT 'UNIT_ES_SPIKE', ResourceType, Cost FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_MODERN_AT_GUN';
INSERT INTO Unit_ClassUpgrades (UnitType, UnitClassType)
SELECT 'UNIT_ES_SPIKE', UnitClassType FROM Unit_ClassUpgrades WHERE UnitType = 'UNIT_MODERN_AT_GUN';
INSERT INTO UnitGameplay2DScripts (UnitType, SelectionSound, FirstSelectionSound)
SELECT 'UNIT_ES_SPIKE', SelectionSound, FirstSelectionSound FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_MODERN_AT_GUN';

INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType)
VALUES ('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_MODERN_AT_GUN', 'UNIT_ES_SPIKE');
