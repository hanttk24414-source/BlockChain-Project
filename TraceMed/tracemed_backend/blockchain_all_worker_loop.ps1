param(
    [int]$JobLimit = 20,
    [int]$PollInterval = 10,
    [int]$EventMaxChunks = 100,
    [int]$ReconcileLimit = 1000,
    [int]$RecoverStaleMinutes = 30
)

$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$LogDir = Join-Path $Root "blockchain_worker_logs"
$LogFile = Join-Path $LogDir "blockchain_all_worker.log"

Set-Location $Root
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

function Get-PythonPath {
    $VenvPython = Join-Path $Root "venv\Scripts\python.exe"
    if (Test-Path $VenvPython) {
        return $VenvPython
    }
    return "python"
}

function Write-WorkerLog {
    param([string]$Message)

    $Line = "[{0}] {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $Message
    $Line | Tee-Object -FilePath $LogFile -Append
}

function Invoke-WorkerCommand {
    param([string[]]$Arguments)

    Write-WorkerLog ("RUN {0}" -f ($Arguments -join " "))
    $Output = & $Python @Arguments 2>&1
    $ExitCode = $LASTEXITCODE

    foreach ($Line in $Output) {
        Write-WorkerLog $Line
    }

    if ($ExitCode -ne 0) {
        Write-WorkerLog ("EXIT {0}" -f $ExitCode)
    }
}

$Python = Get-PythonPath
Write-WorkerLog "TraceMed blockchain worker started."
Write-WorkerLog ("Python: {0}" -f $Python)

while ($true) {
    Invoke-WorkerCommand @(
        "manage.py",
        "process_blockchain_jobs",
        "--once",
        "--limit",
        "$JobLimit",
        "--recover-stale-minutes",
        "$RecoverStaleMinutes",
        "--quiet-if-idle"
    )

    Invoke-WorkerCommand @(
        "manage.py",
        "sync_blockchain_events",
        "--max-chunks",
        "$EventMaxChunks",
        "--quiet-if-idle"
    )

    Invoke-WorkerCommand @(
        "manage.py",
        "reconcile_blockchain_events",
        "--limit",
        "$ReconcileLimit",
        "--quiet-if-idle"
    )

    Start-Sleep -Seconds ([Math]::Max(1, $PollInterval))
}
