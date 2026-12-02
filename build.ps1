param(
    [string]$Version = '1.2',
    [string]$PayloadDir = ''
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

$repo = $PSScriptRoot
if ([string]::IsNullOrWhiteSpace($PayloadDir)) {
    $PayloadDir = Join-Path $repo 'work\release_120\payload'
}
if (-not (Test-Path -LiteralPath (Join-Path $PayloadDir 'manifest.json'))) {
    throw "Missing payload manifest in $PayloadDir. Run python tools\build_hkp_patch.py first."
}
$iconPath = Join-Path $repo 'installer\app.ico'
if (-not (Test-Path -LiteralPath $iconPath)) {
    throw "Missing installer icon: $iconPath"
}

$dist = Join-Path $repo 'dist'
$work = Join-Path $repo ('work\build_120_' + [Guid]::NewGuid().ToString('N'))
$package = Join-Path $work 'package'
New-Item -ItemType Directory -Path (Join-Path $package 'payload'), (Join-Path $package 'installer'), $dist -Force | Out-Null

# Ensure InstallCore.ps1 has UTF-8 BOM for PowerShell 5.1 compatibility
$installCoreText = [IO.File]::ReadAllText((Join-Path $repo 'installer\InstallCore.ps1'), [Text.Encoding]::UTF8)
[IO.File]::WriteAllText((Join-Path $repo 'installer\InstallCore.ps1'), $installCoreText, [Text.UTF8Encoding]::new($true))
[IO.File]::WriteAllText((Join-Path $package 'installer\InstallCore.ps1'), $installCoreText, [Text.UTF8Encoding]::new($true))

foreach ($f in Get-ChildItem -LiteralPath $PayloadDir -File) {
    Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $package ('payload\' + $f.Name))
}

foreach ($doc in @('README.md', 'RIGHTS.md', 'COMPATIBILITY.md', 'VALIDATION.md', 'CHANGELOG.md')) {
    Copy-Item -LiteralPath (Join-Path $repo $doc) -Destination (Join-Path $package $doc)
}

$bats = @{
    'Install.bat' = "@echo off`r`nchcp 65001 >nul`r`npowershell.exe -NoProfile -ExecutionPolicy Bypass -File `"%~dp0installer\InstallCore.ps1`" -Mode Install`r`npause`r`n"
    'Uninstall.bat' = "@echo off`r`nchcp 65001 >nul`r`npowershell.exe -NoProfile -ExecutionPolicy Bypass -File `"%~dp0installer\InstallCore.ps1`" -Mode Uninstall`r`npause`r`n"
}
foreach ($name in $bats.Keys) {
    [IO.File]::WriteAllText((Join-Path $package $name), $bats[$name], [Text.Encoding]::ASCII)
}

$sums = New-Object 'System.Collections.Generic.List[string]'
foreach ($file in (Get-ChildItem -LiteralPath $package -Recurse -File | Sort-Object FullName)) {
    $rel = $file.FullName.Substring($package.Length + 1).Replace('\', '/')
    $sums.Add((Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant() + '  ' + $rel)
}
[IO.File]::WriteAllLines((Join-Path $package 'SHA256SUMS.txt'), $sums, [Text.UTF8Encoding]::new($false))

$zipPath = Join-Path $dist ("GTAV-Enhanced-zhHK-$Version-portable.zip")
if (Test-Path -LiteralPath $zipPath) { Remove-Item -LiteralPath $zipPath -Force }
$zipStream = [IO.File]::Open($zipPath, [IO.FileMode]::Create)
$zip = New-Object IO.Compression.ZipArchive($zipStream, [IO.Compression.ZipArchiveMode]::Create)
try {
    foreach ($file in (Get-ChildItem -LiteralPath $package -Recurse -File | Sort-Object FullName)) {
        $rel = $file.FullName.Substring($package.Length + 1).Replace('\', '/')
        $entry = $zip.CreateEntry($rel, [IO.Compression.CompressionLevel]::Optimal)
        $entry.LastWriteTime = [DateTimeOffset]::new(2026, 12, 2, 0, 0, 0, [TimeSpan]::Zero)
        $input = [IO.File]::OpenRead($file.FullName)
        $output = $entry.Open()
        try { $input.CopyTo($output) } finally { $input.Dispose(); $output.Dispose() }
    }
} finally {
    $zip.Dispose()
    $zipStream.Dispose()
}

$zipHash = (Get-FileHash -LiteralPath $zipPath -Algorithm SHA256).Hash.ToLowerInvariant()
$setupSrc = [IO.File]::ReadAllText((Join-Path $repo 'installer\Setup.cs'), [Text.Encoding]::UTF8).Replace('@PACKAGE_SHA256@', $zipHash)
$genSrc = Join-Path $work 'Setup.cs'
[IO.File]::WriteAllText($genSrc, $setupSrc, [Text.UTF8Encoding]::new($false))

$compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path -LiteralPath $compiler)) { throw '找不到 .NET Framework x64 C# 編譯器 (csc.exe)。' }

$exePath = Join-Path $dist ("GTAV-Enhanced-zhHK-Setup-$Version.exe")
if (Test-Path -LiteralPath $exePath) { Remove-Item -LiteralPath $exePath -Force }
& $compiler /nologo /target:winexe /platform:x64 /optimize+ /codepage:65001 "/out:$exePath" "/win32icon:$iconPath" "/win32manifest:$(Join-Path $repo 'installer\app.manifest')" "/resource:$zipPath,GTAVHK.Package" /reference:System.Windows.Forms.dll /reference:System.Drawing.dll /reference:System.IO.Compression.dll /reference:System.IO.Compression.FileSystem.dll $genSrc
if ($LASTEXITCODE -ne 0) { throw "Setup.exe 編譯失敗，exit code $LASTEXITCODE" }

$proc = Start-Process -FilePath $exePath -ArgumentList '--verify-payload' -WindowStyle Hidden -Wait -PassThru
if ($proc.ExitCode -ne 0) { throw "Setup.exe --verify-payload 驗證失敗，exit code $($proc.ExitCode)" }

$exeHash = (Get-FileHash -LiteralPath $exePath -Algorithm SHA256).Hash.ToLowerInvariant()
$releaseSums = @(
    "$exeHash  $([IO.Path]::GetFileName($exePath))",
    "$zipHash  $([IO.Path]::GetFileName($zipPath))"
)
[IO.File]::WriteAllLines((Join-Path $dist 'SHA256SUMS.txt'), $releaseSums, [Text.Encoding]::ASCII)

$qa = [IO.File]::ReadAllText((Join-Path $repo 'data\ledger\enhanced_1158_16_qa.json'), [Text.Encoding]::UTF8) | ConvertFrom-Json
$manifest = [IO.File]::ReadAllText((Join-Path $PayloadDir 'manifest.json'), [Text.Encoding]::UTF8) | ConvertFrom-Json
$verif = [ordered]@{
    version = $Version
    checkpoint_type = 'v1.2_story_hk_flavor_and_franklin_revert'
    author = '柔軟的蝦'
    game = 'Grand Theft Auto V Enhanced'
    game_version = '1.0.1158.16'
    build_id = '25971420'
    tos_gate = $true
    icon_sha256 = (Get-FileHash -LiteralPath $iconPath -Algorithm SHA256).Hash.ToLowerInvariant()
    qa_files_verified = $qa.files_verified
    qa_total_entries = $qa.total_entries
    qa_all_passed = $qa.all_passed
    core3_rpf_count = $manifest.core3_rpfs.Count
    artifacts = [ordered]@{
        exe = @{ name = [IO.Path]::GetFileName($exePath); bytes = (Get-Item -LiteralPath $exePath).Length; sha256 = $exeHash }
        zip = @{ name = [IO.Path]::GetFileName($zipPath); bytes = (Get-Item -LiteralPath $zipPath).Length; sha256 = $zipHash }
    }
}
[IO.File]::WriteAllText((Join-Path $dist 'verification.json'), (($verif | ConvertTo-Json -Depth 5) + "`n"), [Text.UTF8Encoding]::new($false))

Remove-Item -LiteralPath $work -Recurse -Force
Write-Output "Built & verified:"
Write-Output "  EXE: $exePath ($((Get-Item -LiteralPath $exePath).Length) bytes, sha256=$exeHash)"
Write-Output "  ZIP: $zipPath ($((Get-Item -LiteralPath $zipPath).Length) bytes, sha256=$zipHash)"
