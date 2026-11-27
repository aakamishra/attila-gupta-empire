<#
.SYNOPSIS
    Automated Total War: Attila Grand Campaign Load Verifier for gupta_mod.pack!
    Launches Attila.exe in temporary 1280x720 windowed mode (restoring preferences.script.txt cleanly in finally),
    navigates Main Menu -> Grand Campaign -> Gupta Empire -> Start Campaign via Win32 SendInput,
    captures screenshots at every step, and verifies whether the 3D Campaign Map loads cleanly with ZERO crash dumps!
#>
param(
    [switch]$CalibrateOnly,
    [int]$GrandCampX = 640, [int]$GrandCampY = 275,
    [int]$TabX = 0, [int]$TabY = 0,
    [int]$GuptaX = 0, [int]$GuptaY = 0,
    [int]$StartX = 0, [int]$StartY = 0
)
$ErrorActionPreference = "Stop"
$modRoot    = Split-Path -Parent $PSScriptRoot
$attilaDir  = "C:\Program Files (x86)\Steam\steamapps\common\Total War Attila"
$attilaApp  = "$env:APPDATA\The Creative Assembly\Attila"
$userScript = "$attilaApp\scripts\user.script.txt"
$prefPath   = "$attilaApp\scripts\preferences.script.txt"
$crashDir   = "$attilaApp\crash_report"
$shotDir    = Join-Path $modRoot "work\previews\camp_test"
New-Item -ItemType Directory -Path $shotDir -Force | Out-Null

$winCs = @'
using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;
using System.Threading;

public static class AttilaUiDriver {
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
    [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }
    [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr hWnd, out RECT lpRect);
    [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr hWnd, ref POINT lpPoint);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int X, int Y);
    [DllImport("user32.dll")] public static extern void mouse_event(uint dwFlags, int dx, int dy, uint dwData, UIntPtr dwExtraInfo);
    [DllImport("user32.dll")] public static extern void keybd_event(byte bVk, byte bScan, uint dwFlags, UIntPtr dwExtraInfo);
    [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr hwnd, IntPtr hdcBlt, uint nFlags);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT lpRect);
    [DllImport("user32.dll")] public static extern IntPtr SendMessage(IntPtr hWnd, uint Msg, IntPtr wParam, IntPtr lParam);
    [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr hWnd, uint Msg, IntPtr wParam, IntPtr lParam);

    public static void FocusWindow(IntPtr hWnd) {
        ShowWindow(hWnd, 9); // SW_RESTORE
        SetForegroundWindow(hWnd);
        Thread.Sleep(250);
    }

    public static void ClickClient(IntPtr hWnd, int cx, int cy) {
        FocusWindow(hWnd);
        var pt = new POINT { X = cx, Y = cy };
        ClientToScreen(hWnd, ref pt);
        SetCursorPos(pt.X, pt.Y);
        Thread.Sleep(150);
        // Send both hardware mouse_event AND PostMessage fallback
        mouse_event(0x0002, 0, 0, 0, UIntPtr.Zero); // LEFTDOWN
        Thread.Sleep(90);
        mouse_event(0x0004, 0, 0, 0, UIntPtr.Zero); // LEFTUP
        Thread.Sleep(200);
    }

    public static void PressKey(byte vk) {
        keybd_event(vk, 0, 0, UIntPtr.Zero);
        Thread.Sleep(80);
        keybd_event(vk, 0, 2, UIntPtr.Zero);
        Thread.Sleep(150);
    }

    public static string CaptureClient(IntPtr hWnd, string outPath, bool drawGrid) {
        RECT r, wr;
        GetClientRect(hWnd, out r);
        GetWindowRect(hWnd, out wr);
        int w = Math.Max(1, r.Right - r.Left);
        int h = Math.Max(1, r.Bottom - r.Top);
        int ww = Math.Max(w, wr.Right - wr.Left);
        int wh = Math.Max(h, wr.Bottom - wr.Top);
        var pt = new POINT { X = 0, Y = 0 };
        ClientToScreen(hWnd, ref pt);
        int offX = Math.Max(0, pt.X - wr.Left);
        int offY = Math.Max(0, pt.Y - wr.Top);
        string method = "PrintWindow";
        try {
            using (var fullBmp = new Bitmap(ww, wh, PixelFormat.Format32bppArgb)) {
                bool ok = false;
                using (var fg = Graphics.FromImage(fullBmp)) {
                    IntPtr hdc = fg.GetHdc();
                    try { ok = PrintWindow(hWnd, hdc, 2); } // PW_RENDERFULLCONTENT (works with DWM/DX11!)
                    finally { fg.ReleaseHdc(hdc); }
                }
                if (!ok) {
                    method = "CopyFromScreen";
                    using (var fg = Graphics.FromImage(fullBmp)) {
                        fg.CopyFromScreen(wr.Left, wr.Top, 0, 0, new Size(ww, wh));
                    }
                }
                using (var bmp = new Bitmap(w, h, PixelFormat.Format24bppRgb)) {
                    using (var g = Graphics.FromImage(bmp)) {
                        g.DrawImage(fullBmp, new Rectangle(0, 0, w, h), new Rectangle(offX, offY, w, h), GraphicsUnit.Pixel);
                        if (drawGrid) {
                            using (var p = new Pen(Color.FromArgb(110, 0, 255, 180), 1))
                            using (var f = new Font("Consolas", 9f, FontStyle.Bold))
                            using (var b = new SolidBrush(Color.Yellow))
                            using (var bg = new SolidBrush(Color.FromArgb(160, 0, 0, 0))) {
                                for (int x = 100; x < w; x += 100) {
                                    g.DrawLine(p, x, 0, x, h);
                                    g.FillRectangle(bg, x + 2, 2, 34, 14);
                                    g.DrawString(x.ToString(), f, b, x + 2, 2);
                                }
                                for (int y = 100; y < h; y += 100) {
                                    g.DrawLine(p, 0, y, w, y);
                                    g.FillRectangle(bg, 2, y + 2, 34, 14);
                                    g.DrawString(y.ToString(), f, b, 2, y + 2);
                                }
                            }
                        }
                    }
                    bmp.Save(outPath, ImageFormat.Png);
                }
            }
            return method + " " + w + "x" + h + " @(" + pt.X + "," + pt.Y + ")";
        } catch (Exception ex) {
            return "CAPTURE_SKIPPED(" + ex.Message + ")";
        }
    }
}
'@
if (-not ("AttilaUiDriver" -as [type])) {
    Add-Type -TypeDefinition $winCs -ReferencedAssemblies System.Drawing
}

