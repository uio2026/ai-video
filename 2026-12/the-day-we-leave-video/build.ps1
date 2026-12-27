$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    foreach ($step in @('voice.py','sound.py','render.py','verify.py','compact.py')) {
        python $step
        if ($LASTEXITCODE -ne 0) { throw "Failed in $step" }
    }
} finally {
    Pop-Location
}
