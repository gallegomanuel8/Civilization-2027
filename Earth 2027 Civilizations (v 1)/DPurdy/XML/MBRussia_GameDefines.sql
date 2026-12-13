--------------------------------------------------------------------------------------------------------------------------
-- Units
--------------------------------------------------------------------------------------------------------------------------
	
INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_RUSSIA_KA52',	'TECH_MOBILE_TACTICS',  Special, Class, '80',   '75', 'UNITCOMBAT_ARCHER', '2250', '1000',  RequiresFaithPurchaseEnabled, Moves, '1',   Domain, 'UNITAI_RANGED',	HurryCostModifier, WorkRate, Domain, 'UNITAI_COUNTER', 'TXT_KEY_UNIT_RUSSIA_KA52', 'TXT_KEY_UNIT_RUSSIA_KA52_STRATEGY',	'TXT_KEY_UNIT_HELP_RUSSIA_KA52',	'TXT_KEY_UNIT_RUSSIA_KA52_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_RUSSIA_KA52',      UnitFlagAtlas,	                UnitFlagIconOffset,		'UNIT_ICON_ATLAS_MODERN',	            0, 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_HELICOPTER_GUNSHIP';

INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_RUSSIA_T14',	'TECH_ADVANCED_BALLISTICS',  Special, Class, '110',   RangedCombat, CombatClass, '2500', '1000',  RequiresFaithPurchaseEnabled, Moves, Range,   Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_RUSSIA_T14', 'TXT_KEY_UNIT_RUSSIA_T14_STRATEGY',	'TXT_KEY_UNIT_HELP_RUSSIA_T14',	'TXT_KEY_UNIT_RUSSIA_T14_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_RUSSIA_T14',      UnitFlagAtlas,	                UnitFlagIconOffset,		'UNIT_ICON_ATLAS_MODERN',	            2, 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_MODERN_ARMOR';

INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_RUSSIA_T15',	 PrereqTech,            Special, Class, '85',   RangedCombat, CombatClass, '1800', '1000',  RequiresFaithPurchaseEnabled, Moves, Range,   Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_RUSSIA_T15', 'TXT_KEY_UNIT_RUSSIA_T15_STRATEGY',	'TXT_KEY_UNIT_HELP_RUSSIA_T15',	'TXT_KEY_UNIT_RUSSIA_T15_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_RUSSIA_T15',      UnitFlagAtlas,	                UnitFlagIconOffset,		'UNIT_ICON_ATLAS_MODERN',	            5, 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_MECHANIZED_INFANTRY';

INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, AirInterceptRange, NoSupply, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_RUSSIA_SUKHOI',	 PrereqTech,            Special, Class, Combat,   RangedCombat, CombatClass, '2100', '1000',  RequiresFaithPurchaseEnabled, Moves, '11', '11', '1', Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_RUSSIA_SUKHOI', 'TXT_KEY_UNIT_RUSSIA_SUKHOI_STRATEGY',	'TXT_KEY_UNIT_HELP_RUSSIA_SUKHOI',	'TXT_KEY_UNIT_RUSSIA_SUKHOI_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  '300', CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_RUSSIA_SUKHOI',      UnitFlagAtlas,	                UnitFlagIconOffset,		'UNIT_ICON_ATLAS_MODERN',	            4, 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_JET_FIGHTER';

INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_RUSSIA_SPETSNAZ',	 PrereqTech,            Special, Class, '75',   RangedCombat, CombatClass, '1500', '1000',  RequiresFaithPurchaseEnabled, '5', Range,   Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_RUSSIA_SPETSNAZ', 'TXT_KEY_UNIT_RUSSIA_SPETSNAZ_STRATEGY',	'TXT_KEY_UNIT_HELP_RUSSIA_SPETSNAZ',	'TXT_KEY_UNIT_RUSSIA_SPETSNAZ_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_RUSSIA_SPETSNAZ',      'UNIT_ICON_ATLAS_FLAG_SPETSNAZ',	                0,		'UNIT_ICON_ATLAS_MODERN',	            3, 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_MODERN_INFANTRY';
--------------------------------------------------------------------------------------------------------------------------
-- UnitGameplay2DScripts
--------------------------------------------------------------------------------------------------------------------------	
INSERT INTO UnitGameplay2DScripts 	
		(UnitType, 				SelectionSound, FirstSelectionSound)