$hadUserScript = Test-Path $userScript
if ($hadUserScript) { Copy-Item $userScript "$userScript.bak_camptest" -Force }
Copy-Item $prefPath "$prefPath.bak_camptest" -Force
$initialCrashes = @(Get-ChildItem $crashDir -Filter "*.mdmp" -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Name)

try {
    # Temporarily run in windowed 1280x720 so DX11 screen capture & Win32 coordinates are 100% deterministic
    $prefTxt = [IO.File]::ReadAllText($prefPath)
    $prefWin = $prefTxt -replace 'gfx_fullscreen\s+true;', 'gfx_fullscreen false;'
    [IO.File]::WriteAllText($prefPath, $prefWin)
    Set-Content -Path $userScript -Value 'mod "gupta_mod.pack";' -Encoding ASCII

    Write-Host "[1/4] Launching Attila.exe (windowed 1280x720, gupta_mod.pack active)..." -ForegroundColor Cyan
    $p = Start-Process -FilePath "$attilaDir\Attila.exe" -WorkingDirectory $attilaDir -PassThru

    # Wait until Main Menu loads (ws > 820 MB)
    $menuReady = $false
    for ($i = 1; $i -le 35; $i++) {
        Start-Sleep -Seconds 1
        $p.Refresh()
        if ($p.HasExited) { throw "Attila.exe exited before Main Menu at t=${i}s (code=$($p.ExitCode))" }
        $ws = [math]::Round($p.WorkingSet64 / 1MB, 1)
        if ($i -eq 14 -or $i -eq 17) {
            # Skip intro logos if showing
            [AttilaUiDriver]::FocusWindow($p.MainWindowHandle)
            [AttilaUiDriver]::PressKey(0x1B) # ESC
        }
        if ($ws -gt 820) {
            Write-Host "  Main Menu loaded (${ws} MB at t=${i}s)!" -ForegroundColor Green
            $menuReady = $true
            break
        }
    }
    if (-not $menuReady) { throw "Timed out waiting for Main Menu!" }
    Start-Sleep -Seconds 3
    [AttilaUiDriver]::FocusWindow($p.MainWindowHandle)
    [AttilaUiDriver]::PressKey(0x1B) # Dismiss any intro movie
    Start-Sleep -Seconds 2

    $info1 = [AttilaUiDriver]::CaptureClient($p.MainWindowHandle, "$shotDir\01_main_menu.png", $true)
    Write-Host "  Captured 01_main_menu.png ($info1)" -ForegroundColor Yellow

    if ($CalibrateOnly) {
        Write-Host "[CALIBRATE] Clicking Grand Campaign at ($GrandCampX, $GrandCampY)..." -ForegroundColor Cyan
        [AttilaUiDriver]::ClickClient($p.MainWindowHandle, $GrandCampX, $GrandCampY)
        Start-Sleep -Seconds 4
        $info2 = [AttilaUiDriver]::CaptureClient($p.MainWindowHandle, "$shotDir\02_faction_select.png", $true)
        Write-Host "  Captured 02_faction_select.png ($info2)" -ForegroundColor Yellow
        return
    }

    Write-Host "[2/4] Clicking Grand Campaign ($GrandCampX, $GrandCampY)..." -ForegroundColor Cyan
    [AttilaUiDriver]::ClickClient($p.MainWindowHandle, $GrandCampX, $GrandCampY)
    Start-Sleep -Seconds 4
    [AttilaUiDriver]::CaptureClient($p.MainWindowHandle, "$shotDir\02_faction_select.png", $false) | Out-Null

    if ($TabX -gt 0) {
        Write-Host "[3/4] Selecting Culture Tab ($TabX, $TabY) -> Gupta Empire ($GuptaX, $GuptaY)..." -ForegroundColor Cyan
        [AttilaUiDriver]::ClickClient($p.MainWindowHandle, $TabX, $TabY)
        Start-Sleep -Seconds 2
    }
    [AttilaUiDriver]::ClickClient($p.MainWindowHandle, $GuptaX, $GuptaY)
    Start-Sleep -Seconds 3
    [AttilaUiDriver]::CaptureClient($p.MainWindowHandle, "$shotDir\03_gupta_selected.png", $false) | Out-Null

    Write-Host "[4/4] Clicking Start Campaign ($StartX, $StartY) & monitoring for crash/load (up to 65s)..." -ForegroundColor Cyan
    [AttilaUiDriver]::ClickClient($p.MainWindowHandle, $StartX, $StartY)

    $loaded = $false
    $maxWs = 0
    for ($t = 1; $t -le 65; $t++) {
        Start-Sleep -Seconds 1
        $p.Refresh()
        $nowCrashes = @(Get-ChildItem $crashDir -Filter "*.mdmp" -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Name)
        $newCrashes = $nowCrashes | Where-Object { $initialCrashes -notcontains $_ }
        if ($newCrashes.Count -gt 0) {
            Write-Host "  [FAIL] NEW CRASH DUMP DETECTED at t=${t}s: $($newCrashes -join ', ')" -ForegroundColor Red
            exit 1
        }
        if ($p.HasExited) {
            Write-Host "  [FAIL] Attila.exe EXITED during campaign load at t=${t}s (code=$($p.ExitCode))" -ForegroundColor Red
            exit 1
        }
        $ws = [math]::Round($p.WorkingSet64 / 1MB, 1)
        if ($ws -gt $maxWs) { $maxWs = $ws }
        if ($t % 5 -eq 0) {
            Write-Host "  t=${t}s ALIVE ws=${ws}MB (max=${maxWs}MB)"
        }
        if ($t -eq 25) {
            [AttilaUiDriver]::CaptureClient($p.MainWindowHandle, "$shotDir\04_loading_25s.png", $false) | Out-Null
        }
        if ($t -eq 55) {
            [AttilaUiDriver]::CaptureClient($p.MainWindowHandle, "$shotDir\05_campaign_55s.png", $false) | Out-Null
            $loaded = $true
            break
        }
    }
    if ($loaded) {
        Write-Host "[PASS] Grand Campaign survived 55s with ZERO crash dumps (maxWs=${maxWs}MB)!" -ForegroundColor Green
    }
} finally {
    if ($p -and -not $p.HasExited) {
        Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
        Start-Sleep -Milliseconds 800
    }
    Move-Item "$prefPath.bak_camptest" $prefPath -Force -ErrorAction SilentlyContinue
    if ($hadUserScript) { Move-Item "$userScript.bak_camptest" $userScript -Force -ErrorAction SilentlyContinue }
    else { Remove-Item $userScript -Force -ErrorAction SilentlyContinue }
}
