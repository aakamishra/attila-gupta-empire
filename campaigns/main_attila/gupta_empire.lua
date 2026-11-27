-----------------------------------------------------------------------------------
-- Total War: Attila — Gupta Empire (Makran) Grand Campaign Script
--   * Harmosia Maritime Trade Route from the Gupta Heartland (Barygaza -> Harmosia):
--     Generates real engine-native Trade Income (+220% sea trade tariffs, +3 sea routes,
--     +30% maritime commerce) routed through Harmosia's harbor — ZERO "Other Income"!
--     If Harmosia is blockaded, besieged, or lost, sea trade halts immediately.
--   * Hinduism Golden Age sync (avoids double-stacking with native att_bundle_rel_hinduism)
--   * Turn-1 Western Expedition briefing incident (player)
--   * Turn-2 Royal Patronage of Sanatan Dharma dilemma (player)
-----------------------------------------------------------------------------------

GUPTA_FACTION_KEY        = "att_fact_makran";
GUPTA_PURA_REGION_KEY    = "att_reg_makran_pura";
GUPTA_HARMOSIA_REGION    = "att_reg_makran_harmosia";
GUPTA_RELIGION_KEY       = "att_rel_hinduism";
GUPTA_EXPED_BUNDLE       = "gupta_bundle_golden_age";
GUPTA_INDIA_TRADE_BUNDLE = "gupta_bundle_india_trade_route";
GUPTA_HARMOSIA_ENTREPOT  = "gupta_bundle_harmosia_entrepot";

local gupta_initialized  = false;
local gupta_dilemma_sent = false;
local gupta_intro_incident_sent = false;
local gupta_harmosia_routes_v2 = false;

function Gupta_Reveal_Home_Shroud()
	-- Ensure Pura, Harmosia, Phra, immediate border marches, and the Arabian Sea trade lanes
	-- are never hidden behind the cloned Sassanid CAMPAIGN_SHROUD in startpos.esf!
	local reveal_regions = {
		"att_reg_makran_pura",
		"att_reg_makran_harmosia",
		"att_reg_makran_phra",
		"att_reg_persis_behdeshir",
		"att_reg_persis_siraf",
		"att_reg_khwarasan_harey",
		"att_reg_arabia_felix_omana",
		"att_reg_arabia_felix_zafar",
		"att_reg_aethiopia_adulis",
	};
	for i = 1, #reveal_regions do
		pcall(function()
			cm:make_region_visible_in_shroud(GUPTA_FACTION_KEY, reveal_regions[i]);
		end);
	end;
	local reveal_seas = {
		"att_sea_mare_indicum",
		"att_sea_sinus_persicus",
		"att_sea_mare_rubrum",
	};
	for i = 1, #reveal_seas do
		pcall(function()
			cm:make_sea_region_visible_in_shroud(GUPTA_FACTION_KEY, reveal_seas[i]);
		end);
	end;
end;

function Gupta_Trigger_Intro_Incident()
	if gupta_intro_incident_sent then
		return;
	end;
	local gupta = cm:model():world():faction_by_key(GUPTA_FACTION_KEY);
	if gupta and not gupta:is_null_interface() and gupta:is_human() and not cm:is_multiplayer() then
		gupta_intro_incident_sent = true;
		cm:trigger_incident(GUPTA_FACTION_KEY, "gupta_incident_western_expedition");
	end;
end;

local function Gupta_Is_Harmosia_Trade_Open()
	local world = cm:model():world();
	local harmosia = world:region_manager():region_by_key(GUPTA_HARMOSIA_REGION);
	if not harmosia or harmosia:is_null_interface() then
		return false;
	end;

	local owner = harmosia:owning_faction();
	if not owner or owner:is_null_interface() or owner:name() ~= GUPTA_FACTION_KEY then
		return false;
	end;

	-- If Harmosia's settlement or harbor is under siege / naval blockade, monsoon trade from Barygaza halts!
	local ok_siege, under_siege = pcall(function()
		local sett = harmosia:settlement();
		if sett and not sett:is_null_interface() then
			return sett:is_under_siege();
		end;
		return false;
	end);
	if ok_siege and under_siege then
		return false;
	end;

	return true;
