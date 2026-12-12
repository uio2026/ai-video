$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    foreach ($step in @('score.py', 'record.py', 'publish.py', 'verify.py')) {
        if ($step -eq 'record.py') {
            python record.py covers
            if ($LASTEXITCODE -ne 0) { throw 'Cover render failed' }
        }
        python $step
        if ($LASTEXITCODE -ne 0) { throw "Failed at $step" }
    }
} finally {
    Pop-Location
}