SELECT	'UNIT_RUSSIA_KA52', 		SelectionSound, FirstSelectionSound
FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';

INSERT INTO UnitGameplay2DScripts 	
		(UnitType, 				SelectionSound, FirstSelectionSound)
SELECT	'UNIT_RUSSIA_T14', 		SelectionSound, FirstSelectionSound
FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_MODERN_ARMOR';

INSERT INTO UnitGameplay2DScripts 	
		(UnitType, 				SelectionSound, FirstSelectionSound)
SELECT	'UNIT_RUSSIA_T15', 		SelectionSound, FirstSelectionSound
FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_MECHANIZED_INFANTRY';

INSERT INTO UnitGameplay2DScripts 	
		(UnitType, 				SelectionSound, FirstSelectionSound)
SELECT	'UNIT_RUSSIA_SUKHOI', 		SelectionSound, FirstSelectionSound
FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_JET_FIGHTER';
--------------------------------------------------------------------------------------------------------------------------
-- Unit_AITypes
--------------------------------------------------------------------------------------------------------------------------	
DELETE FROM Unit_AITypes WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_RUSSIA_KA52',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_RUSSIA_KA52',		'UNITAI_RANGED';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_RUSSIA_KA52',		'UNITAI_COUNTER';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_RUSSIA_T14',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_MODERN_ARMOR';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_RUSSIA_T15',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_MECHANIZED_INFANTRY';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_RUSSIA_SUKHOI',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_JET_FIGHTER';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_RUSSIA_SPETSNAZ',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_MODERN_INFANTRY';
--------------------------------------------------------------------------------------------------------------------------	
-- Unit_ResourceQuantityRequirements
--------------------------------------------------------------------------------------------------------------------------		
INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_RUSSIA_KA52', 		ResourceType, Cost
FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';

INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_RUSSIA_T14', 		'RESOURCE_OIL', '1';

INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_RUSSIA_T15', 		ResourceType, Cost
FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_MECHANZIED_INFANTRY';

INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_RUSSIA_SUKHOI', 		ResourceType, Cost
FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_JET_FIGHTER';

INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_RUSSIA_SPETSNAZ', 		ResourceType, Cost
FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_MODERN_INFANTRY';
--------------------------------------------------------------------------------------------------------------------------
-- Unit_Flavors
--------------------------------------------------------------------------------------------------------------------------	
INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_RUSSIA_KA52', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';

INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_RUSSIA_T14', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_MODERN_ARMOR';

INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_RUSSIA_T15', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_MECHANZIED_INFANTRY';

INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_RUSSIA_SUKHOI', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_JET_FIGHTER';

INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_RUSSIA_SPETSNAZ', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_MODERN_INFANTRY';

