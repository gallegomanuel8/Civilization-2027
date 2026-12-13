-- Improvement Airbase / Manage Airfield Units
-- Author: sman1975
-- DateCreated: 12/16/2018 5:32:16 PM
--------------------------------------------------------------

print("Loading `Airfield Management Script`")


local g_bDebugPrint = false																	-- Global to turn verbose debug messages on/off

local gCityAirStandardCapacity = GameDefines.BASE_CITY_AIR_STACKING							-- Get "standard" city stack number
gAirports = {}
for row in DB.Query("SELECT ID, AirModifier FROM Buildings WHERE AirModifier != 0") do		-- Build a global table of buildings that adjust the number of air units in a city
    gAirports[row.ID] = row.AirModifier
end


local iAirstripImprovement = GameInfoTypes.IMPROVEMENT_SMAN_TACTICAL_AIRSTRIP				-- Relevant airfield improvement IDs
local iAirfieldImprovement = GameInfoTypes.IMPROVEMENT_SMAN_STRATEGIC_AIRFIELD
local iAirbaseImprovement = GameInfoTypes.IMPROVEMENT_SMAN_THEATER_AIRBASE

local iAirstripUnit = GameInfoTypes.UNIT_SMAN_TACTICAL_AIRSTRIP								-- Relevant airfield unit IDs
local iAirfieldUnit = GameInfoTypes.UNIT_SMAN_STRATEGIC_AIRFIELD
local iAirbaseUnit = GameInfoTypes.UNIT_SMAN_THEATER_AIRBASE

local g_bHasCanSaveFired = false															-- Global to help manage a single pass-thru on CanSaveUnit event processing


-- ==================================================================================================================================
--		Support Functions
-- ==================================================================================================================================

function dPrint(sPrintString)																-- Conditional print function
	if g_bDebugPrint then																	-- If the global setting is "verbose print", then...
		print(sPrintString)																	-- Print the passed-in string
	end
end


function AddAirfieldNotification(iKey, pPlayer, sHeader, sMessage, iDisplayUnitType, x, y)	-- Inform human player if one of their Airfields is destroyed	
	if pPlayer:IsHuman() then																-- Only send notifications to human players about their own airfields
		if iKey == 1 then																	-- The airfield unit was created
			pPlayer:AddNotification(NotificationTypes.NOTIFICATION_GREAT_PERSON_ACTIVE_PLAYER, sMessage, sHeader, x, y, iDisplayUnitType, -1)
		elseif iKey == 2 then																-- The airfield unit was destroyed
			pPlayer:AddNotification(NotificationTypes.NOTIFICATION_UNIT_DIED, sMessage, sHeader, x, y, iDisplayUnitType, -1)
		end
	end
end


function GetAirfieldUnitType(iImprovementID)												-- Returns the Airfield Unit type, based on the improvementID
	local iReturnType = -1																	-- Default return -1 (NOT an airfield improvement)
	if (iImprovementID == iAirstripImprovement) then										-- If this is an Airstrip TI, then set spawn unit to Airstrip Unit, etc.
		iReturnType = iAirstripUnit															-- Airstrip TI spawns Airstrip unit (flight)
	elseif (iImprovementID == iAirfieldImprovement) then
		iReturnType = iAirfieldUnit															-- Airfield TI spawns Airfield unit (radar)
	elseif (iImprovementID == iAirbaseImprovement) then
		iReturnType = iAirbaseUnit															-- Airbase TI spawns Airbase unit (rocketry)
	end
	return iReturnType
end


function IsImprovementAirfield(iImprovementType)
	if ( iImprovementType == iAirstripImprovement ) or ( iImprovementType == iAirfieldImprovement ) or ( iImprovementType == iAirbaseImprovement ) then 
		return true
	else
		return false
	end
end


function IsUnitAirfield(iUnitType)
	if ( iUnitType == iAirstripUnit ) or ( iUnitType == iAirfieldUnit ) or ( iUnitType == iAirbaseUnit ) then 
		return true
	else
		return false
	end
end
-- ==================================================================================================================================
-- ==================================================================================================================================


-- ==================================================================================================================================
--		Airfield destroyed (by combat) Functions
-- ==================================================================================================================================

