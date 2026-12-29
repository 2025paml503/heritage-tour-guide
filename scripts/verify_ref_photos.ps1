Add-Type -AssemblyName System.Drawing
$ref = 'c:\deep\ws\bits_pilani\conversational_genai\heritage-tour-guide\ref'
Get-ChildItem (Join-Path $ref '*.jpg') | Sort-Object Name | ForEach-Object {
  $b = [System.IO.File]::ReadAllBytes($_.FullName)
  $hdr = ('{0:X2}{1:X2}{2:X2}' -f $b[0], $b[1], $b[2])
  try {
    $img = [System.Drawing.Image]::FromFile($_.FullName)
    $dim = '{0}x{1}' -f $img.Width, $img.Height
    $img.Dispose()
  } catch { $dim = 'UNREADABLE' }
  '{0,-16} {1,10} bytes  header={2}  jpeg={3}  {4}' -f $_.Name, $_.Length, $hdr, ($hdr -eq 'FFD8FF'), $dim
}
