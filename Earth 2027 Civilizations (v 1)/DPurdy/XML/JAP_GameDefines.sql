--------------------------------------------------------------------------------------------------------------------------
-- Units
------------------------------------------------------------------------------------------------------------------------
INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_JAPAN_TYPE90',	'TECH_ADVANCED_BALLISTICS',  Special, Class, Combat,   RangedCombat, CombatClass, '2500', '1000',  RequiresFaithPurchaseEnabled, Moves, Range,   Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_JAPAN_TYPE90', 'TXT_KEY_UNIT_JAPAN_TYPE90_STRATEGY',	'TXT_KEY_UNIT_HELP_JAPAN_TYPE90',	'TXT_KEY_UNIT_JAPAN_TYPE90_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_JAPAN_TYPE90',      UnitFlagAtlas,	                UnitFlagIconOffset,		'JAPAN_ICON_ATLAS_MODERN',	            '0', 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_MODERN_ARMOR';

INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_JAPAN_TYPE89',	 PrereqTech,            Special, Class, Combat,   RangedCombat, CombatClass, '1800', '1000',  RequiresFaithPurchaseEnabled, Moves, Range,   Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_JAPAN_TYPE89', 'TXT_KEY_UNIT_JAPAN_TYPE89_STRATEGY',	'TXT_KEY_UNIT_HELP_JAPAN_TYPE89',	'TXT_KEY_UNIT_JAPAN_TYPE89_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_JAPAN_TYPE89',      UnitFlagAtlas,	                UnitFlagIconOffset,		'JAPAN_ICON_ATLAS_MODERN',	            '1', 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_MECHANIZED_INFANTRY';

INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, AirInterceptRange, NoSupply, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_JAPAN_MITSUBISHI_X2',	 PrereqTech,            Special, Class, Combat,   RangedCombat, CombatClass, '2100', '1000',  RequiresFaithPurchaseEnabled, Moves, Range, AirInterceptRange, NoSupply, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_JAPAN_MITSUBISHI_X2', 'TXT_KEY_UNIT_JAPAN_MITSUBISHI_X2_STRATEGY',	'TXT_KEY_UNIT_HELP_JAPAN_MITSUBISHI_X2',	'TXT_KEY_UNIT_JAPAN_MITSUBISHI_X2_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_JAPAN_MITSUBISHI_X2',      UnitFlagAtlas,	                UnitFlagIconOffset,		'JAPAN_ICON_ATLAS_MODERN',	            '2', 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_JET_FIGHTER';

INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_JAPAN_MODERN_INF',	 PrereqTech,            Special, Class, '70',   RangedCombat, CombatClass, '1500', '1000',  RequiresFaithPurchaseEnabled, '4', Range,   Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, 'TXT_KEY_UNIT_JAPAN_MODERN_INF', 'TXT_KEY_UNIT_JAPAN_MODERN_INF_STRATEGY',	'TXT_KEY_UNIT_HELP_JAPAN_MODERN_INF',	'TXT_KEY_UNIT_JAPAN_MODERN_INF_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_JAPAN_MODERN_INF',      'UNITS_MODERN_INFANTRY_FLAG_ATLAS',	                0,		'JAPAN_ICON_ATLAS_MODERN',	            '3', 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_MODERN_INFANTRY';

INSERT INTO Units 	
		(Type,	             PrereqTech, 			Special, Class, Combat, RangedCombat, CombatClass, Cost, FaithCost, RequiresFaithPurchaseEnabled, Moves, Range, Domain, DefaultUnitAI,	HurryCostModifier, WorkRate, Domain, DefaultUnitAI, Description, 				Strategy, 								Help, 								Civilopedia, 						Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, UnitArtInfo, 					UnitFlagAtlas,					UnitFlagIconOffset,      IconAtlas,					PortraitIndex, 	            MoveRate, DontShowYields, GlobalFaithPurchaseCooldown)
