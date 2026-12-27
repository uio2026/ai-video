$ErrorActionPreference = 'Stop'
python (Join-Path $PSScriptRoot '../../tools/hn-weather/build.py') $PSScriptRoot @args
if ($LASTEXITCODE -ne 0) { throw 'build failed' }
