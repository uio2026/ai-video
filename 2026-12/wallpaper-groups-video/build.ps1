# Runs build.py with any arguments, for example: ./build.ps1 picture
# Python's progress on stderr must not stop the script, so only its exit code decides.
$ErrorActionPreference = 'Continue'
python (Join-Path $PSScriptRoot 'build.py') @args
if ($LASTEXITCODE -ne 0) { throw 'build failed' }
