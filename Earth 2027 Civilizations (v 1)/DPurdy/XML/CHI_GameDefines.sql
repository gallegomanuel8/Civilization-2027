---Trait---
INSERT INTO Traits
		(Type,		Description,		ShortDescription,		NumTradeRoutesModifier,		LandTradeRouteRangeBonus,		WorkerSpeedModifier,		SpyMoveRateModifier,		SpyExtraRankBonus,		EspionageRateModifier)
VALUES	('TRAIT_ONE_BELT_ONE_ROAD',		'TXT_KEY_TRAIT_ONE_BELT_ONE_ROAD',		'TXT_KEY_TRAIT_ONE_BELT_ONE_ROAD_SHORT',		100,		10,			25,			3,		1,		-25);

INSERT INTO Trait_YieldChangesPerTradePartner
		(TraitType,		YieldType,		Yield)
VALUES	('TRAIT_ONE_BELT_ONE_ROAD',		'YIELD_GOLD',	8);

INSERT INTO Trait_YieldChangesIncomingTradeRoute
		(TraitType,		YieldType,		Yield)
VALUES	('TRAIT_ONE_BELT_ONE_ROAD',		'YIELD_GOLD',	2);

--------------------------------------------------------------------------------------------------------------------------
-- Units
------------------------------------------------------------------------------------------------------------------------
INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Trade,  Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown, ProductionCostAddedPerEra, PurchaseCooldown)
SELECT  'UNIT_CHINA_SHANGREN',	'TECH_HORSEBACK_RIDING',  Special, 1,  Class, Combat,   RangedCombat, 'UNITCOMBAT_CARAVAN', 90, FaithCost,  RequiresFaithPurchaseEnabled, Moves, Range,   Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_CHINA_SHANGREN', 'TXT_KEY_UNIT_CHINA_SHANGREN_STRATEGY',	'TXT_KEY_UNIT_HELP_CHINA_SHANGREN',	'TXT_KEY_UNIT_CHINA_SHANGREN_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo,      UnitFlagAtlas,	                UnitFlagIconOffset,		IconAtlas,	            PortraitIndex, 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown,	75,		5
FROM Units WHERE Type = 'UNIT_CARAVAN';

INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_CHINA_TYPE99',	'TECH_ADVANCED_BALLISTICS',  Special, Class, Combat,   RangedCombat, CombatClass, '2500', '1000',  RequiresFaithPurchaseEnabled, Moves, Range,   Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_CHINA_TYPE99', 'TXT_KEY_UNIT_CHINA_TYPE99_STRATEGY',	'TXT_KEY_UNIT_HELP_CHINA_TYPE99',	'TXT_KEY_UNIT_CHINA_TYPE99_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_CHINA_TYPE99',      UnitFlagAtlas,	                UnitFlagIconOffset,		'CHINA_ICON_ATLAS_MODERN_UNITS_1',	            0, 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_MODERN_ARMOR';

INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_CHINA_TYPE08',	 PrereqTech,            Special, Class, Combat,   RangedCombat, CombatClass, '1800', '1000',  RequiresFaithPurchaseEnabled, Moves, Range,   Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_CHINA_TYPE08', 'TXT_KEY_UNIT_CHINA_TYPE08_STRATEGY',	'TXT_KEY_UNIT_HELP_CHINA_TYPE08',	'TXT_KEY_UNIT_CHINA_TYPE08_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_CHINA_TYPE08',      UnitFlagAtlas,	                UnitFlagIconOffset,		'CHINA_ICON_ATLAS_MODERN_UNITS_1',	            1, 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_MECHANIZED_INFANTRY';

INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_CHINA_PLA',	 PrereqTech,            Special, Class, '70',   RangedCombat, CombatClass, '1500', '1000',  RequiresFaithPurchaseEnabled, '4', Range,   Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_CHINA_PLA', 'TXT_KEY_UNIT_CHINA_PLA_STRATEGY',	'TXT_KEY_UNIT_HELP_CHINA_PLA',	'TXT_KEY_UNIT_CHINA_PLA_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_CHINA_PLA',      'UNITS_MODERN_INFANTRY_FLAG_ATLAS',	                0,		'CHINA_ICON_ATLAS_MODERN_UNITS_1',	            2, 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_MODERN_INFANTRY';

INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_CHINA_Z10',	'TECH_MOBILE_TACTICS',  Special, Class, Combat,   '75', 'UNITCOMBAT_ARCHER', '2250', '1000',  RequiresFaithPurchaseEnabled, Moves, '1',   Domain, 'UNITAI_RANGED',	HurryCostModifier, WorkRate, Domain, 'UNITAI_COUNTER', 'TXT_KEY_UNIT_CHINA_Z10', 'TXT_KEY_UNIT_CHINA_Z10_STRATEGY',	'TXT_KEY_UNIT_HELP_CHINA_Z10',	'TXT_KEY_UNIT_CHINA_Z10_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_CHINA_Z10',      UnitFlagAtlas,	                UnitFlagIconOffset,		'CHINA_ICON_ATLAS_MODERN_UNITS_1',	            3, 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_HELICOPTER_GUNSHIP';

INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, AirInterceptRange, NoSupply, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_CHINA_J31',	 PrereqTech,            Special, Class, Combat,   RangedCombat, CombatClass, '2100', '1000',  RequiresFaithPurchaseEnabled, Moves, Range, AirInterceptRange, NoSupply, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_CHINA_J31', 'TXT_KEY_UNIT_CHINA_J31_STRATEGY',	'TXT_KEY_UNIT_HELP_CHINA_J31',	'TXT_KEY_UNIT_CHINA_J31_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_CHINA_J31',      UnitFlagAtlas,	                UnitFlagIconOffset,		'CHINA_ICON_ATLAS_MODERN_UNITS_2',	            0, 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_JET_FIGHTER';

INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, AirInterceptRange, NoSupply, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_CHINA_QIANTING',	 'TECH_STEALTH',            Special, Class, '70',   '80', CombatClass, '2250', '1250',  RequiresFaithPurchaseEnabled, '6', '1', AirInterceptRange, NoSupply, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_CHINA_QIANTING', 'TXT_KEY_UNIT_CHINA_QIANTING_STRATEGY',	'TXT_KEY_UNIT_HELP_CHINA_QIANTING',	'TXT_KEY_UNIT_CHINA_QIANTING_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo,      UnitFlagAtlas,	                UnitFlagIconOffset,		'CHINA_ICON_ATLAS_MODERN_UNITS_2',	            2, 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_NUCLEAR_SUBMARINE';
--------------------------------------------------------------------------------------------------------------------------
-- UnitGameplay2DScripts
--------------------------------------------------------------------------------------------------------------------------	
INSERT INTO UnitGameplay2DScripts 	
		(UnitType, 				SelectionSound, FirstSelectionSound)
SELECT	'UNIT_CHINA_SHANGREN', 		SelectionSound, FirstSelectionSound
FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_CARAVAN';

INSERT INTO UnitGameplay2DScripts 	
		(UnitType, 				SelectionSound, FirstSelectionSound)
SELECT	'UNIT_CHINA_TYPE99', 		SelectionSound, FirstSelectionSound
FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_MODERN_ARMOR';

INSERT INTO UnitGameplay2DScripts 	
		(UnitType, 				SelectionSound, FirstSelectionSound)
SELECT	'UNIT_CHINA_TYPE08', 		SelectionSound, FirstSelectionSound
FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_MECHANIZED_INFANTRY';

INSERT INTO UnitGameplay2DScripts 	
		(UnitType, 				SelectionSound, FirstSelectionSound)
SELECT	'UNIT_CHINA_Z10', 		SelectionSound, FirstSelectionSound
FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';

INSERT INTO UnitGameplay2DScripts 	
		(UnitType, 				SelectionSound, FirstSelectionSound)
SELECT	'UNIT_CHINA_J31', 		SelectionSound, FirstSelectionSound
FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_JET_FIGHTER';

INSERT INTO UnitGameplay2DScripts 	
		(UnitType, 				SelectionSound, FirstSelectionSound)
SELECT	'UNIT_CHINA_QIANTING', 		SelectionSound, FirstSelectionSound
FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_NUCLEAR_SUBMARINE';
--------------------------------------------------------------------------------------------------------------------------
-- Unit_AITypes
--------------------------------------------------------------------------------------------------------------------------	
INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_CHINA_SHANGREN',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_CARAVAN';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_CHINA_TYPE99',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_MODERN_ARMOR';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_CHINA_TYPE08',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_MECHANIZED_INFANTRY';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_CHINA_PLA',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_MODERN_INFANTRY';

DELETE FROM Unit_AITypes WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_CHINA_Z10',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_CHINA_Z10',		'UNITAI_RANGED';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_CHINA_Z10',		'UNITAI_COUNTER';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_CHINA_J31',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_JET_FIGHTER';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_CHINA_QIANTING',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_NUCLEAR_SUBMARINE';
--------------------------------------------------------------------------------------------------------------------------	
-- Unit_ResourceQuantityRequirements
--------------------------------------------------------------------------------------------------------------------------		
INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_CHINA_TYPE99', 		'RESOURCE_OIL', '1';

INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_CHINA_TYPE08', 		ResourceType, Cost
FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_MECHANZIED_INFANTRY';

INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_CHINA_PLA', 		ResourceType, Cost
FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_MODERN_INFANTRY';

INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_CHINA_Z10', 		ResourceType, Cost
FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';

INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_CHINA_J31', 		ResourceType, Cost
FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_JET_FIGHTER';

INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_CHINA_QIANTING', 		'RESOURCE_ALUMINUM', '1';
--------------------------------------------------------------------------------------------------------------------------	
-- Unit_Flavors
--------------------------------------------------------------------------------------------------------------------------	
INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_CHINA_SHANGREN', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_CARAVAN';

INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_CHINA_TYPE99', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_MODERN_ARMOR';

INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_CHINA_TYPE08', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_MECHANZIED_INFANTRY';

INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_CHINA_PLA', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_MODERN_INFANTRY';

INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_CHINA_Z10', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';

INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_CHINA_J31', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_JET_FIGHTER';

INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_CHINA_QIANTING', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_NUCLEAR_SUBMARINE';
--------------------------------------------------------------------------------------------------------------------------	
-- Unit_Promotions
--------------------------------------------------------------------------------------------------------------------------	
DELETE FROM Unit_FreePromotions WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP' AND PromotionType = 'PROMOTION_NO_CAPTURE';
DELETE FROM Unit_FreePromotions WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP' AND PromotionType = 'PROMOTION_EMBARKATION';
DELETE FROM Unit_FreePromotions WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP' AND PromotionType = 'PROMOTION_DEFENSIVE_EMBARKATION';
DELETE FROM Unit_FreePromotions WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP' AND PromotionType = 'PROMOTION_ALLWATER_EMBARKATION';
DELETE FROM Unit_FreePromotions WHERE UnitType = 'UNIT_JET_FIGHTER' AND PromotionType = 'PROMOTION_INTERCEPTION_IV' AND EXISTS (SELECT * FROM COMMUNITY WHERE Type='COMMUNITY_CORE_BALANCE_UNITS' AND Value= 1 );
DELETE FROM Unit_FreePromotions WHERE UnitType = 'UNIT_JET_FIGHTER' AND PromotionType = 'PROMOTION_ANTI_AIR_II' AND EXISTS (SELECT * FROM COMMUNITY WHERE Type='COMMUNITY_CORE_BALANCE_UNITS' AND Value= 1 );

INSERT INTO Unit_FreePromotions	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_SHANGREN', 		PromotionType
FROM Unit_FreePromotions WHERE UnitType = 'UNIT_CARAVAN';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_TYPE99', 		PromotionType
FROM Unit_FreePromotions WHERE UnitType = 'UNIT_MODERN_ARMOR';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_TYPE99', 		'PROMOTION_ARMOR_PLATING_1';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_TYPE99', 		'PROMOTION_IGNORE_TERRAIN_COST';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_TYPE08', 		PromotionType
FROM Unit_FreePromotions WHERE UnitType = 'UNIT_MECHANIZED_INFANTRY';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_TYPE08', 		'PROMOTION_FIELD_WORKS_3';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_TYPE08', 		'PROMOTION_IGNORE_TERRAIN_COST';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_PLA', 		PromotionType
FROM Unit_FreePromotions WHERE UnitType = 'UNIT_MODERN_INFANTRY';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_Z10', 		PromotionType
FROM Unit_FreePromotions WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_Z10', 		'PROMOTION_NAVAL_MISFIRE';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_Z10', 		'PROMOTION_CAN_MOVE_AFTER_ATTACKING';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_Z10', 		'PROMOTION_ONLY_DEFENSIVE';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_Z10', 		'PROMOTION_HOVER_UNIT';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_J31', 		'PROMOTION_ANTI_AIR';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_J31', 		'PROMOTION_AIR_MISFIRE';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_J31', 		'PROMOTION_ANTI_HELICOPTER';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_J31', 		'PROMOTION_INTERCEPTION_1';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_J31', 		'PROMOTION_AIR_RECON';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_J31', 		'PROMOTION_AIR_SWEEP';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_QIANTING', 		'PROMOTION_INVISIBLE_SUBMARINE';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_QIANTING', 		'PROMOTION_SEE_INVISIBLE_SUBMARINE';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_QIANTING', 		'PROMOTION_CARGO_II';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_QIANTING', 		'PROMOTION_CAN_MOVE_IMPASSABLE';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_QIANTING', 		'PROMOTION_ONLY_DEFENSIVE';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_QIANTING', 		'PROMOTION_SILENT_HUNTER';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_QIANTING', 		'PROMOTION_EXTRA_SIGHT_I';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_QIANTING', 		'PROMOTION_BIG_CITY_PENALTY';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_QIANTING', 		'PROMOTION_CAN_MOVE_AFTER_ATTACKING';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_CHINA_QIANTING', 		'PROMOTION_ENTER_FOREIGN_TERRITORY';
--------------------------------------------------------------------------------------------------------------------------
-- Civilization_UnitClassOverrides 
--------------------------------------------------------------------------------------------------------------------------	
--------------------------------------------------------------------------------------------------------------------------
-- Updates
--------------------------------------------------------------------------------------------------------------------------	
