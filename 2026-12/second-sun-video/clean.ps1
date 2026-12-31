$ErrorActionPreference = 'Stop'
foreach ($name in @('build/mix.wav','build/preview.mp4','out/cover.jpg','out/cover-vertical.jpg','out/Second-Sun-4K.mp4')) {
    $path = Join-Path $PSScriptRoot $name
    if (Test-Path -LiteralPath $path -PathType Leaf) { Remove-Item -LiteralPath $path }
}
