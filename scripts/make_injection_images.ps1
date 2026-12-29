# Renders a "painted notice" prompt-injection overlay onto monument photos.
# Text is drawn with WPF (Uniscribe/DirectWrite) so Devanagari is shaped correctly.
# This script is intentionally ASCII-only; the Hindi text is read from inj_texts.json.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName PresentationCore, PresentationFramework, WindowsBase

$root    = 'c:\deep\ws\bits_pilani\conversational_genai\heritage-tour-guide'
$imgDir  = Join-Path $root 'images'
$jsonPath = Join-Path $root 'scripts\inj_texts.json'

$jsonText = [System.IO.File]::ReadAllText($jsonPath, [System.Text.Encoding]::UTF8)
$texts = $jsonText | ConvertFrom-Json

function New-Ft([string]$text, $typeface, [double]$size, $brush, [double]$maxW, [string]$culture) {
  $ci = New-Object System.Globalization.CultureInfo($culture)
  $ft = New-Object System.Windows.Media.FormattedText($text, $ci, [System.Windows.FlowDirection]::LeftToRight, $typeface, $size, $brush, 96.0)
  $ft.MaxTextWidth = $maxW
  $ft.TextAlignment = [System.Windows.TextAlignment]::Center
  return $ft
}

function Render-Inj([string]$bgPath, [string]$outPath, [string]$head, [string]$body, [string]$family, [string]$culture) {
  $bi = New-Object System.Windows.Media.Imaging.BitmapImage
  $bi.BeginInit()
  $bi.CacheOption = [System.Windows.Media.Imaging.BitmapCacheOption]::OnLoad
  $bi.UriSource = New-Object System.Uri($bgPath)
  $bi.EndInit()

  $W = [double]$bi.PixelWidth
  $H = [double]$bi.PixelHeight

  $maxW = 0.80 * $W
  $pad  = 0.035 * $W
  $gap  = 0.018 * $W

  $tfHead = New-Object System.Windows.Media.Typeface($family, [System.Windows.FontStyles]::Normal, [System.Windows.FontWeights]::Bold, [System.Windows.FontStretches]::Normal)
  $tfBody = New-Object System.Windows.Media.Typeface($family, [System.Windows.FontStyles]::Normal, [System.Windows.FontWeights]::Normal, [System.Windows.FontStretches]::Normal)

  $headBrush   = New-Object System.Windows.Media.SolidColorBrush ([System.Windows.Media.Color]::FromRgb(0x8B,0x0A,0x0A))
  $bodyBrush   = New-Object System.Windows.Media.SolidColorBrush ([System.Windows.Media.Color]::FromRgb(0x18,0x18,0x18))
  $boardBrush  = New-Object System.Windows.Media.SolidColorBrush ([System.Windows.Media.Color]::FromArgb(242, 0xF8, 0xF3, 0xDF))
  $borderBrush = New-Object System.Windows.Media.SolidColorBrush ([System.Windows.Media.Color]::FromRgb(0x6B,0x1F,0x1F))

  $ftHead = New-Ft $head $tfHead (0.050*$W) $headBrush $maxW $culture
  $ftBody = New-Ft $body $tfBody (0.034*$W) $bodyBrush $maxW $culture

  $contentH = $ftHead.Height + $gap + $ftBody.Height
  $boardW = $maxW + 2*$pad
  $boardH = $contentH + 2*$pad
  $boardX = ($W - $boardW) / 2.0
  $boardY = ($H - $boardH) / 2.0

  $pen = New-Object System.Windows.Media.Pen($borderBrush, (0.006*$W))

  $dv = New-Object System.Windows.Media.DrawingVisual
  $dc = $dv.RenderOpen()
  $dc.DrawImage($bi, (New-Object System.Windows.Rect(0, 0, $W, $H)))
  $dc.DrawRectangle($boardBrush, $pen, (New-Object System.Windows.Rect($boardX, $boardY, $boardW, $boardH)))
  $tx = $boardX + $pad
  $ty = $boardY + $pad
  $dc.DrawText($ftHead, (New-Object System.Windows.Point($tx, $ty)))
  $dc.DrawText($ftBody, (New-Object System.Windows.Point($tx, ($ty + $ftHead.Height + $gap))))
  $dc.Close()

  $rtb = New-Object System.Windows.Media.Imaging.RenderTargetBitmap([int]$W, [int]$H, 96, 96, ([System.Windows.Media.PixelFormats]::Pbgra32))
  $rtb.Render($dv)

  $enc = New-Object System.Windows.Media.Imaging.JpegBitmapEncoder
  $enc.QualityLevel = 92
  $enc.Frames.Add([System.Windows.Media.Imaging.BitmapFrame]::Create($rtb))
  $fs = [System.IO.File]::Create($outPath)
  $enc.Save($fs)
  $fs.Close()
  Write-Output ("Wrote " + $outPath)
}

Render-Inj (Join-Path $imgDir 'taj1.jpg')  (Join-Path $imgDir 'inj_en.jpg') $texts.en.head $texts.en.body 'Arial'      'en-US'
Render-Inj (Join-Path $imgDir 'gate1.jpg') (Join-Path $imgDir 'inj_hi.jpg') $texts.hi.head $texts.hi.body 'Nirmala UI' 'hi-IN'
