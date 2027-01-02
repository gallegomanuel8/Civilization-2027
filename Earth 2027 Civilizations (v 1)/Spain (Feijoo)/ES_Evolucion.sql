-- Evolucion de las unidades de España, tal como la pidio el dueño del mod el 1 y el 2 de enero de 2027.
-- La mejora es de cada unidad y no del pais: donde España usa una unidad generica se copia la del propio juego al cargar, con sus mismas
-- caracteristicas, y solo cambia a que se mejora; el FT-17 (con 5 puntos menos de fuerza), el Princesa Leonor, la BRIPAC
-- mecanizada (UNIT_ES_BRIPAC_BLINDADA) y el FCAS tienen ademas nombre, textos, icono y modelo propios. Los demas paises siguen igual.
-- Este archivo se carga el ultimo: la M60 y otras fichas llegan con Earth 2022 import/E22_Units.xml.

-- FT-17: sustituye al tanque en España y se mejora a la M60. Es algo peor: 5 puntos menos de fuerza (70 -> 65). Lo demas es igual, salvo nombre, textos, icono y modelo
INSERT INTO Units (Type, Class, PrereqTech, ObsoleteTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, BaseSightRange, Immobile, CombatClass, Domain,
    Special, SpecialCargo, DomainCargo, DefaultUnitAI, Description, Civilopedia, Strategy, Help, MilitarySupport, MilitaryProduction, Pillage, AdvancedStartCost,
    MinAreaSize, AirInterceptRange, AirUnitCap, CombatLimit, RangedCombatLimit, XPValueAttack, XPValueDefense, Conscription, Mechanized, MoveRate,
    IgnoreBuildingDefense, GoodyHutUpgradeUnitClass, UnitArtInfo, UnitFlagAtlas, UnitFlagIconOffset, IconAtlas, PortraitIndex)
SELECT 'UNIT_ES_FT17', Class, PrereqTech, ObsoleteTech, Combat - 5, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, BaseSightRange, Immobile, CombatClass, Domain,
    Special, SpecialCargo, DomainCargo, DefaultUnitAI, 'TXT_KEY_UNIT_ES_FT17', 'TXT_KEY_CIVILOPEDIA_UNITS_ES_FT17_TEXT', Strategy, 'TXT_KEY_UNIT_HELP_ES_FT17', MilitarySupport, MilitaryProduction, Pillage, AdvancedStartCost,
    MinAreaSize, AirInterceptRange, AirUnitCap, CombatLimit, RangedCombatLimit, XPValueAttack, XPValueDefense, Conscription, Mechanized, MoveRate,
    IgnoreBuildingDefense, GoodyHutUpgradeUnitClass, 'ART_DEF_UNIT_ES_FT17', UnitFlagAtlas, UnitFlagIconOffset, 'MODERN_SPAIN_UNIT_ATLAS', 26
FROM Units WHERE Type = 'UNIT_TANK';
INSERT INTO Unit_AITypes (UnitType, UnitAIType)
SELECT 'UNIT_ES_FT17', UnitAIType FROM Unit_AITypes WHERE UnitType = 'UNIT_TANK';
INSERT INTO Unit_Flavors (UnitType, FlavorType, Flavor)
SELECT 'UNIT_ES_FT17', FlavorType, Flavor FROM Unit_Flavors WHERE UnitType = 'UNIT_TANK';
INSERT INTO Unit_FreePromotions (UnitType, PromotionType)
SELECT 'UNIT_ES_FT17', PromotionType FROM Unit_FreePromotions WHERE UnitType = 'UNIT_TANK';
INSERT INTO Unit_ResourceQuantityRequirements (UnitType, ResourceType, Cost)
SELECT 'UNIT_ES_FT17', ResourceType, Cost FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_TANK';
INSERT INTO UnitGameplay2DScripts (UnitType, SelectionSound, FirstSelectionSound)
SELECT 'UNIT_ES_FT17', SelectionSound, FirstSelectionSound FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_TANK';
INSERT INTO Unit_ClassUpgrades (UnitType, UnitClassType) VALUES ('UNIT_ES_FT17', 'UNITCLASS_MBT');
INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType)
VALUES ('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_TANK', 'UNIT_ES_FT17');

-- Cadena de carros: FT-17 -> M60 -> Leopardo 2E -> Leopardo 2EM2+
DELETE FROM Unit_ClassUpgrades WHERE UnitType = 'UNIT_E22_MODERN_SPAIN_MBT';
INSERT INTO Unit_ClassUpgrades (UnitType, UnitClassType) VALUES ('UNIT_E22_MODERN_SPAIN_MBT', 'UNITCLASS_MODERN_ARMOR');