--------------------------------------------------------------------------------------------------------------------------
-- Unit_FreePromotions
--------------------------------------------------------------------------------------------------------------------------	
DELETE FROM Unit_FreePromotions WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP' AND PromotionType = 'PROMOTION_NO_CAPTURE';
DELETE FROM Unit_FreePromotions WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP' AND PromotionType = 'PROMOTION_EMBARKATION';
DELETE FROM Unit_FreePromotions WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP' AND PromotionType = 'PROMOTION_DEFENSIVE_EMBARKATION';
DELETE FROM Unit_FreePromotions WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP' AND PromotionType = 'PROMOTION_ALLWATER_EMBARKATION';
DELETE FROM Unit_FreePromotions WHERE UnitType = 'UNIT_JET_FIGHTER' AND PromotionType = 'PROMOTION_INTERCEPTION_IV' AND EXISTS (SELECT * FROM COMMUNITY WHERE Type='COMMUNITY_CORE_BALANCE_UNITS' AND Value= 1 );
DELETE FROM Unit_FreePromotions WHERE UnitType = 'UNIT_JET_FIGHTER' AND PromotionType = 'PROMOTION_ANTI_AIR_II' AND EXISTS (SELECT * FROM COMMUNITY WHERE Type='COMMUNITY_CORE_BALANCE_UNITS' AND Value= 1 );

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_RUSSIA_KA52', 		PromotionType
FROM Unit_FreePromotions WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_RUSSIA_KA52', 		'PROMOTION_NAVAL_MISFIRE';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_RUSSIA_KA52', 		'PROMOTION_CAN_MOVE_AFTER_ATTACKING';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_RUSSIA_KA52', 		'PROMOTION_ONLY_DEFENSIVE';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_RUSSIA_KA52', 		'PROMOTION_HOVER_UNIT';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_RUSSIA_T14', 		PromotionType
FROM Unit_FreePromotions WHERE UnitType = 'UNIT_MODERN_ARMOR';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_RUSSIA_T14', 		'PROMOTION_ARMOR_PLATING_1';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_RUSSIA_T15', 		PromotionType
FROM Unit_FreePromotions WHERE UnitType = 'UNIT_MECHANIZED_INFANTRY';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_RUSSIA_T15', 		'PROMOTION_FIELD_WORKS_3';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_RUSSIA_SUKHOI', 		'PROMOTION_INTERCEPTION_1';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_RUSSIA_SUKHOI', 		'PROMOTION_ANTI_AIR';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_RUSSIA_SUKHOI', 		'PROMOTION_AIR_MISFIRE';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_RUSSIA_SUKHOI', 		'PROMOTION_ANTI_HELICOPTER';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_RUSSIA_SPETSNAZ', 		PromotionType
FROM Unit_FreePromotions WHERE UnitType = 'UNIT_MODERN_INFANTRY';

--------------------------------------------------------------------------------------------------------------------------
-- Civilization_UnitClassOverrides 
--------------------------------------------------------------------------------------------------------------------------	
INSERT INTO Civilization_UnitClassOverrides 
		(CivilizationType, 					UnitClassType, 				UnitType)
VALUES	('CIVILIZATION_MODERN_RUSSIA', 	'UNITCLASS_HELICOPTER_GUNSHIP', 		'UNIT_RUSSIA_KA52'),
		('CIVILIZATION_MODERN_RUSSIA', 	'UNITCLASS_MODERN_ARMOR', 		'UNIT_RUSSIA_T14'),
		('CIVILIZATION_MODERN_RUSSIA', 	'UNITCLASS_MECHANIZED_INFANTRY', 		'UNIT_RUSSIA_T15'),
		('CIVILIZATION_MODERN_RUSSIA', 	'UNITCLASS_JET_FIGHTER', 		'UNIT_RUSSIA_SUKHOI'),
		('CIVILIZATION_MODERN_RUSSIA', 	'UNITCLASS_MODERN_INFANTRY', 		'UNIT_RUSSIA_SPETSNAZ');
--------------------------------------------------------------------------------------------------------------------------	
-- TRAITS
--==========================================================================================================================		
-- Traits
--------------------------------------------------------------------------------------------------------------------------	
INSERT INTO Traits 
		(Type, 						Description, 						ShortDescription)
VALUES	('TRAIT_MODERN_RUSSIA_PUTIN', 	'TXT_KEY_TRAIT_MODERN_RUSSIA_PUTIN', 	'TXT_KEY_TRAIT_MODERN_RUSSIA_PUTIN_SHORT');	
--------------------------------------------------------------------------------------------------------------------------
-- Trait_GoldenAgeYieldModifiers (NEW)
--------------------------------------------------------------------------------------------------------------------------
INSERT INTO Trait_GoldenAgeYieldModifiers
		(TraitType, YieldType, Yield)
VALUES	('TRAIT_MODERN_RUSSIA_PUTIN', 'YIELD_CULTURE', '25'),
		('TRAIT_MODERN_RUSSIA_PUTIN', 'YIELD_GOLD', '25'),
		('TRAIT_MODERN_RUSSIA_PUTIN', 'YIELD_PRODUCTION', '25');
--------------------------------------------------------------------------------------------------------------------------
-- Trait_UnitCombatProductionCostModifiers (NEW)
--------------------------------------------------------------------------------------------------------------------------
INSERT INTO Trait_UnitCombatProductionCostModifiers
		(TraitType, UnitCombatType, CostModifier, IsGoldenAgeOnly)
