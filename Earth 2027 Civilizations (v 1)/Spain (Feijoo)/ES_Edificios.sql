-- Edificios propios de España. Los dos copian el edificio del juego al que sustituyen, con los valores que tenga al cargar el mod, y cambian solo lo que se indica.
-- Son de la misma clase que el original: lo que dependa de tener hoteles o puertos maritimos (centro de visitantes, politicas...) los cuenta igual.

-- Parador: sustituye al hotel (BUILDING_HOTEL). +2 de cultura, +2 de oro y cuesta una sexta parte menos
INSERT INTO Buildings (Type, Description, Civilopedia, Strategy, Help, Cost, IconAtlas, PortraitIndex,
    BuildingClass, GoldMaintenance, PrereqTech, ObsoleteTech, FreeStartEra, MaxStartEra, NeverCapture, ConquestProb, HurryCostModifier,
    MinAreaSize, DisplayPosition, Water, River, FreshWater, Happiness, SpecialistType, SpecialistCount, GreatWorkSlotType, GreatWorkCount,
    LandmarksTourismPercent, GreatWorksTourismModifier, ArtDefineTag, ArtInfoEraVariation)
SELECT 'BUILDING_ES_PARADOR', 'TXT_KEY_BUILDING_ES_PARADOR', 'TXT_KEY_BUILDING_ES_PARADOR_PEDIA', 'TXT_KEY_BUILDING_ES_PARADOR_STRATEGY', 'TXT_KEY_BUILDING_ES_PARADOR_HELP', Cost * 5 / 6, 'MODERN_SPAIN_BUILDING_ATLAS', 0,
    BuildingClass, GoldMaintenance, PrereqTech, ObsoleteTech, FreeStartEra, MaxStartEra, NeverCapture, ConquestProb, HurryCostModifier,
    MinAreaSize, DisplayPosition, Water, River, FreshWater, Happiness, SpecialistType, SpecialistCount, GreatWorkSlotType, GreatWorkCount,
    LandmarksTourismPercent, GreatWorksTourismModifier, ArtDefineTag, ArtInfoEraVariation
FROM Buildings WHERE Type = 'BUILDING_HOTEL';

INSERT INTO Building_Flavors (BuildingType, FlavorType, Flavor)
SELECT 'BUILDING_ES_PARADOR', FlavorType, Flavor FROM Building_Flavors WHERE BuildingType = 'BUILDING_HOTEL';
INSERT INTO Building_ClassesNeededInCity (BuildingType, BuildingClassType)
SELECT 'BUILDING_ES_PARADOR', BuildingClassType FROM Building_ClassesNeededInCity WHERE BuildingType = 'BUILDING_HOTEL';
INSERT INTO Building_PrereqBuildingClasses (BuildingType, BuildingClassType, NumBuildingNeeded)
SELECT 'BUILDING_ES_PARADOR', BuildingClassType, NumBuildingNeeded FROM Building_PrereqBuildingClasses WHERE BuildingType = 'BUILDING_HOTEL';
INSERT INTO Building_ResourceQuantityRequirements (BuildingType, ResourceType, Cost)
SELECT 'BUILDING_ES_PARADOR', ResourceType, Cost FROM Building_ResourceQuantityRequirements WHERE BuildingType = 'BUILDING_HOTEL';
INSERT INTO Building_YieldModifiers (BuildingType, YieldType, Yield)
SELECT 'BUILDING_ES_PARADOR', YieldType, Yield FROM Building_YieldModifiers WHERE BuildingType = 'BUILDING_HOTEL';
INSERT INTO Building_SeaResourceYieldChanges (BuildingType, YieldType, Yield)
SELECT 'BUILDING_ES_PARADOR', YieldType, Yield FROM Building_SeaResourceYieldChanges WHERE BuildingType = 'BUILDING_HOTEL';
INSERT INTO Building_LakePlotYieldChanges (BuildingType, YieldType, Yield)
SELECT 'BUILDING_ES_PARADOR', YieldType, Yield FROM Building_LakePlotYieldChanges WHERE BuildingType = 'BUILDING_HOTEL';
INSERT INTO Building_FeatureYieldChanges (BuildingType, FeatureType, YieldType, Yield)
SELECT 'BUILDING_ES_PARADOR', FeatureType, YieldType, Yield FROM Building_FeatureYieldChanges WHERE BuildingType = 'BUILDING_HOTEL';
INSERT INTO Building_YieldChanges (BuildingType, YieldType, Yield)
SELECT 'BUILDING_ES_PARADOR', YieldType, Yield FROM Building_YieldChanges WHERE BuildingType = 'BUILDING_HOTEL' AND YieldType NOT IN ('YIELD_CULTURE', 'YIELD_GOLD');
INSERT INTO Building_YieldChanges (BuildingType, YieldType, Yield)
SELECT 'BUILDING_ES_PARADOR', 'YIELD_CULTURE', 2 + IFNULL((SELECT SUM(Yield) FROM Building_YieldChanges WHERE BuildingType = 'BUILDING_HOTEL' AND YieldType = 'YIELD_CULTURE'), 0);
INSERT INTO Building_YieldChanges (BuildingType, YieldType, Yield)
SELECT 'BUILDING_ES_PARADOR', 'YIELD_GOLD', 2 + IFNULL((SELECT SUM(Yield) FROM Building_YieldChanges WHERE BuildingType = 'BUILDING_HOTEL' AND YieldType = 'YIELD_GOLD'), 0);

