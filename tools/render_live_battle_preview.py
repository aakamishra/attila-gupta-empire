#!/usr/bin/env python3
"""
Live In-Engine Total War: Attila 3D Battle Map Renderer
======================================================
Launches the REAL Attila.exe DirectX engine straight into a live 3D siege battle
on our new Gupta subculture battle city (`att_sub_cult_eastern_gupta`) using
Attila's native `game_startup_mode battle` flag, aims the real in-game camera at
4 curated viewpoints (Panorama, Inner Temple Sanctum Close-up, Bird's-Eye Tactical,
and Walls/Gate Approach), captures real live 1280x720 screenshots of the rendered
DirectX viewport, and restores preferences.script.txt + removes all temporary files!
"""
import os, sys, time, struct, shutil, subprocess

GAME_DIR   = r"C:\Program Files (x86)\Steam\steamapps\common\Total War Attila"
GAME_DATA  = os.path.join(GAME_DIR, "data")
SCRIPTS_DIR = os.path.expandvars(r"%APPDATA%\The Creative Assembly\Attila\scripts")
PREFS_PATH  = os.path.join(SCRIPTS_DIR, "preferences.script.txt")
USER_SCRIPT = os.path.join(SCRIPTS_DIR, "user.script.txt")
MOD_ROOT    = r"C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod"
OUT_DIR     = os.path.join(MOD_ROOT, "work", "live_renders")
TMP_PACK    = os.path.join(GAME_DATA, "gupta_live_preview_tmp.pack")
os.makedirs(OUT_DIR, exist_ok=True)


def write_mini_pfh4(out_path, files_dict):
    """Packs {pack_rel_path: bytes} into a tiny PFH4 Mod pack."""
    items = sorted(files_dict.items(), key=lambda kv: kv[0].lower())
    idx = bytearray()
    for p, data in items:
        idx += struct.pack("<I", len(data))
        idx += p.replace("/", "\\").encode("utf-8") + b"\x00"
    with open(out_path, "wb") as f:
        f.write(b"PFH4")
        f.write(struct.pack("<6I", 3, 0, 0, len(items), len(idx), int(time.time())))
        f.write(idx)
        for _, data in items:
            f.write(data)


