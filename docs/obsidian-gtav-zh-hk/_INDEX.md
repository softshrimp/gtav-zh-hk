---
date: 2026-11-22
tags:
  - moc
  - gtav
  - localization
  - zh-hk
  - game-mod
project: gtav-zh-hk
author: 柔軟的蝦
version: v0.1.0
status: offline-verified-awaiting-windows-qa
---

# GTA V 繁體中文（香港書面語）語言包 (`GTAV-zh-HK`) — MOC 與跨機交接

> 為《Grand Theft Auto V》單機故事模式製作繁體中文（香港書面語）語言包。已於 Mac 端完成可用初版 `v0.1.0` 與全部離線 QA 驗證；接手電腦（Windows）主要負責**實機安裝與遊戲內畫面驗收**，以及因應本機最新遊戲版本或 Enhanced (Gen 9) 檔案結構繼續推進 `v0.2.0`。

## 快速資料（2026-11-22 基準）

| 項目 | 內容 |
| --- | --- |
| 作者署名 | **柔軟的蝦** |
| 目前版本 | **`v0.1.0`**（離線 7 項 QA 與雙向測試全部通過；**尚未於 Windows 實機啟動《GTA V》驗收**） |
| Mac 本機專案路徑 | `/Users/sunnyyylai/Documents/Agy/gtav-zh-hk`（Git `main` commit `a20284d`，目前僅存本機、未推送至 remote） |
| 參考前作與規範 | `softshrimp/Modern-Warfare-HK`、`softshrimp/ac-black-flag-resynced-zh-hk`、`[[GLOSSARY]]` |
| 上游語料 `lollolong/gxt2` (MIT) | Commit `450292f5a01a94926a32a1a911ef02429a26678b`（新版 `global.gxt2`：繁中 63,383／簡中 63,390／美式英文 63,382 ＋ `labels.txt`） |
| 上游語料 `Katock-Cricket/GTAV-CNDub-Agent` (MIT) | Commit `f7cc258f273e2400c8e592d67400f4f989cc0fbc`（全套 609 個故事模式 `.oxt`；為 `global` 補回 82 條獨有舊鍵，合計 63,465 條） |
| 格式規範 `OpenIV-Team/OpenIV-PackageFormat` | Commit `6f9d25aab8b2144446881ba2b2ea5fc41f79a95e`（OpenIV Package Format 2.2 與嵌套 `RPF7` 規格） |

## 核心本地化硬規則

1. **翻譯基底**：以官方繁體中文 `chinese_rel` 為基底，逐條對照官方美式英文 `american_rel` 與簡體中文 `chinesesimp_rel` 消歧。
2. **純淨香港書面語**：嚴格統一香港標準繁體正字（`裏／甚麼／計劃／炮／污／身份／盡快`）與港式用詞（`解像度／軟件／硬件／網絡／屏幕／短訊／的士／電單車／客貨車／滅聲器／導彈／激光／疑犯／油站`），設 22 個 `著` 保護複合詞（`著名／著作／顯著／原著／名著／土著／執著／著色` 等）及 `穿著名 → 穿着名`。**嚴禁任何粵語口語字**（`係、唔、嘅、咗、咁、啲、喺、嘢、佢、哋、冇、畀、嚟、睇、諗、搵`）。
3. **人名、綽號、地方名與組織香港粵語譯音**：
   - 人物／綽號：`Michael`→米高、`De Santa`→迪聖達、`Trevor`→杜利華、`老崔`→老杜、`Lester`→李斯特、`Brad / 小布`→畢特／阿畢、`Amanda`→阿曼達、`Jimmy`→占美、`Tracey`→翠絲、`LJT`（官方錯寫 `LPµ大大`）→`LJT`、`Jasmine`（依 EN 保留 `茉莉`）vs `Molly`（`莫莉`）。
   - 地方／組織：`Vinewood`→維恩活、`Blaine County`→布連郡、`Vespucci`→韋斯普奇、`Paleto Bay`→帕萊托灣、`Grove St`→格羅夫街、`Rockford Hills`→洛福德山、`Cayo Perico`→佩里科島、`Liberty City`→自由城、`Ballas`→巴拉斯幫、`Merryweather`→梅里韋瑟。
4. **句段最尾句號規則**：刪除整個句段最尾的 `。`（包括位於結尾引號 `」』）］)"”’` 及尾隨格式標籤 `~s~`、`~n~`、`<br/>` 之前）。**保留**所有句段中間及換行前的 `。`（含 `~n~` 後接下一句的情況），並保留問號、感嘆號、省略號及末尾內容佔位符（如 `~a~結束了。~a~`）。
5. **技術結構保護**：非 CJK 紀錄（115,860 條純 ASCII／數值／音頻 ID）逐位元組鎖定不變；隔離保護所有 GTA 控制碼（`~...~`、`<...>`）、URL、路徑、`*Handle` 及 Scaleform CJK 微空格 `µ`（`U+00B5`）。
6. **安全紅線**：**僅限單機故事模式（Story Mode，`mods` 資料夾）**；啟動 GTA Online 前必須移除或停用所有 `.rpf`／`mods`／ASI 模組（避免觸發 BattlEye 反作弊）。**Legacy (Gen 8)** 與 **Enhanced (Gen 9)** 的 `.rpf` 封裝結構互不相容，不可跨代直接套用。

