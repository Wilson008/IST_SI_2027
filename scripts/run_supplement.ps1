# Supplementary code search (stage 1) and the full pipeline on the new repositories.
# Usage, from any folder (set the token in the same window first):
#   $env:GITHUB_TOKEN = "ghp_..."
#   powershell -ExecutionPolicy Bypass -File .\scripts\run_supplement.ps1
# The search runs in data/baseline (it reads the baseline lists to exclude known repositories) and writes
# data/supplement/repositories.csv and search_log.csv. Everything is cached; rerun to continue.

$ErrorActionPreference = "Continue"
$root = Split-Path $PSScriptRoot -Parent
$pilot = Join-Path $PSScriptRoot "pilot.py"
New-Item -ItemType Directory -Force -Path (Join-Path $root "logs") | Out-Null
Start-Transcript -Path (Join-Path $root "logs\run_supplement.log") -Append
if (-not $env:GITHUB_TOKEN) { Write-Host "GITHUB_TOKEN is not set"; Stop-Transcript; exit 1 }

Set-Location (Join-Path $root "data\baseline")
$env:PILOT_SUPPLEMENT_DIR = (Join-Path $root "data\supplement")
Write-Host "=== $(Get-Date -Format s) search"
py $pilot search
if ($LASTEXITCODE -ne 0) { Write-Host "search failed; rerun this script to continue"; Set-Location $root; Stop-Transcript; exit 1 }

Set-Location (Join-Path $root "data\supplement")
$env:PILOT_ACTIVE_ONLY = "1"
foreach ($step in "repos", "prs", "commits", "dslext", "files", "summary") {
    Write-Host "=== $(Get-Date -Format s) $step"
    py $pilot $step
    if ($LASTEXITCODE -ne 0) { Write-Host "$step failed; rerun this script to continue"; break }
}
Set-Location $root
Remove-Item Env:PILOT_ACTIVE_ONLY, Env:PILOT_SUPPLEMENT_DIR -ErrorAction SilentlyContinue
Write-Host "=== $(Get-Date -Format s) done"
Stop-Transcript
