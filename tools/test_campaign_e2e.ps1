<#
.SYNOPSIS
    100% Automated Zero-Click End-to-End Grand Campaign Integration Test for gupta_mod.pack!
    Uses a temporary VFS Lua harness pack (!zz_gupta_e2e_harness.pack, removed in finally)
    to drive Attila's real Frontend UI via UIComponent:SimulateLClick() into
      Grand Campaign -> Eastern Empires -> Gupta Empire (att_fact_makran) -> Start Campaign
    and verifies live Turn-1 Campaign Map load via FirstTickAfterNewCampaignStarted
    with ZERO new crash minidumps!
#>
param(
    [int]$TimeoutSeconds = 90
)
$ErrorActionPreference = "Stop"

$modRoot    = Split-Path -Parent $PSScriptRoot
$attilaDir  = "C:\Program Files (x86)\Steam\steamapps\common\Total War Attila"
$attilaData = "$attilaDir\data"
$attilaApp  = "$env:APPDATA\The Creative Assembly\Attila"
$userScript = "$attilaApp\scripts\user.script.txt"
$crashDir   = "$attilaApp\crash_report"
$logFile    = Join-Path $modRoot "work\e2e_campaign_test.log"
$harnessPack = Join-Path $attilaData "!zz_gupta_e2e_harness.pack"

if (Test-Path $logFile) { Remove-Item $logFile -Force }

# Build temporary PFH4 harness pack containing ONLY the two test Lua hooks
$pyBuild = @"
import struct, os

log_lua = r'''$logFile'''.replace('\\', '\\\\')

