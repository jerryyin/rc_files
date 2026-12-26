<# .SYNOPSIS
  Migrate npm packages from machine prefix to user prefix.

  Close Obsidian and any Codex sessions before running. Run from an ordinary
  (non-elevated) terminal; the script elevates itself for the uninstall.
#>
param([switch]$Elevated)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'packages.psm1') -DisableNameChecking

$packages = @(
    @{ npm = '@anthropic-ai/claude-code'; command = 'claude' },
    @{ npm = '@openai/codex'; command = 'codex' },
    @{ npm = '@agentclientprotocol/codex-acp'; command = 'codex-acp' }
)

# Step 1: Install to user prefix (no elevation needed).
Write-Host 'Installing npm packages to user prefix...'
foreach ($package in $packages) {
    $prefix = Join-Path $env:APPDATA 'npm'
    & npm.cmd install --global --prefix $prefix ($package.npm + '@latest')
    if ($LASTEXITCODE -ne 0) { throw "npm install failed for $($package.npm): $LASTEXITCODE" }
    $command = Join-Path $prefix ($package.command + '.cmd')
    & $command --version
    if ($LASTEXITCODE -ne 0) { throw "Command failed after install: $command" }
    Write-Host "$($package.npm): installed to $prefix"
}
Add-UserPath (Join-Path $env:APPDATA 'npm')

# Step 2: Uninstall from machine prefix (requires elevation).
$machinePrefix = Join-Path $env:ProgramFiles 'npm'
$needsElevation = $false
foreach ($package in $packages) {
    $manifest = Join-Path $machinePrefix "node_modules/$($package.npm)/package.json"
    if (Test-Path -LiteralPath $manifest) { $needsElevation = $true; break }
}
# Also check for stale retire directories.
$stale = Get-ChildItem -LiteralPath (Join-Path $machinePrefix 'node_modules/@openai') -Filter '.*' -Directory -ErrorAction SilentlyContinue
if ($stale) { $needsElevation = $true }

if ($needsElevation) {
    $administrator = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    if (!$administrator) {
        Write-Host 'Elevating to uninstall machine packages...'
        $command = "& '$($PSCommandPath.Replace("'", "''"))' -Elevated"
        $encoded = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($command))
        $process = Start-Process powershell.exe -Verb RunAs -Wait -PassThru -ArgumentList @('-NoProfile','-ExecutionPolicy','Bypass','-EncodedCommand',$encoded)
        if ($process.ExitCode -ne 0) { throw "Elevated uninstall failed: $($process.ExitCode)" }
    } else {
        foreach ($package in $packages) {
            Uninstall-MachineNpmPackage $package
            Write-Host "$($package.npm): uninstalled from machine prefix"
        }
        # Clean up stale retire directories from all scopes.
        foreach ($scope in @('@anthropic-ai', '@openai', '@agentclientprotocol')) {
            $parent = Join-Path $machinePrefix "node_modules/$scope"
            if (!(Test-Path -LiteralPath $parent)) { continue }
            Get-ChildItem -LiteralPath $parent -Filter '.*' -Directory -ErrorAction SilentlyContinue | ForEach-Object {
                Remove-Item -LiteralPath $_.FullName -Recurse -Force
                Write-Host "Removed stale directory: $scope/$($_.Name)"
            }
            # Remove scope directory if empty.
            if (!@(Get-ChildItem -LiteralPath $parent -ErrorAction SilentlyContinue).Count) {
                Remove-Item -LiteralPath $parent -Force
                Write-Host "Removed empty scope: $scope"
            }
        }
        # Remove machine NPM_CONFIG_PREFIX since npm packages are now user-scoped.
        if ([Environment]::GetEnvironmentVariable('NPM_CONFIG_PREFIX', 'Machine')) {
            [Environment]::SetEnvironmentVariable('NPM_CONFIG_PREFIX', $null, 'Machine')
            Write-Host 'Removed machine NPM_CONFIG_PREFIX'
        }
        # Remove machine npm from machine PATH if present and empty.
        $machinePath = [Environment]::GetEnvironmentVariable('Path', 'Machine')
        $entries = @($machinePath -split ';' | Where-Object { $_ -and $_.ToLower() -ne $machinePrefix.ToLower() })
        $remaining = @(Get-ChildItem -LiteralPath (Join-Path $machinePrefix 'node_modules') -ErrorAction SilentlyContinue).Count
        if ($entries.Count -lt @($machinePath -split ';').Count -and !$remaining) {
            [Environment]::SetEnvironmentVariable('Path', ($entries -join ';'), 'Machine')
            Write-Host 'Removed machine npm from machine PATH'
        }
    }
}

if (!$Elevated) {
    Write-Host ''
    Write-Host 'Migration complete. npm packages now live in %APPDATA%\npm.'
    Write-Host 'Codex updates no longer require elevation.'
}
