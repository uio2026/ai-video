$ErrorActionPreference = 'Stop'
python (Join-Path $PSScriptRoot 'clean.py') @args
if ($LASTEXITCODE -ne 0) { throw 'clean failed' }