end;

local function Gupta_Sync_India_Trade_Route()
	-- Clean up any legacy Pura region bundle from older saves
	pcall(function() cm:remove_effect_bundle_from_region(GUPTA_INDIA_TRADE_BUNDLE, GUPTA_PURA_REGION_KEY); end);

	if Gupta_Is_Harmosia_Trade_Open() then
		-- Real engine-native Maritime Trade Tariff + Barygaza Monsoon Resource Imports (NO flat treasury_mod "Other Income"!)
		-- Harmosia receives Indian Spices, Silk, Gems, and Dyes from Barygaza and exports them over visible
		-- sea trade routes across the Arabian Sea. Blockading or capturing Harmosia cuts both sea routes and imports!
		cm:apply_effect_bundle(GUPTA_INDIA_TRADE_BUNDLE, GUPTA_FACTION_KEY, 0);
		cm:apply_effect_bundle_to_region(GUPTA_HARMOSIA_ENTREPOT, GUPTA_HARMOSIA_REGION, 0);
	else
		cm:remove_effect_bundle(GUPTA_INDIA_TRADE_BUNDLE, GUPTA_FACTION_KEY);
		cm:remove_effect_bundle_from_region(GUPTA_HARMOSIA_ENTREPOT, GUPTA_HARMOSIA_REGION);
	end;
end;

local function Gupta_Sync_Golden_Age_Bundle()
	local gupta = cm:model():world():faction_by_key(GUPTA_FACTION_KEY);
	if not gupta or gupta:is_null_interface() then
		return;
	end;

	if gupta:state_religion() == GUPTA_RELIGION_KEY then
		-- Native att_bundle_rel_hinduism is active from startpos.esf; ensure expedition fallback bundle is off
		cm:remove_effect_bundle(GUPTA_EXPED_BUNDLE, GUPTA_FACTION_KEY);
	else
		-- Fallback if paired with another startpos.esf that starts Makran as Zoroastrian
		cm:apply_effect_bundle(GUPTA_EXPED_BUNDLE, GUPTA_FACTION_KEY, 0);
	end;
end;

local function Gupta_Handle_Dilemma_Choice(context)
	if context:dilemma() ~= "gupta_dilemma_patronage_of_dharma" then
		return;
	end;
	local choice = context:choice();
	if choice == 0 then
		cm:apply_effect_bundle("gupta_bundle_patron_vishnu", GUPTA_FACTION_KEY, 10);
	elseif choice == 1 then
		cm:apply_effect_bundle("gupta_bundle_patron_shiva", GUPTA_FACTION_KEY, 10);
	elseif choice == 2 then
		cm:apply_effect_bundle("gupta_bundle_patron_vihara", GUPTA_FACTION_KEY, 10);
	end;
end;

local function Gupta_Establish_Harmosia_Sea_Trade()
	-- Engine-native Arabian Sea & Red Sea trade agreements routing directly into Harmosia's harbor!
	-- Draws visible animated golden sea trade routes with merchant ships into Harmosia, counted 100%
	-- under Trade Income and natively severed by the engine if an enemy fleet blockades Harmosia.
	local world = cm:model():world();
	local gupta = world:faction_by_key(GUPTA_FACTION_KEY);
	if not gupta or gupta:is_null_interface() then
		return;
	end;
	local sea_partners = { "att_fact_mazun", "att_fact_himyar", "att_fact_axum", "att_fact_eastern_roman_empire" };
	for i = 1, #sea_partners do
		pcall(function()
			local pf = world:faction_by_key(sea_partners[i]);
			if pf and not pf:is_null_interface() and not gupta:at_war_with(pf) and not gupta:is_trading_with(pf) then
				cm:force_make_trade_agreement(GUPTA_FACTION_KEY, sea_partners[i]);
			end;
		end);
	end;
end;

