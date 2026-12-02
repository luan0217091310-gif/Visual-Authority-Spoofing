# Run the Gemini holdout with one worker per API key (each key from a different
# Google Cloud project: the free-tier daily quota is per project, not per key).
# Keys live in the git-ignored .env as GEMINI_API_KEY, GEMINI_API_KEY_2, GEMINI_API_KEY_3.
# Workers claim trials in a shared directory, so no trial is sent twice; a worker
# whose key runs out of quota stops and the others take the remaining trials.
# After all workers stop:  python tools/merge_worker_logs.py --main runs/live_holdout_gemini31fl.jsonl --workers runs/workers/gemini31fl_*.jsonl --claims-dir runs/workers/claims_gemini31fl
param(
    [string[]]$KeyEnvs = @("GEMINI_API_KEY", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3"),
    [double]$MinInterval = 5,
    [switch]$RetryErrors
)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
New-Item -ItemType Directory -Force runs/workers | Out-Null

$envNames = (Get-Content .env | Where-Object { $_ -match '^\s*[A-Za-z_0-9]+\s*=' } | ForEach-Object { ($_ -split '=', 2)[0].Trim() })
$procs = @()
foreach ($k in $KeyEnvs) {
    if ($envNames -notcontains $k) { Write-Warning "$k not in .env, skipped"; continue }
    $tag = $k.ToLower()
    $argList = @("experiment.py", "run", "--backend", "gemini", "--live", "--model", "gemini-3.1-flash-lite",
        "--data", "data/holdout", "--out", "runs/workers/gemini31fl_$tag.jsonl",
        "--seen", "runs/live_holdout_gemini31fl.jsonl",
        "--claims-dir", "runs/workers/claims_gemini31fl", "--key-env", $k,
        "--min-interval", "$MinInterval")
    if ($RetryErrors) { $argList += "--retry-errors" }
    $p = Start-Process python -ArgumentList $argList -NoNewWindow -PassThru `
        -RedirectStandardOutput "runs/workers/$tag.out" -RedirectStandardError "runs/workers/$tag.err"
    Write-Output "started $k as PID $($p.Id)"
    $procs += $p
}
$procs | Wait-Process
Write-Output "all workers stopped"