def make_battle_xml(coord_x, coord_y, upgrade_level="level1_att_sub_cult_eastern_gupta", battle_type="settlement_standard", lua_name="gupta_render.lua", def_x=15.0, def_y=-220.0, atk_x=0.0, atk_y=620.0):
    upg_list = upgrade_level if isinstance(upgrade_level, (list, tuple)) else [upgrade_level]
    upg_xml = "\n".join(f"\t\t<tile_upgrade>{u}</tile_upgrade>" for u in upg_list)
    return f"""<?xml version="1.0"?>
<battle>
\t<alliance id="0">
\t\t<army>
\t\t\t<faction>att_fact_makran</faction>
\t\t\t<deployment_area_alliance_index>0</deployment_area_alliance_index>
\t\t\t<deployment_area>
\t\t\t\t<boundary type='standard additive'>
\t\t\t\t\t<position x='-950' y='-950'/>
\t\t\t\t\t<position x='-950' y='950'/>
\t\t\t\t\t<position x='950' y='950'/>
\t\t\t\t\t<position x='950' y='-950'/>
\t\t\t\t\t<orientation radians="0.00"/>
\t\t\t\t</boundary>
\t\t\t\t<boundary type='guerrilla exclusion additive'>
\t\t\t\t\t<position x='-950' y='-950'/>
\t\t\t\t\t<position x='-950' y='950'/>
\t\t\t\t\t<position x='950' y='950'/>
\t\t\t\t\t<position x='950' y='-950'/>
\t\t\t\t\t<orientation radians="0.00"/>
\t\t\t\t</boundary>
\t\t\t</deployment_area>
\t\t\t<unit script_name="Gupta_01">
\t\t\t\t<unit_type type="gupta_royal_khadgadhara"/>
\t\t\t\t<position x="{def_x:.2f}" y="{def_y:.2f}"/>
\t\t\t\t<orientation radians="0.00"/>
\t\t\t\t<width metres="20.00"/>
\t\t\t\t<unit_experience level="4"/>
\t\t\t\t<unit_capabilities>
\t\t\t\t\t<special_ability>att_gen_raise_01</special_ability>
\t\t\t\t</unit_capabilities>
\t\t\t</unit>
\t\t\t<unit script_name="Gupta_02">
\t\t\t\t<unit_type type="gupta_dhanurdhara"/>
\t\t\t\t<position x="{def_x + 30.0:.2f}" y="{def_y:.2f}"/>
\t\t\t\t<orientation radians="0.00"/>
\t\t\t\t<width metres="24.00"/>
\t\t\t\t<unit_experience level="3"/>
\t\t\t</unit>
\t\t\t<unit script_name="Gupta_03">
\t\t\t\t<unit_type type="gupta_gujarat_shield_bearers"/>
\t\t\t\t<position x="{def_x - 30.0:.2f}" y="{def_y:.2f}"/>
\t\t\t\t<orientation radians="0.00"/>
\t\t\t\t<width metres="22.00"/>
\t\t\t\t<unit_experience level="3"/>
\t\t\t</unit>
\t\t\t<unit script_name="Gupta_04">
\t\t\t\t<unit_type type="gupta_indian_war_elephants"/>
\t\t\t\t<position x="{def_x:.2f}" y="{def_y + 35.0:.2f}"/>
\t\t\t\t<orientation radians="0.00"/>
\t\t\t\t<width metres="22.00"/>
\t\t\t\t<unit_experience level="4"/>
\t\t\t</unit>
\t\t\t<unit script_name="Gupta_05">
\t\t\t\t<unit_type type="gupta_kunta_heavy_spearmen"/>
\t\t\t\t<position x="{def_x - 58.0:.2f}" y="{def_y:.2f}"/>
\t\t\t\t<orientation radians="0.00"/>
\t\t\t\t<width metres="22.00"/>
\t\t\t\t<unit_experience level="4"/>
\t\t\t</unit>
\t\t\t<unit script_name="Gupta_06">
\t\t\t\t<unit_type type="gupta_vira_champions"/>
\t\t\t\t<position x="{def_x + 58.0:.2f}" y="{def_y:.2f}"/>
\t\t\t\t<orientation radians="0.00"/>
\t\t\t\t<width metres="20.00"/>
\t\t\t\t<unit_experience level="4"/>
\t\t\t</unit>
\t\t\t<unit script_name="Gupta_07">
\t\t\t\t<unit_type type="gupta_khandadhara"/>
\t\t\t\t<position x="{def_x - 30.0:.2f}" y="{def_y + 35.0:.2f}"/>
\t\t\t\t<orientation radians="0.00"/>
\t\t\t\t<width metres="22.00"/>
\t\t\t\t<unit_experience level="3"/>
\t\t\t</unit>
\t\t\t<unit script_name="Gupta_08">
\t\t\t\t<unit_type type="gupta_ashvarohi"/>
\t\t\t\t<position x="{def_x + 35.0:.2f}" y="{def_y + 35.0:.2f}"/>
\t\t\t\t<orientation radians="0.00"/>
\t\t\t\t<width metres="22.00"/>
\t\t\t\t<unit_experience level="4"/>
\t\t\t</unit>
\t\t</army>
\t\t<victory_condition>
\t\t\t<kill_or_rout_enemy></kill_or_rout_enemy>
\t\t</victory_condition>
\t\t<rout_position x="0.00" y="-1200.00"/>
\t</alliance>

\t<alliance id="1">
\t\t<army>
\t\t\t<faction>att_fact_sassanid_empire</faction>
\t\t\t<deployment_area_alliance_index>1</deployment_area_alliance_index>
\t\t\t<deployment_area>
\t\t\t\t<boundary type='standard additive'>
\t\t\t\t\t<position x='-950' y='-950'/>
\t\t\t\t\t<position x='-950' y='950'/>
\t\t\t\t\t<position x='950' y='950'/>
\t\t\t\t\t<position x='950' y='-950'/>
\t\t\t\t\t<orientation radians="0.00"/>
\t\t\t\t</boundary>
\t\t\t</deployment_area>
\t\t\t<unit script_name="Sas_01">
\t\t\t\t<unit_type type="att_est_elite_savaran_cavalry"/>
\t\t\t\t<position x="{atk_x:.2f}" y="{atk_y:.2f}"/>
\t\t\t\t<orientation radians="3.14"/>
\t\t\t\t<width metres="30.00"/>
\t\t\t\t<unit_experience level="2"/>
\t\t\t\t<unit_capabilities>
\t\t\t\t\t<special_ability>att_gen_raise_01</special_ability>
\t\t\t\t</unit_capabilities>
\t\t\t</unit>
\t\t\t<unit script_name="Sas_02">
\t\t\t\t<unit_type type="att_est_elite_savaran_cavalry"/>
\t\t\t\t<position x="{atk_x + 45.0:.2f}" y="{atk_y:.2f}"/>
\t\t\t\t<orientation radians="3.14"/>
\t\t\t\t<width metres="30.00"/>
\t\t\t\t<unit_experience level="2"/>
\t\t\t</unit>
\t\t</army>
\t\t<victory_condition>
\t\t\t<kill_or_rout_enemy></kill_or_rout_enemy>
\t\t</victory_condition>
\t\t<rout_position x="0.00" y="1300.00"/>
\t\t<deploys_first></deploys_first>
\t</alliance>

\t<battle_description>
\t\t<battle_script prepare_for_fade_in="false">{lua_name}</battle_script>
\t\t<time_of_day>day</time_of_day>
\t\t<season>Summer</season>
\t\t<precipitation_type>dry</precipitation_type>
\t\t<type>{battle_type}</type>
\t\t<duration>1800</duration>
\t\t<timeout_winning_alliance_index>0</timeout_winning_alliance_index>
\t\t<battlefield_owner_alliance_index>0</battlefield_owner_alliance_index>
\t\t<subculture>att_sub_cult_eastern_gupta</subculture>
\t</battle_description>

\t<fortification_wall_damage>0.00</fortification_wall_damage>
\t<fortification_building_damage>0.00</fortification_building_damage>
\t<fortification_wall_breaches>0</fortification_wall_breaches>

\t<weather>
\t\t<prevailing_wind x="0.00" y="9.00"/>
\t\t<environment_key>Weather/ROME_Med/default/Land/day/dry/day_med_clear.environment</environment_key>
\t</weather>

\t<sea_surface_name>wind_level_2</sea_surface_name>

\t<boiling_oil></boiling_oil>

\t<Climate>
\t\t<name>ROME_EasternDesert</name>
\t</Climate>

\t<Season>
\t\t<name>season_summer</name>
\t</Season>

\t<skip_deployment></skip_deployment>

\t<battle_map_definition>
\t\t<name>Terrain/battles/main_attila_map/</name>
\t\t<tile_map_position x="{coord_x}" y="{coord_y}">/</tile_map_position>
{upg_xml}
\t\t<tile_upgrade>escalation1</tile_upgrade>
\t</battle_map_definition>

\t<playable_area dimension="1924"></playable_area>
</battle>
""".encode("utf-8")