-- Astillero de Navantia: sustituye al puerto maritimo (BUILDING_SEAPORT). +25 % de produccion de barcos en vez del 15 %, +2 de produccion y 10 de experiencia para los barcos
INSERT INTO Buildings (Type, Description, Civilopedia, Strategy, Help, Cost, IconAtlas, PortraitIndex,
    BuildingClass, GoldMaintenance, PrereqTech, ObsoleteTech, FreeStartEra, MaxStartEra, NeverCapture, ConquestProb, HurryCostModifier,
    MinAreaSize, DisplayPosition, Water, River, FreshWater, Happiness, SpecialistType, SpecialistCount, GreatWorkSlotType, GreatWorkCount,
    LandmarksTourismPercent, GreatWorksTourismModifier, ArtDefineTag, ArtInfoEraVariation)
SELECT 'BUILDING_ES_NAVANTIA', 'TXT_KEY_BUILDING_ES_NAVANTIA', 'TXT_KEY_BUILDING_ES_NAVANTIA_PEDIA', 'TXT_KEY_BUILDING_ES_NAVANTIA_STRATEGY', 'TXT_KEY_BUILDING_ES_NAVANTIA_HELP', Cost, 'MODERN_SPAIN_BUILDING_ATLAS', 1,
    BuildingClass, GoldMaintenance, PrereqTech, ObsoleteTech, FreeStartEra, MaxStartEra, NeverCapture, ConquestProb, HurryCostModifier,
    MinAreaSize, DisplayPosition, Water, River, FreshWater, Happiness, SpecialistType, SpecialistCount, GreatWorkSlotType, GreatWorkCount,
    LandmarksTourismPercent, GreatWorksTourismModifier, ArtDefineTag, ArtInfoEraVariation
FROM Buildings WHERE Type = 'BUILDING_SEAPORT';

INSERT INTO Building_Flavors (BuildingType, FlavorType, Flavor)
SELECT 'BUILDING_ES_NAVANTIA', FlavorType, Flavor FROM Building_Flavors WHERE BuildingType = 'BUILDING_SEAPORT';
INSERT INTO Building_ClassesNeededInCity (BuildingType, BuildingClassType)
SELECT 'BUILDING_ES_NAVANTIA', BuildingClassType FROM Building_ClassesNeededInCity WHERE BuildingType = 'BUILDING_SEAPORT';
INSERT INTO Building_PrereqBuildingClasses (BuildingType, BuildingClassType, NumBuildingNeeded)
SELECT 'BUILDING_ES_NAVANTIA', BuildingClassType, NumBuildingNeeded FROM Building_PrereqBuildingClasses WHERE BuildingType = 'BUILDING_SEAPORT';
INSERT INTO Building_ResourceQuantityRequirements (BuildingType, ResourceType, Cost)
SELECT 'BUILDING_ES_NAVANTIA', ResourceType, Cost FROM Building_ResourceQuantityRequirements WHERE BuildingType = 'BUILDING_SEAPORT';
INSERT INTO Building_YieldModifiers (BuildingType, YieldType, Yield)
SELECT 'BUILDING_ES_NAVANTIA', YieldType, Yield FROM Building_YieldModifiers WHERE BuildingType = 'BUILDING_SEAPORT';
INSERT INTO Building_SeaResourceYieldChanges (BuildingType, YieldType, Yield)
SELECT 'BUILDING_ES_NAVANTIA', YieldType, Yield FROM Building_SeaResourceYieldChanges WHERE BuildingType = 'BUILDING_SEAPORT';
INSERT INTO Building_LakePlotYieldChanges (BuildingType, YieldType, Yield)
SELECT 'BUILDING_ES_NAVANTIA', YieldType, Yield FROM Building_LakePlotYieldChanges WHERE BuildingType = 'BUILDING_SEAPORT';
INSERT INTO Building_FeatureYieldChanges (BuildingType, FeatureType, YieldType, Yield)
SELECT 'BUILDING_ES_NAVANTIA', FeatureType, YieldType, Yield FROM Building_FeatureYieldChanges WHERE BuildingType = 'BUILDING_SEAPORT';
INSERT INTO Building_YieldChanges (BuildingType, YieldType, Yield)
SELECT 'BUILDING_ES_NAVANTIA', YieldType, Yield FROM Building_YieldChanges WHERE BuildingType = 'BUILDING_SEAPORT' AND YieldType NOT IN ('YIELD_PRODUCTION');
INSERT INTO Building_YieldChanges (BuildingType, YieldType, Yield)
SELECT 'BUILDING_ES_NAVANTIA', 'YIELD_PRODUCTION', 2 + IFNULL((SELECT SUM(Yield) FROM Building_YieldChanges WHERE BuildingType = 'BUILDING_SEAPORT' AND YieldType = 'YIELD_PRODUCTION'), 0);
INSERT INTO Building_DomainProductionModifiers (BuildingType, DomainType, Modifier)
VALUES ('BUILDING_ES_NAVANTIA', 'DOMAIN_SEA', 25);
INSERT INTO Building_DomainFreeExperiences (BuildingType, DomainType, Experience)
VALUES ('BUILDING_ES_NAVANTIA', 'DOMAIN_SEA', 10);

INSERT INTO Civilization_BuildingClassOverrides (CivilizationType, BuildingClassType, BuildingType)
VALUES ('CIVILIZATION_MODERN_SPAIN', 'BUILDINGCLASS_HOTEL', 'BUILDING_ES_PARADOR');
INSERT INTO Civilization_BuildingClassOverrides (CivilizationType, BuildingClassType, BuildingType)
VALUES ('CIVILIZATION_MODERN_SPAIN', 'BUILDINGCLASS_SEAPORT', 'BUILDING_ES_NAVANTIA');