function OnCanSaveKilledAirbaseUnit(iPlayerID, iUnitID)										-- Function fires (twice, usually) when any unit is killed - only used here to destroy the associate TI for the destroyed airfield unit
	if g_bHasCanSaveFired then																-- Boolean test - if unit has underwent this function already?
		g_bHasCanSaveFired = false															-- If so, then set global point to false (for next unit) 
		return																				-- Exit early
	end
	g_bHasCanSaveFired = true																-- Since this is first pass thru function, set boolean global to true, meaning we've "processed" this unit the first time; goal is to only use this function once

	local pPlayer = Players[iPlayerID]														-- Set up the active player pointer
	local pKilledUnit = pPlayer:GetUnitByID(iUnitID)										-- Get the unit pointer, based on the unit instance ID
	local iKilledUnitType = pKilledUnit:GetUnitType()										-- Get the type of unit - we're only interested in Airfields

	--dPrint("OnCanSaveKilledUnit. Player: " .. pPlayer:GetCivilizationShortDescription() .. "    Unit: " .. iUnitID .. "    Type: " .. pKilledUnit:GetName())
	
	--if (iKilledUnitType == iAirstripUnit) or (iKilledUnitType == iAirfieldUnit) or (iKilledUnitType == iAirbaseUnit) then		-- If the unit in question is an airstrip of any kind, then...		

	if IsUnitAirfield(iKilledUnitType) then
		dPrint("OnCanSaveKilledUnit. Player: " .. pPlayer:GetCivilizationShortDescription() .. "    Unit: " .. iUnitID .. "    Type: " .. pKilledUnit:GetName())
		--print("Killed unit was an airstrip type")

		local x = pKilledUnit:GetX()														-- Get the X location for the unit
		local y = pKilledUnit:GetY()														-- Get the Y location for the unit		
		local pKilledPlot = Map.GetPlot(x, y)												-- Get the plot pointer for X/Y
		
		-- The improvement will be a non-airfield by now - if the airfield unit is being killed by a worker replacing an airfield with a different TI		
		
		--if (pKilledPlot:GetImprovementType() == iAirstripImprovement) or (pKilledPlot:GetImprovementType() == iAirfieldImprovement)		-- If current improvement is any kind of airfield, then... - fires when killed by enemies - if airfield is removed by being replaced with a different TI, this won't fire
		--	or (pKilledPlot:GetImprovementType() == iAirbaseImprovement) then				-- Needed in case airfield is destroyed by a replacing TI - if this is so, then DON'T clear the plot

		if IsImprovementAirfield(pKilledPlot:GetImprovementType()) then
			
			print("Removing airfield TI")
			
			pKilledPlot:SetImprovementType(-1)												-- Remove any airfield improvement from this plot						
		end
	end	
end
GameEvents.CanSaveUnit.Add(OnCanSaveKilledAirbaseUnit)
-- ==================================================================================================================================
-- ==================================================================================================================================


-- ==================================================================================================================================
--		Rebasing Functions - primarily from LeeS' spectacular UnitSpawnHandler script
-- ==================================================================================================================================
------------------------------------------------------------------------------------------------------
--	CalculateCityAirCapacity determines the total Air Unit capacity of the city
--	it returns that calculated value as an integer
-----------------------------------------------------------------------------------------------------
function CalculateCityAirCapacity(pCity)	
    local iCityAirCapacity = gCityAirStandardCapacity or 0
	    
    for iBuilding, iAirModifier in pairs(gAirports) do
        if (pCity:IsHasBuilding(iBuilding)) then
            iCityAirCapacity = iCityAirCapacity + iAirModifier
        end
    end

    dPrint(pCity:GetName() .. ": Total air capacity calculated is " .. iCityAirCapacity .. " Air Units")
    return iCityAirCapacity
end