frontend_lua = '''
print("frontend_scripted.lua loaded (GUPTA E2E HARNESS)");
system.ClearRequiredFiles();
package.path = ";?.lua;data/ui/templates/?.lua;data/ui/?.lua"
require "data.lua_scripts.all_scripted"
events = get_events();
local advice = require "data.lua_scripts.export_advice"
local m_user_defined_event_callbacks = {}
function AddEventCallBack(event, func, add_to_user_defined_list)
	assert(events[event] ~= nil, "Missing event " .. tostring(event))
	assert(func ~= nil, "Nil callback for " .. tostring(event))
	events[event][#events[event]+1] = func
	if add_to_user_defined_list ~= false then
		m_user_defined_event_callbacks[#m_user_defined_event_callbacks+1] = { event = event, func = func }
	end
end
require "lua_scripts.FE_Script_Header";
eh = event_handler:new(AddEventCallBack);
tm = timer_manager:new(Timers);
svr = ScriptedValueRegistry:new();
m_root = nil;
require "lua_scripts.frontend_prologue"
require "lua_scripts.frontend_hbs"

local LOG_PATH = "''' + log_lua + '''";
local function e2e_log(msg)
	local f = io.open(LOG_PATH, "a");
	if f then
		f:write(msg .. "\\n");
		f:flush();
		f:close();
	end
end

local function find_by_predicate(uic, pred, depth)
	if not uic then return nil end
	depth = depth or 0
	if depth > 14 then return nil end
	local ok_pred, matched = pcall(pred, uic)
	if ok_pred and matched then return uic end
	local ok_cnt, cnt = pcall(function() return uic:ChildCount() end)
	if not ok_cnt or not cnt then return nil end
	for i = 0, cnt - 1 do
		local ok_ch, ch_addr = pcall(function() return uic:Find(i) end)
		if ok_ch and ch_addr then
			local ch = UIComponent(ch_addr)
			local res = find_by_predicate(ch, pred, depth + 1)
			if res then return res end
		end
	end
	return nil
end

local function dump_visible_buttons(uic, prefix, depth)
	if not uic or depth > 8 then return end
	local ok_id, id = pcall(function() return uic:Id() end)
	local ok_vis, vis = pcall(function() return uic:Visible() end)
	local ok_txt, txt = pcall(function() return uic:GetStateText() end)
	if ok_vis and vis and ok_id and id and (string.find(id, "button") or string.find(id, "makran") or string.find(id, "faction") or string.find(id, "campaign") or string.find(id, "Eastern") or (ok_txt and txt and string.find(txt, "Gupta"))) then
		e2e_log("  UI[" .. tostring(depth) .. "] id=" .. tostring(id) .. " text=" .. tostring(txt or ""))
	end
	local ok_cnt, cnt = pcall(function() return uic:ChildCount() end)
	if ok_cnt and cnt then
		for i = 0, cnt - 1 do
			local ok_ch, ch_addr = pcall(function() return uic:Find(i) end)
			if ok_ch and ch_addr then
				dump_visible_buttons(UIComponent(ch_addr), prefix, depth + 1)
			end
		end
	end
end

local function click_id(id_name)
	if not m_root then return false end
	local addr = m_root:Find(id_name, true)
	if addr then
		local u = UIComponent(addr)
		local ok_vis, vis = pcall(function() return u:Visible() end)
		e2e_log("[FE] Found " .. id_name .. " visible=" .. tostring(vis) .. " -> SimulateLClick()")
		u:SimulateLClick()
		return true
	end
	e2e_log("[FE] NOT FOUND: " .. id_name)
	return false
end

local function safe_step(label, fn)
	local ok, err = pcall(fn)
	if not ok then
		e2e_log("[FE_ERR] " .. label .. ": " .. tostring(err))
	end
end

function E2E_Step1()
	safe_step("Step1", function()
		e2e_log("[FE] Step 1: Clicking button_campaign then button_new_campaign...")
		click_id("button_campaign")
		tm:callback(function()
			safe_step("Step1b", function()
				if not click_id("button_new_campaign") then
					dump_visible_buttons(m_root, "", 0)
				end
				tm:callback(E2E_Step2, 2500)
			end)
		end, 1200)
	end)
end

function E2E_Step2()
	safe_step("Step2", function()
		local sp = m_root:Find("sp_grand_campaign", true)
		if not sp then
			e2e_log("[FE] Step 2: sp_grand_campaign not open yet, trying button_new_campaign / main_attila...")
			if not click_id("button_new_campaign") then
				local b = find_by_predicate(m_root, function(u)
					return u:Visible() and (u:Id() == "main_attila" or string.find(tostring(u:GetStateText() or ""), "Grand Campaign"))
				end)
				if b then
					e2e_log("[FE] Clicking matched Grand Campaign button id=" .. tostring(b:Id()))
					b:SimulateLClick()
				else
					dump_visible_buttons(m_root, "", 0)
				end
			end
		else
			e2e_log("[FE] Step 2: sp_grand_campaign is already open!")
		end
		tm:callback(E2E_Step3, 3000)
	end)
end

function E2E_Step3()
	safe_step("Step3", function()
		e2e_log("[FE] Step 3: Selecting Gupta Empire (att_fact_makran)...")
		local mak = find_by_predicate(m_root, function(u)
			local id = tostring(u:Id() or "")
			local tx = tostring(u:GetStateText() or "")
			return id == "att_fact_makran" or string.find(id, "makran") or string.find(tx, "Gupta")
		end)
		if not mak then
			local east = find_by_predicate(m_root, function(u)
				local id = tostring(u:Id() or "")
				local tx = tostring(u:GetStateText() or "")
				return u:Visible() and (string.find(id, "eastern") or string.find(id, "Eastern") or string.find(tx, "Eastern"))
			end)
			if east then
				e2e_log("[FE] Clicking culture group id=" .. tostring(east:Id()) .. " text=" .. tostring(east:GetStateText()))
				east:SimulateLClick()
			else
				e2e_log("[FE] Culture group not found; dumping visible buttons:")
				dump_visible_buttons(m_root, "", 0)
			end
		else
			e2e_log("[FE] Found Gupta directly id=" .. tostring(mak:Id()) .. " text=" .. tostring(mak:GetStateText()))
			mak:SimulateLClick()
		end
		tm:callback(E2E_Step4, 2500)
	end)
end

function E2E_Step4()
	safe_step("Step4", function()
		local mak = find_by_predicate(m_root, function(u)
			local id = tostring(u:Id() or "")
			local tx = tostring(u:GetStateText() or "")
			return id == "att_fact_makran" or string.find(id, "makran") or string.find(tx, "Gupta")
		end)
		if mak then
			e2e_log("[FE] Step 4: Clicking Gupta faction id=" .. tostring(mak:Id()) .. " text=" .. tostring(mak:GetStateText()))
			mak:SimulateLClick()
		else
			e2e_log("[FE] Step 4: Gupta STILL not found; dumping sp_grand_campaign:")
			local sp = m_root:Find("sp_grand_campaign", true)
			dump_visible_buttons(sp and UIComponent(sp) or m_root, "", 0)
		end
		tm:callback(E2E_Step5, 2500)
	end)
end

function E2E_Step5()
	safe_step("Step5", function()
		e2e_log("[FE] Step 5: Clicking button_start_campaign...")
		if not click_id("button_start_campaign") then
			dump_visible_buttons(m_root, "", 0)
		end
	end)
end

local e2e_stage = 0
eh:add_listener(
	"E2E_PanelOpened",
	"PanelOpenedFrontend",
	true,
	function(context)
		local p = ""
		pcall(function() p = tostring(context.string) end)
		e2e_log("[FE] PanelOpenedFrontend: " .. p)
		if p == "sp_grand_campaign" or (m_root and m_root:Find("sp_grand_campaign", true)) then
			if e2e_stage < 3 then
				e2e_log("[FE] sp_grand_campaign OPENED! Scheduling Gupta selection...")
				e2e_stage = 3
				tm:callback(E2E_Step3, 1500)
			end
		end
	end,
	true
);

eh:add_listener(
	"OnUICreated",
	"UICreated",
	true,
	function(context)
		if context then
			m_root = UIComponent(context.component);
			e2e_log("[FE] UICreated! m_root acquired. ChildCount=" .. tostring(m_root:ChildCount()));
			tm:callback(function()
				e2e_log("[FE] tm:callback 2000ms FIRED! Launching E2E_Step1...");
				e2e_stage = 1;
				E2E_Step1();
			end, 2000);
		end
	end,
	false
);
'''

