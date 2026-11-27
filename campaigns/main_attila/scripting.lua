-----------------------------------------------------------------------------------
-----------------------------------------------------------------------------------
--
--	CAMPAIGN SCRIPT (with Gupta Empire Mod hook)
--
-----------------------------------------------------------------------------------
-----------------------------------------------------------------------------------

local load_script = true;

if not load_script then
	out.ting("*** WARNING: Not loading script for campaign " .. campaign_start_file .. " as load_script variable is set to false! Edit lua file at " .. debug.getinfo(1).source .. " to change this back ***");
	return;
end;

package.loaded["lua_scripts.Campaign_Script_Header"] = nil;
require "lua_scripts.Campaign_Script_Header";

campaign_name = get_folder_name_and_shortform();
local_faction = "";

package.path = package.path .. ";data/campaigns/" .. campaign_name .. "/?.lua";
package.path = package.path .. ";data/campaigns/" .. campaign_name .. "/factions/?.lua";

cm = campaign_manager:new(campaign_name);

cm:register_ui_created_callback(
	function()
		local_faction = cm:get_local_faction();
		if not (local_faction == "") then
			output("Loading faction script for faction " .. local_faction);
			inc_tab();
			_G.script_env = getfenv(1);
			if load_faction_script(local_faction) and load_faction_script(local_faction .. "_intro") then
				dec_tab();
				output("Faction scripts loaded");
			else
				dec_tab();
			end;
		end
	end
);

function load_faction_script(scriptname)
	local success, err_code = pcall(function() require(scriptname) end);
	if success then
		output(scriptname .. ".lua loaded");
	else
		script_error("ERROR: Tried to load faction script " .. scriptname .. " without success - either the script is not present or it is not valid. See error below");
		output("*************");
		output("Returned lua error is:");
		output(err_code);
		output("*************");
	end;
	return success;
end;

cm:register_first_tick_callback(
	function()
		if is_function(start_game_for_faction) then
			start_game_for_faction(true);
		else
			script_error("start_game_for_faction() function is being called but hasn't been loaded - the script has gone wrong somewhere else, investigate!");
		end;
		start_game_all_factions();
		if is_function(Init_Gupta_Empire) then
			Init_Gupta_Empire();
		end;
	end
);

require("att_save_load");
require("att_start");
require("att_preservation");
require("att_climate_change");
require("att_traits");
require("att_attila_story");
require("restrict_military_building");
require("restrict_religious_building");
require("restrict_trade_building");
require("roman_empire_no_vassal");

-- SANDS
require("sands/axum_events");
require("sands/axum_mechanics");
require("sands/himyar_events");
require("sands/himyar_mechanics");
require("sands/lakhmids_events");
require("sands/lakhmids_mechanics");
require("sands/tanukhids_events");
require("sands/tanukhids_mechanics");
require("sands/free_unit_horde");
require("sands/military_building_locking");
ram = require("sands/random_army");
require("sands/religious_events");

-- SLAVS
require("slavs/antes_events");
require("slavs/sclaveni_events");
require("slavs/venedi_events");
require("slavs/wonder");

-- GUPTA EMPIRE MOD
require("gupta_empire");