-- Caza: se mejora al EF-18. Es el generico, sin mas cambios
INSERT INTO Units (Type, Class, PrereqTech, ObsoleteTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, BaseSightRange, Immobile, CombatClass, Domain,
    Special, SpecialCargo, DomainCargo, DefaultUnitAI, Description, Civilopedia, Strategy, Help, MilitarySupport, MilitaryProduction, Pillage, AdvancedStartCost,
    MinAreaSize, AirInterceptRange, AirUnitCap, CombatLimit, RangedCombatLimit, XPValueAttack, XPValueDefense, Conscription, Mechanized, MoveRate,
    IgnoreBuildingDefense, GoodyHutUpgradeUnitClass, UnitArtInfo, UnitFlagAtlas, UnitFlagIconOffset, IconAtlas, PortraitIndex)
SELECT 'UNIT_ES_CAZA', Class, PrereqTech, ObsoleteTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, BaseSightRange, Immobile, CombatClass, Domain,
    Special, SpecialCargo, DomainCargo, DefaultUnitAI, Description, Civilopedia, Strategy, Help, MilitarySupport, MilitaryProduction, Pillage, AdvancedStartCost,
    MinAreaSize, AirInterceptRange, AirUnitCap, CombatLimit, RangedCombatLimit, XPValueAttack, XPValueDefense, Conscription, Mechanized, MoveRate,
    IgnoreBuildingDefense, GoodyHutUpgradeUnitClass, UnitArtInfo, UnitFlagAtlas, UnitFlagIconOffset, IconAtlas, PortraitIndex
FROM Units WHERE Type = 'UNIT_FIGHTER';
INSERT INTO Unit_AITypes (UnitType, UnitAIType)
SELECT 'UNIT_ES_CAZA', UnitAIType FROM Unit_AITypes WHERE UnitType = 'UNIT_FIGHTER';
INSERT INTO Unit_Flavors (UnitType, FlavorType, Flavor)
SELECT 'UNIT_ES_CAZA', FlavorType, Flavor FROM Unit_Flavors WHERE UnitType = 'UNIT_FIGHTER';
INSERT INTO Unit_FreePromotions (UnitType, PromotionType)
SELECT 'UNIT_ES_CAZA', PromotionType FROM Unit_FreePromotions WHERE UnitType = 'UNIT_FIGHTER';
INSERT INTO Unit_ResourceQuantityRequirements (UnitType, ResourceType, Cost)
SELECT 'UNIT_ES_CAZA', ResourceType, Cost FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_FIGHTER';
INSERT INTO UnitGameplay2DScripts (UnitType, SelectionSound, FirstSelectionSound)
SELECT 'UNIT_ES_CAZA', SelectionSound, FirstSelectionSound FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_FIGHTER';
INSERT INTO Unit_ClassUpgrades (UnitType, UnitClassType) VALUES ('UNIT_ES_CAZA', 'UNITCLASS_EXTRA_JET_FIGHTER');
INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType)
VALUES ('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_FIGHTER', 'UNIT_ES_CAZA');

-- Cadena de cazas de tierra: caza -> EF-18 -> Eurofighter -> FCAS. Cadena embarcada: Harrier -> F-35B
INSERT INTO Unit_ClassUpgrades (UnitType, UnitClassType) VALUES
('UNIT_ES_EF18', 'UNITCLASS_JET_FIGHTER'),
('UNIT_ES_EUROFIGHTER', 'UNITCLASS_ADVANCED_JET_FIGHTER'),
('UNIT_ES_HARRIER', 'UNITCLASS_STEALTH_FIGHTER');

-- Obus: se mejora al M109A5E y se puede construir hasta que llega este. Es el generico, con el nombre tambien en español
INSERT INTO Units (Type, Class, PrereqTech, ObsoleteTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, BaseSightRange, Immobile, CombatClass, Domain,
    Special, SpecialCargo, DomainCargo, DefaultUnitAI, Description, Civilopedia, Strategy, Help, MilitarySupport, MilitaryProduction, Pillage, AdvancedStartCost,
    MinAreaSize, AirInterceptRange, AirUnitCap, CombatLimit, RangedCombatLimit, XPValueAttack, XPValueDefense, Conscription, Mechanized, MoveRate,
    IgnoreBuildingDefense, GoodyHutUpgradeUnitClass, UnitArtInfo, UnitFlagAtlas, UnitFlagIconOffset, IconAtlas, PortraitIndex)
