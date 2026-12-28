$ErrorActionPreference = 'Stop'
$projectRoot = Join-Path (Split-Path $PSScriptRoot -Parent) 'SmartShop_AI'
$dataDirectory = Join-Path $projectRoot 'data'
$healthUrl = 'http://127.0.0.1:8001/health'

New-Item -ItemType Directory -Force -Path $dataDirectory | Out-Null

try {
    Invoke-WebRequest -Uri $healthUrl -TimeoutSec 1 | Out-Null
    Write-Output 'SmartShop is already running at http://127.0.0.1:8001'
    exit 0
} catch {
    # Start the app below when the health endpoint is not available.
}

$env:DB_PATH = Join-Path $dataDirectory 'smartshop.db'
$stdoutLog = Join-Path $dataDirectory 'uvicorn.log'
$stderrLog = Join-Path $dataDirectory 'uvicorn-error.log'

Start-Process -FilePath 'py' `
    -ArgumentList @('-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', '8001') `
    -WorkingDirectory $projectRoot `
    -RedirectStandardOutput $stdoutLog `
    -RedirectStandardError $stderrLog | Out-Null

for ($attempt = 0; $attempt -lt 30; $attempt++) {
    try {
        Invoke-WebRequest -Uri $healthUrl -TimeoutSec 1 | Out-Null
        Write-Output 'SmartShop is running at http://127.0.0.1:8001'
        exit 0
    } catch {
        Start-Sleep -Seconds 1
    }
}

if (Test-Path $stderrLog) {
    Get-Content $stderrLog -Tail 30
}
throw 'SmartShop failed to start. Check that Python dependencies are installed.'
