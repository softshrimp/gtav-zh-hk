<#
.SYNOPSIS
    協助 Windows 玩家於遊戲更新後，將本機提取的 GTA V Legacy 或 Enhanced 最新 .gxt2 / .oxt 語言檔套用繁體中文（香港書面語）本地化規則。

.DESCRIPTION
    重要安全警示：
    1. 本語言包僅供 Grand Theft Auto V 單機故事模式（Story Mode）使用。
    2. 切勿在安裝或啟用任何模組（包括 OpenIV.asi、OpenRPF 或 mods 資料夾）的情況下啟動 GTA Online（BattlEye 反作弊系統可能封鎖帳戶）。
    3. 修改任何遊戲檔案或使用 OpenIV / CodeWalker 導入前，請務必完整備份原始 .rpf 檔案，並確保修改僅寫入 mods 資料夾。

.PARAMETER ExtractedDir
    已從 OpenIV 或 CodeWalker（建議同時配合 english/american_rel 以啟用英文錨點詞彙）提取之 chinese_rel .gxt2 或 .oxt 資料夾路徑。

.PARAMETER OutputDir
    輸出香港繁中 .gxt2 或 .oxt 檔案的目標資料夾路徑。

.PARAMETER EnglishDir
    （可選）對應英文 american_rel 的 .gxt2 或 .oxt 資料夾路徑，用於精準識別人地名與詞彙語境。

.EXAMPLE
    .\extract_from_game.ps1 -ExtractedDir "D:\GTAV_Lang\chinese_rel" -OutputDir "D:\GTAV_Lang\zh_hk_out" -EnglishDir "D:\GTAV_Lang\american_rel"
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$ExtractedDir,

    [Parameter(Mandatory = $true)]
    [string]$OutputDir,

    [Parameter(Mandatory = $false)]
    [string]$EnglishDir = ""
)

$ErrorActionPreference = "Stop"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " GTA V 繁體中文（香港書面語）更新適配輔助腳本" -ForegroundColor Cyan
Write-Host " 作者：柔軟的蝦 | 僅限單機故事模式使用（請勿用於 GTA Online）" -ForegroundColor Yellow
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

if (-not (Test-Path -LiteralPath $ExtractedDir -PathType Container)) {
    throw "找不到提取資料夾：$ExtractedDir"
}

$ScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $ScriptRoot
$LocalizePy = Join-Path $RepoRoot "tools\localize.py"

if (-not (Test-Path -LiteralPath $LocalizePy -PathType Leaf)) {
    $LocalizePy = Join-Path $ScriptRoot "localize.py"
}

if (-not (Test-Path -LiteralPath $LocalizePy -PathType Leaf)) {
    throw "找不到 localize.py，請確認本腳本置於完整專案或包含 tools\localize.py 的目錄內。"
}

$PythonCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $PythonCmd) {
    $PythonCmd = Get-Command python3 -ErrorAction SilentlyContinue
}
if (-not $PythonCmd) {
    throw "找不到 Python 3，請先安裝 Python 3.10 或更新版本。"
}

Write-Host "[提醒] 1. 請先確認已完整備份原始 update2.rpf / x64b.rpf。" -ForegroundColor Yellow
Write-Host "[提醒] 2. Legacy 版請透過 OpenIV 編輯模式導入 mods 資料夾；Enhanced 版請透過 CodeWalker / OpenRPF 導入散裝 .gxt2。" -ForegroundColor Yellow
Write-Host "[提醒] 3. 進入 GTA Online 前，請移除或停用所有模組與 ASI Loader。" -ForegroundColor Red
Write-Host ""

$ArgsList = @($LocalizePy, "--input-dir", $ExtractedDir, "--output-dir", $OutputDir)
if ($EnglishDir -ne "") {
    if (-not (Test-Path -LiteralPath $EnglishDir -PathType Container)) {
        throw "找不到英文對照資料夾：$EnglishDir"
    }
    $ArgsList += @("--en-dir", $EnglishDir)
}

Write-Host "正在套用香港繁體書面語本地化規則..." -ForegroundColor Green
& $PythonCmd.Source @ArgsList
if ($LASTEXITCODE -ne 0) {
    throw "localize.py 執行失敗（結束代碼：$LASTEXITCODE）"
}

Write-Host ""
Write-Host "完成！已輸出至：$OutputDir" -ForegroundColor Green
Write-Host "請使用 OpenIV（Legacy）或 CodeWalker（Enhanced）將輸出之 .gxt2 檔案導入 chinese_rel.rpf。" -ForegroundColor Cyan
