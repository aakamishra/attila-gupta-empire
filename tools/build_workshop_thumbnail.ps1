<#
.SYNOPSIS
    Builds the 512x512 Steam Workshop thumbnail (gupta_mod.png, < 1 MB) for
    Total War: Attila — Gupta Empire (395 AD) Mod using zero-dependency .NET System.Drawing.
#>
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing

$ModRoot   = Split-Path -Parent $PSScriptRoot
$GameData  = "C:\Program Files (x86)\Steam\steamapps\common\Total War Attila\data"
$SrcArt    = Join-Path $ModRoot "work\previews\gupta_workshop_thumb_raw.jpg"
$OutRel    = Join-Path $ModRoot "release\gupta_mod.png"
$OutPrev   = Join-Path $ModRoot "work\previews\gupta_mod_thumb_512.png"
$OutClean  = Join-Path $ModRoot "work\previews\gupta_mod_thumb_clean.png"
$OutData   = Join-Path $GameData "gupta_mod.png"

if (-not (Test-Path $SrcArt)) { throw "Source key art not found: $SrcArt" }
New-Item -ItemType Directory -Path (Split-Path $OutRel) -Force | Out-Null
New-Item -ItemType Directory -Path (Split-Path $OutPrev) -Force | Out-Null

$rawImg = [System.Drawing.Image]::FromFile($SrcArt)
$bmp    = New-Object System.Drawing.Bitmap(512, 512, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
$g      = [System.Drawing.Graphics]::FromImage($bmp)

try {
    $g.InterpolationMode  = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.SmoothingMode      = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
    $g.PixelOffsetMode    = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
    $g.TextRenderingHint  = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit

    # 1. Draw full-bleed 512x512 base art & save text-free clean copy
    $g.DrawImage($rawImg, 0, 0, 512, 512)
    $bmp.Save($OutClean, [System.Drawing.Imaging.ImageFormat]::Png)

    # 2. Subtle top darkening + bottom crimson-charcoal vignette for title legibility
    $topRect  = New-Object System.Drawing.Rectangle(0, 0, 512, 46)
    $topBrush = New-Object System.Drawing.Drawing2D.LinearGradientBrush(
        $topRect,
        [System.Drawing.Color]::FromArgb(120, 16, 8, 6),
        [System.Drawing.Color]::FromArgb(0, 16, 8, 6),
        90.0
    )
    $g.FillRectangle($topBrush, $topRect)
    $topBrush.Dispose()

    $botRect  = New-Object System.Drawing.Rectangle(0, 350, 512, 162)
    $botBrush = New-Object System.Drawing.Drawing2D.LinearGradientBrush(
        $botRect,
        [System.Drawing.Color]::FromArgb(0, 18, 7, 5),
        [System.Drawing.Color]::FromArgb(238, 18, 7, 5),
        90.0
    )
    $g.FillRectangle($botBrush, $botRect)
    $botBrush.Dispose()

    # 3. Antique Total War bronze/gold double border bevel
    $penDark = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(255, 24, 12, 8), 6)
    $g.DrawRectangle($penDark, 3, 3, 506, 506)
    $penDark.Dispose()

    $penGold = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(235, 218, 172, 80), 2)
    $g.DrawRectangle($penGold, 7, 7, 497, 497)
    $penGold.Dispose()

    $penCrim = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(190, 125, 36, 20), 1)
    $g.DrawRectangle($penCrim, 10, 10, 491, 491)
    $penCrim.Dispose()

    # 4. Ornamental gold divider rule with central diamond
    $divY = 466
    $penRule = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(225, 222, 178, 86), 2)
    $g.DrawLine($penRule, 120, $divY, 224, $divY)
    $g.DrawLine($penRule, 288, $divY, 392, $divY)
    $penRule.Dispose()

    $diamond = @(
        (New-Object System.Drawing.Point(256, ($divY - 5))),
        (New-Object System.Drawing.Point(262, $divY)),
        (New-Object System.Drawing.Point(256, ($divY + 5))),
        (New-Object System.Drawing.Point(250, $divY))
    )
    $diaBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(245, 242, 204, 110))
    $g.FillPolygon($diaBrush, $diamond)
    $diaBrush.Dispose()

    # 5. Gilded serif typography: "GUPTA EMPIRE" + "395 AD"
    $sf = New-Object System.Drawing.StringFormat
    $sf.Alignment = [System.Drawing.StringAlignment]::Center
    $sf.LineAlignment = [System.Drawing.StringAlignment]::Near

    $fontFamily = "Palatino Linotype"
    try { $testF = New-Object System.Drawing.Font($fontFamily, 36, [System.Drawing.FontStyle]::Bold); $testF.Dispose() }
    catch { $fontFamily = "Georgia" }

    $titleFont = New-Object System.Drawing.Font($fontFamily, 34, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
    $subFont   = New-Object System.Drawing.Font($fontFamily, 18, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)

    $shadowBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(235, 10, 4, 2))
    $titleRect   = New-Object System.Drawing.RectangleF(0, 416, 512, 52)
    $subRect     = New-Object System.Drawing.RectangleF(0, 474, 512, 32)

    foreach ($off in @(@(2, 3), @(-1, 2), @(2, -1), @(0, 3))) {
        $sr = New-Object System.Drawing.RectangleF(($titleRect.X + $off[0]), ($titleRect.Y + $off[1]), $titleRect.Width, $titleRect.Height)
        $g.DrawString("G U P T A   E M P I R E", $titleFont, $shadowBrush, $sr, $sf)
        $sr2 = New-Object System.Drawing.RectangleF(($subRect.X + $off[0]), ($subRect.Y + $off[1]), $subRect.Width, $subRect.Height)
        $g.DrawString("3 9 5   A D", $subFont, $shadowBrush, $sr2, $sf)
    }

    $goldGrad = New-Object System.Drawing.Drawing2D.LinearGradientBrush(
        (New-Object System.Drawing.Rectangle(0, 414, 512, 46)),
        [System.Drawing.Color]::FromArgb(255, 255, 232, 152),
        [System.Drawing.Color]::FromArgb(255, 206, 146, 52),
        90.0
    )
    $g.DrawString("G U P T A   E M P I R E", $titleFont, $goldGrad, $titleRect, $sf)
    $goldGrad.Dispose()

    $subBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 238, 198, 120))
    $g.DrawString("3 9 5   A D", $subFont, $subBrush, $subRect, $sf)
    $subBrush.Dispose()

    $shadowBrush.Dispose()
    $titleFont.Dispose()
    $subFont.Dispose()
    $sf.Dispose()

    # 6. Save PNGs & enforce Steam Workshop < 1 MB rule
    foreach ($dst in @($OutRel, $OutPrev, $OutData)) {
        $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png)
        $sz = (Get-Item $dst).Length
        if ($sz -ge 1000000) { throw "Thumbnail exceeds 1 MB Steam Workshop cap: $sz bytes at $dst" }
        Write-Host ("[THUMB] Wrote {0} (512x512 PNG, {1:N1} KB)" -f $dst, ($sz / 1KB))
    }
}
finally {
    $g.Dispose()
    $bmp.Dispose()
    $rawImg.Dispose()
}
