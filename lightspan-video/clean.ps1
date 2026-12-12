param([switch]$Original)
$edition = if ($Original) { 'original' } else { 'extended' }
$ErrorActionPreference = 'Stop'
python (Join-Path $PSScriptRoot 'clean.py') $edition
if ($LASTEXITCODE -ne 0) { throw 'Cleanup failed' }
