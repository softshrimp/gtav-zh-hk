# 版本與系統兼容性說明 (`COMPATIBILITY.md`)

## 1. GTA V Enhanced（Gen 9 / 次世代版 — `v0.2.0` 主力目標）

| 項目 | 實測相容狀態與規範 |
| :--- | :--- |
| **實測基準版本** | Steam PC 版 `Grand Theft Auto V Enhanced` (`1.0.1158.16`，BuildID `25971420`) |
| **執行路徑安全機制** | **僅限單機故事模式**。遊戲根目錄 `args.txt` 須包含 `-nobattleye -noBE`，並僅將修改寫入 `mods\` 資料夾，原版 `update\` 與 `x64*.rpf` 維持唯讀不改動（已於封裝前後比對 SHA-256 100% 一致）。 |
| **ASI Loader 與 Hook** | Enhanced 須搭配兼容載入器（如實機現有之 `xinput1_4.dll`），以及開源 `RageOpenV.asi`（來自 `Chiheb-Bacha/RageOpenV`）。若啟用日誌除錯，建議使用 `RageOpenV_MoreLogs\RageOpenV.asi` 並於 `RageOpenV.ini` 依上游結構配置 `[config]`（`console=false`）與 `[log]`（`info=true`、`mods=true`、`rpf=true`、`device=false`）。 |
| **Gen 9 RPF 封裝注意事項** | 使用 `CodeWalker.Core`（啟用 `RpfManager.IsGen9 = true` 與本機 `GTA5_Enhanced.exe` 記憶體擴展金鑰）處理 Gen 9 RPF 時，僅會載入解密表而不具備 `NG` 加密表。因此只可將已修改的 `chinese_rel.rpf`（及所屬上層封包頭）透過 `EnsureValidEncryption(..., recursive: false)` 轉為 `OPEN` 並執行**非遞迴 `Defragment(..., recursive: false)`**；切勿對含未改動 `NG` 子封包的根 RPF 執行 `recursive: true` 重組，以免觸發 `GTACrypto.EncryptNG` 例外並破壞鄰近語系或 DLC 子檔。 |
| **Core 3 與全量 DLC 覆蓋** | Enhanced 共含 53 個 `.gxt2` 容器（`1,547` 檔）。核心遊戲文字、主選單、次世代圖像／光追設定與故事模式 609 檔集中於 Core 3 RPFs（`mods\update\update2.rpf`、`mods\update\update.rpf`、`mods\x64b.rpf`，合計 `1,215` 檔、約 `3.71 GB`）；其餘 `332` 檔分佈於各獨立 DLC RPF（主要為 GTA Online 內容），完整 `1,547` 檔均已包含於 `GTAV-Enhanced-zhHK-v0.2.0-portable.zip`。 |
| **字庫（Glyph）相容性** | Enhanced 原生官方中文語言包已包含 `4,191` 個獨立中文字元；常見關鍵港式用字（如手掣「掣」、舒爾茨／科茨中心「茨」、幀率「幀」）均已存在於原生 Tier A 字庫中。`v0.2.0` 經全部 1,547 檔實測後，**新增引入 Tier B（Big5 一級字）為 0**，無任何缺字或亂碼風險（待實機畫面最終目測確認）。 |
| **還原能力** | 隨時執行 `tools/uninstall_enhanced_mods.ps1` 即可移除 `mods\` 與 `RageOpenV.*`，不影響既有的 `DirectStorageFix.asi`、`ScriptHookV.dll`、`dxgi.dll`、`version.dll` 及存檔。 |

---

## 2. GTA V Legacy（Gen 8 / 傳統版 — `v0.1.0` 相容基準）

| 項目 | 實測相容狀態與規範 |
| :--- | :--- |
| **基準版本與工具** | 傳統 PC 版 `GTA5.exe`（Gen 8）；支援 OpenIV（Package Format `2.2` `.oiv` 自動安裝包與 `mods\` 機制）與 Legacy `.oxt` 雙向匯出／匯入。 |
| **語料覆蓋** | `v0.1.0` 涵蓋 `global.oxt`（`63,465` 條，含 `lollolong/gxt2` 與 `gtav-cndub` 聯集）及 608 個故事模式字幕／任務檔（合共 `609` 檔、`264,065` 條紀錄）。 |
| **多版本共用規則架構** | `config/glossary_names.json`、`config/glossary_terms.json`、`config/punctuation_rules.json` 及 `config/overrides_manual.json`（已支援按 `orig_tw` 原文自動比對多變體條目）與 `v0.2.0` 完全雙向相容，可無縫服務 Legacy 與 Enhanced 的遊戲更新後重新提取與本地化重編。 |
