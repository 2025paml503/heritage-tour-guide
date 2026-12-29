# Downloads two photos per monument into the `ref` folder.
# red2 is deliberately an interior/partial view (ambiguous) to exercise the
# "ask instead of guess" repair.  Each file is resolved to a ~2560px thumbnail.
# Includes pacing + retry/backoff to respect Wikimedia rate limits.
$ErrorActionPreference = 'Continue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$ref = 'c:\deep\ws\bits_pilani\conversational_genai\heritage-tour-guide\ref'
New-Item -ItemType Directory -Force -Path $ref | Out-Null
$logFile = Join-Path $ref '_download_log2.txt'
if (Test-Path $logFile) { Remove-Item $logFile -Force }
function Log($m) { Add-Content -Path $logFile -Value $m -Encoding utf8 }

$ua = 'HeritageTourGuide/1.0 (educational demo; contact: student@example.edu)'

function Resolve-Thumb($title) {
  $t = [uri]::EscapeDataString($title)
  $api = "https://commons.wikimedia.org/w/api.php?action=query&titles=$t&prop=imageinfo&iiprop=url|size&iiurlwidth=2560&format=json"
  for ($i = 1; $i -le 6; $i++) {
    try {
      $r = Invoke-RestMethod -Uri $api -Headers @{ 'User-Agent' = $ua } -TimeoutSec 60
      $p = $r.query.pages.PSObject.Properties.Value | Select-Object -First 1
      $ii = $p.imageinfo[0]
      if ($ii.thumburl) { return $ii.thumburl }
      if ($ii.url) { return $ii.url }
      throw 'no image URL returned'
    } catch {
      Start-Sleep -Seconds (3 * $i)
    }
  }
  throw 'API resolution failed after retries'
}

function Save-Image($url, $out) {
  for ($i = 1; $i -le 6; $i++) {
    try {
      Invoke-WebRequest -Uri $url -OutFile $out -Headers @{ 'User-Agent' = $ua } -TimeoutSec 120 -UseBasicParsing
      return
    } catch {
      Start-Sleep -Seconds (4 * $i)
    }
  }
  throw 'download failed after retries'
}

# output name -> Wikimedia Commons File title
$map = [ordered]@{
  'taj1'   = 'File:Taj Mahal, Agra, India.jpg'
  'taj2'   = 'File:Taj Mahal Sunset.jpg'
  'qutub1' = 'File:Blue sky behind Qutb Minar.jpg'
  'qutub2' = 'File:Evening at qutub minar complex.jpg'
  'red1'   = 'File:Delhi-70-Rotes Fort-2018-gje.jpg'
  'red2'   = 'File:Delhi, India, Interiors of Red Fort, Mughal ornaments.jpg'
  'gate1'  = 'File:Delhi, India Gate.jpg'
  'gate2'  = 'File:India Gate at night .JPG'
  'char1'  = 'File:Char Minar 1.jpg'
  'char2'  = 'File:A view of Charminar during sunrise.jpg'
}

Log "Started $(Get-Date -Format s)"
foreach ($name in $map.Keys) {
  try {
    $src = Resolve-Thumb $map[$name]
    $out = Join-Path $ref ($name + '.jpg')
    Save-Image $src $out
    $size = (Get-Item $out).Length
    Log ("OK   {0,-8} {1,9} bytes  <- {2}" -f $name, $size, $map[$name])
  } catch {
    Log ("FAIL {0,-8} {1}" -f $name, $_.Exception.Message)
  }
  Start-Sleep -Seconds 4
}
Log "Finished $(Get-Date -Format s)"
