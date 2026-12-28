# Targeted collection for large repositories (> 2,000 PRs all-time) that the PR step skipped.
# Batch 2 (default): the 7 repositories re-admitted under codebook v0.3, collected into data\large2.
# Batch 1 (data\large, collected 2026-12-09) is not touched unless -Batch 1 is given.
#
#   $env:GITHUB_TOKEN = "ghp_..."
#   powershell -ExecutionPolicy Bypass -File .\scripts\run_large.ps1            # batch 2
#   powershell -ExecutionPolicy Bypass -File .\scripts\run_large.ps1 -Batch 1   # batch 1 (only to redo it)
#
# Same rules and code as the other samples (pilot.py, rules v1.1). Differences: the 2,000-PR limit is off
# (PILOT_MAX_PRS) and progress is logged about every 100 PRs (PILOT_VERBOSE). Resumable: run it again after an
# interruption; cached responses in the batch folder's pilot_cache are reused.
# Afterwards run build_review_list.py and repo_info.py again (see the end of this script).
# Log: logs\run_large.log
param([string]$Batch = "2")

$ErrorActionPreference = "Continue"
$root = Split-Path $PSScriptRoot -Parent
$pilot = Join-Path $PSScriptRoot "pilot.py"
$folder = if ($Batch -eq "1") { "large" } else { "large2" }
New-Item -ItemType Directory -Force -Path (Join-Path $root "logs") | Out-Null
Start-Transcript -Path (Join-Path $root "logs\run_large.log") -Append

if (-not $env:GITHUB_TOKEN) { Write-Host "GITHUB_TOKEN is not set"; Stop-Transcript; exit 1 }
Remove-Item Env:PILOT_OFFLINE, Env:PILOT_ACTIVE_ONLY -ErrorAction SilentlyContinue
$env:PILOT_MAX_PRS = "1000000"
$env:PILOT_VERBOSE = "1"
$env:PYTHONUNBUFFERED = "1"

Write-Host "=== $(Get-Date -Format s) setup data\$folder (batch $Batch)"
py (Join-Path $PSScriptRoot "setup_large.py") --batch $Batch
if ($LASTEXITCODE -ne 0) { Write-Host "setup failed"; Stop-Transcript; exit 1 }

Set-Location (Join-Path $root "data\$folder")
foreach ($step in "prs", "commits", "dslext", "files", "summary") {
    Write-Host "=== $(Get-Date -Format s) data\$folder : $step"
    py $pilot $step
    if ($LASTEXITCODE -ne 0) { Write-Host "$step failed"; Set-Location $root; Stop-Transcript; exit 1 }
}
Set-Location $root

Write-Host "=== $(Get-Date -Format s) human PR file lists (RQ2)"
py (Join-Path $PSScriptRoot "human_pr_files.py") --samples $folder
py (Join-Path $PSScriptRoot "check_human_pr_files.py") --samples $folder

Write-Host "=== $(Get-Date -Format s) review list and repository information"
py (Join-Path $PSScriptRoot "build_review_list.py")
py (Join-Path $PSScriptRoot "repo_info.py")

Remove-Item Env:PILOT_MAX_PRS, Env:PILOT_VERBOSE -ErrorAction SilentlyContinue
Write-Host "=== $(Get-Date -Format s) done"
Stop-Transcript
