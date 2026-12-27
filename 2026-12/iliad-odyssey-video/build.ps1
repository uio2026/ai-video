$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    foreach ($step in @('fetch.py','plates.py','maps.py','voice.py','timeline.py','sound.py','render.py','cover.py','script_md.py','verify.py')) {
        Write-Host "== $step"
        python $step
        if ($LASTEXITCODE -ne 0) { throw "Failed in $step" }
    }
} finally {
    Pop-Location
}
