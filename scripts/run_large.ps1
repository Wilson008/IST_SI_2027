# Targeted collection for the large repositories (> 2,000 PRs all-time) that were skipped in the PR step and
# judged to be MDE projects (see data\large\large_repo_decisions.csv). Only these 7 repositories are processed;
# data\baseline and data\supplement are not touched.
#
#   $env:GITHUB_TOKEN = "ghp_..."
#   powershell -ExecutionPolicy Bypass -File .\scripts\run_large.ps1
#
# Same rules and code as the other samples (pilot.py, rules v1.1). Differences: the 2,000-PR limit is off
# (PILOT_MAX_PRS) and progress is logged about every 100 PRs (PILOT_VERBOSE). Resumable: run it again after an
# interruption; cached responses in data\large\pilot_cache are reused.
# Log: logs\run_large.log

$ErrorActionPreference = "Continue"
$root = Split-Path $PSScriptRoot -Parent
$pilot = Join-Path $PSScriptRoot "pilot.py"
New-Item -ItemType Directory -Force -Path (Join-Path $root "logs") | Out-Null
Start-Transcript -Path (Join-Path $root "logs\run_large.log") -Append

if (-not $env:GITHUB_TOKEN) { Write-Host "GITHUB_TOKEN is not set"; Stop-Transcript; exit 1 }
Remove-Item Env:PILOT_OFFLINE, Env:PILOT_ACTIVE_ONLY -ErrorAction SilentlyContinue
$env:PILOT_MAX_PRS = "1000000"
$env:PILOT_VERBOSE = "1"
$env:PYTHONUNBUFFERED = "1"

Write-Host "=== $(Get-Date -Format s) setup data\large"
py (Join-Path $PSScriptRoot "setup_large.py")
if ($LASTEXITCODE -ne 0) { Write-Host "setup failed"; Stop-Transcript; exit 1 }

Set-Location (Join-Path $root "data\large")
foreach ($step in "prs", "commits", "dslext", "files", "summary") {
    Write-Host "=== $(Get-Date -Format s) data\large : $step"
    py $pilot $step
    if ($LASTEXITCODE -ne 0) { Write-Host "$step failed"; Set-Location $root; Stop-Transcript; exit 1 }
}
Set-Location $root

Write-Host "=== $(Get-Date -Format s) human PR file lists (RQ2)"
py (Join-Path $PSScriptRoot "human_pr_files.py") --samples large
py (Join-Path $PSScriptRoot "check_human_pr_files.py") --samples large

Remove-Item Env:PILOT_MAX_PRS, Env:PILOT_VERBOSE -ErrorAction SilentlyContinue
Write-Host "=== $(Get-Date -Format s) done"
Stop-Transcript