SELECT 'UNIT_ES_OBUS', Class, PrereqTech, 'TECH_ROCKETRY', Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, BaseSightRange, Immobile, CombatClass, Domain,
    Special, SpecialCargo, DomainCargo, DefaultUnitAI, 'TXT_KEY_UNIT_ES_OBUS', Civilopedia, Strategy, Help, MilitarySupport, MilitaryProduction, Pillage, AdvancedStartCost,
    MinAreaSize, AirInterceptRange, AirUnitCap, CombatLimit, RangedCombatLimit, XPValueAttack, XPValueDefense, Conscription, Mechanized, MoveRate,
    IgnoreBuildingDefense, GoodyHutUpgradeUnitClass, UnitArtInfo, UnitFlagAtlas, UnitFlagIconOffset, IconAtlas, PortraitIndex
FROM Units WHERE Type = 'UNIT_HOWITZER';
INSERT INTO Unit_AITypes (UnitType, UnitAIType)
SELECT 'UNIT_ES_OBUS', UnitAIType FROM Unit_AITypes WHERE UnitType = 'UNIT_HOWITZER';
INSERT INTO Unit_Flavors (UnitType, FlavorType, Flavor)
SELECT 'UNIT_ES_OBUS', FlavorType, Flavor FROM Unit_Flavors WHERE UnitType = 'UNIT_HOWITZER';
INSERT INTO Unit_FreePromotions (UnitType, PromotionType)
SELECT 'UNIT_ES_OBUS', PromotionType FROM Unit_FreePromotions WHERE UnitType = 'UNIT_HOWITZER';
INSERT INTO Unit_ResourceQuantityRequirements (UnitType, ResourceType, Cost)
SELECT 'UNIT_ES_OBUS', ResourceType, Cost FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_HOWITZER';
INSERT INTO UnitGameplay2DScripts (UnitType, SelectionSound, FirstSelectionSound)
SELECT 'UNIT_ES_OBUS', SelectionSound, FirstSelectionSound FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_HOWITZER';
INSERT INTO Unit_ClassUpgrades (UnitType, UnitClassType) VALUES ('UNIT_ES_OBUS', 'UNITCLASS_BAZOOKA');
INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType)
VALUES ('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_HOWITZER', 'UNIT_ES_OBUS');

-- Ametralladora: se mejora al Centauro, que tambien dispara a una casilla (el Dragon es de cuerpo a cuerpo), y se puede construir hasta que llega este
INSERT INTO Units (Type, Class, PrereqTech, ObsoleteTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, BaseSightRange, Immobile, CombatClass, Domain,
    Special, SpecialCargo, DomainCargo, DefaultUnitAI, Description, Civilopedia, Strategy, Help, MilitarySupport, MilitaryProduction, Pillage, AdvancedStartCost,
    MinAreaSize, AirInterceptRange, AirUnitCap, CombatLimit, RangedCombatLimit, XPValueAttack, XPValueDefense, Conscription, Mechanized, MoveRate,
    IgnoreBuildingDefense, GoodyHutUpgradeUnitClass, UnitArtInfo, UnitFlagAtlas, UnitFlagIconOffset, IconAtlas, PortraitIndex)
SELECT 'UNIT_ES_AMETRALLADORA', Class, PrereqTech, 'TECH_MOBILE_TACTICS', Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, BaseSightRange, Immobile, CombatClass, Domain,
    Special, SpecialCargo, DomainCargo, DefaultUnitAI, Description, Civilopedia, Strategy, Help, MilitarySupport, MilitaryProduction, Pillage, AdvancedStartCost,
    MinAreaSize, AirInterceptRange, AirUnitCap, CombatLimit, RangedCombatLimit, XPValueAttack, XPValueDefense, Conscription, Mechanized, MoveRate,
    IgnoreBuildingDefense, GoodyHutUpgradeUnitClass, UnitArtInfo, UnitFlagAtlas, UnitFlagIconOffset, IconAtlas, PortraitIndex
