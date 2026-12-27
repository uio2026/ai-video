$ErrorActionPreference = "Stop"
Push-Location $PSScriptRoot
try {
    python build.py @args
    if ($LASTEXITCODE -ne 0) { throw "Build failed ($LASTEXITCODE)" }
} finally { Pop-Location }
