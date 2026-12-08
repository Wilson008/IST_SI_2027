# Overnight run: supplementary code search (stage 1) + full pilot pipeline on the new repositories.
# Usage (in the repository folder, after setting the token in the same window):
#   $env:GITHUB_TOKEN = "ghp_..."
#   powershell -ExecutionPolicy Bypass -File .\run_supplement.ps1
# Everything is cached; if it stops, run the same command again to continue.

$ErrorActionPreference = "Continue"
$root = $PSScriptRoot
Start-Transcript -Path (Join-Path $root "run_supplement.log") -Append

if (-not $env:GITHUB_TOKEN) { Write-Host "GITHUB_TOKEN is not set"; Stop-Transcript; exit 1 }

Set-Location $root
Write-Host "=== $(Get-Date -Format s) search"
py pilot.py search
if ($LASTEXITCODE -ne 0) { Write-Host "search failed; rerun this script to continue"; Stop-Transcript; exit 1 }

Set-Location (Join-Path $root "supplement")
$env:PILOT_ACTIVE_ONLY = "1"
foreach ($step in "repos", "prs", "dslext", "files", "summary") {
    Write-Host "=== $(Get-Date -Format s) $step"
    py ..\pilot.py $step
    if ($LASTEXITCODE -ne 0) { Write-Host "$step failed; rerun this script to continue"; break }
}
Set-Location $root
Write-Host "=== $(Get-Date -Format s) done"
Stop-Transcript
