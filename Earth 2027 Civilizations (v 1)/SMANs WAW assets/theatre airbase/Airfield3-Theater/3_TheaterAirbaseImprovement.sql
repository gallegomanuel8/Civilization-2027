----------------------------------------------------------
-- ArtDefine Landmarks
----------------------------------------------------------
INSERT INTO ArtDefine_LandmarkTypes(Type,			LandmarkType,	FriendlyName)
SELECT 'ART_DEF_IMPROVEMENT_SMAN_THEATER_AIRBASE', 'Improvement',	'Airbase';

INSERT INTO ArtDefine_Landmarks(Era, State, Scale, ImprovementType, LayoutHandler, ResourceType, Model, TerrainContour, Tech)
SELECT 'Any', 'UnderConstruction', 1.25, 'ART_DEF_IMPROVEMENT_SMAN_THEATER_AIRBASE', 'SNAPSHOT', 'ART_DEF_RESOURCE_ALL', 'Airfield_Era2_HB.fxsxml', 1, 'TECH_ROCKETRY' UNION ALL
SELECT 'Any', 'Constructed',       1.25, 'ART_DEF_IMPROVEMENT_SMAN_THEATER_AIRBASE', 'SNAPSHOT', 'ART_DEF_RESOURCE_ALL', 'Airfield_Era2.fxsxml',    1, 'TECH_ROCKETRY';
--SELECT 'Any', 'Pillaged',          1.25, 'ART_DEF_IMPROVEMENT_SMAN_THEATER_AIRBASE', 'SNAPSHOT', 'ART_DEF_RESOURCE_ALL', 'Airfield_Era2_PL.fxsxml', 1, 'TECH_ROCKETRY';

INSERT INTO ArtDefine_StrategicView(StrategicViewType, TileType, Asset)
SELECT 'ART_DEF_IMPROVEMENT_SMAN_THEATER_AIRBASE', 'Improvement', 'SV_WAW_Airbase.dds';


----------------------------------------------------------
-- Improvements
----------------------------------------------------------
INSERT INTO Improvements (Type,			Description,								Civilopedia,											Help,													ArtDefineTag,									RequiresFlatlands,	BuildableOnResources,	Permanent,	DestroyedWhenPillaged,	DefenseModifier,	OutsideBorders,		IgnoreOwnership,	NoTwoAdjacent,	PortraitIndex,	IconAtlas) VALUES
('IMPROVEMENT_SMAN_THEATER_AIRBASE',	'TXT_KEY_IMPROVEMENT_SMAN_THEATER_AIRBASE',	'TXT_KEY_CIV5_IMPROVEMENT_SMAN_THEATER_AIRBASE_TEXT',	'TXT_KEY_CIV5_IMPROVEMENT_SMAN_THEATER_AIRBASE_HELP',	'ART_DEF_IMPROVEMENT_SMAN_THEATER_AIRBASE',		1,					1,						0,			0,						33,					0,					1,					0,				15,				'WAW_IMPROVEMENTS_ATLAS'	);

INSERT INTO Improvement_ValidTerrains (ImprovementType, TerrainType) VALUES ('IMPROVEMENT_SMAN_THEATER_AIRBASE',			'TERRAIN_GRASS' );
INSERT INTO Improvement_ValidTerrains (ImprovementType, TerrainType) VALUES ('IMPROVEMENT_SMAN_THEATER_AIRBASE',			'TERRAIN_PLAINS');
INSERT INTO Improvement_ValidTerrains (ImprovementType, TerrainType) VALUES ('IMPROVEMENT_SMAN_THEATER_AIRBASE',			'TERRAIN_DESERT');
INSERT INTO Improvement_ValidTerrains (ImprovementType, TerrainType) VALUES ('IMPROVEMENT_SMAN_THEATER_AIRBASE',			'TERRAIN_TUNDRA');
INSERT INTO Improvement_ValidTerrains (ImprovementType, TerrainType) VALUES ('IMPROVEMENT_SMAN_THEATER_AIRBASE',			'TERRAIN_SNOW'	);

INSERT INTO Improvement_Flavors (	ImprovementType,						FlavorType,				Flavor) 
							SELECT	'IMPROVEMENT_SMAN_THEATER_AIRBASE',	'FLAVOR_OFFENSE',		25 UNION ALL
							SELECT	'IMPROVEMENT_SMAN_THEATER_AIRBASE',	'FLAVOR_DEFENSE',		15 UNION ALL
							SELECT	'IMPROVEMENT_SMAN_THEATER_AIRBASE',	'FLAVOR_AIR_CARRIER',	33;

INSERT INTO Improvement_Yields (ImprovementType,					YieldType,			Yield) 
					SELECT		'IMPROVEMENT_SMAN_THEATER_AIRBASE',	'YIELD_SCIENCE',	1	UNION ALL
					SELECT		'IMPROVEMENT_SMAN_THEATER_AIRBASE',	'YIELD_FAITH',		2;

