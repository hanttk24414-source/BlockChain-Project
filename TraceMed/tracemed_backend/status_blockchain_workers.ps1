$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$LogDir = Join-Path $Root "blockchain_worker_logs"
$PidFile = Join-Path $LogDir "blockchain_all_worker.pid"
$LogFile = Join-Path $LogDir "blockchain_all_worker.log"

if (-not (Test-Path $PidFile)) {
    Write-Host "TraceMed blockchain worker: stopped"
    exit 0
}

$PidValue = Get-Content $PidFile -ErrorAction SilentlyContinue | Select-Object -First 1
$Process = $null
if ($PidValue) {
    $Process = Get-Process -Id $PidValue -ErrorAction SilentlyContinue
}

if ($Process) {
    Write-Host "TraceMed blockchain worker: running PID=$PidValue"
    Write-Host "Log: $LogFile"
} else {
    Write-Host "TraceMed blockchain worker: stopped (stale PID file)"
    Write-Host "Run .\stop_blockchain_workers.ps1 to clean the PID file."
}
