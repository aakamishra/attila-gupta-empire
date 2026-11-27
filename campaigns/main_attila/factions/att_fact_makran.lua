-----------------------------------------------------------------------------------
-- Gupta Empire (att_fact_makran) Playable Grand Campaign Faction Script
-----------------------------------------------------------------------------------
setfenv(1, _G.script_env);

-- Initial camera framed over Pura & Harmosia's harbour (Makran, eastern edge of the Grand Campaign map)
cam_start_x = 584.0;
cam_start_y = 128.0;
cam_start_h = 1.15;
cam_start_r = 0;

set_intro_cinematic("att_seal_2c");

local intro_script_file = local_faction .. "_intro";
pcall(function() require(intro_script_file) end);

fs_player = faction_start:new(local_faction, cam_start_x, cam_start_y, cam_start_h, cam_start_r);

fs_player:register_intro_cutscene_callback(function() cutscene_intro_start() end);
fs_player:register_new_sp_game_callback(function() faction_new_sp_game_startup() end);
fs_player:register_each_sp_game_callback(function() faction_each_sp_game_startup() end);
fs_player:register_new_mp_game_callback(function() faction_new_mp_game_startup() end);
fs_player:register_each_mp_game_callback(function() faction_each_mp_game_startup() end);

function cutscene_intro_start()
	if is_function(cutscene_intro_play) then
		cutscene_intro_play();
	else
		start_faction();
	end;
end;

function start_game_for_faction(should_show_cutscene)
	fs_player:start(should_show_cutscene, true);
end;

function faction_new_sp_game_startup()
	output("[GUPTA] New SP Grand Campaign started as Gupta Empire (att_fact_makran)");
end;

function faction_new_mp_game_startup()
	output("[GUPTA] New MP Grand Campaign started as Gupta Empire (att_fact_makran)");
end;

function faction_each_sp_game_startup()
end;

function faction_each_mp_game_startup()
end;

function start_faction()
	output("[GUPTA] Gupta Empire start_faction() ready.");
	cm:show_shroud(true);
	if is_function(Gupta_Reveal_Home_Shroud) then
		Gupta_Reveal_Home_Shroud();
	end;
	if is_function(Gupta_Trigger_Intro_Incident) then
		Gupta_Trigger_Intro_Incident();
	end;
end;
