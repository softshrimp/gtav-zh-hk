param(
    [Parameter(Mandatory=$true)][ValidateSet('Install','Uninstall')][string]$Mode,
    [string]$GameRoot = '',
    [switch]$SkipProcessCheck
)

$ErrorActionPreference = 'Stop'
$Utf8NoBom = New-Object System.Text.UTF8Encoding($false)

function Find-GtaEnhancedRoot {
    $candidates = New-Object System.Collections.Generic.List[string]
    $candidates.Add('C:\Program Files (x86)\Steam\steamapps\common\Grand Theft Auto V Enhanced')
    $candidates.Add('C:\Program Files\Rockstar Games\Grand Theft Auto V Enhanced')

    foreach ($regPath in @('HKCU:\Software\Valve\Steam', 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam', 'HKLM:\SOFTWARE\Valve\Steam')) {
        if (Test-Path -LiteralPath $regPath) {
            try {
                $steamPath = (Get-ItemProperty -LiteralPath $regPath -ErrorAction SilentlyContinue).SteamPath
                if (-not $steamPath) { $steamPath = (Get-ItemProperty -LiteralPath $regPath -ErrorAction SilentlyContinue).InstallPath }
                if ($steamPath) {
                    $candidates.Add((Join-Path $steamPath 'steamapps\common\Grand Theft Auto V Enhanced'))
                    $vdf = Join-Path $steamPath 'steamapps\libraryfolders.vdf'
                    if (Test-Path -LiteralPath $vdf) {
                        $vdfText = [IO.File]::ReadAllText($vdf, [Text.Encoding]::UTF8)
                        foreach ($m in [regex]::Matches($vdfText, '"path"\s+"([^"]+)"')) {
                            $lib = $m.Groups[1].Value.Replace('\\', '\')
                            $candidates.Add((Join-Path $lib 'steamapps\common\Grand Theft Auto V Enhanced'))
                        }
                    }
                }
            } catch {}
        }
    }

    foreach ($c in $candidates) {
        if ($c -and (Test-Path -LiteralPath (Join-Path $c 'GTA5_Enhanced.exe'))) {
            return $c
        }
    }
    return ''
}

$patcherCode = @'
using System;
using System.IO;
using System.IO.Compression;
using System.Security.Cryptography;
using System.Text;

public static class HkpPatcher
{
    private static string Sha256File(string path)
    {
        using (var sha = SHA256.Create())
        using (var fs = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.Read, 1048576))
        {
            byte[] hash = sha.ComputeHash(fs);
            var sb = new StringBuilder(64);
            for (int i = 0; i < hash.Length; i++) sb.Append(hash[i].ToString("x2"));
            return sb.ToString();
        }
    }

    private static string BytesToHex(byte[] b)
    {
        var sb = new StringBuilder(b.Length * 2);
        for (int i = 0; i < b.Length; i++) sb.Append(b[i].ToString("x2"));
        return sb.ToString();
    }

    public static void ApplyPatch(string srcPath, string hkpPath, string dstPath, string expectedSrcSha, string expectedDstSha)
    {
        if (!File.Exists(srcPath)) throw new FileNotFoundException("找不到原版遊戲檔案: " + srcPath);
        if (!File.Exists(hkpPath)) throw new FileNotFoundException("找不到補丁檔案: " + hkpPath);

        string actualSrcSha = Sha256File(srcPath);
        if (!string.Equals(actualSrcSha, expectedSrcSha, StringComparison.OrdinalIgnoreCase))
        {
            throw new InvalidDataException(
                "原版檔案版本或雜湊不符（僅支援 Steam 1.0.1158.16）:\n  檔案: " + srcPath +
                "\n  預期: " + expectedSrcSha + "\n  實際: " + actualSrcSha);
        }

        string dstDir = Path.GetDirectoryName(dstPath);
        if (!string.IsNullOrEmpty(dstDir)) Directory.CreateDirectory(dstDir);
        string tmpPath = dstPath + ".tmp";
        if (File.Exists(tmpPath)) File.Delete(tmpPath);

        try
        {
            using (var hkpFs = new FileStream(hkpPath, FileMode.Open, FileAccess.Read, FileShare.Read))
            using (var hr = new BinaryReader(hkpFs))
            {
                byte[] magic = hr.ReadBytes(8);
                if (Encoding.ASCII.GetString(magic) != "GTAVHKP1")
                    throw new InvalidDataException("無效的 HKP 補丁標頭。");
                uint sectorSize = hr.ReadUInt32();
                ulong srcLen = hr.ReadUInt64();
                ulong dstLen = hr.ReadUInt64();
                string hdrSrcSha = BytesToHex(hr.ReadBytes(32));
                string hdrDstSha = BytesToHex(hr.ReadBytes(32));

                if (!string.Equals(hdrSrcSha, expectedSrcSha, StringComparison.OrdinalIgnoreCase) ||
                    !string.Equals(hdrDstSha, expectedDstSha, StringComparison.OrdinalIgnoreCase))
                    throw new InvalidDataException("HKP 標頭雜湊與 manifest 不符。");

                using (var srcFs = new FileStream(srcPath, FileMode.Open, FileAccess.Read, FileShare.Read, 1048576))
                {
                    if ((ulong)srcFs.Length != srcLen)
                        throw new InvalidDataException("原版檔案大小不符: " + srcPath);

                    using (var dstFs = new FileStream(tmpPath, FileMode.Create, FileAccess.Write, FileShare.None, 1048576))
                    using (var gz = new GZipStream(hkpFs, CompressionMode.Decompress))
                    using (var br = new BinaryReader(gz))
                    {
                        byte[] buf = new byte[1048576];
                        while (true)
                        {
                            int op = gz.ReadByte();
                            if (op < 0 || op == 0) break;
                            if (op == 1)
                            {
                                uint startSec = br.ReadUInt32();
                                uint secCount = br.ReadUInt32();
                                long offset = (long)startSec * sectorSize;
                                long remaining = (long)secCount * sectorSize;
                                srcFs.Seek(offset, SeekOrigin.Begin);
                                while (remaining > 0)
                                {
                                    int toRead = (int)Math.Min(buf.Length, remaining);
                                    int got = srcFs.Read(buf, 0, toRead);
                                    if (got <= 0) throw new EndOfStreamException("讀取原版檔案失敗。");
                                    dstFs.Write(buf, 0, got);
                                    remaining -= got;
                                }
                            }
                            else if (op == 2)
                            {
                                int litLen = (int)br.ReadUInt32();
                                int remaining = litLen;
                                while (remaining > 0)
                                {
                                    int toRead = Math.Min(buf.Length, remaining);
                                    int got = br.Read(buf, 0, toRead);
                                    if (got <= 0) throw new EndOfStreamException("讀取補丁資料失敗。");
                                    dstFs.Write(buf, 0, got);
                                    remaining -= got;
                                }
                            }
                            else
                            {
                                throw new InvalidDataException("未知的補丁指令: " + op);
                            }
                        }
                    }
                }

                if ((ulong)new FileInfo(tmpPath).Length != dstLen)
                    throw new InvalidDataException("輸出檔案大小驗證失敗。");
            }

            string actualDstSha = Sha256File(tmpPath);
            if (!string.Equals(actualDstSha, expectedDstSha, StringComparison.OrdinalIgnoreCase))
                throw new InvalidDataException("輸出檔案 SHA-256 驗證失敗: " + actualDstSha);

            if (File.Exists(dstPath)) File.Delete(dstPath);
            File.Move(tmpPath, dstPath);
        }
        catch
        {
            try { if (File.Exists(tmpPath)) File.Delete(tmpPath); } catch {}
            throw;
        }
    }
}
'@

if (-not ('HkpPatcher' -as [type])) {
    Add-Type -TypeDefinition $patcherCode -Language CSharp
}

$packageRoot = Split-Path -Parent $PSScriptRoot
if ([string]::IsNullOrWhiteSpace($GameRoot)) {
    $GameRoot = Find-GtaEnhancedRoot
}
if ([string]::IsNullOrWhiteSpace($GameRoot)) {
    throw '找不到 Grand Theft Auto V Enhanced 安裝資料夾，請手動指定或選擇內有 GTA5_Enhanced.exe 的路徑。'
}
$GameRoot = [IO.Path]::GetFullPath($GameRoot)
$exePath = Join-Path $GameRoot 'GTA5_Enhanced.exe'
if (-not (Test-Path -LiteralPath $exePath)) {
    throw "無效的遊戲根目錄（未找到 GTA5_Enhanced.exe）：$GameRoot"
}

if (-not $SkipProcessCheck) {
    $running = Get-Process -Name 'GTA5_Enhanced' -ErrorAction SilentlyContinue
    if ($running) {
        throw '偵測到 GTA5_Enhanced.exe 正在執行中，請先完全退出遊戲再進行操作。'
    }
}

$payloadDir = Join-Path $packageRoot 'payload'
$manifestPath = Join-Path $payloadDir 'manifest.json'
if (-not (Test-Path -LiteralPath $manifestPath)) {
    throw "找不到 payload\manifest.json：$manifestPath"
}
$manifest = [IO.File]::ReadAllText($manifestPath, [Text.Encoding]::UTF8) | ConvertFrom-Json

$modsDir = Join-Path $GameRoot 'mods'
$backupDir = Join-Path $modsDir '.gtav_zhhk_backup'
$markerPath = Join-Path $modsDir '.gtav_zhhk_installed.json'

if ($Mode -eq 'Install') {
    Write-Output "目標遊戲目錄：$GameRoot"
    Write-Output "語言包版本：$($manifest.version)（對應遊戲 $($manifest.game_version)）"

    $rootDrive = [IO.Path]::GetPathRoot($GameRoot).TrimEnd('\')
    $driveInfo = New-Object IO.DriveInfo($rootDrive)
    if ($driveInfo.AvailableFreeSpace -lt 4.5GB) {
        $availGb = [Math]::Round($driveInfo.AvailableFreeSpace / 1GB, 2)
        throw "磁碟空間不足（需要至少 4.5 GB 以建立 mods\ 副本，目前可用 $availGb GB）。"
    }

    foreach ($item in $manifest.core3_rpfs) {
        $hkpPath = Join-Path $payloadDir $item.patch_file
        if (-not (Test-Path -LiteralPath $hkpPath)) {
            throw "缺少補丁檔：$hkpPath"
        }
        $actualPatchSha = (Get-FileHash -LiteralPath $hkpPath -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($actualPatchSha -ne $item.patch_sha256.ToLowerInvariant()) {
            throw "補丁檔雜湊驗證失敗：$($item.patch_file)"
        }
    }

    New-Item -ItemType Directory -Path $modsDir -Force | Out-Null
    New-Item -ItemType Directory -Path $backupDir -Force | Out-Null

    foreach ($item in $manifest.core3_rpfs) {
        $srcPath = Join-Path $GameRoot $item.rel_path
        $dstPath = Join-Path $modsDir $item.rel_path
        $hkpPath = Join-Path $payloadDir $item.patch_file
        Write-Output "正在建立 mods\$($item.rel_path)（唯讀比對原版並套用差量補丁，約需數秒）..."
        [HkpPatcher]::ApplyPatch($srcPath, $hkpPath, $dstPath, $item.src_sha256, $item.dst_sha256)
        Write-Output "  [OK] mods\$($item.rel_path) SHA-256 驗證通過"
    }

    # Safely configure args.txt for single-player Story Mode (-nobattleye -noBE)
    $argsPath = Join-Path $GameRoot 'args.txt'
    $argsBak = Join-Path $backupDir 'args.txt.bak'
    $argsExisted = Test-Path -LiteralPath $argsPath
    if ($argsExisted -and -not (Test-Path -LiteralPath $argsBak)) {
        Copy-Item -LiteralPath $argsPath -Destination $argsBak
    }
    $argsContent = if ($argsExisted) { [IO.File]::ReadAllText($argsPath, [Text.Encoding]::UTF8).Trim() } else { '' }
    $tokens = New-Object System.Collections.Generic.List[string]
    if ($argsContent) {
        foreach ($t in ($argsContent -split '\s+')) { if ($t) { $tokens.Add($t) } }
    }
    if (-not ($tokens -contains '-nobattleye')) { $tokens.Add('-nobattleye') }
    if (-not ($tokens -contains '-noBE')) { $tokens.Add('-noBE') }
    [IO.File]::WriteAllText($argsPath, (($tokens -join ' ') + "`r`n"), $Utf8NoBom)
    Write-Output "  [OK] 已確認 args.txt 包含單機安全參數（-nobattleye -noBE）"

    # Safely configure RageOpenV.ini ([config] + [log])
    $iniPath = Join-Path $GameRoot 'RageOpenV.ini'
    $iniBak = Join-Path $backupDir 'RageOpenV.ini.bak'
    $iniExisted = Test-Path -LiteralPath $iniPath
    if ($iniExisted -and -not (Test-Path -LiteralPath $iniBak)) {
        Copy-Item -LiteralPath $iniPath -Destination $iniBak
    }
    $iniBody = "[config]`r`nconsole=false`r`n`r`n[log]`r`ninfo=true`r`nmods=true`r`nrpf=true`r`ndevice=false`r`n"
    [IO.File]::WriteAllText($iniPath, $iniBody, $Utf8NoBom)
    Write-Output "  [OK] 已寫入 RageOpenV.ini"

    $marker = [ordered]@{
        version = $manifest.version
        game_version = $manifest.game_version
        installed_at_utc = [DateTime]::UtcNow.ToString('O')
        args_existed_before = $argsExisted
        ini_existed_before = $iniExisted
        files = @($manifest.core3_rpfs | ForEach-Object { "mods\$($_.rel_path)" })
    }
    [IO.File]::WriteAllText($markerPath, (($marker | ConvertTo-Json -Depth 4) + "`n"), $Utf8NoBom)

    # Check ASI Loader & RageOpenV.asi prerequisites
    $hasAsiLoader = (Test-Path -LiteralPath (Join-Path $GameRoot 'xinput1_4.dll')) -or (Test-Path -LiteralPath (Join-Path $GameRoot 'dinput8.dll'))
    $hasRageOpenV = Test-Path -LiteralPath (Join-Path $GameRoot 'RageOpenV.asi')
    if ($hasAsiLoader -and $hasRageOpenV) {
        Write-Output "  [OK] 偵測到 ASI Loader 與 RageOpenV.asi，已可自行啟動單機故事模式測試。"
    } else {
        Write-Output ""
        Write-Output "  [注意] 本語言包不含第三方載入器，啟動前請自行準備以下檔案放於遊戲根目錄："
        if (-not $hasAsiLoader) { Write-Output "    - 支援 GTA V Enhanced 的 ASI Loader（例如 xinput1_4.dll）" }
        if (-not $hasRageOpenV) { Write-Output "    - RageOpenV.asi（請由 https://github.com/Chiheb-Bacha/RageOpenV 下載）" }
    }
    Write-Output ""
    Write-Output "安裝完成！原版遊戲 RPF 檔案完全未改動。"
}
else {
    Write-Output "正在還原／移除 GTA V Enhanced 香港繁中語言包：$GameRoot"
    $marker = $null
    if (Test-Path -LiteralPath $markerPath) {
        $marker = [IO.File]::ReadAllText($markerPath, [Text.Encoding]::UTF8) | ConvertFrom-Json
    }

    foreach ($rel in @('update\update2.rpf', 'update\update.rpf', 'x64b.rpf')) {
        $p = Join-Path $modsDir $rel
        if (Test-Path -LiteralPath $p) {
            Remove-Item -LiteralPath $p -Force
            Write-Output "  [移除] mods\$rel"
        }
    }

    $logPath = Join-Path $GameRoot 'RageOpenV.log'
    if (Test-Path -LiteralPath $logPath) {
        Remove-Item -LiteralPath $logPath -Force
        Write-Output "  [移除] RageOpenV.log"
    }

    $argsPath = Join-Path $GameRoot 'args.txt'
    $argsBak = Join-Path $backupDir 'args.txt.bak'
    if (Test-Path -LiteralPath $argsBak) {
        Copy-Item -LiteralPath $argsBak -Destination $argsPath -Force
        Write-Output "  [還原] args.txt"
    } elseif ($marker -and (-not $marker.args_existed_before) -and (Test-Path -LiteralPath $argsPath)) {
        Remove-Item -LiteralPath $argsPath -Force
        Write-Output "  [移除] args.txt（安裝前原本不存在）"
    }

    $iniPath = Join-Path $GameRoot 'RageOpenV.ini'
    $iniBak = Join-Path $backupDir 'RageOpenV.ini.bak'
    if (Test-Path -LiteralPath $iniBak) {
        Copy-Item -LiteralPath $iniBak -Destination $iniPath -Force
        Write-Output "  [還原] RageOpenV.ini"
    } elseif ($marker -and (-not $marker.ini_existed_before) -and (Test-Path -LiteralPath $iniPath)) {
        Remove-Item -LiteralPath $iniPath -Force
        Write-Output "  [移除] RageOpenV.ini（安裝前原本不存在）"
    }

    if (Test-Path -LiteralPath $markerPath) { Remove-Item -LiteralPath $markerPath -Force }
    if (Test-Path -LiteralPath $backupDir) { Remove-Item -LiteralPath $backupDir -Recurse -Force }

    $modsUpdate = Join-Path $modsDir 'update'
    if ((Test-Path -LiteralPath $modsUpdate) -and ((Get-ChildItem -LiteralPath $modsUpdate -Force).Count -eq 0)) {
        Remove-Item -LiteralPath $modsUpdate -Force
    }
    if ((Test-Path -LiteralPath $modsDir) -and ((Get-ChildItem -LiteralPath $modsDir -Force).Count -eq 0)) {
        Remove-Item -LiteralPath $modsDir -Force
        Write-Output "  [移除] 空的 mods 資料夾"
    }

    Write-Output "還原完成！遊戲已恢復原版狀態。"
}
