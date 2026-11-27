-----------------------------------------------------------------------------------
-- Gupta Empire (att_fact_makran) Campaign Intro Map Flyover & Narrator Script
-- Mirrors vanilla Total War: Attila multi-beat intro flybys (Garamantians / Anteans)
-- with 5 sequential narrator dialogue beats and smooth Eastern theatre camera tour.
-----------------------------------------------------------------------------------
setfenv(1, _G.script_env);

bool_intro_cutscene_advice_played = false;

function play_intro_cutscene_advice()
	if bool_intro_cutscene_advice_played then
		return;
	end;

	bool_intro_cutscene_advice_played = true;

	cm:show_advice("gupta_advice_intro_flyby_1", true);
end;

function cutscene_intro_construct()

	cutscene_intro = campaign_cutscene:new(
		local_faction .. "_intro",
		60,
		function() start_faction() end
	);

	-- Reveal map during the flyover, then cleanly restore shroud on finish or skip
	cutscene_intro:action(function() cm:show_shroud(false) end, 0);

	cutscene_intro:set_skip_camera(cam_start_x, cam_start_y, cam_start_h, cam_start_r);
	cutscene_intro:set_disable_settlement_labels(false);
	cutscene_intro:set_skippable(true, function() cutscene_intro_skipped() end);

	-- Beat 1 (0s - 12s): Pura & Makran — Amrakardava's Western Expedition
	cutscene_intro:action(function() play_intro_cutscene_advice() end, 0.5);
	cutscene_intro:action(
		function()
			cm:scroll_camera_with_direction(
				12,
				{cam_start_x, cam_start_y, 0.95, cam_start_r},
				{cam_start_x, cam_start_y, 0.62, 0.08}
			);
		end,
		0
	);

	-- Beat 2 (12s - 24s): West across Persis to Ctesiphon — Sassanid Persia
	cutscene_intro:action(function() cm:show_advice("gupta_advice_intro_flyby_2", true) end, 12);
	cutscene_intro:action(
		function()
			cm:scroll_camera_with_direction(
				12,
				{cam_start_x, cam_start_y, 0.62, 0.08},
				{565.0, 168.0, 0.72, 0.0},
				{490.0, 192.5, 0.75, 0.12}
			);
		end,
		12
	);

	-- Beat 3 (24s - 36s): Northeast across Khwarasan to the Kidarite White Huns
	cutscene_intro:action(function() cm:show_advice("gupta_advice_intro_flyby_3", true) end, 24);
	cutscene_intro:action(
		function()
			cm:scroll_camera_with_direction(
				12,
				{490.0, 192.5, 0.75, 0.12},
				{555.0, 232.0, 0.80, -0.10},
				{616.0, 285.0, 0.82, -0.35}
			);
		end,
		24
	);

	-- Beat 4 (36s - 48s): South over Harmosia's spice port & the Arabian Sea trade corridor
	cutscene_intro:action(function() cm:show_advice("gupta_advice_intro_flyby_4", true) end, 36);
	cutscene_intro:action(
		function()
			cm:scroll_camera_with_direction(
				12,
				{616.0, 285.0, 0.82, -0.35},
				{554.0, 112.0, 0.78, -0.15},
				{490.0, 74.0, 0.88, 0.05}
			);
		end,
		36
	);

	-- Beat 5 (48s - 60s): Return east along the Makran coast to Pura & the Chaturanga host
	cutscene_intro:action(function() cm:show_advice("gupta_advice_intro_flyby_5", true) end, 48);
	cutscene_intro:action(
		function()
			cm:scroll_camera_with_direction(
				12,
				{490.0, 74.0, 0.88, 0.05},
				{558.0, 118.0, 0.72, 0.05},
				{cam_start_x, cam_start_y, cam_start_h, cam_start_r}
			);
		end,
		48
	);

	-- Restore fog-of-war shroud when flyover concludes naturally (and ensure Makran/Pura stays revealed!)
	cutscene_intro:action(function()
		cm:show_shroud(true);
		if is_function(Gupta_Reveal_Home_Shroud) then
			Gupta_Reveal_Home_Shroud();
		end;
	end, 60);
end;

function cutscene_intro_skipped()
	cm:show_shroud(true);
	if is_function(Gupta_Reveal_Home_Shroud) then
		Gupta_Reveal_Home_Shroud();
	end;
end;

-------------------------------------------------------
--	Construct and then start the cutscene
-------------------------------------------------------

function cutscene_intro_play()
	cutscene_intro_construct();
	cutscene_intro:start();
end;
