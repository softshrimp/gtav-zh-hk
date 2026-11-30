# 品質保證與驗證報告 (`VALIDATION.md`)

## 0000. `0.20` 檢查點驗證（2026-11-30，詞彙級全面本地化表述）

| 項目 | 結果 |
| :--- | :--- |
| 版本定位 | 詞彙級全面本地化表述檢查點（涵蓋全庫 `5,315` 項英中錯譯修正、`y.sunnylai` 251 項與 AI 24,994 項港式對白／詞彙追蹤修訂匯入） |
| 追蹤修訂無損匯入 | `tools/import_sdlxliff_020.py` 對比 75 份 `.sdlxliff` 共 `219,073` 句段，`Alignment errors = 0`、`Validation errors = 0`，產出 `25,244` 條複合鍵覆寫（`枱燈` 自動維持 `檯燈`） |
| 本地化統計（`1,547` 檔／`706,980` 條） | CJK `376,867`、非 CJK 鎖定 `330,113`、實際異動 `214,058`（內容 `133,489`＋標點 `80,569`）；`register_override=40,152`、`semantic_override=7,717`、`full_corpus_override=28,478`、`override_mismatches=0` |
| 七項 QA Gate（`tools/verify.py`） | **Gate 1–7 全數 `PASS`**（`0` 錯誤；真實 `MHeiHK-Bold` 13,485 碼位字庫核對 **新引入缺字 `0`**） |
| `mods\` Core 3 RPF 回讀 | `CwRpfCli verify-rpf`：`checked 1215 file(s), scan_errors=0, mismatches=0`；原版 `update2.rpf`、`x64b.rpf`、`update.rpf` SHA-256 維持不變 |
| 差量補丁體積（`GTAVHKP1`） | `core3_update2.hkp`（`6.01 MB`）＋`core3_x64b.hkp`（`4.33 MB`）＋`core3_update.hkp`（`0.10 MB`），合計 **`10.45 MB`** |
| EXE／沙盒安裝還原驗證 | `GTAV-Enhanced-zhHK-Setup-0.20.exe --verify-payload` 退出碼 `0`；隔離沙盒實測 `InstallCore.ps1` 安裝與卸載，重建後之 Core 3 RPF 與 `mods\` 成品 SHA-256 **100% 吻合** |

## 000. `0.10` 公開初版檢查點驗證（2026-11-28，EXE + BAT 安裝版）

| 項目 | 結果 |
| :--- | :--- |
| 版本定位 | 純詞彙轉換初版檢查點（保留官方通用譯文，僅轉換人名地名、港式詞彙、正字、粗口與標點；Trevor 為「崔利華／老崔」） |
| 差量補丁體積（`GTAVHKP1`） | `core3_update2.hkp`（`6.01 MB`）＋`core3_x64b.hkp`（`4.33 MB`）＋`core3_update.hkp`（`0.10 MB`），合計 **`10.45 MB`** |
| EXE 內嵌資源校驗 | `GTAV-Enhanced-zhHK-Setup-0.10.exe --verify-payload` 退出碼 `0`（`SHA256SUMS.txt` 逐檔吻合） |
| 沙盒安裝／還原實測 | 模擬遊戲目錄執行 `InstallCore.ps1 -Mode Install` 後，`mods\update\update2.rpf`、`mods\x64b.rpf`、`mods\update\update.rpf` SHA-256 與本機成品 **100% 逐位元吻合**；執行 `Uninstall` 後乾淨移除 `mods\` 與設定檔 |
| 七項 QA Gate／RPF 回讀 | 與 `v0.2.2` 一致（`1,547` 檔／`706,980` 條 Gate 1–7 全數 **PASS**；`CwRpfCli verify-rpf` `1,215` 檔零錯誤） |

## 00. `v0.2.2` 補充驗證（2026-11-25，回退越界改動）

| 項目 | 結果 |
| :--- | :--- |
| 覆寫範圍審核 | `71,182` 條逐批審核；還原 `58,545` 條越界改動，保留 `16,966` 條覆寫 |
| Namaste／平安喜樂 | 全庫回復「平安喜樂」，無「那摩斯戴」等重譯 |
| 七項 QA Gate（`1,547` 檔／`706,980` 條） | 全數 **PASS** |
| `mods\\` Core 3 RPF 回讀 | `checked 1215 file(s), scan_errors=0, mismatches=0` |
| 原版 RPF SHA-256 | 與封包前紀錄一致 |
| 實機驗收 | **待用戶複檢** |

## 0. `v0.2.1` 補充驗證（2026-11-25，實機首輪回饋修正）

| 項目 | 結果 |
| :--- | :--- |
| 真實字型碼位表 | `MHeiHK-Bold`（`font_lib_chinese_pc.gfx`），兩份交集 `13,485` 碼位；輸出唯一缺字為「着」（`6,463` 次），已全數還原為「著」；「裏」字形存在（`211` bytes） |
| 七項 QA Gate（`1,547` 檔／`706,980` 條） | 全數 **PASS**（Gate 6 改用真實字型表，新引入缺字 `0`） |
| `您→你` 及粗口改寫 | 全庫 `您`、`他媽的`、`媽的`、`去你的`、`去他的`、`去你媽`、`去他媽` 殘留 `0`（Gate 5） |
| `mods\` Core 3 RPF 回讀 | `checked 1215 file(s), scan_errors=0, mismatches=0` |
| 原版 RPF SHA-256 | `update2.rpf`、`update.rpf`、`x64b.rpf` 與封包前紀錄一致，未改動 |
| 便攜包 | `dist/GTAV-Enhanced-zhHK-v0.2.1-portable.zip`（`testzip=OK`，不含 `.rpf`／`.asi`／`.dll`／`.exe`） |
| 實機驗收 | **待用戶重開遊戲複檢**（重點：「著」字、「裏」字及各介面是否仍有方塊；粗口字幕及譯名觀感） |

下列第 1 節為 `v0.2.0` 驗證紀錄，字庫及用詞規則以本節為準。

本文件區分各里程碑之「離線自動化測試（QA）」、「`mods\` RPF 實體封包回讀驗證（Ready）」及「實機故事模式畫面驗收（Pending / Live QA）」狀態。

---

## 1. `v0.2.0` — GTA V Enhanced (`1.0.1158.16`, BuildID `25971420`) 驗證紀錄

- **本地化驗證日期**：2026-11-24
- **目前狀態**：**Core 3（故事模式＋主介面 `138,901` 條唯一 CJK 字串）100% 完成 v2 零詞表逐句獨立審核及 500 句盲測 `pro` 二審（`77.8%` clean pass，`110` 條 `pro` 精修已套用）；離線 7-Gate QA（`1,547` 檔／`706,980` 條）及新版 `mods\` Core 3 RPF 回讀驗證（`1,215` 檔）已全部通過（PASS）；DLC 獨有 `68,733` 條 Phase 2 進行中；新版 `mods\` Core 3 RPF 待手動重開單機故事模式進行第二輪畫面複檢（Pending Live Re-QA）**

### 1.1 自動化數據總覽（`data/ledger/enhanced_1158_16_localize_stats.json` 與 `enhanced_1158_16_qa.json`）

| 指標 | 實測數值 |
| :--- | :--- |
| 已掃描原生頂層 RPF | `125` 個（排除 `mods\` 與 `x64\audio\sfx\`），`ScanErrorCount = 0` |
| 提取與處理範圍 | `53` 個 `chinese` 容器、**`1,547` 個 `.gxt2` 檔案**、**`706,980` 條紀錄** |
| 中英對照統計 | CJK 條目 **`376,867`**（去重 **`207,638`** 條）；非 CJK 元數據原樣鎖定 **`330,113`** |
| v2 Core 3 逐句審核 | **Core 3 `138,901 / 138,901`（`100.0%`，`3,181` 批）**：`ok=69,566`、`fix=69,294`、`repaired=724`、`fallback=41`；500 句盲測 `pro` 二審 **`77.8%`** 通過（`ok=389, fix=111`），已套用 **`110`** 條 `pro` 精修（`1` 條技術退回）；DLC 獨有 `68,733` 條 Phase 2 進行中 |
| 本地化異動總數 | **`235,701`** 條（內容改寫 `173,937`、僅句號調整 `61,764`、無需更動 `471,279`） |
| 規則命中分布 | `full_corpus_override`: `139,676`、`trailing_period_removed`: `79,532`、`orthography`: `13,764`、`terms`: `11,249`、`names`: `10,990`、`particles`: `2,952`、`manual_override`: `88` |
| 手動與全庫覆寫規模 | `overrides_manual.json` 命中 `88`（失配數 **`0`**）；`overrides_full_corpus.json` 合併 `core3=70,758 + dlc_v1=3,113 = 73,871`（另套用 `110` 條 `pro` 二審精修） |
| 句中及換行前句號保留 | `internal_periods_retained`: **`39,450`**（其中 `newline_period_retained`: `3,571`） |

### 1.2 七項 QA Gate 檢查結果（`tools/verify.py`）

| Gate | 檢查內容 | 結果 | 錯誤數 |
| :--- | :--- | :--- | :--- |
| **Gate 1** | GXT2 / OXT 結構與鍵值完整雙向對等 | **PASS** | `0` |
| **Gate 2** | 非 CJK 條目與系統佔位元數據完全鎖定 | **PASS** | `0` |
| **Gate 3** | GTA 控制標籤（`~...~`、`<img>`）及微空格 `µ` 守恆 | **PASS** | `0` |
| **Gate 4** | 句段最尾句號 `。`（含尾隨標籤與引號前）全數清除 | **PASS** | `0` |
| **Gate 5** | 零簡體字、零廣東話口語字、零目標台式用詞殘留 | **PASS** | `0` |
| **Gate 6** | 字庫安全審計（Enhanced 官方 Tier A ∪ Big5 一級字） | **PASS** | `0` |
| **Gate 7** | 受保護文學／詞組（`穿著名` 等）完整性檢查 | **PASS** | `0` |

- **字庫（Glyph Audit）詳情**：Enhanced `1.0.1158.16` 原版 `.gxt2` 共使用 `4,191` 個獨立中文字元（與 `v0.1.0` 聯集共 `4,192` 個 Tier A 字元）。本版全部本地化文本**新增引入之 Tier B（Big5 一級字）數量為 `0`**，**`unsafe` 字元數為 `0`**；重點檢查字「掣」、「茨」、「幀」皆已在原生 Enhanced Tier A 字庫中。

### 1.3 `mods\` Core 3 RPF 封裝與原版完整性對核

- **Repack 與回讀檢查（`CwRpfCli verify-rpf`）**：
  - 對象：`mods\update\update2.rpf`（`610` 檔）、`mods\update\update.rpf`（`1` 檔）、`mods\x64b.rpf`（`604` 檔）。
  - 結果：**`checked 1215 file(s), scan_errors=0, mismatches=0`**（所有子封包結構掃描零錯誤，提取回讀 SHA-256 與本地化 `.gxt2` 逐字節 100% 吻合）。
- **原版 RPF 未改動驗證**（封包前／封包後比對）：
  - `update\update2.rpf`（`656,195,584` bytes）：SHA-256 `5B6AAD29F659C82F7E2D821A4B82AB267274DC08A8E01CAB50FD4A6860DA2E63`（吻合）
  - `update\update.rpf`（`3,122,239,488` bytes）：SHA-256 `C3A68386A7D067772D6D6038AC505040E7280640205B230FDC1F829567CEC913`（吻合）
  - `x64b.rpf`（`205,651,968` bytes）：SHA-256 `D41040213EC06C7314A9EFE7F1010FC00547137502C20C4CF8FC08633DED27CD`（吻合）
- **單元測試（`tests/test_gxt2.py`、`tests/test_pipeline.py`）**：全數通過（跨機乾淨複製品環境缺少上游 Legacy 基準目錄之兩項測試與缺 `.oiv` 之單項封包測試按設計略過；核心編解碼、保護片段、`全螢幕`／`螢幕` 統一、台式語氣詞保護、衝突防呆、多變體及全庫 SHA-256 覆寫斷言全部通過）。
- **實機畫面驗收狀態**：首輪啟動已成功並由 `RageOpenV.log` 確認掛載 `mods\` 繁中 RPF；完成本次全庫逐條清理與規則重編後，**新版 `mods\` Core 3 RPF 待用戶手動重開單機故事模式作第二輪畫面複檢（Pending Live Re-QA）** — 重點核對設定選單（`全螢幕`、`解像度`、`幀率`、`幀生成`、`顯示記憶體`、`HDR 校準`、`手掣`）、序幕與地圖地名（「掣」與「茨」字型）及對白字幕去台詞化／去句尾句號表現。

---

## 2. `v0.1.0` — GTA V Legacy (`Gen 8`) 驗證摘要

- **驗證範圍**：`609` 個 `.oxt` 檔案（`global.oxt` `63,465` 條 ＋ `608` 個故事模式檔），合計 `264,065` 條紀錄。
- **規則與成果**：香港粵語譯音人名地名組織命中 `9,740` 次、詞彙命中 `6,974` 次、正字命中 `12,751` 次、句末句號移除 `68,459` 條（保留 `16,087` 條句中句號）、手動覆寫 `47` 條；`tools/verify.py` 全部 7 項 Gate 通過，僅引入 Big5 一級字「茨」（`22` 次）與「掣」（`29` 次）。
