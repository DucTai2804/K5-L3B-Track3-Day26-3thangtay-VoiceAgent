<#
.SYNOPSIS
Run a reproducible VinCoffee tuning session without changing .env.
.EXAMPLE
.\scripts\Start-Tuning.ps1 -Profile vad-balanced -ValidateOnly
.EXAMPLE
.\scripts\Start-Tuning.ps1 -Profile baseline
#>
[CmdletBinding()]
param(
    [ValidateSet('baseline', 'vad-balanced', 'vad-patient', 'concise')]
    [string]$Profile = 'baseline',
    [switch]$ValidateOnly,
    [switch]$SkipOnlineCheck,
    [ValidateRange(1024, 65535)]
    [int]$Port = 7860
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$definitions = Get-Content (Join-Path $projectRoot 'configs/tuning/profiles.json') -Raw -Encoding UTF8 |
    ConvertFrom-Json
$settings = [ordered]@{}
foreach ($item in $definitions.common.PSObject.Properties) { $settings[$item.Name] = [string]$item.Value }
foreach ($item in $definitions.profiles.$Profile.PSObject.Properties) {
    $settings[$item.Name] = [string]$item.Value
}

Write-Host "Profile: $Profile (providers/models/credentials come from your environment or .env)"
$settings.GetEnumerator() | Format-Table -AutoSize | Out-Host
if ($ValidateOnly) { return }

$venvPython = Join-Path $projectRoot '.venv/Scripts/python.exe'
if (-not (Test-Path $venvPython)) {
    throw 'Missing .venv. Install Python 3.12 and follow docs/TUNING_RUNBOOK.md first.'
}
if (-not (Test-Path (Join-Path $projectRoot '.env'))) {
    throw 'Missing .env. Copy .env.example to .env and configure your providers and keys locally.'
}

$previous = @{}
Push-Location $projectRoot
try {
    foreach ($name in $settings.Keys) {
        $previous[$name] = [Environment]::GetEnvironmentVariable($name, 'Process')
        [Environment]::SetEnvironmentVariable($name, $settings[$name], 'Process')
    }
    & $venvPython -m voice_agent.cli check
    if ($LASTEXITCODE -ne 0) { throw 'Configuration check failed. Session was not started.' }
    if (-not $SkipOnlineCheck) {
        & $venvPython -m voice_agent.cli check --online
        if ($LASTEXITCODE -ne 0) { throw 'Provider check failed. Session was not started.' }
    }

    $stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
    $sessionDirectory = Join-Path $projectRoot "logs/tuning-$stamp-$Profile"
    New-Item -ItemType Directory -Path $sessionDirectory | Out-Null
    $commit = & git rev-parse HEAD
    if ($LASTEXITCODE -ne 0) { throw 'Cannot identify the Git commit.' }
    # Whitelisted overrides only: never serialize the complete process environment or .env.
    $metadata = [ordered]@{
        started_at = (Get-Date).ToUniversalTime().ToString('o')
        profile = $Profile
        commit = $commit
        working_tree_dirty = [bool](& git status --porcelain)
        overrides = $settings
        note = 'Record effective models, KB hash, hardware and network in the experiment sheet.'
    }
    $metadata | ConvertTo-Json -Depth 5 |
        Set-Content (Join-Path $sessionDirectory 'manifest.json') -Encoding UTF8
    Write-Host "Manifest: $sessionDirectory/manifest.json"
    Write-Host "Open http://localhost:$Port/client and use the same five questions for each profile."
    Write-Host 'Use a stopwatch for end-to-end latency; service TTFB is a separate metric.'
    & $venvPython -m voice_agent.cli run --port $Port
    if ($LASTEXITCODE -ne 0) { throw 'Voice agent exited with an error.' }
}
finally {
    foreach ($name in $previous.Keys) {
        [Environment]::SetEnvironmentVariable($name, $previous[$name], 'Process')
    }
    Pop-Location
}