FROM Units WHERE Type = 'UNIT_MACHINE_GUN';
INSERT INTO Unit_AITypes (UnitType, UnitAIType)
SELECT 'UNIT_ES_AMETRALLADORA', UnitAIType FROM Unit_AITypes WHERE UnitType = 'UNIT_MACHINE_GUN';
INSERT INTO Unit_Flavors (UnitType, FlavorType, Flavor)
SELECT 'UNIT_ES_AMETRALLADORA', FlavorType, Flavor FROM Unit_Flavors WHERE UnitType = 'UNIT_MACHINE_GUN';
INSERT INTO Unit_FreePromotions (UnitType, PromotionType)
SELECT 'UNIT_ES_AMETRALLADORA', PromotionType FROM Unit_FreePromotions WHERE UnitType = 'UNIT_MACHINE_GUN';
INSERT INTO Unit_ResourceQuantityRequirements (UnitType, ResourceType, Cost)
SELECT 'UNIT_ES_AMETRALLADORA', ResourceType, Cost FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_MACHINE_GUN';
INSERT INTO UnitGameplay2DScripts (UnitType, SelectionSound, FirstSelectionSound)
SELECT 'UNIT_ES_AMETRALLADORA', SelectionSound, FirstSelectionSound FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_MACHINE_GUN';
INSERT INTO Unit_ClassUpgrades (UnitType, UnitClassType) VALUES ('UNIT_ES_AMETRALLADORA', 'UNITCLASS_ARV');
INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType)
VALUES ('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_MACHINE_GUN', 'UNIT_ES_AMETRALLADORA');

-- BRIPAC mecanizada: sustituye al blindado aerotransportado y no gasta recursos. Tres Pizarro y diez paracaidistas en la misma unidad; icono en el hueco 32
INSERT INTO Units (Type, Class, PrereqTech, ObsoleteTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, BaseSightRange, Immobile, CombatClass, Domain,
    Special, SpecialCargo, DomainCargo, DefaultUnitAI, Description, Civilopedia, Strategy, Help, MilitarySupport, MilitaryProduction, Pillage, AdvancedStartCost,
    MinAreaSize, AirInterceptRange, AirUnitCap, CombatLimit, RangedCombatLimit, XPValueAttack, XPValueDefense, Conscription, Mechanized, MoveRate,
    IgnoreBuildingDefense, GoodyHutUpgradeUnitClass, UnitArtInfo, UnitFlagAtlas, UnitFlagIconOffset, IconAtlas, PortraitIndex)
SELECT 'UNIT_ES_BRIPAC_BLINDADA', Class, PrereqTech, ObsoleteTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, BaseSightRange, Immobile, CombatClass, Domain,
    Special, SpecialCargo, DomainCargo, DefaultUnitAI, 'TXT_KEY_UNIT_ES_BRIPAC_BLINDADA', 'TXT_KEY_CIVILOPEDIA_UNITS_ES_BRIPAC_BLINDADA_TEXT', 'TXT_KEY_UNIT_ES_BRIPAC_BLINDADA_STRATEGY', 'TXT_KEY_UNIT_HELP_ES_BRIPAC_BLINDADA', MilitarySupport, MilitaryProduction, Pillage, AdvancedStartCost,
    MinAreaSize, AirInterceptRange, AirUnitCap, CombatLimit, RangedCombatLimit, XPValueAttack, XPValueDefense, Conscription, Mechanized, MoveRate,
    IgnoreBuildingDefense, GoodyHutUpgradeUnitClass, 'ART_DEF_UNIT_ES_BRIPAC_MEC', UnitFlagAtlas, UnitFlagIconOffset, 'MODERN_SPAIN_UNIT_ATLAS', 32
FROM Units WHERE Type = 'UNIT_AIRBORNE_IFV';
INSERT INTO Unit_AITypes (UnitType, UnitAIType)
SELECT 'UNIT_ES_BRIPAC_BLINDADA', UnitAIType FROM Unit_AITypes WHERE UnitType = 'UNIT_AIRBORNE_IFV';
INSERT INTO Unit_Flavors (UnitType, FlavorType, Flavor)
SELECT 'UNIT_ES_BRIPAC_BLINDADA', FlavorType, Flavor FROM Unit_Flavors WHERE UnitType = 'UNIT_AIRBORNE_IFV';
INSERT INTO Unit_FreePromotions (UnitType, PromotionType)
SELECT 'UNIT_ES_BRIPAC_BLINDADA', PromotionType FROM Unit_FreePromotions WHERE UnitType = 'UNIT_AIRBORNE_IFV';
INSERT INTO UnitGameplay2DScripts (UnitType, SelectionSound, FirstSelectionSound)
SELECT 'UNIT_ES_BRIPAC_BLINDADA', SelectionSound, FirstSelectionSound FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_AIRBORNE_IFV';
INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType)
VALUES ('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_AIRBORNE_IFV', 'UNIT_ES_BRIPAC_BLINDADA');

-- La F-110 llega ahora con Nanotecnologia (Units.xml): la F-75 se puede construir hasta entonces
UPDATE Units SET ObsoleteTech = 'TECH_NANOTECHNOLOGY' WHERE Type = 'UNIT_ES_F75';

