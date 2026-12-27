# Runs clean.py with any arguments, for example: ./clean.ps1 --dry-run
# Python's progress on stderr must not stop the script, so only its exit code decides.
$ErrorActionPreference = 'Continue'
python (Join-Path $PSScriptRoot 'clean.py') @args
if ($LASTEXITCODE -ne 0) { throw 'clean failed' }
