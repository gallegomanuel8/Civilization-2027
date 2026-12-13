---Trait---
INSERT INTO Traits
		(Type,		Description,		ShortDescription,	FreeUnit,	FreeUnitPrereqTech, GreatScientistRateModifier, PrereqTech, TechBoostFromCapitalScienceBuildings)
VALUES	('TRAIT_CHAEBOLS',		'TXT_KEY_TRAIT_CHAEBOLS',		'TXT_KEY_TRAIT_CHAEBOLS_SHORT',	'UNITCLASS_SCIENTIST',	'TECH_EDUCATION', '100', 'TECH_EDUCATION', '1');

INSERT INTO Trait_ImprovementYieldChanges
		(TraitType, ImprovementType, YieldType, Yield)
VALUES  ('TRAIT_CHAEBOLS', 'IMPROVEMENT_ACADEMY', 'YIELD_SCIENCE', '12'),
		('TRAIT_CHAEBOLS', 'IMPROVEMENT_ACADEMY', 'YIELD_CULTURE', '6'),
		('TRAIT_CHAEBOLS', 'IMPROVEMENT_ACADEMY', 'YIELD_GOLD', '8');

INSERT INTO Trait_YieldChangesPerTradePartner
		(TraitType,		YieldType,		Yield)
VALUES	('TRAIT_CHAEBOLS',		'YIELD_SCIENCE',	6);

INSERT INTO Trait_YieldChangesIncomingTradeRoute
		(TraitType,		YieldType,		Yield)
VALUES	('TRAIT_CHAEBOLS',		'YIELD_SCIENCE',	1);
--------------------------------------------------------------------------------------------------------------------------
-- Units
------------------------------------------------------------------------------------------------------------------------
INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_KOREA_K2',	'TECH_ADVANCED_BALLISTICS',  Special, Class, Combat,   RangedCombat, CombatClass, '2500', '1000',  RequiresFaithPurchaseEnabled, Moves, Range,   Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_KOREA_K2', 'TXT_KEY_UNIT_KOREA_K2_STRATEGY',	'TXT_KEY_UNIT_HELP_KOREA_K2',	'TXT_KEY_UNIT_KOREA_K2_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_KOREA_K2',      UnitFlagAtlas,	                UnitFlagIconOffset,		'KOREA_ICON_ATLAS_MODERN',	            1, 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_MODERN_ARMOR';

INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_KOREA_K21',	 PrereqTech,            Special, Class, Combat,   RangedCombat, CombatClass, '1800', '1000',  RequiresFaithPurchaseEnabled, Moves, Range,   Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_KOREA_K21', 'TXT_KEY_UNIT_KOREA_K21_STRATEGY',	'TXT_KEY_UNIT_HELP_KOREA_K21',	'TXT_KEY_UNIT_KOREA_K21_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_KOREA_K21',      UnitFlagAtlas,	                UnitFlagIconOffset,		'KOREA_ICON_ATLAS_MODERN',	            2, 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_MECHANIZED_INFANTRY';

INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_KOREA_INF',	 PrereqTech,            Special, Class, '70',   RangedCombat, CombatClass, '1500', '1000',  RequiresFaithPurchaseEnabled, '4', Range,   Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_KOREA_INF', 'TXT_KEY_UNIT_KOREA_INF_STRATEGY',	'TXT_KEY_UNIT_HELP_KOREA_INF',	'TXT_KEY_UNIT_KOREA_INF_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_KOREA_INF',      'UNITS_MODERN_INFANTRY_FLAG_ATLAS',	                0,		'KOREA_ICON_ATLAS_MODERN_1',	            1, 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_MODERN_INFANTRY';

INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, AirInterceptRange, NoSupply, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_KOREA_KFX',	 PrereqTech,            Special, Class, Combat,   RangedCombat, CombatClass, '2100', '1000',  RequiresFaithPurchaseEnabled, Moves, Range, AirInterceptRange, NoSupply, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_KOREA_KFX', 'TXT_KEY_UNIT_KOREA_KFX_STRATEGY',	'TXT_KEY_UNIT_HELP_KOREA_KFX',	'TXT_KEY_UNIT_KOREA_KFX_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_KOREA_KFX',      UnitFlagAtlas,	                UnitFlagIconOffset,		'KOREA_ICON_ATLAS_MODERN',	            3, 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_JET_FIGHTER';