------------------------------------------------------------------------------------------------------
--CalculateNumberAirUnits calculates the number of Air Units already occupying a specified plot
--	it returns that calculated value as an integer
-----------------------------------------------------------------------------------------------------
function CalculateNumberAirUnits(pCity)
	local iNumberAirUnits = 0
	local x = pCity:GetX()
	local y = pCity:GetY()
	local pCityPlot = Map.GetPlot(x, y)
	for i = 0, pCityPlot:GetNumUnits() do
		local pPlotUnit = pCityPlot:GetUnit(i)
		if pPlotUnit then
			if pPlotUnit:GetDomainType() == GameInfoTypes.DOMAIN_AIR then
				iNumberAirUnits = iNumberAirUnits + 1
			end
		end
	end
	dPrint("Total number of air units in " .. pCity:GetName() .. "  (Location: " .. pCityPlot:GetX() .. " / " .. pCityPlot:GetY() .. ")  is: " .. iNumberAirUnits)
	return iNumberAirUnits
end
-- ==================================================================================================================================
-- ==================================================================================================================================


-- ==================================================================================================================================
--		Manage dismantling invalid airfields - if they are resting on non-Airfield TIs or no TI at all
-- ==================================================================================================================================

function FindEmptyCity(pPlayer)																-- Returns a city that can accept an aircraft, or nil if none available	
	for pCity in pPlayer:Cities() do														-- Loop thru all pPlayer's cities
		 local iTotalCapacity = CalculateCityAirCapacity(pCity)								-- Get loop city's total air unit capacity
		 local iTotalNumber = CalculateNumberAirUnits(pCity)								-- Get loop city's current number of units
		 if iTotalNumber < iTotalCapacity then												-- If the total is less than the max, then...
			return pCity																	-- Return loop city as the city pointer
		end																					
	end																						-- End of city loop; if we reach here, we didn't find a city with spare capacity, so....
	return nil																				-- Return a city pointer with nil value
end


