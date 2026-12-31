<#
.SYNOPSIS
  Removes what the build produced: build/, both editions of the film and the two covers.
  Only these named files are touched; anything else in out/ is left alone.

.EXAMPLE
  ./clean.ps1
#>
$ErrorActionPreference = 'Stop'
foreach ($item in @('build', 'out/The Other Sky.mp4', 'out/The Other Sky - 4K.mp4', 'out/cover.jpg', 'out/cover-vertical.jpg')) {
  $target = Join-Path $PSScriptRoot $item
  if (Test-Path -LiteralPath $target) {
    if ((Get-Item -LiteralPath $target).Attributes -band [IO.FileAttributes]::ReparsePoint) {
      throw "Unexpected link at $target"
    }
    Remove-Item -LiteralPath $target -Recurse -Force -Confirm:$false
    Write-Host "removed $item"
  }
}
Write-Host 'clean.'