--------------------------------------------------------------------------------------------------------------------------
-- UnitGameplay2DScripts
--------------------------------------------------------------------------------------------------------------------------	
INSERT INTO UnitGameplay2DScripts 	
		(UnitType, 				SelectionSound, FirstSelectionSound)
SELECT	'UNIT_KOREA_K2', 		SelectionSound, FirstSelectionSound
FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_MODERN_ARMOR';

INSERT INTO UnitGameplay2DScripts 	
		(UnitType, 				SelectionSound, FirstSelectionSound)
SELECT	'UNIT_KOREA_K21', 		SelectionSound, FirstSelectionSound
FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_MECHANIZED_INFANTRY';

INSERT INTO UnitGameplay2DScripts 	
		(UnitType, 				SelectionSound, FirstSelectionSound)
SELECT	'UNIT_KOREA_KFX', 		SelectionSound, FirstSelectionSound
FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_JET_FIGHTER';

--------------------------------------------------------------------------------------------------------------------------
-- Unit_AITypes
--------------------------------------------------------------------------------------------------------------------------	
INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_KOREA_K2',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_MODERN_ARMOR';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_KOREA_K21',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_MECHANIZED_INFANTRY';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_KOREA_INF',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_MODERN_INFANTRY';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_KOREA_KFX',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_JET_FIGHTER';

--------------------------------------------------------------------------------------------------------------------------	
-- Unit_ResourceQuantityRequirements
--------------------------------------------------------------------------------------------------------------------------		
INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_KOREA_K2', 		'RESOURCE_OIL', '1';

INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_KOREA_K21', 		ResourceType, Cost
FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_MECHANZIED_INFANTRY';

INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_KOREA_INF', 		ResourceType, Cost
FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_MODERN_INFANTRY';

INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_KOREA_KFX', 		ResourceType, Cost
FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_JET_FIGHTER';

--------------------------------------------------------------------------------------------------------------------------	
-- Unit_Flavors
--------------------------------------------------------------------------------------------------------------------------	
INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_KOREA_K2', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_MODERN_ARMOR';

INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_KOREA_K21', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_MECHANZIED_INFANTRY';

INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_KOREA_INF', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_MODERN_INFANTRY';

INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_KOREA_KFX', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_JET_FIGHTER';

--------------------------------------------------------------------------------------------------------------------------	
-- Unit_Promotions
--------------------------------------------------------------------------------------------------------------------------	
DELETE FROM Unit_FreePromotions WHERE UnitType = 'UNIT_JET_FIGHTER' AND PromotionType = 'PROMOTION_INTERCEPTION_IV' AND EXISTS (SELECT * FROM COMMUNITY WHERE Type='COMMUNITY_CORE_BALANCE_UNITS' AND Value= 1 );
DELETE FROM Unit_FreePromotions WHERE UnitType = 'UNIT_JET_FIGHTER' AND PromotionType = 'PROMOTION_ANTI_AIR_II' AND EXISTS (SELECT * FROM COMMUNITY WHERE Type='COMMUNITY_CORE_BALANCE_UNITS' AND Value= 1 );

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_KOREA_K2', 		PromotionType
FROM Unit_FreePromotions WHERE UnitType = 'UNIT_MODERN_ARMOR';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_KOREA_K2', 		'PROMOTION_ARMOR_PLATING_1';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_KOREA_K21', 		PromotionType
FROM Unit_FreePromotions WHERE UnitType = 'UNIT_MECHANIZED_INFANTRY';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_KOREA_INF', 		PromotionType
FROM Unit_FreePromotions WHERE UnitType = 'UNIT_MODERN_INFANTRY';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_KOREA_KFX', 		'PROMOTION_ANTI_AIR';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_KOREA_KFX', 		'PROMOTION_AIR_MISFIRE';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_KOREA_KFX', 		'PROMOTION_ANTI_HELICOPTER';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_KOREA_KFX', 		'PROMOTION_INTERCEPTION_1';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_KOREA_KFX', 		'PROMOTION_AIR_RECON';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_KOREA_KFX', 		'PROMOTION_AIR_SWEEP';

--------------------------------------------------------------------------------------------------------------------------
-- Civilization_UnitClassOverrides 
--------------------------------------------------------------------------------------------------------------------------	
--------------------------------------------------------------------------------------------------------------------------
-- Updates
--------------------------------------------------------------------------------------------------------------------------	