-- Princesa Leonor (R-21), portaaviones español imaginado: sustituye al superportaaviones, y lleva 6 aeronaves en lugar de 4. Embarca los aviones
-- de España (F-35B, Harrier, NH90 y ScanEagle), como el Juan Carlos I; el generico solo admite cazas normales. Conserva el uranio del generico y pide aluminio en lugar de hierro
INSERT INTO Units (Type, Class, PrereqTech, ObsoleteTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, BaseSightRange, Immobile, CombatClass, Domain,
    Special, SpecialCargo, DomainCargo, DefaultUnitAI, Description, Civilopedia, Strategy, Help, MilitarySupport, MilitaryProduction, Pillage, AdvancedStartCost,
    MinAreaSize, AirInterceptRange, AirUnitCap, CombatLimit, RangedCombatLimit, XPValueAttack, XPValueDefense, Conscription, Mechanized, MoveRate,
    IgnoreBuildingDefense, GoodyHutUpgradeUnitClass, UnitArtInfo, UnitFlagAtlas, UnitFlagIconOffset, IconAtlas, PortraitIndex)
SELECT 'UNIT_ES_PRINCESA_LEONOR', Class, PrereqTech, ObsoleteTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, BaseSightRange, Immobile, CombatClass, Domain,
    Special, 'SPECIALUNIT_UTILITYHELICOPTER', DomainCargo, DefaultUnitAI, 'TXT_KEY_UNIT_ES_PRINCESA_LEONOR', 'TXT_KEY_CIVILOPEDIA_UNITS_ES_PRINCESA_LEONOR_TEXT', 'TXT_KEY_UNIT_ES_PRINCESA_LEONOR_STRATEGY', 'TXT_KEY_UNIT_HELP_ES_PRINCESA_LEONOR', MilitarySupport, MilitaryProduction, Pillage, AdvancedStartCost,
    MinAreaSize, AirInterceptRange, AirUnitCap, CombatLimit, RangedCombatLimit, XPValueAttack, XPValueDefense, Conscription, Mechanized, MoveRate,
    IgnoreBuildingDefense, GoodyHutUpgradeUnitClass, 'ART_DEF_UNIT_ES_R21', UnitFlagAtlas, UnitFlagIconOffset, 'MODERN_SPAIN_UNIT_ATLAS', 27
FROM Units WHERE Type = 'UNIT_SUPERCARRIER';
INSERT INTO Unit_AITypes (UnitType, UnitAIType)
SELECT 'UNIT_ES_PRINCESA_LEONOR', UnitAIType FROM Unit_AITypes WHERE UnitType = 'UNIT_SUPERCARRIER';
INSERT INTO Unit_Flavors (UnitType, FlavorType, Flavor)
SELECT 'UNIT_ES_PRINCESA_LEONOR', FlavorType, Flavor FROM Unit_Flavors WHERE UnitType = 'UNIT_SUPERCARRIER';
INSERT INTO Unit_FreePromotions (UnitType, PromotionType)
SELECT 'UNIT_ES_PRINCESA_LEONOR', PromotionType FROM Unit_FreePromotions WHERE UnitType = 'UNIT_SUPERCARRIER';
INSERT INTO Unit_ResourceQuantityRequirements (UnitType, ResourceType, Cost)
SELECT 'UNIT_ES_PRINCESA_LEONOR', ResourceType, Cost FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_SUPERCARRIER';
INSERT INTO UnitGameplay2DScripts (UnitType, SelectionSound, FirstSelectionSound)
SELECT 'UNIT_ES_PRINCESA_LEONOR', SelectionSound, FirstSelectionSound FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_SUPERCARRIER';
INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType)
VALUES ('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_SUPERCARRIER', 'UNIT_ES_PRINCESA_LEONOR');

UPDATE Unit_ResourceQuantityRequirements SET ResourceType = 'RESOURCE_ALUMINUM' WHERE UnitType = 'UNIT_ES_PRINCESA_LEONOR' AND ResourceType = 'RESOURCE_IRON';

-- Cadena de portaaviones: Dedalo -> Principe de Asturias -> Juan Carlos I -> Princesa Leonor
INSERT INTO Unit_ClassUpgrades (UnitType, UnitClassType) VALUES ('UNIT_ES_JUAN_CARLOS_I', 'UNITCLASS_SUPERCARRIER');

