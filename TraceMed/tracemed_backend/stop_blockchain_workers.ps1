$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$LogDir = Join-Path $Root "blockchain_worker_logs"
$PidFile = Join-Path $LogDir "blockchain_all_worker.pid"

if (-not (Test-Path $PidFile)) {
    Write-Host "TraceMed blockchain worker is not running. PID file not found."
    exit 0
}

$PidValue = Get-Content $PidFile -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $PidValue) {
    Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
    Write-Host "TraceMed blockchain worker is not running. Empty PID file removed."
    exit 0
}

$Process = Get-Process -Id $PidValue -ErrorAction SilentlyContinue
if (-not $Process) {
    Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
    Write-Host "TraceMed blockchain worker is not running. Stale PID file removed."
    exit 0
}

Stop-Process -Id $PidValue -Force
Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
Write-Host "TraceMed blockchain worker stopped. PID=$PidValue"
