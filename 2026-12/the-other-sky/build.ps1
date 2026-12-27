<#
.SYNOPSIS
  Builds "The Other Sky" from source: picture, stereo effects, covers and the final film.
  Runs in Windows PowerShell 5.1 and in PowerShell 7 (pwsh). The fonts default to C:/Windows/Fonts;
  elsewhere set $env:FONT_DIR to a folder holding constan.ttf and segoeuisl.ttf.

.EXAMPLE
  ./build.ps1            # Full HD edition         -> out/The Other Sky.mp4
  ./build.ps1 -Uhd       # native 3840x2160 edition -> out/The Other Sky - 4K.mp4
  ./build.ps1 -MuxOnly   # reuse the rendered picture and effects, only package the film
#>
param([switch]$Uhd, [switch]$MuxOnly)
$ErrorActionPreference = 'Stop'
# Work in this script's folder, and return to the caller's folder afterwards.
Push-Location -Path $PSScriptRoot
try {
  # Windows installs Python as 'python'; macOS and most Linux systems only have 'python3'.
  $py = if ($env:OS -eq 'Windows_NT' -or -not (Get-Command python3 -ErrorAction SilentlyContinue)) { 'python' } else { 'python3' }
  foreach ($tool in $py, 'ffmpeg') {
    if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) { throw "$tool is not on the PATH (see README.md, 'Render')" }
  }
  $opts = @()
  if ($Uhd) { $opts += '--uhd' }
  if ($MuxOnly) { $opts += '--mux-only' }
  $t0 = Get-Date
  # Fail on the exit code only: Windows PowerShell 5.1 would otherwise stop on any stderr line.
  $ErrorActionPreference = 'Continue'
  & $py make.py @opts
  $code = $LASTEXITCODE
  $ErrorActionPreference = 'Stop'
  if ($code) { throw "make.py failed (exit code $code)" }
  Write-Host ("== finished in {0:n1} min" -f ((Get-Date) - $t0).TotalMinutes) -ForegroundColor Green
} finally { Pop-Location }