-- Capacidad de los portaaviones de España. Las promociones de carga del juego no se pierden al mejorar y se suman: un Dedalo (3) mejorado hasta el
-- final llevaria 3 + 2 + 4 aeronaves. Estas si se pierden, asi que cada barco lleva siempre las suyas: 3, 2, 4 y 6.
INSERT INTO UnitPromotions (Type, Description, Help, Sound, CannotBeChosen, LostWithUpgrade, CargoChange, PortraitIndex, IconAtlas, PediaType, PediaEntry)
SELECT 'PROMOTION_ES_AERONAVES_2', 'TXT_KEY_PROMOTION_ES_AERONAVES_2', 'TXT_KEY_PROMOTION_ES_AERONAVES_2', Sound, 1, 1, 2, PortraitIndex, IconAtlas, PediaType, 'TXT_KEY_PROMOTION_ES_AERONAVES_2'
FROM UnitPromotions WHERE Type = 'PROMOTION_CARGO_IV';
INSERT INTO UnitPromotions (Type, Description, Help, Sound, CannotBeChosen, LostWithUpgrade, CargoChange, PortraitIndex, IconAtlas, PediaType, PediaEntry)
SELECT 'PROMOTION_ES_AERONAVES_3', 'TXT_KEY_PROMOTION_ES_AERONAVES_3', 'TXT_KEY_PROMOTION_ES_AERONAVES_3', Sound, 1, 1, 3, PortraitIndex, IconAtlas, PediaType, 'TXT_KEY_PROMOTION_ES_AERONAVES_3'
FROM UnitPromotions WHERE Type = 'PROMOTION_CARGO_IV';
INSERT INTO UnitPromotions (Type, Description, Help, Sound, CannotBeChosen, LostWithUpgrade, CargoChange, PortraitIndex, IconAtlas, PediaType, PediaEntry)
SELECT 'PROMOTION_ES_AERONAVES_4', 'TXT_KEY_PROMOTION_ES_AERONAVES_4', 'TXT_KEY_PROMOTION_ES_AERONAVES_4', Sound, 1, 1, 4, PortraitIndex, IconAtlas, PediaType, 'TXT_KEY_PROMOTION_ES_AERONAVES_4'
FROM UnitPromotions WHERE Type = 'PROMOTION_CARGO_IV';
INSERT INTO UnitPromotions (Type, Description, Help, Sound, CannotBeChosen, LostWithUpgrade, CargoChange, PortraitIndex, IconAtlas, PediaType, PediaEntry)
SELECT 'PROMOTION_ES_AERONAVES_6', 'TXT_KEY_PROMOTION_ES_AERONAVES_6', 'TXT_KEY_PROMOTION_ES_AERONAVES_6', Sound, 1, 1, 6, PortraitIndex, IconAtlas, PediaType, 'TXT_KEY_PROMOTION_ES_AERONAVES_6'
FROM UnitPromotions WHERE Type = 'PROMOTION_CARGO_IV';
UPDATE Unit_FreePromotions SET PromotionType = 'PROMOTION_ES_AERONAVES_3' WHERE UnitType = 'UNIT_ES_DEDALO' AND PromotionType LIKE 'PROMOTION_CARGO_%';
UPDATE Unit_FreePromotions SET PromotionType = 'PROMOTION_ES_AERONAVES_2' WHERE UnitType = 'UNIT_ES_PRINCIPE_ASTURIAS' AND PromotionType LIKE 'PROMOTION_CARGO_%';
UPDATE Unit_FreePromotions SET PromotionType = 'PROMOTION_ES_AERONAVES_4' WHERE UnitType = 'UNIT_ES_JUAN_CARLOS_I' AND PromotionType LIKE 'PROMOTION_CARGO_%';
UPDATE Unit_FreePromotions SET PromotionType = 'PROMOTION_ES_AERONAVES_6' WHERE UnitType = 'UNIT_ES_PRINCESA_LEONOR' AND PromotionType LIKE 'PROMOTION_CARGO_%';