orig_makran = open(r'''$modRoot\campaigns\main_attila\factions\att_fact_makran.lua''', 'r', encoding='utf-8').read()
hook_lua = orig_makran + '''

-- [E2E HARNESS LIVE CAMPAIGN VERIFICATION HOOK]
local E2E_LOG_PATH = "''' + log_lua + '''";
local function e2e_camp_log(msg)
	local f = io.open(E2E_LOG_PATH, "a");
	if f then f:write(msg .. "\\n"); f:flush(); f:close(); end
end

e2e_camp_log("[CAMP] att_fact_makran.lua loaded! local_faction=" .. tostring(local_faction));

cm:register_first_tick_callback(
	function()
		local ok, err = pcall(function()
			local w = cm:model():world();
			local fac = w:faction_by_key("att_fact_makran");
			local regs = {};
			local rlist = fac:region_list();
			for i = 0, rlist:num_items() - 1 do
				regs[#regs + 1] = rlist:item_at(i):name();
			end
			local function safe_get(fn, fallback)
				local ok2, val = pcall(fn)
				if ok2 and val ~= nil then return val end
				return fallback
			end
			local flist = fac:military_force_list();
			local clist = fac:character_list();
			e2e_camp_log("[CAMP] FirstTickAfterNewCampaignStarted FIRED!");
			e2e_camp_log("[CAMP] turn=" .. tostring(cm:model():turn_number()));
			e2e_camp_log("[CAMP] faction=" .. tostring(fac:name()) .. " is_human=" .. tostring(safe_get(function() return fac:is_human() end, "?")) .. " is_vassal=" .. tostring(safe_get(function() return fac:is_vassal_of(w:faction_by_key("att_fact_sassanid_empire")) end, "?")));
			e2e_camp_log("[CAMP] religion=" .. tostring(safe_get(function() return fac:state_religion() end, "?")) .. " treasury=" .. tostring(safe_get(function() return fac:treasury() end, "?")));
			e2e_camp_log("[CAMP] regions(" .. tostring(rlist:num_items()) .. ")=" .. table.concat(regs, ","));
			-- Log primary building & slot list for every Makran region to verify gupta_bld_city_major/minor_1!
			pcall(function()
				for i = 0, rlist:num_items() - 1 do
					local reg = rlist:item_at(i);
					local sl = reg:slot_list();
					local bkeys = {};
					for j = 0, sl:num_items() - 1 do
						local s = sl:item_at(j);
						if s:has_building() then bkeys[#bkeys + 1] = s:building():name(); end;
					end;
					e2e_camp_log("[CAMP]   REGION " .. reg:name() .. " buildings=" .. table.concat(bkeys, ","));
				end;
			end);
			e2e_camp_log("[CAMP] military_forces=" .. tostring(flist:num_items()) .. " characters=" .. tostring(clist:num_items()));
			-- Log trade partners, trade value, and Harmosia trade resources!
			pcall(function()
				local trade_partners = {};
				for _, pk in ipairs({"att_fact_himyar", "att_fact_axum", "att_fact_eastern_roman_empire", "att_fact_sassanid_empire", "att_fact_aria", "att_fact_mazun"}) do
					local pf = w:faction_by_key(pk);
					if pf and not pf:is_null_interface() and safe_get(function() return fac:is_trading_with(pf) end, false) then
						trade_partners[#trade_partners + 1] = pk;
					end
				end
				local tv  = safe_get(function() return fac:trade_value() end, "n/a");
				local tp  = safe_get(function() return fac:trade_value_percent() end, "n/a");
				local lim = safe_get(function() return fac:trade_route_limit_reached() end, "n/a");
				local unu = safe_get(function() return fac:unused_international_trade_route() end, "n/a");
				local has_sp = safe_get(function() return fac:trade_resource_exists("res_att_spices") end, "n/a");
				local has_sk = safe_get(function() return fac:trade_resource_exists("res_rom_silk") end, "n/a");
				local has_gm = safe_get(function() return fac:trade_resource_exists("res_att_gems") end, "n/a");
				local has_dy = safe_get(function() return fac:trade_resource_exists("res_att_dye") end, "n/a");
				e2e_camp_log("[CAMP] trade_partners(" .. tostring(#trade_partners) .. ")=" .. table.concat(trade_partners, ",") .. " trade_value=" .. tostring(tv) .. " trade_pct=" .. tostring(tp) .. " limit_reached=" .. tostring(lim) .. " unused_route=" .. tostring(unu));
				e2e_camp_log("[CAMP] resources: spices=" .. tostring(has_sp) .. " silk=" .. tostring(safe_get(function() return fac:trade_resource_exists("res_rom_silk") end, "n/a")) .. " gems=" .. tostring(has_gm) .. " dyes=" .. tostring(has_dy));
			end);
			-- Probe after 1.5s via Attila's native TimeTrigger so the command queue has flushed!
			cm:add_listener(
				"E2E_TradeProbe",
				"TimeTrigger",
				true,
				function(context)
					local ts = ""; pcall(function() ts = tostring(context.string) end);
					if ts == "e2e_probe_1" then
						pcall(function()
							local w2 = cm:model():world();
							local fac2 = w2:faction_by_key("att_fact_makran");
							local tp2 = {};
							for _, pk in ipairs({"att_fact_himyar", "att_fact_axum", "att_fact_eastern_roman_empire", "att_fact_sassanid_empire", "att_fact_aria", "att_fact_mazun"}) do
								local pf = w2:faction_by_key(pk);
								if pf and not pf:is_null_interface() and safe_get(function() return fac2:is_trading_with(pf) end, false) then
									tp2[#tp2 + 1] = pk;
								end
							end
							local tv2 = safe_get(function() return fac2:trade_value() end, "n/a");
							e2e_camp_log("[CAMP +1.5s] trade_partners(" .. tostring(#tp2) .. ")=" .. table.concat(tp2, ",") .. " trade_value=" .. tostring(tv2));
							cm:add_time_trigger("e2e_probe_2", 2.0);
						end);
					elseif ts == "e2e_probe_2" then
						pcall(function()
							local w3 = cm:model():world();
							local fac3 = w3:faction_by_key("att_fact_makran");
							local tp3 = {};
							for _, pk in ipairs({"att_fact_himyar", "att_fact_axum", "att_fact_eastern_roman_empire", "att_fact_sassanid_empire", "att_fact_aria", "att_fact_mazun"}) do
								local pf = w3:faction_by_key(pk);
								if pf and not pf:is_null_interface() and safe_get(function() return fac3:is_trading_with(pf) end, false) then
									tp3[#tp3 + 1] = pk;
								end
							end
							local tv3 = safe_get(function() return fac3:trade_value() end, "n/a");
							e2e_camp_log("[CAMP +3.5s] trade_partners(" .. tostring(#tp3) .. ")=" .. table.concat(tp3, ",") .. " trade_value=" .. tostring(tv3));
							-- Dismiss any open Turn-1 popup first, then click the real End Turn button 1.5s later!
							e2e_camp_log("[CAMP] Dismissing Turn-1 popups & scheduling End Turn...");
							cm:add_listener(
								"E2E_Turn2Check",
								"FactionTurnStart",
								true,
								function(ctx2)
									pcall(function()
										local f2 = ctx2:faction();
										local tn = cm:model():turn_number();
										if f2:name() == "att_fact_makran" and tn >= 2 then
											local tv_t2 = safe_get(function() return f2:trade_value() end, "n/a");
											local tr_t2 = safe_get(function() return f2:treasury() end, "n/a");
											e2e_camp_log("[CAMP TURN 2] turn=" .. tostring(tn) .. " treasury=" .. tostring(tr_t2) .. " trade_value=" .. tostring(tv_t2) .. " chars=" .. tostring(f2:character_list():num_items()));
											e2e_camp_log("[E2E_PASS] GRAND CAMPAIGN SURVIVED TURN 1 -> TURN 2 END-TURN & AUTO-SAVE CLEANLY!");
										elseif f2:name() == "att_fact_western_roman_empire" or f2:name() == "att_fact_sassanid_empire" or f2:name() == "att_fact_eastern_roman_empire" then
											e2e_camp_log("[CAMP AI TURN] " .. tostring(f2:name()) .. " turn=" .. tostring(tn));
										end
									end);
								end,
								true
							);
							local root = cm:ui_root();
							local function walk_ui(u, fn, d)
								if not u or (d or 0) > 14 then return end
								pcall(fn, u)
								local ok_c, cnt = pcall(function() return u:ChildCount() end);
								if ok_c and cnt then
									for k = 0, cnt - 1 do
										local ok_ch, ch = pcall(function() return u:Find(k) end);
										if ok_ch and ch then walk_ui(UIComponent(ch), fn, (d or 0) + 1) end
									end
								end
							end
							walk_ui(root, function(u)
								if u:Visible() then
									local id = tostring(u:Id() or "");
									if id == "button_tick" or id == "button_ok" or id == "button_accept" then
										e2e_camp_log("[CAMP] Clicking modal dismiss id=" .. id);
										u:SimulateLClick();
									end
								end
							end);
							cm:add_time_trigger("e2e_probe_3_endturn", 1.5);
						end);
					elseif ts == "e2e_probe_3_endturn" then
						pcall(function()
							e2e_camp_log("[CAMP] Executing cm:end_turn(true) -> testing Auto-Save + full AI turn cycle to Turn 2!");
							cm:end_turn(true);
						end);
					end
				end,
				true
			);
			cm:add_time_trigger("e2e_probe_1", 1.5);
			pcall(function()
				for ci = 0, clist:num_items() - 1 do
					local ch = clist:item_at(ci);
					local cname = tostring(safe_get(function() return ch:get_forename() end, "?")) .. " " .. tostring(safe_get(function() return ch:get_surname() end, ""));
					local ctype = tostring(safe_get(function() return ch:character_type_key() end, "?"));
					local cage  = tostring(safe_get(function() return ch:age() end, "?"));
					local cgrav = tostring(safe_get(function() return ch:gravitas() end, "?"));
					local cpol  = tostring(safe_get(function() return ch:is_politician() end, "?"));
					local cmale = tostring(safe_get(function() return ch:is_male() end, "?"));
					local ccqi  = tostring(safe_get(function() return ch:command_queue_index() end, "?"));
					local fmcqi = tostring(safe_get(function() return ch:family_member():command_queue_index() end, "?"));
					local cfam  = tostring(safe_get(function() return ch:is_faction_leader() end, "?")) .. "/" .. tostring(safe_get(function() return ch:has_military_force() end, "?"));
					e2e_camp_log("[CAMP]   CHAR[" .. tostring(ci) .. "] cqi=" .. ccqi .. " fm=" .. fmcqi .. " name='" .. cname .. "' male=" .. cmale .. " age=" .. cage .. " grav=" .. cgrav .. " pol=" .. cpol .. " ldr/force=" .. cfam);
				end
			end);
		end);
		if not ok then
			e2e_camp_log("[E2E_LUA_ERR] " .. tostring(err));
		end
	end
);
'''

