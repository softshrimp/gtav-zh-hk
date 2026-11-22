# 驗證與品質檢查報告 (`VALIDATION.md`)

版本：**`v0.1.0`** · 作者：**柔軟的蝦**

本文件記錄 `v0.1.0` 在離線環境下完成的編解碼測試、7 項自動化品質驗證門檻、字庫覆蓋審計與交付封裝校驗結果。

> **實機驗收狀態說明**：本版已完成全部離線二進制、單元回歸與 7 項全庫 QA 檢查；**尚未於 Windows 實機啟動《GTA V》進行遊戲畫面截圖驗收**。

## 上游基準語料核實

記錄於 [`data/upstream/SOURCES.json`](data/upstream/SOURCES.json)：

| 來源專案 | Commit SHA | 用途 |
| --- | --- | --- |
| `lollolong/gxt2` (MIT) | `450292f5a01a94926a32a1a911ef02429a26678b` | `global.gxt2` 繁中 (`63,383`)、簡中 (`63,390`)、美式英文 (`63,382`) 及 `labels.txt` |
| `Katock-Cricket/GTAV-CNDub-Agent` (MIT) | `f7cc258f273e2400c8e592d67400f4f989cc0fbc` | 全部 609 個 `.oxt` 對齊檔（繁中／簡中／英文各 609 檔），並補回 `global` 獨有 82 條 |
| `OpenIV-Team/OpenIV-PackageFormat` | `6f9d25aab8b2144446881ba2b2ea5fc41f79a95e` | OpenIV Package Format 2.2 規格及嵌套 RPF7 路徑核證 |

## 7 項自動化 QA 驗證門檻 (`tools/verify.py`)

針對 `dist/gtav-zhhk-v0.1.0-gxt2/*.gxt2` 與 `dist/gtav-zhhk-v0.1.0-oxt/*.oxt` 全數 609 個檔案、264,065 條紀錄執行逐條驗證，**7 項全部通過（結束代碼 0）**：

| 門檻 | 檢查項目 | 實測結果 |
| --- | --- | --- |
| **Gate 1** | 二進制 `.gxt2` 與 `.oxt` 結構及雙向一致 | 609 檔全數可解析、無符號 32-bit hash 嚴格升冪排序、264,065 條紀錄與 `.oxt` 100% 一致 |
| **Gate 2** | 非文字 metadata 零改動 | 全部 115,860 條純 ASCII／數值／音頻 ID 紀錄與基準逐位元組相同 |
| **Gate 3** | GTA 控制碼與 `µ` 微空格守恆 | 全數 148,205 條 CJK 句段之 `~...~`、`<...>` multiset 及 `µ` (`U+00B5`) 數量完整保留（含 `LPµ大大→LJT` 句末合理邊界） |
| **Gate 4** | 句末句號零殘留＋句中句號保留 | 0 條句段殘留句末句號（已清除 68,459 條）；同時保留 16,087 條句中句號（含 1,672 條含 `~n~` 句段） |
| **Gate 5** | 簡體字、粵語口語字及目標台繁詞零殘留 | 0 個簡體獨用字、0 個粵語口語字、0 個禁用目標台繁詞出現於非保護文本 |
| **Gate 6** | 字庫安全審計 (`data/ledger/glyph_audit.json`) | 0 個超出 `Tier A ∪ Big5-L1` 之生僻字；僅引入 2 個 Big5 一級常用字（`茨` 22 次、`掣` 29 次） |
| **Gate 7** | 受保護複合詞完整性 | 「著作／顯著／原著／名著／土著／執著」等未誤轉為「着」；「Jasmine」未誤轉為「莫莉」；「出租車 (rental car)」轉為「租車」；「魚雷控制器／警報控制器／號誌控制器／碼頭控制器／控制器實驗室」等非遊戲手掣詞彙維持「控制器」 |

## 編解碼與單元回歸測試

- **`tests/test_gxt2.py`**（全數通過，exit code 0）：
  - 16 bytes 空 GXT2 二進制建置與回讀驗證。
  - 官方 `chinese_rel`（63,383 條，3,422,821 bytes）、`chinesesimp_rel`（63,390 條）、`american_rel`（63,382 條）無損 round-trip。
  - `labels.txt` JOAAT 雜湊計算與 `american_rel/global.gxt2` 命中核對（35,182 / 53,246 條匹配）。
  - 全數 1,827 個上游 `.oxt` 檔（766,391 條紀錄）解析及 609 份繁中 `.oxt → .gxt2 → dict` 回讀 0 錯誤。
- **`tests/test_pipeline.py`**（全數通過，exit code 0）：
  - 受保護片段（`~...~`、`<img ...>`、URL、`µ`、`*Handle`）隔離保護測試。
  - 裸句號、引號內句號、`~s~`／`~n~` 尾隨標籤、內容佔位符（`~a~結束了。~a~`）、句中句號及省略號邊界測試。
  - `著→着` 保護詞與 `穿著名→穿着名` 測試。
  - 英文錨點與複合詞消歧測試（`Molly` vs `Jasmine`、`rental car` vs `taxi`、`LPµ大大` vs `LJT`、遊戲「手掣」vs「魚雷／警報／號誌／碼頭控制器」及「控制器實驗室」）。
  - `GTAV-zhHK-v0.1.0.oiv` ZIP CRC 校驗、`icon.png` 128×128 IHDR、`assembly.xml` v2.2 解析及全部 1,218 個 `<add>` 檔案映射檢查。
  - `--input-dir` 外部資料夾批處理模式回歸測試。
