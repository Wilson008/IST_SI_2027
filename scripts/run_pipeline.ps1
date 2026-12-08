# Re-run the pilot pipeline (prs, commits, dslext, files, summary) on both samples.
#
# Default: OFFLINE. Only cached API responses are used and nothing is sent to GitHub, so the run reproduces
# the frozen data exactly; results change only if the detection rules or extension lists change.
#   powershell -ExecutionPolicy Bypass -File .\scripts\run_pipeline.ps1
#
# Online (fetches anything missing from GitHub; results may then differ from the frozen data):
#   $env:GITHUB_TOKEN = "ghp_..."
#   powershell -ExecutionPolicy Bypass -File .\scripts\run_pipeline.ps1 -Online
#
# The repository verification step (repos) is not repeated here.
param([switch]$Online)

$ErrorActionPreference = "Continue"
$root = Split-Path $PSScriptRoot -Parent
$pilot = Join-Path $PSScriptRoot "pilot.py"
New-Item -ItemType Directory -Force -Path (Join-Path $root "logs") | Out-Null
Start-Transcript -Path (Join-Path $root "logs\run_pipeline.log") -Append

if ($Online) {
    Remove-Item Env:PILOT_OFFLINE -ErrorAction SilentlyContinue
    if (-not $env:GITHUB_TOKEN) { Write-Host "GITHUB_TOKEN is not set"; Stop-Transcript; exit 1 }
    Write-Host "Mode: ONLINE (missing data is fetched from GitHub)"
} else {
    $env:PILOT_OFFLINE = "1"
    Write-Host "Mode: OFFLINE (cache only)"
}

$steps = "prs", "commits", "dslext", "files", "summary"
$samples = @(
    @{dir = (Join-Path $root "data\baseline"); active = $null},
    @{dir = (Join-Path $root "data\supplement"); active = "1"}
)
foreach ($sample in $samples) {
    Set-Location $sample.dir
    if ($sample.active) { $env:PILOT_ACTIVE_ONLY = $sample.active } else { Remove-Item Env:PILOT_ACTIVE_ONLY -ErrorAction SilentlyContinue }
    foreach ($step in $steps) {
        Write-Host "=== $(Get-Date -Format s) $($sample.dir) : $step"
        py $pilot $step
        if ($LASTEXITCODE -eq 3) { Write-Host "$step used fallbacks for data missing from the cache; check the warnings above" }
        elseif ($LASTEXITCODE -ne 0) { Write-Host "$step failed"; Set-Location $root; Stop-Transcript; exit 1 }
    }
}
Set-Location $root
Remove-Item Env:PILOT_ACTIVE_ONLY, Env:PILOT_OFFLINE -ErrorAction SilentlyContinue
Write-Host "=== $(Get-Date -Format s) done"
Stop-Transcript
