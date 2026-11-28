<#
.SYNOPSIS
    Safely uninstall the GTA V Enhanced zh-HK mods\ package and RageOpenV files.
.DESCRIPTION
    Removes ONLY RageOpenV.asi, RageOpenV.ini, RageOpenV.log, and the mods\ directory.
    Vanilla game .rpf archives, args.txt, xinput1_4.dll, DirectStorageFix.asi,
    ScriptHookV.dll, dxgi.dll, and version.dll are never modified or removed.
#>
[CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = "Medium")]
param(
    [string]$GtaDir = "C:\Program Files (x86)\Steam\steamapps\common\Grand Theft Auto V Enhanced"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$ResolvedDir = (Resolve-Path -LiteralPath $GtaDir).Path
$Targets = @(
    @{ Rel = "RageOpenV.asi"; Type = "File" },
    @{ Rel = "RageOpenV.ini"; Type = "File" },
    @{ Rel = "RageOpenV.log"; Type = "File" },
    @{ Rel = "mods";          Type = "Directory" }
)

$RemovedCount = 0
foreach ($Item in $Targets) {
    $FullPath = Join-Path $ResolvedDir $Item.Rel
    if (-not (Test-Path -LiteralPath $FullPath)) {
        Write-Host "[SKIP] Not present: $FullPath"
        continue
    }

    if ($Item.Type -eq "Directory") {
        if ($PSCmdlet.ShouldProcess($FullPath, "Remove directory recursively")) {
            Remove-Item -LiteralPath $FullPath -Recurse -Force
            Write-Host "[REMOVED] Directory: $FullPath"
            $RemovedCount++
        }
    }
    else {
        if ($PSCmdlet.ShouldProcess($FullPath, "Remove file")) {
            Remove-Item -LiteralPath $FullPath -Force
            Write-Host "[REMOVED] File: $FullPath"
            $RemovedCount++
        }
    }
}

$Preserved = @("args.txt", "xinput1_4.dll", "DirectStorageFix.asi", "ScriptHookV.dll", "dxgi.dll", "version.dll", "update\update2.rpf", "update\update.rpf", "x64b.rpf")
foreach ($Rel in $Preserved) {
    $CheckPath = Join-Path $ResolvedDir $Rel
    if (Test-Path -LiteralPath $CheckPath) {
        Write-Host "[PRESERVED] $Rel"
    }
}

Write-Host "Done. Removed $RemovedCount item(s) under '$ResolvedDir'."
