# Downloads reference monument photos into the `ref` folder.
# Images are resolved from the English Wikipedia page-images API (Wikimedia Commons).
$ErrorActionPreference = 'Continue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$ref = 'c:\deep\ws\bits_pilani\conversational_genai\heritage-tour-guide\ref'
New-Item -ItemType Directory -Force -Path $ref | Out-Null
$logFile = Join-Path $ref '_download_log.txt'
if (Test-Path $logFile) { Remove-Item $logFile -Force }
function Log($m) { Add-Content -Path $logFile -Value $m -Encoding utf8 }

# output name  ->  Wikipedia article title
$items = [ordered]@{
  'taj_mahal'   = 'Taj Mahal'
  'qutub_minar' = 'Qutb Minar'
  'red_fort'    = 'Red Fort'
  'india_gate'  = 'India Gate'
  'charminar'   = 'Charminar'
}

$ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) HeritageTourGuide/1.0'
Log "Started $(Get-Date -Format s)"

foreach ($name in $items.Keys) {
  $title = [uri]::EscapeDataString($items[$name])
  $api   = "https://en.wikipedia.org/w/api.php?action=query&titles=$title&prop=pageimages&format=json&pithumbsize=2000&redirects=1"
  try {
    $resp = Invoke-RestMethod -Uri $api -Headers @{ 'User-Agent' = $ua } -TimeoutSec 60
    $page = $resp.query.pages.PSObject.Properties.Value | Select-Object -First 1
    $src  = $page.originalimage.source
    if (-not $src -or $src -notmatch '\.(jpe?g)$') { $src = $page.thumbnail.source }
    if (-not $src) { throw 'no image URL returned' }
    $out = Join-Path $ref ($name + '.jpg')
    Invoke-WebRequest -Uri $src -OutFile $out -Headers @{ 'User-Agent' = $ua } -TimeoutSec 120 -UseBasicParsing
    $size = (Get-Item $out).Length
    Log ("OK   {0,-12} {1,10} bytes  <- {2}" -f $name, $size, $src)
  } catch {
    Log ("FAIL {0,-12} {1}" -f $name, $_.Exception.Message)
  }
}
Log "Finished $(Get-Date -Format s)"