----------------------------------------------------------
-- Builds
----------------------------------------------------------
INSERT INTO Builds	(Type,								PrereqTech,		ImprovementType,						Description,							Help,										Recommendation,								EntityEvent,				HotKey,		OrderPriority,	CtrlDown,	Time,	IconIndex,	IconAtlas			) VALUES
					('BUILD_SMAN_THEATER_AIRBASE',		'TECH_ROCKETRY',	'IMPROVEMENT_SMAN_THEATER_AIRBASE',	'TXT_KEY_BUILD_SMAN_THEATER_AIRBASE',	'TXT_KEY_BUILD_SMAN_THEATER_AIRBASE_HELP',	'TXT_KEY_BUILD_SMAN_THEATER_AIRBASE_REC',	'ENTITY_EVENT_BUILD',		'KB_G',		10,				1,			1000,	7,			'WAW_IMPROVEMENTS_ACTION_ATLAS'	);


INSERT INTO BuildFeatures (	BuildType,						FeatureType,		PrereqTech,				Time,	Remove) 
					SELECT	'BUILD_SMAN_THEATER_AIRBASE',	'FEATURE_JUNGLE',	'TECH_BRONZE_WORKING',	700,	1	UNION ALL
					SELECT	'BUILD_SMAN_THEATER_AIRBASE',	'FEATURE_FOREST',	'TECH_MINING',			400,	1	UNION ALL
					SELECT	'BUILD_SMAN_THEATER_AIRBASE',	'FEATURE_MARSH',	'TECH_MASONRY',			600,	1;


INSERT INTO Unit_Builds (UnitType, BuildType) VALUES ('UNIT_WORKER', 'BUILD_SMAN_THEATER_AIRBASE');
				

----------------------------------------------------------
-- Text Keys
----------------------------------------------------------
INSERT INTO Language_en_US (Tag, Text) VALUES ( 'TXT_KEY_IMPROVEMENT_SMAN_THEATER_AIRBASE', 'Theater Airbase' );
INSERT INTO Language_en_US (Tag, Text) VALUES ( 'TXT_KEY_CIV5_IMPROVEMENT_SMAN_THEATER_AIRBASE', 'Theater Airbase' );
INSERT INTO Language_en_US (Tag, Text) VALUES ( 'TXT_KEY_CIV5_IMPROVEMENT_SMAN_THEATER_AIRBASE_HELP', 'Permits up to eight air units to be based on the tile. Provides a 33% defensive bonus to Units in non-enemy tiles.');
INSERT INTO Language_en_US (Tag, Text) VALUES ( 'TXT_KEY_CIV5_IMPROVEMENT_SMAN_THEATER_AIRBASE_TEXT', 'The Theater Airbase is a special Tile Improvement that allows you to station aircraft away from Cities or Aircraft Carriers. It becomes available at the discovery of Rocketry, and allow stationing up to 8 Units (Bombers, Fighters and Jet Fighters. No Missiles or Stealth Bombers).[NEWLINE][NEWLINE]Strategic Airbases may be constructed in your own territory or in unowned Desert, Grass, Plains, Snow, and Tundra Tiles.[NEWLINE][NEWLINE]Theater Airbases do not increase a hex`s productivity or provide access to a Resource. Instead, they permit stationing of aircraft, and also improve a hex`s defensive bonus by 33%. However, they do not provide a defensive bonus to Units in enemy territory.[NEWLINE][NEWLINE]You may build a Theater Airbase in another Civilization`s territory if you are on the same team or if you have an Open Borders Agreement. You may also station aircraft in those Airstrips on foreign soil. If your Open Borders Agreement is subsequently cancelled or expires, or you become involved in a war with this Civ, then those aircraft will be destroyed.' );
INSERT INTO Language_en_US (Tag, Text) VALUES ( 'TXT_KEY_CIV5_IMPROVEMENT_SMAN_THEATER_AIRBASE_TITLE1', 'Technology Required' );
INSERT INTO Language_en_US (Tag, Text) VALUES ( 'TXT_KEY_CIV5_IMPROVEMENT_SMAN_THEATER_AIRBASE_TITLE2', 'Where It Can Be Constructed' );
INSERT INTO Language_en_US (Tag, Text) VALUES ( 'TXT_KEY_CIV5_IMPROVEMENT_SMAN_THEATER_AIRBASE_TITLE3', 'Yield Effect' );
INSERT INTO Language_en_US (Tag, Text) VALUES ( 'TXT_KEY_CIV5_IMPROVEMENT_SMAN_THEATER_AIRBASE_TITLE4', 'Resource Accessed' );

INSERT INTO Language_en_US (Tag, Text) VALUES ( 'TXT_KEY_BUILD_SMAN_THEATER_AIRBASE', 'Construct [LINK=IMPROVEMENT_SMAN_THEATER_AIRBASE]Theater Airbase[\LINK]' );
INSERT INTO Language_en_US (Tag, Text) VALUES ( 'TXT_KEY_BUILD_SMAN_THEATER_AIRBASE_HELP', 'Permits up to eight air units to be based on the tile. +33% [ICON_STRENGTH] Defensive Strength for any Unit stationed in this Tile.' );
INSERT INTO Language_en_US (Tag, Text) VALUES ( 'TXT_KEY_BUILD_SMAN_THEATER_AIRBASE_REC', 'Improve the [ICON_STRENGTH] Defense of any military unit stationed in this tile.' );