SELECT  'UNIT_JAPAN_AH64J',	'TECH_MOBILE_TACTICS',  Special, Class, Combat,   '75', 'UNITCOMBAT_ARCHER', '2250', '1000',  RequiresFaithPurchaseEnabled, Moves, '1',   Domain, 'UNITAI_RANGED',	HurryCostModifier, WorkRate, Domain, 'UNITAI_COUNTER', 'TXT_KEY_UNIT_JAPAN_AH64J', 'TXT_KEY_UNIT_JAPAN_AH64J_STRATEGY',	'TXT_KEY_UNIT_HELP_JAPAN_AH64J',	'TXT_KEY_UNIT_JAPAN_AH64J_TEXT', 	Pillage, MilitarySupport, MilitaryProduction, IgnoreBuildingDefense, Mechanized, ObsoleteTech, AdvancedStartCost, GoodyHutUpgradeUnitClass,  RangedCombatLimit, CombatLimit, XPValueAttack, XPValueDefense, Conscription, UnitArtInfoEraVariation, 'ART_DEF_UNIT_JAPAN_AH64J',      UnitFlagAtlas,	                UnitFlagIconOffset,		'JAPAN_ICON_ATLAS_MODERN',	            '4', 			    MoveRate, DontShowYields, GlobalFaithPurchaseCooldown
FROM Units WHERE Type = 'UNIT_HELICOPTER_GUNSHIP';
--------------------------------------------------------------------------------------------------------------------------
-- UnitGameplay2DScripts
--------------------------------------------------------------------------------------------------------------------------	
INSERT INTO UnitGameplay2DScripts 	
		(UnitType, 				SelectionSound, FirstSelectionSound)
SELECT	'UNIT_JAPAN_TYPE90', 		SelectionSound, FirstSelectionSound
FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_MODERN_ARMOR';

INSERT INTO UnitGameplay2DScripts 	
		(UnitType, 				SelectionSound, FirstSelectionSound)
SELECT	'UNIT_JAPAN_TYPE89', 		SelectionSound, FirstSelectionSound
FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_MECHANIZED_INFANTRY';

INSERT INTO UnitGameplay2DScripts 	
		(UnitType, 				SelectionSound, FirstSelectionSound)
SELECT	'UNIT_JAPAN_MITSUBISHI_X2', 		SelectionSound, FirstSelectionSound
FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_JET_FIGHTER';

INSERT INTO UnitGameplay2DScripts 	
		(UnitType, 				SelectionSound, FirstSelectionSound)
SELECT	'UNIT_JAPAN_AH64J', 		SelectionSound, FirstSelectionSound
FROM UnitGameplay2DScripts WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';
--------------------------------------------------------------------------------------------------------------------------
-- Unit_AITypes
--------------------------------------------------------------------------------------------------------------------------	
INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_JAPAN_TYPE90',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_MODERN_ARMOR';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_JAPAN_TYPE89',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_MECHANIZED_INFANTRY';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_JAPAN_MITSUBISHI_X2',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_JET_FIGHTER';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_JAPAN_MODERN_INF',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_MODERN_INFANTRY';

DELETE FROM Unit_AITypes WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_JAPAN_AH64J',		UnitAIType
FROM Unit_AITypes WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_JAPAN_AH64J',		'UNITAI_RANGED';

INSERT INTO Unit_AITypes 	
		(UnitType, 				UnitAIType)
SELECT	'UNIT_JAPAN_AH64J',		'UNITAI_COUNTER';
--------------------------------------------------------------------------------------------------------------------------	
-- Unit_ResourceQuantityRequirements
--------------------------------------------------------------------------------------------------------------------------		
INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_JAPAN_TYPE90', 		'RESOURCE_OIL', '1';

INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_JAPAN_TYPE89', 		ResourceType, Cost
FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_MECHANZIED_INFANTRY';

INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_JAPAN_MITSUBISHI_X2', 		ResourceType, Cost
FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_JET_FIGHTER';

INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_JAPAN_MODERN_INF', 		ResourceType, Cost
FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_MODERN_INFANTRY';

INSERT INTO Unit_ResourceQuantityRequirements 	
		(UnitType, 				ResourceType, Cost)
SELECT	'UNIT_JAPAN_AH64J', 		ResourceType, Cost
FROM Unit_ResourceQuantityRequirements WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';

--------------------------------------------------------------------------------------------------------------------------
-- Unit_Flavors
--------------------------------------------------------------------------------------------------------------------------	
INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_JAPAN_TYPE90', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_MODERN_ARMOR';

INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_JAPAN_TYPE89', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_MECHANZIED_INFANTRY';

INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_JAPAN_MITSUBISHI_X2', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_JET_FIGHTER';

INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_JAPAN_MODERN_INF', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_MODERN_INFANTRY';

INSERT INTO Unit_Flavors 	
		(UnitType, 				FlavorType, Flavor)
SELECT	'UNIT_JAPAN_AH64J', 		FlavorType, Flavor
FROM Unit_Flavors WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';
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
SELECT	'UNIT_JAPAN_TYPE90', 		PromotionType
FROM Unit_FreePromotions WHERE UnitType = 'UNIT_MODERN_ARMOR';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_JAPAN_TYPE90', 		'PROMOTION_ARMOR_PLATING_1';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_JAPAN_TYPE90', 		'PROMOTION_JAPAN_GSDF';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_JAPAN_TYPE89', 		PromotionType
FROM Unit_FreePromotions WHERE UnitType = 'UNIT_MECHANIZED_INFANTRY';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_JAPAN_TYPE89', 		'PROMOTION_FIELD_WORKS_3';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_JAPAN_TYPE89', 		'PROMOTION_JAPAN_GSDF';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_JAPAN_MITSUBISHI_X2', 		'PROMOTION_ANTI_AIR';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_JAPAN_MITSUBISHI_X2', 		'PROMOTION_AIR_MISFIRE';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_JAPAN_MITSUBISHI_X2', 		'PROMOTION_ANTI_HELICOPTER';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_JAPAN_MITSUBISHI_X2', 		'PROMOTION_JAPAN_GSDF';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_JAPAN_MODERN_INF', 		PromotionType
FROM Unit_FreePromotions WHERE UnitType = 'UNIT_MODERN_INFANTRY';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_JAPAN_MODERN_INF', 		'PROMOTION_JAPAN_GSDF';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_JAPAN_AH64J', 		PromotionType
FROM Unit_FreePromotions WHERE UnitType = 'UNIT_HELICOPTER_GUNSHIP';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_JAPAN_AH64J', 		'PROMOTION_NAVAL_MISFIRE';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_JAPAN_AH64J', 		'PROMOTION_CAN_MOVE_AFTER_ATTACKING';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_JAPAN_AH64J', 		'PROMOTION_ONLY_DEFENSIVE';

INSERT INTO Unit_FreePromotions 	
		(UnitType, 				PromotionType)
SELECT	'UNIT_JAPAN_AH64J', 		'PROMOTION_HOVER_UNIT';

--------------------------------------------------------------------------------------------------------------------------
-- Civilization_UnitClassOverrides 
--------------------------------------------------------------------------------------------------------------------------	
INSERT INTO Civilization_UnitClassOverrides 
		(CivilizationType, 					UnitClassType, 				UnitType)
VALUES	('CIVILIZATION_MODERN_JAPAN', 	'UNITCLASS_MODERN_ARMOR', 		'UNIT_JAPAN_TYPE90'),
		('CIVILIZATION_MODERN_JAPAN', 	'UNITCLASS_JET_FIGHTER', 		'UNIT_JAPAN_MITSUBISHI_X2'),		
		('CIVILIZATION_MODERN_JAPAN', 	'UNITCLASS_MECHANIZED_INFANTRY', 'UNIT_JAPAN_TYPE89'),
		('CIVILIZATION_MODERN_JAPAN', 	'UNITCLASS_HELICOPTER_GUNSHIP', 		'UNIT_JAPAN_AH64J'),
		('CIVILIZATION_MODERN_JAPAN', 	'UNITCLASS_MODERN_INFANTRY', 	'UNIT_JAPAN_MODERN_INF'),
		('CIVILIZATION_MODERN_JAPAN', 	'UNITCLASS_LONGSWORDSMAN', 	'UNIT_JAPANESE_SAMURAI'),
		('CIVILIZATION_MODERN_JAPAN', 	'UNITCLASS_LONGSWORDSMAN', 	'UNIT_JAPANESE_ZERO');

-- Traits
--------------------------------------------------------------------------------------------------------------------------	
INSERT INTO Traits 
		(Type, 						Description, 						ShortDescription,		FightWellDamaged,		CombatBonusVsLargerCiv,		StaysAliveZeroCities)
VALUES	('TRAIT_KAMI_NO_ISHI', 	'TXT_KEY_TRAIT_KAMI_NO_ISHI', 	'TXT_KEY_TRAIT_KAMI_NO_ISHI_SHORT',		'true',		'25',		'true');

	