param(
    [int]$JobLimit = 20,
    [int]$PollInterval = 10,
    [int]$EventMaxChunks = 100,
    [int]$ReconcileLimit = 1000,
    [int]$RecoverStaleMinutes = 30
)

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$LogDir = Join-Path $Root "blockchain_worker_logs"
$PidFile = Join-Path $LogDir "blockchain_all_worker.pid"
$WorkerScript = Join-Path $Root "blockchain_all_worker_loop.ps1"

New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

if (Test-Path $PidFile) {
    $ExistingPid = Get-Content $PidFile -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($ExistingPid -and (Get-Process -Id $ExistingPid -ErrorAction SilentlyContinue)) {
        Write-Host "TraceMed blockchain worker is already running. PID=$ExistingPid"
        exit 0
    }
}

$Arguments = @(
    "-NoProfile",
    "-ExecutionPolicy",
    "Bypass",
    "-File",
    "`"$WorkerScript`"",
    "-JobLimit",
    "$JobLimit",
    "-PollInterval",
    "$PollInterval",
    "-EventMaxChunks",
    "$EventMaxChunks",
    "-ReconcileLimit",
    "$ReconcileLimit",
    "-RecoverStaleMinutes",
    "$RecoverStaleMinutes"
)

$Process = Start-Process `
    -FilePath "powershell.exe" `
    -ArgumentList $Arguments `
    -WorkingDirectory $Root `
    -WindowStyle Hidden `
    -PassThru

$Process.Id | Set-Content -Path $PidFile
Write-Host "TraceMed blockchain worker started. PID=$($Process.Id)"
Write-Host "Log: $LogDir\blockchain_all_worker.log"