function Init_Gupta_Empire()
	output("[GUPTA] Initializing Gupta Empire Grand Campaign systems...");

	local gupta = cm:model():world():faction_by_key(GUPTA_FACTION_KEY);
	if not gupta or gupta:is_null_interface() then
		output("[GUPTA] Faction " .. GUPTA_FACTION_KEY .. " not present in this campaign.");
		return;
	end;

	if cm:is_new_game() and not gupta_initialized then
		gupta_initialized = true;
		gupta_harmosia_routes_v2 = true;
		-- Engine-native Turn-1 unification of Makran province (transfers Phra cleanly in BOTH WORLD & CAI_WORLD!)
		pcall(function()
			cm:transfer_region_to_faction("att_reg_makran_phra", GUPTA_FACTION_KEY);
		end);
		-- Apply Harmosia Trade Route bundle FIRST so +4 trade route slots are active before creating sea trade agreements!
		Gupta_Sync_Golden_Age_Bundle();
		Gupta_Sync_India_Trade_Route();
		Gupta_Reveal_Home_Shroud();
		Gupta_Establish_Harmosia_Sea_Trade();

		output("[GUPTA] Turn 1 Western Expedition setup complete for " .. GUPTA_FACTION_KEY);
	else
		Gupta_Sync_Golden_Age_Bundle();
		Gupta_Sync_India_Trade_Route();
		Gupta_Reveal_Home_Shroud();
		-- Also migrate existing saves once so Harmosia's sea trade routes appear immediately on load!
		if not gupta_harmosia_routes_v2 then
			gupta_harmosia_routes_v2 = true;
			Gupta_Establish_Harmosia_Sea_Trade();
		end;
	end;

	-- Sync Harmosia Maritime Trade Route, Golden Age bundle, and Turn-2 dilemma every turn
	cm:add_listener(
		"Gupta_TurnStart_Sync",
		"FactionTurnStart",
		true,
		function(context)
			local fac = context:faction();
			if fac:name() == GUPTA_FACTION_KEY then
				Gupta_Sync_Golden_Age_Bundle();
				Gupta_Sync_India_Trade_Route();

				local turn = cm:model():turn_number();
				if turn >= 2 and not gupta_dilemma_sent and fac:is_human() and not cm:is_multiplayer() then
					gupta_dilemma_sent = true;
					cm:trigger_dilemma(GUPTA_FACTION_KEY, "gupta_dilemma_patronage_of_dharma");
				end;
			end;
		end,
		true
	);

	-- Immediately re-evaluate Harmosia trade link if Harmosia changes hands or comes under siege/blockade!
	cm:add_listener(
		"Gupta_Harmosia_RegionChange",
		"RegionFactionChangeEvent",
		true,
		function(context)
			if context:region():name() == GUPTA_HARMOSIA_REGION then
				Gupta_Sync_India_Trade_Route();
			end;
		end,
		true
	);

	cm:add_listener(
		"Gupta_Harmosia_SiegeCheck",
		"CharacterBesiegesSettlement",
		true,
		function(context)
			pcall(function()
				if context:region():name() == GUPTA_HARMOSIA_REGION then
					Gupta_Sync_India_Trade_Route();
				end;
			end);
		end,
		true
	);

	-- Handle Royal Patronage of Sanatan Dharma dilemma choices
	cm:add_listener(
		"Gupta_Dilemma_Choice",
		"DilemmaChoiceMadeEvent",
		true,
		function(context) Gupta_Handle_Dilemma_Choice(context); end,
		true
	);
end;

cm:register_saving_game_callback(
	function(context)
		cm:save_value("gupta_initialized", gupta_initialized, context);
		cm:save_value("gupta_dilemma_sent", gupta_dilemma_sent, context);
		cm:save_value("gupta_intro_incident_sent", gupta_intro_incident_sent, context);
		cm:save_value("gupta_harmosia_routes_v2", gupta_harmosia_routes_v2, context);
	end
);

cm:register_loading_game_callback(
	function(context)
		gupta_initialized         = cm:load_value("gupta_initialized", false, context);
		gupta_dilemma_sent        = cm:load_value("gupta_dilemma_sent", false, context);
		gupta_intro_incident_sent = cm:load_value("gupta_intro_incident_sent", false, context);
		gupta_harmosia_routes_v2  = cm:load_value("gupta_harmosia_routes_v2", false, context);
	end
);
