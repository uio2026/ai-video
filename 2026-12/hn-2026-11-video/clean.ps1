$ErrorActionPreference = 'Stop'
python (Join-Path $PSScriptRoot '../../tools/hn-weather/build.py') $PSScriptRoot clean
if ($LASTEXITCODE -ne 0) { throw 'clean failed' }