entries = [
    ("lua_scripts\\frontend_scripted.lua", frontend_lua.encode('utf-8')),
    ("campaigns\\main_attila\\factions\\att_fact_makran.lua", hook_lua.encode('utf-8')),
    # 0-byte movie overrides ONLY inside temporary test harness so intro/trailer/seal cutscenes skip in 0ms!
    ("movies\\sega_logo_sting_hd.ca_vp8", b""),
    ("movies\\intro.ca_vp8", b""),
    ("movies\\att_seal_2c.ca_vp8", b""),
]
entries.sort(key=lambda x: x[0])

idx_buf = bytearray()
data_buf = bytearray()
for name, payload in entries:
    idx_buf += struct.pack('<I', len(payload)) + name.encode('ascii') + b'\x00'
    data_buf += payload

hdr = struct.pack('<4s6I', b'PFH4', 3, 0, 0, len(entries), len(idx_buf), 0)
out_path = r'''$harnessPack'''
with open(out_path, 'wb') as out:
    out.write(hdr + idx_buf + data_buf)
print("[HARNESS] Built", out_path, len(hdr)+len(idx_buf)+len(data_buf), "bytes")
"@

$pyBuild | python -
if ($LASTEXITCODE -ne 0) { throw "Failed to build E2E harness pack" }

