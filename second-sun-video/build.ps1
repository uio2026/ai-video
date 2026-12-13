param([switch]$Amf)
$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    python sound.py
    if ($LASTEXITCODE -ne 0) { throw "Sound synthesis failed" }
    if ($Amf) { python render.py --amf } else { python render.py }
    if ($LASTEXITCODE -ne 0) { throw "Render failed" }
    python finish.py
    if ($LASTEXITCODE -ne 0) { throw "Release check failed" }
} finally {
    Pop-Location
}