VALUES	('TRAIT_MODERN_RUSSIA_PUTIN', 'UNITCOMBAT_RECON', '-20', '1'),
		('TRAIT_MODERN_RUSSIA_PUTIN', 'UNITCOMBAT_ARCHER', '-20', '1'),
		('TRAIT_MODERN_RUSSIA_PUTIN', 'UNITCOMBAT_MOUNTED', '-20', '1'),
		('TRAIT_MODERN_RUSSIA_PUTIN', 'UNITCOMBAT_MELEE', '-20', '1'),
		('TRAIT_MODERN_RUSSIA_PUTIN', 'UNITCOMBAT_SIEGE', '-20', '1'),
		('TRAIT_MODERN_RUSSIA_PUTIN', 'UNITCOMBAT_GUN', '-20', '1'),
		('TRAIT_MODERN_RUSSIA_PUTIN', 'UNITCOMBAT_ARMOR', '-20', '1'),
		('TRAIT_MODERN_RUSSIA_PUTIN', 'UNITCOMBAT_HELICOPTER', '-20', '1'),
		('TRAIT_MODERN_RUSSIA_PUTIN', 'UNITCOMBAT_NAVALRANGED', '-20', '1'),
		('TRAIT_MODERN_RUSSIA_PUTIN', 'UNITCOMBAT_FIGHTER', '-20', '1'),
		('TRAIT_MODERN_RUSSIA_PUTIN', 'UNITCOMBAT_BOMBER', '-20', '1'),
		('TRAIT_MODERN_RUSSIA_PUTIN', 'UNITCOMBAT_NAVALMELEE', '-20', '1'),
		('TRAIT_MODERN_RUSSIA_PUTIN', 'UNITCOMBAT_SUBMARINE', '-20', '1'),
		('TRAIT_MODERN_RUSSIA_PUTIN', 'UNITCOMBAT_CARRIER', '-20', '1');
--------------------------------------------------------------------------------------------------------------------------
-- Trait_BuildingClassYieldChanges (NEW)
--------------------------------------------------------------------------------------------------------------------------
--------------------------------------------------------------------------------------------------------------------------
-- Trait_GoldenAgeDomainFreeExperiences
-------------------------------------------------------------------------------------------------------------------------- 
INSERT INTO Trait_GoldenAgeDomainFreeExperiences 
		(TraitType, 				DomainType, 		FreeExperience)
VALUES	('TRAIT_MODERN_RUSSIA_PUTIN', 	'DOMAIN_AIR', 		15),
		('TRAIT_MODERN_RUSSIA_PUTIN', 	'DOMAIN_LAND', 		15),
		('TRAIT_MODERN_RUSSIA_PUTIN', 	'DOMAIN_SEA', 		15);

-------------------------------------------------------------------------------------------------------------------------- 
  -- Trait_YieldChanges --
 INSERT INTO Trait_YieldChangesStrategicResources
				(TraitType,					YieldType,			Yield)
 VALUES			('TRAIT_MODERN_RUSSIA_PUTIN', 'YIELD_PRODUCTION', '1'),
				('TRAIT_MODERN_RUSSIA_PUTIN', 'YIELD_CULTURE', '1');

 -------------------------------------------------------------------------------------------------------------------------- 
  -- Trait_ResourceQuantityModifiers --
INSERT INTO Trait_ResourceQuantityModifiers
			(TraitType, ResourceType, ResourceQuanityModifier)
VALUES		('TRAIT_MODERN_RUSSIA_PUTIN', 'RESOURCE_HORSE', '100'),
			('TRAIT_MODERN_RUSSIA_PUTIN', 'RESOURCE_IRON', '100'),
			('TRAIT_MODERN_RUSSIA_PUTIN', 'RESOURCE_OIL', '100'),
			('TRAIT_MODERN_RUSSIA_PUTIN', 'RESOURCE_ALUMINUM', '100'),
			('TRAIT_MODERN_RUSSIA_PUTIN', 'RESOURCE_URANIUM', '100'),
			('TRAIT_MODERN_RUSSIA_PUTIN', 'RESOURCE_COAL', '100'),

UPDATE Traits
SET PlotCultureCostModifier = '-25'
WHERE Type = 'TRAIT_MODERN_RUSSIA_PUTIN'
