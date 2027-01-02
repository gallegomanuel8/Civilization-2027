-- Dedalo R-01: sustituye al portaaviones para España, con sus mismas caracteristicas. Se copia la fila del propio juego al cargar, asi que hereda
-- lo que le cambia el mod (Information Era Ship Fix.xml): caduca con TECH_MOBILE_TACTICS y se mejora a UNITCLASS_FLEET_CARRIER, que en España es el
-- Principe de Asturias. Lleva los mismos aviones que el generico.
INSERT INTO Units (Type, Class, PrereqTech, ObsoleteTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, BaseSightRange, CombatClass, Domain,
    Special, SpecialCargo, DomainCargo, DefaultUnitAI, Description, Civilopedia, Strategy, Help, MilitarySupport, MilitaryProduction, Pillage, AdvancedStartCost, MinAreaSize, AirInterceptRange, CombatLimit, RangedCombatLimit,
    XPValueAttack, XPValueDefense, Conscription, Mechanized, MoveRate, IgnoreBuildingDefense, UnitArtInfo, UnitFlagAtlas, UnitFlagIconOffset, IconAtlas, PortraitIndex)
SELECT 'UNIT_ES_DEDALO', Class, PrereqTech, ObsoleteTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, BaseSightRange, CombatClass, Domain,
    Special, SpecialCargo, DomainCargo, DefaultUnitAI, 'TXT_KEY_UNIT_ES_DEDALO', 'TXT_KEY_CIVILOPEDIA_UNITS_ES_DEDALO_TEXT', Strategy, 'TXT_KEY_UNIT_HELP_ES_DEDALO', MilitarySupport, MilitaryProduction, Pillage, AdvancedStartCost, MinAreaSize, AirInterceptRange, CombatLimit, RangedCombatLimit,
    XPValueAttack, XPValueDefense, Conscription, Mechanized, MoveRate, IgnoreBuildingDefense, 'ART_DEF_UNIT_ES_R01', UnitFlagAtlas, UnitFlagIconOffset, 'MODERN_SPAIN_UNIT_ATLAS', 25
FROM Units WHERE Type = 'UNIT_CARRIER';

INSERT INTO Unit_AITypes (UnitType, UnitAIType)
SELECT 'UNIT_ES_DEDALO', UnitAIType FROM Unit_AITypes WHERE UnitType = 'UNIT_CARRIER';
INSERT INTO Unit_Flavors (UnitType, FlavorType, Flavor)
SELECT 'UNIT_ES_DEDALO', FlavorType, Flavor FROM Unit_Flavors WHERE UnitType = 'UNIT_CARRIER';
INSERT INTO Unit_FreePromotions (UnitType, PromotionType)
SELECT 'UNIT_ES_DEDALO', PromotionType FROM Unit_FreePromotions WHERE UnitType = 'UNIT_CARRIER';
INSERT INTO Unit_ResourceQuantityRequirements (UnitType, ResourceType, Cost)
SELECT 'UNIT_ES_DEDALO', ResourceType, Cost FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_CARRIER';
INSERT INTO Unit_ClassUpgrades (UnitType, UnitClassType)
SELECT 'UNIT_ES_DEDALO', UnitClassType FROM Unit_ClassUpgrades WHERE UnitType = 'UNIT_CARRIER';
INSERT INTO UnitGameplay2DScripts (UnitType, SelectionSound, FirstSelectionSound)
SELECT 'UNIT_ES_DEDALO', SelectionSound, FirstSelectionSound FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_CARRIER';

INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType)
VALUES ('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_CARRIER', 'UNIT_ES_DEDALO');
