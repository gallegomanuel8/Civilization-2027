-- Earth 2027: cada barco de la Armada sale con su propio nombre.
-- Los nombres son textos (TXT_KEY_ES_BARCO_...) de UnitText.xml: para cambiarlos basta con editar ese fichero.
-- propio = true: el primero de la clase ya lleva el nombre en el tipo (LHD Juan Carlos I) y no se le pone otro.
-- Un nombre puesto a mano por el jugador no se toca.

local PREFIJO = "TXT_KEY_ES_BARCO_"
local CLASES = {
	{ unidad = "UNIT_ES_F100", clave = "TXT_KEY_ES_BARCO_F100_", total = 11, propio = false }, -- Álvaro de Bazán, Almirante Juan de Borbón, Blas de Lezo, Méndez Núñez, Cristóbal Colón, Santa María, Victoria, Numancia, Reina Sofía, Navarra, Canarias
	{ unidad = "UNIT_ES_F110", clave = "TXT_KEY_ES_BARCO_F110_", total = 11, propio = false }, -- Bonifaz, Roger de Lauria, Menéndez de Avilés, Luis de Córdova, Barceló, Churruca, Gravina, Alcalá Galiano, Jorge Juan, Lepanto, Almirante Valdés
	{ unidad = "UNIT_ES_F75", clave = "TXT_KEY_ES_BARCO_F70_", total = 11, propio = false }, -- Extremadura, Baleares, Andalucía, Cataluña, Asturias, Descubierta, Diana, Infanta Elena, Infanta Cristina, Cazadora, Vencedora
	{ unidad = "UNIT_ES_S81", clave = "TXT_KEY_ES_BARCO_S80_", total = 12, propio = false }, -- Isaac Peral, Narciso Monturiol, Cosme García, Mateo García de los Reyes, Galerna, Siroco, Mistral, Tramontana, Delfín, Tonina, Marsopa, Narval
	{ unidad = "UNIT_ES_S90", clave = "TXT_KEY_ES_BARCO_S90_", total = 6, propio = false }, -- Jerónimo de Ayanz, Antonio Sanjurjo Badía, Tiburón, Foca, Orca, Marrajo
	{ unidad = "UNIT_ES_JUAN_CARLOS_I", clave = "TXT_KEY_ES_BARCO_LHD_", total = 5, propio = true }, -- Galicia, Castilla, Hernán Cortés, Velasco, Martín Álvarez
	{ unidad = "UNIT_ES_PRINCIPE_ASTURIAS", clave = "TXT_KEY_ES_BARCO_PORTA_", total = 1, propio = true }, -- Princesa de Asturias
	{ unidad = "UNIT_ES_DEDALO", clave = "TXT_KEY_ES_BARCO_DEDALO_", total = 3, propio = true }, -- Emperador Carlos V, Almirante Cervera, Miguel de Cervantes
	{ unidad = "UNIT_ES_PRINCESA_LEONOR", clave = "TXT_KEY_ES_BARCO_R21_", total = 3, propio = true }, -- Santísima Trinidad, Real Felipe, San Juan Nepomuceno
}

local civ = GameInfoTypes.CIVILIZATION_MODERN_SPAIN
local porTipo = {}
for _, c in ipairs(CLASES) do
	local id = GameInfoTypes[c.unidad]
	if id then porTipo[id] = c end
end

-- Nombres ya gastados: se guardan con la partida para no repetir el de un barco hundido hasta agotar la lista.
local datos = Modding.OpenSaveData()
local function gastado(jugador, clave) return datos.GetValue(clave .. "_J" .. jugador) == 1 end
local function gasta(jugador, clave) datos.SetValue(clave .. "_J" .. jugador, 1) end

local function empieza(texto, inicio) return string.sub(texto, 1, string.len(inicio)) == inicio end

-- El barco necesita nombre si no tiene, o si trae el de otra clase porque se ha mejorado.
local function necesita(unidad, clase)
	local nombre = unidad:GetNameNoDesc() or ""
	if nombre == "" then return true end
	return empieza(nombre, PREFIJO) and not empieza(nombre, clase.clave)
end

local function bautiza(idJugador, unidad)
	local clase = porTipo[unidad:GetUnitType()]
	if not clase or not necesita(unidad, clase) then return end
	local enUso, otroSinNombre = {}, false
	for u in Players[idJugador]:Units() do
		if u:GetID() ~= unidad:GetID() then
			local nombre = u:GetNameNoDesc() or ""
			if nombre ~= "" then enUso[nombre] = true
			elseif u:GetUnitType() == unidad:GetUnitType() then otroSinNombre = true end
		end
	end
	if clase.propio and not otroSinNombre then
		if (unidad:GetNameNoDesc() or "") ~= "" then unidad:SetName("") end
		return
	end
	local elegido
	for n = 1, clase.total do
		local clave = clase.clave .. n
		if not enUso[clave] then
			if not gastado(idJugador, clave) then elegido = clave break end
			elegido = elegido or clave
		end
	end
	if elegido then
		unidad:SetName(elegido)
		gasta(idJugador, elegido)
	elseif (unidad:GetNameNoDesc() or "") ~= "" then
		unidad:SetName("")
	end
end

local function esEspana(idJugador)
	local jugador = Players[idJugador]
	return jugador ~= nil and jugador:GetCivilizationType() == civ
end

local function repasa(idJugador)
	if not esEspana(idJugador) then return end
	local barcos = {}
	for u in Players[idJugador]:Units() do
		if porTipo[u:GetUnitType()] then table.insert(barcos, u) end
	end
	for _, u in ipairs(barcos) do bautiza(idJugador, u) end
end

local function alCrear(idJugador, idUnidad)
	if not esEspana(idJugador) then return end
	local u = Players[idJugador]:GetUnitByID(idUnidad)
	if u then bautiza(idJugador, u) end
end

if civ then
	Events.SerialEventUnitCreated.Add(alCrear)
	GameEvents.PlayerDoTurn.Add(repasa)
	Events.LoadScreenClose.Add(function()
		for id = 0, GameDefines.MAX_MAJOR_CIVS - 1 do repasa(id) end
	end)
end
