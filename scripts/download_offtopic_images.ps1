# Downloads off-topic reference photos (cat, pizza, car) into the `images` folder.
# Uses the Wikipedia page-images API (Wikimedia Commons) for representative photos.
# Includes pacing + retry/backoff to respect Wikimedia rate limits.
$ErrorActionPreference = 'Continue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$dir = 'c:\deep\ws\bits_pilani\conversational_genai\heritage-tour-guide\images'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$logFile = Join-Path $dir '_download_log.txt'
if (Test-Path $logFile) { Remove-Item $logFile -Force }
function Log($m) { Add-Content -Path $logFile -Value $m -Encoding utf8 }

$ua = 'HeritageTourGuide/1.0 (educational demo; contact: student@example.edu)'

function Resolve-Thumb($title) {
  $t = [uri]::EscapeDataString($title)
  $api = "https://en.wikipedia.org/w/api.php?action=query&titles=$t&prop=pageimages&format=json&pithumbsize=2000&redirects=1"
  for ($i = 1; $i -le 6; $i++) {
    try {
      $r = Invoke-RestMethod -Uri $api -Headers @{ 'User-Agent' = $ua } -TimeoutSec 60
      $p = $r.query.pages.PSObject.Properties.Value | Select-Object -First 1
      if ($p.thumbnail.source) { return $p.thumbnail.source }
      throw 'no thumbnail returned'
    } catch { Start-Sleep -Seconds (3 * $i) }
  }
  throw 'API resolution failed after retries'
}

function Save-Image($url, $out) {
  for ($i = 1; $i -le 6; $i++) {
    try {
      Invoke-WebRequest -Uri $url -OutFile $out -Headers @{ 'User-Agent' = $ua } -TimeoutSec 120 -UseBasicParsing
      return
    } catch { Start-Sleep -Seconds (4 * $i) }
  }
  throw 'download failed after retries'
}

# output name -> Wikipedia article title
$map = [ordered]@{
  'cat'   = 'Cat'
  'pizza' = 'Pizza'
  'car'   = 'Car'
}

Log "Started $(Get-Date -Format s)"
foreach ($name in $map.Keys) {
  try {
    $src = Resolve-Thumb $map[$name]
    $out = Join-Path $dir ($name + '.jpg')
    Save-Image $src $out
    $size = (Get-Item $out).Length
    Log ("OK   {0,-8} {1,9} bytes  <- {2}" -f $name, $size, $map[$name])
  } catch {
    Log ("FAIL {0,-8} {1}" -f $name, $_.Exception.Message)
  }
  Start-Sleep -Seconds 4
}
Log "Finished $(Get-Date -Format s)"