$hadUserScript = Test-Path $userScript
if ($hadUserScript) { Copy-Item $userScript "$userScript.bak_e2e" -Force }
$initialCrashes = @(Get-ChildItem $crashDir -Filter "*.mdmp" -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Name)

$winEscCs = @'
using System;
using System.Runtime.InteropServices;
using System.Threading;
public static class AttilaKeySkip {
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr hWnd, uint Msg, IntPtr wParam, IntPtr lParam);
    [DllImport("user32.dll")] public static extern void keybd_event(byte bVk, byte bScan, uint dwFlags, UIntPtr dwExtraInfo);
    public static void SendEsc(IntPtr hWnd) {
        if (hWnd != IntPtr.Zero) {
            SetForegroundWindow(hWnd);
            PostMessage(hWnd, 0x0100, (IntPtr)0x1B, (IntPtr)0x00010001); // WM_KEYDOWN VK_ESCAPE
            Thread.Sleep(50);
            PostMessage(hWnd, 0x0101, (IntPtr)0x1B, (IntPtr)0xC0010001); // WM_KEYUP VK_ESCAPE
        }
        keybd_event(0x1B, 0x01, 0, UIntPtr.Zero);
        Thread.Sleep(60);
        keybd_event(0x1B, 0x01, 2, UIntPtr.Zero);
    }
}
'@
if (-not ("AttilaKeySkip" -as [type])) { Add-Type -TypeDefinition $winEscCs }

