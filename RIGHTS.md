# 版權與授權聲明 (`RIGHTS.md`)

Copyright (c) 2026 **柔軟的蝦**

## 原創程式碼與本地化修訂

本專案之原創工具程式碼（`tools/gxt2.py`、`tools/localize.py`、`tools/verify.py`、`tools/build_pack.py`、`tools/build_enhanced_pack.py`、`tools/build_hkp_patch.py`、`tools/make_installer_icon.py`、`tools/make_readme_assets.py`、`tools/parse_gfx_fonts.py`、`tools/audit_corpus.py`、`tools/fetch_corpus.py`、`tools/extract_from_game.ps1`、`tools/uninstall_enhanced_mods.ps1`、`installer/InstallCore.ps1`、`installer/Setup.cs`、`installer/app.ico`、`build.ps1`）、視覺素材（`assets/`）、詞彙與譯名規則設定（`config/*.json`）、翻譯修訂與說明文件均由「柔軟的蝦」製作，現階段保留所有權利；公開展示程式碼與規格不代表授予 MIT 或其他廣泛再分發授權。

## 遊戲原權利與免責聲明

- 《Grand Theft Auto V》遊戲本體、商標、原始遊戲文本、字型庫及 RAGE 資源格式權利均屬 Rockstar Games / Take-Two Interactive Software 及相關原權利人所有。
- 本語言包為非官方玩家本地化作品，**不提供任何遊戲本體檔案、原版 `.rpf`、第三方 `.asi`/`.dll` 載入器或破解內容**；`.hkp` 補丁檔僅含 512-byte 區塊差量資訊，使用者須自行持有合法購買之相符遊戲版本。

## 上游開源專案與參考資料致謝

本專案之基準文本提取工具、參考語料與封裝規格檔案分別引用或依賴下列開源專案（各自保留其原授權條款）：

- **`lollolong/gxt2`**（MIT License，Copyright (c) 2024 lollolong）：參考 `.gxt2` 二進制格式結構並使用其公開之 `global.gxt2` 與 `labels.txt` 基準檔案。
- **`Katock-Cricket/GTAV-CNDub-Agent`**（MIT License，Copyright (c) 2024 Katock-Cricket）：使用其公開提取之全套 609 個故事模式 `.oxt` 雙語／三語對齊文本。
- **`OpenIV-Team/OpenIV-PackageFormat`**：依據其公開之 OpenIV Package Format 2.2 規範撰寫 `assembly.xml` 安裝描述檔。