## `v0.1.0` 已完成結構與驗證數據

- **專案檔案**：
  - 核心規則：`config/glossary_names.json`（155 條）、`config/glossary_terms.json`（19 條正字＋22 個 `著` 保護詞＋103 條詞彙）、`config/punctuation_rules.json`、`config/overrides_manual.json`（47 條英中語義與錯字精修）。
  - 工具腳本：`tools/fetch_corpus.py`、`tools/gxt2.py`、`tools/audit_corpus.py`、`tools/localize.py`（支援預設 609 檔語料及 `--input-dir`/`--en-dir`/`--output-dir` 外部更新模式）、`tools/verify.py`（7 項 QA）、`tools/build_pack.py`、`tools/extract_from_game.ps1`（Windows PowerShell 輔助腳本）。
  - 測試與文件：`tests/test_gxt2.py`、`tests/test_pipeline.py`、`README.md`、`COMPATIBILITY.md`、`VALIDATION.md`、`RIGHTS.md`、`CHANGELOG.md`。
- **全庫處理統計**：共 **609 檔、264,065 條紀錄**（CJK **148,205**、非 CJK 鎖定 **115,860**）；實際修訂 **79,028** 條（內容修訂 **25,103**、僅去句末句號 **53,925**），完全保留原樣 **185,037** 條。
  - 規則累積命中：去句末句號 **68,459** 次（並保留 **16,087** 條句中句號，含 **1,672** 條 `~n~` 換行句段）、香港正字 **12,751** 次、譯名 **9,740** 次、港式詞彙 **6,974** 次、人工精修 **47** 條。
- **離線產物（位於 Mac `dist/`，未計入 Git）**：
  - `GTAV-zhHK-v0.1.0.oiv`（5,169,793 bytes，OpenIV Package Format 2.2，映射 `update\update2.rpf\x64\data\lang\chinese_rel.rpf` 與 `x64b.rpf\x64\data\lang\chinese_rel.rpf` 共 1,218 個 `<add>`）。
  - `GTAV-zhHK-v0.1.0-portable.zip`（10,502,392 bytes，含 609 個 `.gxt2`、609 個 `.oxt` 及說明文件）。
  - `SHA256SUMS.txt`（611 條 SHA-256）。
- **自動化 QA 與字庫結果**：
  - `tools/verify.py` Gate 1–7 全部 `[PASS]`；`tests/test_gxt2.py` 與 `tests/test_pipeline.py` 全部通過。
  - 字庫安全審計（`data/ledger/glyph_audit.json`）：官方原生 `Tier A` 共有 **3,902 字**，本版僅引入 **2 個** Big5 一級常用字——**`茨`**（`U+8328`，22 次，用於舒爾茨／科茨中心）與 **`掣`**（`U+63A3`，29 次，用於手掣），0 個生僻字。

## 已踩過的關鍵坑與處理方案（交接避坑清單）

1. **`git sparse-checkout` 混合檔案與目錄**：新版 Git 預設 `--cone` 會拒絕 `labels.txt`、`LICENSE` 等單檔路徑，須改用 `--no-cone` 並以 `/path/` 錨定。
2. **空白與含空格鍵名 `.oxt`**：`afterm.oxt`、`tmsg.oxt` 等 0 條目檔案僅得 `Version 2 30` 而沒有 `{}`；部分鍵名含空格（如 `BR BLACK_STEEL`），`read_oxt` 不可只用 `[^\s=]+`。
3. **`.gxt2` Hash 順序**：`lollolong/gxt2` 支援同字串共享 offset，但二進制匯出時 hash 必須嚴格按無符號 32-bit `uint32` 升冪排列。
4. **「出租車」≠「的士」**：官方繁中 22 處「出租車」中有 21 處英文是 `rental car`／`hire car`（1 處 `car service`），須以 `en_anchor` 分流為「租車」／「專車服務」，僅「計程車」轉「的士」。
5. **`LPµ大大` 還原為 `LJT`**：`µ`（`U+00B5`）緊貼 CJK 與英文字之間；替換時若後方仍接 CJK 字元須保留後置 `µ`，否則句末直接結束（`我µLJTµ啦`／`好朋友µLJT`）。
6. **`~a~` 並非尾隨格式標籤**：`~a~結束了。~a~。` 第一個 `。` 屬於句段中間句末而非整段結尾，只有 `~s~`、`~n~`、`~HUD_COLOUR_*~`、`<br/>` 等純格式／顏色標籤才列入 `trailing_tag_pattern`。
7. **字庫「厘米」改用「釐米」**：`厘`（`U+5398`）屬 Big5-L2，而 `釐` 本身已存在於官方 `Tier A` 原檔內，改用 `釐米` 即可零風險通過字庫檢查。
8. **`控制器 → 手掣` 誤傷遊戲世界物件**：GTA 內含 `魚雷控制器`（Torpedo ECU）、`警報控制器`（alarm console）、`號誌控制器`（signal box）、`右/左碼頭控制器`（Docks Control）、`控制器實驗室`（Keypad Biolab）。已在 `glossary_terms.json` 加設英文錨點 `\b(gamepad|controllers?|vibrat\w*)\b` 及前後複合詞保護（保留該 17 條為「控制器」，僅 26 條／29 處遊戲手掣轉「手掣」），並由 `verify.py` Gate 5／7 雙向監控。