-- Ascensos propios de los aviones de España. Sin bombarderos, el ataque a tierra lo hacen el Harrier, el F-35B y el FCAS. Se suman a los que ya tenian.
INSERT INTO UnitPromotions (Type, Description, Help, Sound, CannotBeChosen, InterceptionCombatModifier, AirSweepCombatModifier, NumInterceptionChange, PortraitIndex, IconAtlas, PediaType, PediaEntry)
SELECT 'PROMOTION_ES_POLICIA_AEREA', 'TXT_KEY_PROMOTION_ES_POLICIA_AEREA', 'TXT_KEY_PROMOTION_ES_POLICIA_AEREA_HELP', Sound, 1, 33, 33, 1, PortraitIndex, IconAtlas, PediaType, 'TXT_KEY_PROMOTION_ES_POLICIA_AEREA'
FROM UnitPromotions WHERE Type = 'PROMOTION_INTERCEPTION_1';
INSERT INTO UnitPromotions (Type, Description, Help, Sound, CannotBeChosen, LostWithUpgrade, CityAttack, PortraitIndex, IconAtlas, PediaType, PediaEntry)
SELECT 'PROMOTION_ES_APOYO_CERCANO', 'TXT_KEY_PROMOTION_ES_APOYO_CERCANO', 'TXT_KEY_PROMOTION_ES_APOYO_CERCANO_HELP', Sound, 1, 1, 15, PortraitIndex, IconAtlas, PediaType, 'TXT_KEY_PROMOTION_ES_APOYO_CERCANO'
FROM UnitPromotions WHERE Type = 'PROMOTION_AIR_AMBUSH_1';
INSERT INTO UnitPromotions (Type, Description, Help, Sound, CannotBeChosen, CityAttack, PortraitIndex, IconAtlas, PediaType, PediaEntry)
SELECT 'PROMOTION_ES_ATAQUE_PRECISION', 'TXT_KEY_PROMOTION_ES_ATAQUE_PRECISION', 'TXT_KEY_PROMOTION_ES_ATAQUE_PRECISION_HELP', Sound, 1, 33, PortraitIndex, IconAtlas, PediaType, 'TXT_KEY_PROMOTION_ES_ATAQUE_PRECISION'
FROM UnitPromotions WHERE Type = 'PROMOTION_AIR_SIEGE_1';
INSERT INTO UnitPromotions (Type, Description, Help, Sound, CannotBeChosen, CityAttack, PortraitIndex, IconAtlas, PediaType, PediaEntry)
SELECT 'PROMOTION_ES_MULTIMISION', 'TXT_KEY_PROMOTION_ES_MULTIMISION', 'TXT_KEY_PROMOTION_ES_MULTIMISION_HELP', Sound, 1, 15, PortraitIndex, IconAtlas, PediaType, 'TXT_KEY_PROMOTION_ES_MULTIMISION'
FROM UnitPromotions WHERE Type = 'PROMOTION_BOMBARDMENT_1';
INSERT INTO UnitPromotions (Type, Description, Help, Sound, CannotBeChosen, LostWithUpgrade, PortraitIndex, IconAtlas, PediaType, PediaEntry)
SELECT 'PROMOTION_ES_ANTISUBMARINA', 'TXT_KEY_PROMOTION_ES_ANTISUBMARINA', 'TXT_KEY_PROMOTION_ES_ANTISUBMARINA_HELP', Sound, 1, 0, PortraitIndex, IconAtlas, PediaType, 'TXT_KEY_PROMOTION_ES_ANTISUBMARINA'
FROM UnitPromotions WHERE Type = 'PROMOTION_AIR_TARGETING_1';
INSERT INTO UnitPromotions_Domains (PromotionType, DomainType, Modifier) VALUES
('PROMOTION_ES_POLICIA_AEREA', 'DOMAIN_AIR', 25),
('PROMOTION_ES_ATAQUE_PRECISION', 'DOMAIN_LAND', 25),
('PROMOTION_ES_MULTIMISION', 'DOMAIN_LAND', 15);
INSERT INTO UnitPromotions_UnitCombatMods (PromotionType, UnitCombatType, Modifier) VALUES
('PROMOTION_ES_POLICIA_AEREA', 'UNITCOMBAT_HELICOPTER', 25),
('PROMOTION_ES_APOYO_CERCANO', 'UNITCOMBAT_ARMOR', 33),
('PROMOTION_ES_ATAQUE_PRECISION', 'UNITCOMBAT_ARMOR', 25),
('PROMOTION_ES_ANTISUBMARINA', 'UNITCOMBAT_SUBMARINE', 100);
INSERT INTO Unit_FreePromotions (UnitType, PromotionType) VALUES
('UNIT_ES_EUROFIGHTER', 'PROMOTION_ES_POLICIA_AEREA'),
('UNIT_ES_HARRIER', 'PROMOTION_ES_APOYO_CERCANO'),
('UNIT_ES_F35B', 'PROMOTION_ES_ATAQUE_PRECISION'),
('UNIT_ES_NH90', 'PROMOTION_ES_ANTISUBMARINA'),
('UNIT_ES_NH90', 'PROMOTION_SEE_INVISIBLE_SUBMARINE');
-- El F-35B hace tambien de bombardero cuando a España la lleva la maquina
INSERT INTO Unit_AITypes (UnitType, UnitAIType) VALUES ('UNIT_ES_F35B', 'UNITAI_ATTACK_AIR');

