# 更新日誌 (`CHANGELOG.md`)

## `v0.1.0` — 2026-11-22

首次可用發行版（Story Mode 離線驗證通過）。

### 新增與本地化內容
- 建立雙向 RAGE `.gxt2` 與 OpenIV `.oxt` 編解碼工具（`tools/gxt2.py`）及香港書面語本地化管線（`tools/localize.py`）。
- 合併 `lollolong/gxt2` 較新版 `global.gxt2`（63,383 條）與 `gtav-cndub` 獨有 82 條（合計 63,465 條）及全部 608 個故事模式檔案（合共 609 檔、264,065 條紀錄）。
- 實作香港粵語譯音人名、綽號、地方名與組織表（`config/glossary_names.json`，累積命中 9,740 次）。
- 實作香港書面語詞彙與標準正字表（`config/glossary_terms.json`，詞彙命中 6,974 次、正字命中 12,751 次），包含 `著→着` 保護詞、英文錨點與複合詞防歧義（「出租車→租車」與「計程車→的士」分流，以及遊戲「手掣」與非手掣設備「魚雷控制器／警報控制器」等消歧）及「LJT」還原。
- 實作句段最尾句號去除規則（`config/punctuation_rules.json`，清除 68,459 條句末句號並保留 16,087 條句中句號）。
- 加入 47 條英中語義精修與官方錯字修正（`config/overrides_manual.json`）。

### 交付與驗證
- 建置 OpenIV `.oiv`（Package Format 2.2）安裝包、`GTAV-zhHK-v0.1.0-portable.zip`、Windows 更新適配輔助腳本（`tools/extract_from_game.ps1`）及 `SHA256SUMS.txt`。
- 通過 `tools/verify.py` 全部 7 項自動化 QA 檢查（Gate 1–7）、`tests/test_gxt2.py` 及 `tests/test_pipeline.py`；確認僅引入 `茨`（22 次）與 `掣`（29 次）兩個 Big5 一級字，無任何生僻字或簡體／粵語口語字殘留。