## 另一部電腦（Windows）接手步驟

### 情境 A：先從 Mac 把專案傳過去（推薦）
1. 在 Mac 將 `/Users/sunnyyylai/Documents/Agy/gtav-zh-hk` 推送至 GitHub（建議連 `dist/GTAV-zhHK-v0.1.0.oiv` 與 `GTAV-zhHK-v0.1.0-portable.zip` 另存或放 Release），或直接整個資料夾傳到 Windows。
2. 檢查 Windows 電腦安裝的《GTA V》版本：
   - **Legacy (Gen 8)**：先確認遊戲語言封裝是否有比 2024 年更新的鍵值；如完全對口，可直接以 OpenIV（Edit Mode + `mods` 資料夾）安裝 `.oiv`；如有新 DLC 字串，先以 CodeWalker / OpenIV 提取本機最新 `chinese_rel.rpf` 與 `american_rel.rpf` 內的 `.gxt2`，再跑 `tools/extract_from_game.ps1`。
   - **Enhanced (Gen 9)**：切勿安裝 Legacy `.oiv` 或跨代覆蓋 `.rpf`；務必先用支援 Enhanced 的 CodeWalker / OpenRPF 從本機遊戲提取最新 `.gxt2`，透過 `tools/extract_from_game.ps1` 產出香港書面語 `.gxt2` 後再 Raw Import 回 `mods`。
3. 啟動**單機故事模式**（**切勿進 GTA Online**）進行實機驗收：
   - 重點檢查設定選單中的 **`掣`**（「手掣」）與任務「科茨中心」中的 **`茨`**，確認原生字型無缺字方塊。
   - 核對序幕、地圖地標（維恩活／布連郡）、載具商店（的士／電單車）、短訊電郵，收集實機截圖與 UI 長度截斷反饋，作為 `v0.2.0` 微調依據。

### 情境 B：若直接從零於另一部電腦開工／重製
直接依本筆記的「上游語料＋核心規則＋避坑清單」，從本機 GTA V 提取最新 `chinese_rel.rpf` + `american_rel.rpf` 並對齊上述規則即可開工。

## 給另一部電腦的第一段提示詞

```text
我們要繼續推進「GTA V 繁體中文（香港書面語）語言包 (`zh-Hant-HK`)」，作者署名「柔軟的蝦」。之前已經在另一部 Mac 完成可用初版 `v0.1.0`（離線 609 檔 / 264,065 條紀錄、7 項 QA 檢查、雙向 GXT2/OXT 測試全部通過，並已寫入 Obsidian 筆記 `GTAV-zh-HK/_INDEX.md`）。

在開始任何修改或安裝前，請先做以下三件事並向我匯報：
1. 確認本機目前是否有現成的 `gtav-zh-hk` 專案資料夾／Git repo，或是需要先從 Mac／GitHub 複製過來；同時檢視目前 Windows 上已安裝的 GTA V 版本（Legacy Gen 8 還是 Enhanced Gen 9、遊戲路徑、是否有 OpenIV / CodeWalker / OpenRPF / `mods` 資料夾）。
2. 先讀取 Obsidian 內的 `GTAV-zh-HK/_INDEX.md`（如同時對照專案內的 `README.md`、`COMPATIBILITY.md`、`VALIDATION.md`），確認以下硬規範：
   - 嚴格採用繁體中文香港書面語，禁用廣東話口語字（係、唔、嘅、咗、咁、啲、喺、嘢、佢、哋、冇、畀、嚟、睇、諗、搵）。
   - 所有人名、綽號、地方名、街名與組織轉為香港粵語譯音（如 Michael→米高、Trevor→杜利華、Vinewood→維恩活、Blaine County→布連郡、LJT 保留而不作 LP大大）。
   - 刪除每個句段最尾的 `。`（含引號與 `~s~`/`~n~` 等尾隨格式標籤前），保留句段中間及換行前的 `。`，並保持非 CJK 紀錄、GTA 控制碼與微空格 `µ` 守恆。
   - 僅限單機故事模式 `mods` 資料夾測試，絕對不可在模組啟用時進入 GTA Online（BattlEye）。
3. 針對本機 GTA V 版本列出最安全的安裝與測試路線：若本機遊戲 `.rpf` 比 `v0.1.0` 基準有更新鍵值，優先從本機提取 `chinese_rel.rpf` 與 `american_rel.rpf` 透過 `tools/extract_from_game.ps1`／`tools/localize.py` 無損套用規則重編；完成後在單機故事模式實機重點驗收 Big5 一級字「掣」（手掣）與「茨」（舒爾茨／科茨中心）字型顯示、設定選單、序幕與地圖地名，並準備 `v0.2.0` 的校對與修正清單。
```