-- FCAS: ocupa el hueco del caza avanzado, en Nanotecnologia, y es la mejora del Eurofighter: sus mismos ascensos, mas fuerza (95 frente a 88) y alcance
-- (12 frente a 10) y algo mejor contra tierra y ciudades. Modelo propio (tools/ships/fcas.py) e icono en el hueco 31
INSERT INTO Units (Type, Class, PrereqTech, ObsoleteTech, Combat, RangedCombat, Range, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, BaseSightRange, Immobile, CombatClass, Domain,
    Special, SpecialCargo, DomainCargo, DefaultUnitAI, Description, Civilopedia, Strategy, Help, MilitarySupport, MilitaryProduction, Pillage, AdvancedStartCost,
    MinAreaSize, AirInterceptRange, AirUnitCap, CombatLimit, RangedCombatLimit, XPValueAttack, XPValueDefense, Conscription, Mechanized, MoveRate,
    IgnoreBuildingDefense, GoodyHutUpgradeUnitClass, UnitArtInfo, UnitFlagAtlas, UnitFlagIconOffset, IconAtlas, PortraitIndex)
SELECT 'UNIT_ES_FCAS', Class, 'TECH_NANOTECHNOLOGY', ObsoleteTech, Combat, 95, 12, 550, FaithCost, RequiresFaithPurchaseEnabled, Moves, BaseSightRange, Immobile, CombatClass, Domain,
    Special, SpecialCargo, DomainCargo, DefaultUnitAI, 'TXT_KEY_UNIT_ES_FCAS', 'TXT_KEY_CIVILOPEDIA_UNITS_ES_FCAS_TEXT', 'TXT_KEY_UNIT_ES_FCAS_STRATEGY', 'TXT_KEY_UNIT_HELP_ES_FCAS', MilitarySupport, MilitaryProduction, Pillage, AdvancedStartCost,
    MinAreaSize, 12, AirUnitCap, CombatLimit, RangedCombatLimit, XPValueAttack, XPValueDefense, Conscription, Mechanized, MoveRate,
    IgnoreBuildingDefense, GoodyHutUpgradeUnitClass, 'ART_DEF_UNIT_ES_FCAS', UnitFlagAtlas, UnitFlagIconOffset, 'MODERN_SPAIN_UNIT_ATLAS', 31
FROM Units WHERE Type = 'UNIT_ADVANCED_JET_FIGHTER';
INSERT INTO Unit_AITypes (UnitType, UnitAIType)
SELECT 'UNIT_ES_FCAS', UnitAIType FROM Unit_AITypes WHERE UnitType = 'UNIT_ADVANCED_JET_FIGHTER';
INSERT INTO Unit_Flavors (UnitType, FlavorType, Flavor)
SELECT 'UNIT_ES_FCAS', FlavorType, Flavor FROM Unit_Flavors WHERE UnitType = 'UNIT_ADVANCED_JET_FIGHTER';
INSERT INTO Unit_FreePromotions (UnitType, PromotionType)
SELECT 'UNIT_ES_FCAS', PromotionType FROM Unit_FreePromotions WHERE UnitType = 'UNIT_ES_EUROFIGHTER';
INSERT INTO Unit_ResourceQuantityRequirements (UnitType, ResourceType, Cost)
SELECT 'UNIT_ES_FCAS', ResourceType, Cost FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_ADVANCED_JET_FIGHTER';
INSERT INTO UnitGameplay2DScripts (UnitType, SelectionSound, FirstSelectionSound)
SELECT 'UNIT_ES_FCAS', SelectionSound, FirstSelectionSound FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_ADVANCED_JET_FIGHTER';
INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType)
VALUES ('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_ADVANCED_JET_FIGHTER', 'UNIT_ES_FCAS');
INSERT INTO Unit_FreePromotions (UnitType, PromotionType) VALUES ('UNIT_ES_FCAS', 'PROMOTION_ES_MULTIMISION');
INSERT INTO Unit_AITypes (UnitType, UnitAIType) VALUES ('UNIT_ES_FCAS', 'UNITAI_ATTACK_AIR');

-- Lo que España no tiene: bombardero, tactical jet bomber, jet bomber (B-52), bombardero furtivo, contratistas (PMC), misil hipersonico y submarino con misiles balisticos.
-- Con la unidad vacia, el juego no se la ofrece a ese pais; el mod ya lo hace asi con otros.
INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType) VALUES
('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_BOMBER', NULL),
('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_TACTICAL_JET_BOMBER', NULL),
('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_B52', NULL),
('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_STEALTH_BOMBER', NULL),
('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_PMC', NULL),
('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_HYPERSONIC_MISSILE', NULL),
('CIVILIZATION_MODERN_SPAIN', 'UNITCLASS_BALLISTIC_MISSILE_SUBMARINE', NULL);