function DismantleAirfield(pPlayer, pUnit, pAirfieldPlot)									-- Properly relocates aircraft, then deletes airfield unit
	local iUnitCount = pAirfieldPlot:GetNumUnits() or 0										-- How many units (of any kind) are there?
	local iRelocatedCount = 0																-- Tally of air units successfully relocated
	local iUnrelocatedCount = 0																-- Tally of air units not successfully relocated	
	local iAirfieldX = pUnit:GetX()															-- Location of the Airfield Plot
	local iAirfieldY = pUnit:GetY() 
	local tAirUnits = {}																	-- Table for keeping air unit pointers

	if iUnitCount > 0 then																	-- If there are more than 0 units, then (should always be true, due to airfield unit)
		dPrint("DismantleAirfield.  Units to process: " .. iUnitCount)		
		for i = 0, iUnitCount - 1, 1 do														-- Loop thru all units on this plot
			local pPlotUnit = pAirfieldPlot:GetUnit( i )									-- Get the Unit pointer for unit 'i'			
			dPrint("================ i: " .. i)		
			if pPlotUnit then																-- If the unit pointer is valid, then...
				if pPlotUnit:GetTransportUnit() == pUnit then								-- If the pPlotUnit is cargo of pUnit, then...  (unit belongs to the airfield unit)							
					dPrint("Unit: " .. pPlotUnit:GetName() .. " (" ..pPlotUnit:GetID() .. ") is an air unit belonging to this airfield.  Adding to table..." )
					tAirUnits[#tAirUnits + 1] = pPlotUnit									-- Add this unit's pointer to the AirUnits table
				end			
			end
		end																					-- end i loop
		--dPrint("Air Unit Table Size: " .. #tAirUnits)
		
		for i = 1, #tAirUnits, 1 do															-- Loop thru all units on this plot
			local pRelocationCity = FindEmptyCity(pPlayer)									-- Find a city with spare air unit capacity
			if pRelocationCity then															-- If there is such a city, then
				local iOldX = tAirUnits[i]:GetX()											-- Get old X location for debug
				local iOldY = tAirUnits[i]:GetY()											-- Get old X location for debug
				local x = pRelocationCity:GetX()											-- Get new city X location for jumping
				local y = pRelocationCity:GetY()											-- Get new city Y location for jumping
				tAirUnits[i]:SetXY(x,y)														-- Physically relocate the unit to the new city's X/Y
				iRelocatedCount = iRelocatedCount + 1										-- Bump relocated unit count
				dPrint("Relocating Unit " .. tAirUnits[i]:GetName() .. " to " .. pRelocationCity:GetName() .. ".   Old Location: " .. iOldX .. " / " .. iOldY .. ",   New Location: " .. x .. " / " .. y)					
			else
				iUnrelocatedCount = iUnrelocatedCount + 1									-- Bump unrelocated unit count
			end
		end																					-- end i loop
	end

	local sHeader = pPlayer:GetCivilizationShortDescription() .. " dismantled a " .. pUnit:GetName()	-- Build Notification strings
	local sMessage = pPlayer:GetCivilizationShortDescription() .. " has dismantled a " .. pUnit:GetName() .. "."	
	if iRelocatedCount > 0 then
		sMessage = sMessage .. "  They managed to relocate " .. iRelocatedCount .. " aircraft."
	end
	if iUnrelocatedCount > 0 then
		sMessage = sMessage .. "  Unfortunately, " .. iUnrelocatedCount .. " aircraft could not be relocated and were lost."
	end	
	AddAirfieldNotification(2, pPlayer, sHeader, sMessage, pUnit:GetUnitType(), iAirfieldX, iAirfieldY)	-- Send Notification

	pUnit:Kill()																			-- Remove the Airfield unit from the map, along with all unrelocated planes
end


function TestForAirfieldImprovements(playerID)												-- Look through all unts, check airfields to see if they're resting on airfield improvements
	pPlayer = Players[playerID]																-- Set active player pointer
	if pPlayer then																			-- If valid, then...
		if (pPlayer:IsAlive()) then															-- If player is alive (one would hope...), then...
			for pUnit in pPlayer:Units() do													-- Loop thru all active player's units
				local iUnitType = pUnit:GetUnitType() or -1									-- Get the unit type				
				if IsUnitAirfield(iUnitType) then											-- If the unit is an airfield, then...
					local pUnitPlot = pUnit:GetPlot()										-- Get the unit's plot
					if pUnitPlot then														-- Is the plot valid?						
						local iImprovementType = pUnitPlot:GetImprovementType()				-- Get the improvement type at unit's plot
						if not IsImprovementAirfield(iImprovementType) then					-- Here we have an airfield unit on a non-airfield improvement (no improvement/improvement under construction = -1)
							dPrint(pUnit:GetName() .. " at location " .. pUnit:GetX() .. " / " .. pUnit:GetY() .. " is no longer on an airfield TI.  Dismantling...")
							DismantleAirfield(pPlayer, pUnit, pUnitPlot)					-- Delete the airfield unit, attempt to relocate aircraft
						end
					end
				end
			end
		end
	end
end
GameEvents.PlayerDoTurn.Add( TestForAirfieldImprovements )

-- ==================================================================================================================================
-- ==================================================================================================================================


-- ==================================================================================================================================
--	Airfield Improvement/Unit Creation Function
-- ==================================================================================================================================

GameEvents.BuildFinished.Add(																-- Function fires every time an improvement completes
function( playerID, x, y, improvementID )										
	local pPlayer = Players[ playerID ]														-- Set up the active player pointer
	if pPlayer and pPlayer:IsEverAlive() then												-- If there is an active player, and it was ever alive, then...			
		local iAirfieldUnitType = GetAirfieldUnitType(improvementID)						-- Get airfield type, or -1 if not an airfield TI (which would be true in almost all cases)
		
		if ( iAirfieldUnitType > -1 ) then													-- If the unit to spawn is more than -1, this is an airfield improvement
			local pNewAirfieldUnit = pPlayer:InitUnit( iAirfieldUnitType, x, y )			-- Spawn the appropriate Airfield Unit, based on the actual TI
			local sHeader = pPlayer:GetCivilizationShortDescription() .. " has a new " .. pNewAirfieldUnit:GetName()
			local sMessage = pPlayer:GetCivilizationShortDescription() .. " has constructed a new " .. pNewAirfieldUnit:GetName() .. ", allowing the stationing of " .. pNewAirfieldUnit:CargoSpace() .. " aircraft units."				
			AddAirfieldNotification(1, pPlayer, sHeader, sMessage, iAirfieldUnitType, x, y)		-- Display notification
			dPrint("Notification: " .. sMessage)
		end
	end
end)