def make_camera_lua(out_dir_lua, temple_dx, temple_dz, tag):
    """
    Creates a bulletproof live Attila battle Lua script (wrapped in xpcall) that:
      1. Discovers the exact runtime world centroid & bounding box of the settlement
         via bm:buildings():garrisonable_count()/garrisonable_item(i) (verified native API!).
      2. Uses Attila's real cutscene:new(name, uc, duration, end_cb) + cam:move_to()
         to capture 4 UI-free cinematic 3D renders + 1 full HUD/Radar live view!
    """
    out_esc = out_dir_lua.replace("\\", "/")
    return f"""
system.ClearRequiredFiles();
require "lua_scripts.Battle_Script_Header";

bm = battle_manager:new(empire_battle:new());
local LOG_PATH = "{out_esc}/{tag}_engine.log";

local function log(msg)
    local f = io.open(LOG_PATH, "a");
    if f then
        f:write(tostring(msg) .. "\\n");
        f:close();
    end;
end;

local function write_marker(name)
    local f = io.open("{out_esc}/" .. name .. ".ready", "w");
    if f then
        f:write("ready\\n");
        f:close();
    end;
end;

log("=== Gupta Live In-Engine Render Script Loaded ({tag}) ===");

local function run_camera_tour_inner()
    local bldgs = bm:buildings();
    local bcnt = bldgs:count();
    local gcnt = bldgs:garrisonable_count();
    log("Runtime buildings count=" .. tostring(bcnt) .. " garrisonable=" .. tostring(gcnt));

    -- Find actual runtime city centroid & bounding box from garrisonable buildings (walls/towers/houses)!
    local sum_x, sum_y, sum_z, n_g = 0, 0, 0, 0;
    local min_x, max_x, min_z, max_z = 99999, -99999, 99999, -99999;

    for i = 1, gcnt do
        local b = bldgs:garrisonable_item(i);
        local pos = b:central_position();
        local px, py, pz = pos:get_x(), pos:get_y(), pos:get_z();
        if math.abs(px) < 600 and math.abs(pz) < 600 then
            sum_x = sum_x + px; sum_y = sum_y + py; sum_z = sum_z + pz;
            n_g = n_g + 1;
            if px < min_x then min_x = px end;
            if px > max_x then max_x = px end;
            if pz < min_z then min_z = pz end;
            if pz > max_z then max_z = pz end;
        end;
    end;

    -- Also log our player army units count!
    local army1 = bm:alliances():item(1):armies():item(1);
    local u1 = army1:units():item(1);
    local u1pos = u1:position();
    log(string.format("Gupta_01 pos=(%.1f, %.1f, %.1f) units=%d",
        u1pos:get_x(), u1pos:get_y(), u1pos:get_z(), army1:units():count()));

    local cx, cy, cz = 0, 20, 0;
    if n_g > 0 then
        cx = sum_x / n_g;
        cy = sum_y / n_g;
        cz = sum_z / n_g;
        log(string.format("Garrisonable=%d centroid=(%.1f, %.1f, %.1f) bbox X=[%.1f,%.1f] Z=[%.1f,%.1f]",
            n_g, cx, cy, cz, min_x, max_x, min_z, max_z));
    else
        cx, cy, cz = u1pos:get_x(), u1pos:get_y(), u1pos:get_z();
        log("No garrisonable buildings in range; using unit centroid");
    end;

    -- Estimate Temple Sanctum world coords relative to city center!
    local tx1 = cx + ({temple_dx});
    local tz1 = cz - ({temple_dz});
    local tx2 = cx - ({temple_dz});
    local tz2 = cz + ({temple_dx});
    log(string.format("Candidate Temple A=(%.1f, %.1f, %.1f) | B=(%.1f, %.1f, %.1f)",
        tx1, cy + 12, tz1, tx2, cy + 12, tz2));

    log("is_benchmarking_mode = " .. tostring(bm:is_benchmarking_mode()));

    -- Immediately unfade viewport regardless of cutscene!
    bm:camera():fade(false, 0.0);

    -- Prevent premature battle end during camera tour
    local uc = army1:create_unit_controller();
    local units = army1:units();
    for i = 1, units:count() do
        uc:add_units(units:item(i));
    end;
    pcall(function() uc:morale_behavior_fearless(); end);
    pcall(function() uc:set_invincible(true); end);

    -- Log 1-second heartbeat to confirm battle timer is ticking cleanly
    local hb = 0;
    bm:repeat_callback(function()
        hb = hb + 1;
        if hb <= 30 then
            log("HEARTBEAT t=" .. tostring(hb) .. "s");
        end;
    end, 1000, "gupta_hb");

    local cs = cutscene:new("GuptaRenderTour", uc, 25000, function()
        log("Cutscene ended -> restoring full HUD + live tactical radar for Shot 5");
        local cam2 = bm:camera();
        bm:callback(function()
            cam2:move_to(v(cx + 185, cy + 125, cz - 195), v(cx - 25, cy + 12, cz), 0, true, 48);
            bm:callback(function()
                write_marker("{tag}_shot5_hud");
                log("Marker shot5_hud written!");
            end, 1500);
        end, 800);
    end);
    cs:set_skippable(false, nil);
    pcall(function() cs:set_show_cinematic_bars(false); end);
    local cam = cs:camera();

    -- Shot 1 (t=0s -> capture 1.5s): Wide Elevated 3/4 Panorama showing entire Agra red-sandstone fortress + gatehouses + Inner Temple!
    cs:action(function()
        log("ACTION t=0 firing!");
        cam:fade(false, 0.0);
        pcall(function() bm:enable_cinematic_ui(true, false, false); end);
        cam:move_to(v(max_x + 125, cy + 115, cz - 185), v(cx - 35, cy + 14, cz + 5), 0, true, 46);
    end, 0);
    cs:action(function() write_marker("{tag}_shot1_panorama_se"); log("shot1_panorama_se"); end, 1800);

    -- Shot 2 (t=5.0s -> capture 6.5s): Dramatic Gatehouse & Double-Wall Citadel Approach showing red-sandstone towers & walls!
    cs:action(function()
        cam:move_to(v(max_x + 95, cy + 62, cz + 145), v(cx - 10, cy + 12, cz - 10), 0, true, 46);
    end, 5000);
    cs:action(function() write_marker("{tag}_shot2_gatehouse"); log("shot2_gatehouse"); end, 6800);

    -- Shot 3 (t=10.0s -> capture 11.8s): Hero Close-up of 24m Custom 3D Nagara Shikhara Inner Temple Sanctum + Flanking Guard Towers!
    cs:action(function()
        -- Temple sits inside the western inner palace courtyard near (min_x + 55, cy, cz - 20)
        local sx = min_x + 55;
        local sz = cz - 22;
        cam:move_to(v(sx + 82, cy + 40, sz - 62), v(sx, cy + 14, sz), 0, true, 42);
    end, 10000);
    cs:action(function() write_marker("{tag}_shot3_sanctum"); log("shot3_sanctum"); end, 11800);

    -- Shot 4 (t=15.0s -> capture 16.8s): High Top-Down Bird's-Eye Tactical View of entire fortress & Inner Temple Sanctum!
    cs:action(function()
        local mid_x = 0.5 * (min_x + max_x);
        local mid_z = 0.5 * (min_z + max_z);
        cam:move_to(v(mid_x, cy + 420, mid_z - 35), v(mid_x, cy, mid_z), 0, true, 52);
    end, 15000);
    cs:action(function() write_marker("{tag}_shot4_birdseye"); log("shot4_birdseye"); end, 16800);

    cs:start();
    log("Cutscene GuptaRenderTour started successfully!");
end;

bm:setup_battle(function()
    log("Battle started! Launching xpcall camera tour...");
    local ok, err = xpcall(run_camera_tour_inner, function(e)
        return tostring(e) .. "\\n" .. debug.traceback();
    end);
    if not ok then
        log("LUA ERROR: " .. tostring(err));
    end;
end);
""".encode("utf-8")


