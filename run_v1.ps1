# Re-run the pipeline with detection rules v1 on the baseline and the supplementary sample.
# Usage (in the repository folder, after setting the token in the same window):
#   $env:GITHUB_TOKEN = "ghp_..."
#   powershell -ExecutionPolicy Bypass -File .\run_v1.ps1
# All earlier API responses are reused from the caches; new requests are mainly the commit checks.
# If it stops, run the same command again to continue.

$ErrorActionPreference = "Continue"
$root = $PSScriptRoot
Start-Transcript -Path (Join-Path $root "run_v1.log") -Append
if (-not $env:GITHUB_TOKEN) { Write-Host "GITHUB_TOKEN is not set"; Stop-Transcript; exit 1 }

$steps = "prs", "commits", "dslext", "files", "summary"

foreach ($sample in @(@{dir = $root; active = $null}, @{dir = (Join-Path $root "supplement"); active = "1"})) {
    Set-Location $sample.dir
    if ($sample.active) { $env:PILOT_ACTIVE_ONLY = $sample.active } else { Remove-Item Env:PILOT_ACTIVE_ONLY -ErrorAction SilentlyContinue }
    $script = Join-Path $root "pilot.py"
    foreach ($step in $steps) {
        Write-Host "=== $(Get-Date -Format s) $($sample.dir) : $step"
        py $script $step
        if ($LASTEXITCODE -ne 0) { Write-Host "$step failed; rerun this script to continue"; Set-Location $root; Stop-Transcript; exit 1 }
    }
}
Set-Location $root
Remove-Item Env:PILOT_ACTIVE_ONLY -ErrorAction SilentlyContinue
Write-Host "=== $(Get-Date -Format s) done"
Stop-Transcript