$p = $null
try {
    # Harness pack FIRST so it overrides only frontend_scripted.lua & att_fact_makran.lua while loading ALL of gupta_mod.pack!
    Set-Content -Path $userScript -Value @'
mod "!zz_gupta_e2e_harness.pack";
mod "gupta_mod.pack";
'@ -Encoding ASCII

    Write-Host "[E2E] Launching Attila.exe with gupta_mod.pack + E2E Auto-Launch Harness..." -ForegroundColor Cyan
    $p = Start-Process -FilePath "$attilaDir\Attila.exe" -WorkingDirectory $attilaDir -PassThru

    $seenLines = 0
    $passed = $false
    $feActive = $false
    $campClicked = $false
    $campLoaded = $false
    for ($t = 1; $t -le $TimeoutSeconds; $t++) {
        Start-Sleep -Seconds 1
        $p.Refresh()

        # Skip intro logos & trailer cutscenes via ESC until Campaign FirstTick loads (stop pressing ESC once in-game so Pause Menu never opens!)
        if ((-not $feActive -and $t -ge 4 -and $t % 2 -eq 0) -or ($campClicked -and -not $campLoaded -and $t % 4 -eq 0)) {
            [AttilaKeySkip]::SendEsc($p.MainWindowHandle)
        }

        # Stream any new lines from e2e_campaign_test.log
        if (Test-Path $logFile) {
            $lines = @(Get-Content $logFile -ErrorAction SilentlyContinue)
            while ($seenLines -lt $lines.Count) {
                $ln = $lines[$seenLines]
                $seenLines++
                Write-Host "  [t=${t}s] $ln" -ForegroundColor $(if ($ln -like '*E2E_PASS*') { 'Green' } elseif ($ln -like '*ERR*' -or $ln -like '*NOT FOUND*') { 'Yellow' } else { 'Gray' })
                if ($ln -like '*Step 1*' -or $ln -like '*E2E_Tick*') { $feActive = $true }
                if ($ln -like '*Step 5*') { $campClicked = $true }
                if ($ln -like '*FirstTickAfterNewCampaignStarted*') { $campLoaded = $true }
                if ($ln -like '*E2E_PASS*') { $passed = $true }
            }
        }

        if ($passed) {
            Write-Host "`n[PASS] AUTOMATED GRAND CAMPAIGN E2E TEST SUCCEEDED IN ${t}s WITH ZERO CRASHES!" -ForegroundColor Green
            break
        }

        # Check for new crash minidumps!
        $nowCrashes = @(Get-ChildItem $crashDir -Filter "*.mdmp" -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Name)
        $newCrashes = @($nowCrashes | Where-Object { $initialCrashes -notcontains $_ })
        if ($newCrashes.Count -gt 0) {
            Start-Sleep -Seconds 4
            Write-Host "`n[FAIL] NEW CRASH MINIDUMP DETECTED at t=${t}s: $($newCrashes -join ', ')" -ForegroundColor Red
            exit 1
        }
        if ($p.HasExited) {
            Write-Host "`n[FAIL] Attila.exe EXITED unexpectedly at t=${t}s (code=$($p.ExitCode))" -ForegroundColor Red
            exit 1
        }
        if ($t % 10 -eq 0) {
            $ws = [math]::Round($p.WorkingSet64 / 1MB, 1)
            Write-Host "  [t=${t}s] alive ws=${ws}MB" -ForegroundColor DarkCyan
        }
    }
    if (-not $passed) {
        Write-Host "`n[FAIL] Timed out after ${TimeoutSeconds}s without reaching Turn 1 Campaign Map!" -ForegroundColor Red
        exit 1
    }
} finally {
    if ($p -and -not $p.HasExited) {
        Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
        Start-Sleep -Milliseconds 800
    }
    if (Test-Path $harnessPack) { Remove-Item $harnessPack -Force -ErrorAction SilentlyContinue }
    if ($hadUserScript) { Move-Item "$userScript.bak_e2e" $userScript -Force -ErrorAction SilentlyContinue }
    else { Remove-Item $userScript -Force -ErrorAction SilentlyContinue }
}