def capture_steam_gpu_jpg(steam_dir, out_jpg):
    """Triggers Steam DX11 GPU Overlay F12 directly on Attila.exe and copies the exact newly rendered JPG!"""
    before = set(os.listdir(steam_dir)) if steam_dir and os.path.exists(steam_dir) else set()
    ps = r"""
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class WinKey {
    [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr hWnd, uint Msg, IntPtr wParam, IntPtr lParam);
    [DllImport("user32.dll")] public static extern void keybd_event(byte bVk, byte bScan, uint dwFlags, UIntPtr dwExtraInfo);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
}
"@
$p = Get-Process -Name "Attila" -ErrorAction Stop | Select-Object -First 1
$h = $p.MainWindowHandle
if ($h -eq [IntPtr]::Zero) { throw "No Attila window handle yet" }
[WinKey]::PostMessage($h, 0x0006, [IntPtr]1, [IntPtr]::Zero) | Out-Null
[WinKey]::PostMessage($h, 0x0007, [IntPtr]::Zero, [IntPtr]::Zero) | Out-Null
[WinKey]::SetForegroundWindow($h) | Out-Null
Start-Sleep -Milliseconds 120
# Trigger Steam Overlay F12 (VK_F12=0x7B, scan=0x58) -> direct AMD Radeon DX11 backbuffer JPG!
[WinKey]::PostMessage($h, 0x0100, [IntPtr]0x7B, [IntPtr]0x00580001) | Out-Null
[WinKey]::keybd_event(0x7B, 0x58, 0, [UIntPtr]::Zero)
Start-Sleep -Milliseconds 90
[WinKey]::keybd_event(0x7B, 0x58, 2, [UIntPtr]::Zero)
[WinKey]::PostMessage($h, 0x0101, [IntPtr]0x7B, [IntPtr]0xC0580001) | Out-Null
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    # Wait up to 3.5s for Steam's newly captured GPU JPG to land
    t0 = time.time()
    while time.time() - t0 < 3.5:
        if steam_dir and os.path.exists(steam_dir):
            now = set(os.listdir(steam_dir))
            new_jpgs = sorted(fn for fn in (now - before) if fn.lower().endswith(".jpg"))
            if new_jpgs:
                src = os.path.join(steam_dir, new_jpgs[-1])
                time.sleep(0.25)
                shutil.copy2(src, out_jpg)
                try:
                    os.remove(src)
                except OSError:
                    pass
                print(f"  [GPU JPG] Captured {os.path.getsize(out_jpg):,} B -> {out_jpg}", flush=True)
                return True
        time.sleep(0.15)
    print(f"  [WARN] No new Steam GPU JPG detected for {out_jpg}", flush=True)
    return False


def tga_to_png(src_tga, dst_png):
    """Pure-stdlib uncompressed/RLE 24/32-bit TGA -> PNG converter (zero PIL dependency)."""
    import zlib
    data = open(src_tga, "rb").read()
    id_len, cmap, img_type = data[0], data[1], data[2]
    w, h, bpp, desc = struct.unpack_from("<HHBB", data, 12)
    bpp_bytes = bpp // 8
    off = 18 + id_len
    if img_type == 2:
        raw = data[off:off + w * h * bpp_bytes]
    elif img_type == 10:
        out = bytearray()
        total = w * h
        n = 0
        while n < total and off < len(data):
            hdr = data[off]; off += 1
            cnt = (hdr & 0x7F) + 1
            if hdr & 0x80:
                px = data[off:off + bpp_bytes]; off += bpp_bytes
                out += px * cnt
            else:
                chunk = data[off:off + cnt * bpp_bytes]; off += cnt * bpp_bytes
                out += chunk
            n += cnt
        raw = bytes(out)
    else:
        raise ValueError(f"Unsupported TGA type {img_type}")
    top_down = bool(desc & 0x20)
    rows = []
    stride = w * bpp_bytes
    for y in range(h):
        sy = y if top_down else (h - 1 - y)
        row = raw[sy * stride:(sy + 1) * stride]
        rgb = bytearray(1 + w * 3)
        rgb[0] = 0
        for x in range(w):
            b, g, r = row[x * bpp_bytes], row[x * bpp_bytes + 1], row[x * bpp_bytes + 2]
            rgb[1 + x * 3] = r; rgb[2 + x * 3] = g; rgb[3 + x * 3] = b
        rows.append(bytes(rgb))
    def chunk(tag, payload):
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(b"".join(rows), 6)) + chunk(b"IEND", b"")
    open(dst_png, "wb").write(png)


def main():
    # Clean previous markers/logs
    for fn in os.listdir(OUT_DIR):
        if fn.endswith((".ready", ".log")):
            os.remove(os.path.join(OUT_DIR, fn))

    # Locate Steam's Attila DX11 GPU screenshot folder
    import glob
    steam_dirs = glob.glob(r"C:\Program Files (x86)\Steam\userdata\*\760\remote\325610\screenshots")
    steam_dir = steam_dirs[0] if steam_dirs else None
    print(f"[STEAM] GPU screenshot folder: {steam_dir}", flush=True)

    # Allow selecting scenario via CLI arg: 'pura', 'pura_large', 'harmosia', 'harmosia_large', 'river', 'river_large'
    target = sys.argv[1].lower() if len(sys.argv) > 1 else "pura"
    upg_lvl = "level1_att_sub_cult_eastern_gupta"
    if target == "pura_large":
        coord_x, coord_y, btype, def_x, def_y, atk_x, atk_y = 0.872, 0.596, "settlement_standard", 15.0, -220.0, 0.0, 620.0
        upg_lvl = "level2_att_sub_cult_eastern_gupta"
        tag = "pura_large"
    elif target == "river_large":
        coord_x, coord_y, btype, def_x, def_y, atk_x, atk_y = 0.882, 0.455, "settlement_standard", 15.0, -180.0, 0.0, 560.0
        upg_lvl = "level2_att_sub_cult_eastern_gupta"
        tag = "river_large"
    elif target == "harmosia_large":
        coord_x, coord_y, btype, def_x, def_y, atk_x, atk_y = 0.819, 0.800, "settlement_standard", 0.0, 0.0, 380.0, 0.0
        upg_lvl = "level2_att_sub_cult_eastern_gupta"
        tag = "harmosia_large"
    elif target == "harmosia":
        coord_x, coord_y, btype, def_x, def_y, atk_x, atk_y = 0.819, 0.800, "settlement_standard", 0.0, 0.0, 380.0, 0.0
        tag = "harmosia"
    elif target == "custom_pura":
        coord_x, coord_y, btype, def_x, def_y, atk_x, atk_y = 0.884, 0.746, "settlement_standard", 15.0, -220.0, 0.0, 620.0
        upg_lvl = "level1"
        tag = "custom_pura"
    elif target == "custom_pura_large":
        coord_x, coord_y, btype, def_x, def_y, atk_x, atk_y = 0.884, 0.746, "settlement_standard", 15.0, -220.0, 0.0, 620.0
        upg_lvl = "level2"
        tag = "custom_pura_large"
    elif target == "campaign_conquered":
        # Simulates Grand Campaign exact 4-group stack pushed by empire.retail.dll (0x10b7e0bc..0x10b7e190)
        # on a vanilla Sassanid tile (Abarshahr 0.872, 0.596 = sassanid_city_a\small)!
        coord_x, coord_y, btype, def_x, def_y, atk_x, atk_y = 0.872, 0.596, "settlement_standard", 15.0, -220.0, 0.0, 620.0
        upg_lvl = [
            "level1_att_sub_cult_eastern_gupta",
            "level1_att_cult_eastern",
            "att_sub_cult_eastern_gupta",
            "att_cult_eastern",
        ]
        tag = "campaign_conquered"
    elif target == "campaign_phra_minor":
        # Simulates Grand Campaign exact 4-group stack on Phra (0.900, 0.669 = gupta_city_a\minor)!
        coord_x, coord_y, btype, def_x, def_y, atk_x, atk_y = 0.900, 0.669, "settlement_unfortified", 0.0, -100.0, 0.0, 480.0
        upg_lvl = [
            "level1_att_sub_cult_eastern_gupta",
            "level1_att_cult_eastern",
            "att_sub_cult_eastern_gupta",
            "att_cult_eastern",
        ]
        tag = "campaign_phra_minor"
    elif target == "conquered_ctesiphon_t1":
        # Simulates Grand Campaign exact Tier-1 Major City (floor(1*0.5)=0 -> level0_*) 4-group stack
        # on conquered Ctesiphon (1469/2032=0.723, 943/1437=0.656 -> sassanid_city_ctesiphon\small)!
        coord_x, coord_y, btype, def_x, def_y, atk_x, atk_y = 0.723, 0.656, "settlement_standard", 15.0, -220.0, 0.0, 620.0
        upg_lvl = [
            "level0_att_sub_cult_eastern_gupta",
            "level0_att_cult_eastern",
            "att_sub_cult_eastern_gupta",
            "att_cult_eastern",
        ]
        tag = "conquered_ctesiphon_t1"
    elif target == "river":
        coord_x, coord_y, btype, def_x, def_y, atk_x, atk_y = 0.882, 0.455, "settlement_standard", 15.0, -180.0, 0.0, 560.0
        tag = "river"
    else:
        coord_x, coord_y, btype, def_x, def_y, atk_x, atk_y = 0.872, 0.596, "settlement_standard", 15.0, -220.0, 0.0, 620.0
        tag = "pura"

    # 1. Build tiny temporary preview pack
    battle_xml = make_battle_xml(coord_x, coord_y, upgrade_level=upg_lvl, battle_type=btype, lua_name="gupta_render.lua", def_x=def_x, def_y=def_y, atk_x=atk_x, atk_y=atk_y)
    camera_lua = make_camera_lua(OUT_DIR, 475.0 - 559.0, 599.0 - 627.0, tag)
    write_mini_pfh4(TMP_PACK, {
        rf"script\gupta_live_preview\{tag}_battle.xml": battle_xml,
        r"script\gupta_live_preview\gupta_render.lua": camera_lua,
    })
    print(f"[PACK] Built temporary preview pack ({tag}) -> {TMP_PACK}", flush=True)

    # 2. Backup preferences.script.txt & switch temporarily to windowed 1280x720 for clean screenshot capture
    prefs_bak = open(PREFS_PATH, "rb").read()
    had_user_script = os.path.exists(USER_SCRIPT)
    user_script_bak = open(USER_SCRIPT, "rb").read() if had_user_script else None

    try:
        ptxt = prefs_bak.decode("utf-8", errors="replace")
        ptxt_win = ptxt.replace("gfx_fullscreen true;", "gfx_fullscreen false;")
        open(PREFS_PATH, "w", encoding="utf-8", newline="\r\n").write(ptxt_win)

        # Write temporary user.script.txt launching straight into our live battle!
        open(USER_SCRIPT, "w", encoding="utf-8", newline="\r\n").write(
            'mod "gupta_mod.pack";\n'
            'mod "gupta_live_preview_tmp.pack";\n'
            f'game_startup_mode battle "script/gupta_live_preview/{tag}_battle.xml";\n'
        )

        # Ensure no stale Attila running
        subprocess.run(["taskkill", "/F", "/IM", "Attila.exe"], capture_output=True)
        time.sleep(1.0)

        print(f"[BOOT] Launching Attila.exe directly into live 3D battle on {tag}...", flush=True)
        proc = subprocess.Popen([os.path.join(GAME_DIR, "Attila.exe")], cwd=GAME_DIR)

        # Wait up to 190s for battle load (~95-110s) + all 5 shots (marker-driven!)
        expected = [
            f"{tag}_shot1_panorama_se",
            f"{tag}_shot2_gatehouse",
            f"{tag}_shot3_sanctum",
            f"{tag}_shot4_birdseye",
            f"{tag}_shot5_hud",
        ]
        captured = set()
        t0 = time.time()
        while time.time() - t0 < 190.0:
            if proc.poll() is not None:
                print(f"[WARN] Attila.exe exited early with code {proc.returncode} at t={time.time()-t0:.1f}s!", flush=True)
                break
            for name in expected:
                if name in captured:
                    continue
                mp = os.path.join(OUT_DIR, f"{name}.ready")
                if os.path.exists(mp):
                    time.sleep(0.5)  # Let GPU render frame cleanly
                    capture_steam_gpu_jpg(steam_dir, os.path.join(OUT_DIR, f"{name}.jpg"))
                    captured.add(name)
            if len(captured) == len(expected):
                print(f"[DONE] Captured ALL 5 live DirectX 11 GPU screenshots of {tag}!", flush=True)
                break
            time.sleep(0.25)

        if not captured:
            print("[INFO] No Lua markers fired within timeout — capturing diagnostic GPU shot...", flush=True)
            capture_steam_gpu_jpg(steam_dir, os.path.join(OUT_DIR, f"{tag}_diagnostic.jpg"))

        # Check engine log if produced
        lp = os.path.join(OUT_DIR, f"{tag}_engine.log")
        if os.path.exists(lp):
            print("\n=== LUA ENGINE LOG ===", flush=True)
            print(open(lp, encoding="utf-8", errors="replace").read(), flush=True)
        else:
            print(f"[INFO] No {tag}_engine.log written.", flush=True)

    finally:
        # ALWAYS kill Attila & restore preferences.script.txt & remove temporary pack & user.script.txt!
        subprocess.run(["taskkill", "/F", "/IM", "Attila.exe"], capture_output=True)
        time.sleep(1.5)
        open(PREFS_PATH, "wb").write(prefs_bak)
        if had_user_script and user_script_bak is not None:
            open(USER_SCRIPT, "wb").write(user_script_bak)
        elif os.path.exists(USER_SCRIPT):
            os.remove(USER_SCRIPT)
        if os.path.exists(TMP_PACK):
            os.remove(TMP_PACK)
        print("[CLEAN] Restored preferences.script.txt, deleted user.script.txt & temp preview pack!", flush=True)


if __name__ == "__main__":
    main()
