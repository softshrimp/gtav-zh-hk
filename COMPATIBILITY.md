# 版本相容性說明 (`COMPATIBILITY.md`)

本文件說明 **GTA V 繁體中文（香港書面語）語言包 `v0.1.0`** 與各 PC 版本及遊戲語言設定之相容情況。

## 支援遊戲設定

- **遊戲介面語言槽**：繁體中文（對應遊戲語言封裝 `chinese_rel.rpf`）。
- **遊玩模式**：**僅限單機故事模式（Story Mode）**。
- **GTA Online 警示**：Rockstar 已為 PC 版啟用 BattlEye 反作弊機制。任何對 `.rpf`、`mods` 資料夾或 ASI Loader 的修改均不可用於 GTA Online。

## PC 版本相容性矩陣

| PC 版本 | 安裝方式 | 相容狀態 | 說明 |
| --- | --- | --- | --- |
| **GTA V Legacy (Gen 8)** | OpenIV `.oiv`（安裝至 `mods` 資料夾） | 設計支援（待實機截圖驗收） | 對應 `update\update2.rpf\x64\data\lang\chinese_rel.rpf` 及 `x64b.rpf\data\lang\chinese_rel.rpf`。 |
| **GTA V Enhanced (Gen 9)** | CodeWalker RPF Explorer / OpenRPF 導入散裝 `.gxt2` | 須注意版本差異 | 切勿直接套用 Legacy 專用 `.oiv` 或跨代複製整個 `.rpf` 封裝，應從本機 Enhanced 封裝提取最新 `chinese_rel.rpf` 內的 `.gxt2` 後使用 `tools/extract_from_game.ps1` 轉製再導入。 |

## Legacy 與 Enhanced 檔案結構差異

1. **RPF 封裝格式不同**：GTA V Legacy 採用 RPF7 封裝結構與加密方案，Enhanced（Gen 9）更新了底層封裝與資源格式。直接把為 Legacy 打包的整個 `.rpf` 複製到 Enhanced 目錄會導致遊戲崩潰或無法啟動。
2. **字串鍵值新增與變動**：`v0.1.0` 的 `global.gxt2` 基準結合了 `lollolong/gxt2`（63,383 條）及 `Katock-Cricket/GTAV-CNDub-Agent` 獨有條目（82 條），合共 63,465 條，並包含 608 個故事模式任務／對白 `.gxt2` 檔。若你的遊戲版本較新而帶有額外鍵值，請使用以下流程保留新版鍵值：
   - 以 CodeWalker 或 OpenIV 提取你目前遊戲內的 `chinese_rel.rpf` 及 `american_rel.rpf` 內全部 `.gxt2` 至本機資料夾。
   - 執行 `tools/extract_from_game.ps1`（內部調用 `python3 tools/localize.py --input-dir ... --en-dir ... --output-dir ...`）。
   - 將產出的 `.gxt2` 重新導入至 `mods` 資料夾內對應語言封裝。

## 語言字型與 Tier B 字碼相容說明

GTA V PC 版繁體中文使用內建 Scaleform 字型庫（`font_lib_chinese_pc.gfx`）。經本專案全庫盤點，官方繁中 609 個檔案中共出現 **3,902 個不重複字元**（`Tier A`）。

`v0.1.0` 嚴格限制僅使用 `Tier A` 字元及 Big5 一級常用字（`Tier B`）。全庫 264,065 條輸出字串中，僅引入 **2 個**未曾出現於官方原文本的 Big5 一級常用字（均屬 Windows 繁體標準常用字碼）：

- `茨`（`U+8328`，Big5 `AFFD`，出現 22 次，用於「舒爾茨」、「科茨中心」等人地名）
- `掣`（`U+63A3`，Big5 `B477`，出現 29 次，用於「手掣」）

其餘所有港式字詞（包括 `裏`、`着`、`炮`、`甚`、`繫`、`釐` 等）均已證實存在於官方原繁中語料之內（`Tier A`）。若日後於實機遊玩中發現遊戲字型內未收錄 `掣` 或 `茨` 而顯示缺字方塊，可於 `config/` 調整或配合擴充 `.gfx` 字型檔處理。
