# 更新日誌 (`CHANGELOG.md`)

## `0.10` — 2026-11-28（公開初版檢查點：純詞彙轉換版）

將 `v0.2.2`（回退越界改動後之純詞彙／正字／譯名／粗口轉換狀態）正式定版為公開初版檢查點 **`0.10`**，提供 **EXE 圖形安裝版**與 **BAT 腳本便攜版**：

- **人名微調**：將 Trevor 譯名由「杜利華／老杜」調整為「**崔利華／老崔**」，保留玩家熟悉的「崔」姓。
- **定位凍結**：保留官方台灣繁中（`zh-Hant-TW`）原本通順且港台通用的譯文結構（如 `Namaste`＝`平安喜樂`），不作全庫重譯，僅轉換人名地名、港式詞彙與正字、粗口字幕化、語氣詞清理與句末句號移除。
- **原創 512-byte 區塊差量補丁器（`tools/build_hkp_patch.py`、`GTAVHKP1`）**：將 Core 3 RPF（`update\update2.rpf`、`x64b.rpf`、`update\update.rpf`，原版合計約 `3.98 GB`）壓縮為約 `10.45 MB` 的純差量補丁，安裝時以唯讀模式驗證本機原版 SHA-256 並重建 `mods\` 副本，絕不改動原版 RPF 或夾帶受版權保護之原版資源。
- **雙版本安裝程式（`installer/Setup.cs`、`installer/InstallCore.ps1`、`build.ps1`）**：
  - **EXE 版**：`GTAV-Enhanced-zhHK-Setup-0.10.exe`（內嵌已校驗 ZIP 資源，提供資料夾自動偵測、安裝與一鍵還原按鈕）。
  - **BAT 版**：`GTAV-Enhanced-zhHK-0.10-portable.zip`（附 `Install.bat`／`Uninstall.bat`，雙擊即可安裝或還原 `mods\`、`args.txt` 與 `RageOpenV.ini`）。
- **沙盒與完整性驗證**：`Setup.exe --verify-payload` 通過；隔離沙盒實測完整安裝與還原，重建後之 Core 3 `mods\` RPF 與本機成品 SHA-256 逐位元 100% 吻合。

## `v0.2.2` — 2026-11-25（回退越界改動版）

試玩時發現全庫覆寫中有越界改動：例如官方 ZHTW 固定譯作「平安喜樂」的 Namaste，被部分條目依英文重譯為「那摩斯戴」「納瑪斯戴」「合十致敬」等。本版全面回退。

- 審核 `overrides_full_corpus.json`（`75,238` 條）：`71,182` 條逐批審核是否屬真正港式修正；越界（依英文重譯、風格潤飾、港台通用且通順的官方原譯被改寫、同一中文對應多個英文而被鎖定單一意思）者還原為確定性規則引擎結果。
- 還原 `58,545` 條，另移除 `46` 條與規則結果相同的多餘覆寫；因還原後仍殘留台式用語／粗口而回復的 `319` 條覆寫予以保留；現時共 `16,966` 條覆寫（v0.2.1 粗口改寫 `4,010` 條不動）。
- 全庫 Namaste／平安喜樂句子回復為「平安喜樂」（`Namastake` 雙關句保留港式改寫）；`快走！` 等多義短句已還原。
- 七項 Gate 全過；`mods\` Core 3 RPF 回讀 `1,215` 檔零錯誤；原版 RPF SHA-256 不變。

## `v0.2.1` — 2026-11-25（實機首輪複檢回饋：字型安全、港式用語與譯名深化版）

根據用戶首輪實機試玩（已成功載入繁中語言包）回饋，針對字型方塊、台式用語殘留及譯名未夠港式三項問題作出修正。

### 修正內容
- **字型方塊（Tofu）根因查證與字庫閘門升級**：
  - 新增 `CwRpfCli extract-fonts`（唯讀）自 `update.rpf` 及 `x64b.rpf` 取出 `font_lib_chinese_pc.gfx`，並以 `tools/parse_gfx_fonts.py` 解析 Scaleform 壓縮字型 `MHeiHK-Bold`，得出兩份字庫交集共 `13,485` 個碼位（`data/real_font_glyphs.json`）。
  - 比對全部 `706,980` 條輸出後，字型缺字只有「着」（`U+7740`，`6,463` 次，來自 `著→着` 轉換）；「裏」「掣」「幀」「茨」「占」等均有真實字形（「裏」字形資料 `211` bytes）。
  - 已停用 `著→着` 轉換並將全庫覆寫還原為「著」；`tools/verify.py` Gate 6 改以真實字型碼位表核對，凡新引入且不在字型內的字元一律不通過。
- **港式書面語深化**：`您→你` 全庫統一；`媽的／他媽的／去你的／去他的／去你媽／去他媽` 共 `4,012` 條唯一字串按語境改寫為港式字幕書面語（該死、見鬼、可惡、混帳、滾開等），並由程式校驗標籤、微空格、字庫及禁用字詞後併入 `overrides_full_corpus.json`（現共 `75,238` 條）。
- **人名地名港式化擴充**：新增 `富蘭克林→法蘭克林`、`傑克森→積遜`、`佛斯特→福斯特`、`艾佛瑞→艾弗里`、`哈黎思→哈里斯`、`辛西亞→仙蒂亞`、`布瑞吉爾→布里吉爾`、`崔克斯→特里克斯`、`朗恩→朗`、`查德→查特`、`瑞克→歷克`、`菲臘斯產業→菲臘斯實業`，以及 `俱樂部→會所`（高爾夫球會、遊艇會、脫衣舞夜店等特例）。
- **品質閘門**：七項 Gate 全數通過；Gate 5 新增 `您／着／他媽的／媽的／去你的／去他的／去你媽／去他媽` 及舊譯名檢測。

## `v0.2.0` — 2026-11-24（Enhanced 次世代版 Core 3 v2 全句校對與待實機複檢版）

面向 **Grand Theft Auto V Enhanced（Gen 9，`1.0.1158.16`，Steam BuildID `25971420`）** 的香港書面語（`zh-Hant-HK`）全庫校對與次世代封裝升級版。

> 現況區分：**Core 3（`138,901 / 138,901` 條／`3,181` 批）100% 完成 v2 零詞表逐句獨立審核（`ok=69,566`、`fix=69,294`）與 500 句盲測 `pro` 二審（`77.8%` clean pass，已套用 `110` 條 `pro` 精修）、離線 7 項自動化 QA（`1,547` 檔／`706,980` 條）及新版 `mods\` Core 3 RPF 回讀驗證（`1,215` 檔）已全部通過**；DLC 獨有 `68,733` 條 Phase 2 進行中；新版仍待手動重開單機故事模式作第二輪畫面複檢。

### 新增與升級內容
- **v2 Core 3 `138,901` 條零詞表逐句獨立審核與 `pro` 盲審（`config/overrides_full_corpus.json`）**：
  - 在 v1 全庫校對基礎上，對 Core 3（故事模式＋主介面）全部 **`138,901 / 138,901`** 條（`3,181` 批）執行零預設詞表、零豁免限制的逐句獨立 `OK`/`FIX` 覆檢（`ok=69,566`、`fix=69,294`、`repaired=724`、`fallback=41`），並合併為 `core3=70,758 + dlc_v1=3,113 = 73,871` 條覆寫（DLC 獨有 `68,733` 條 Phase 2 進行中）。
  - 接續執行 500 句盲測 `pro` 二審，獲得 **`77.8%`** 通過率（`ok=389, fix=111`），並通過技術校驗後額外套用 **`110`** 條 `pro` 語氣與詞彙精修（`1` 條因控制標籤不符而安全退回）。
- **上下文敏感語氣詞規範與港式詞彙／防衝突全面補強（`config/particle_rules.json`、`config/glossary_terms.json`）**：
  - 新增 `config/particle_rules.json`，於隔離說話標籤與微空格後系統性清理台式句尾／句首語氣詞（`耶/喔/咧/唷/囉/哩/欸/吼/齁/哎唷/唉唷/嘎/掰`，全庫命中 `7,151` 次），並嚴格保護 `耶！/噢耶/西門．耶塔利安/耶穌/咧嘴/囉唆/哈囉/嘍囉/幾哩路/~1~µ哩/怒吼` 等合法字詞。
  - 統一 `全屏幕→全螢幕`、`屏幕→螢幕`；加入 `怪咖→怪人`、`機機歪歪→囉囉唆唆`、`機歪天堂→暗面天堂`、`胡扯→胡說`、`鬼扯→廢話`、`電扶梯→扶手電梯`、`係屬→屬於`、`好象→好像` 等百餘項港式詞彙與防誤傷前後保護（如 `鐵軌` 排除 `地鐵軌道`、`電梯` 排除 `扶手電梯`、`我靠/我操/把到/水啦/還滿/有夠/白目/娘炮/哈拉/沒品/跟本` 語境守衛）。
- **Enhanced 語料全量適配與自動化規則管線升級（`tools/localize.py`、`tools/verify.py`）**：
  - 支援遞迴批次處理遊戲解包之 `.gxt2`／`.oxt` 目錄結構（`--input-dir` / `--en-dir` / `--output-dir` / `--ledger-out`），並自動對應 `chinese -> american` 英文對照目錄以支援英文錨點消歧規則。
  - `overrides_manual.json` 查表升級為多變體清單機制（同時支援檔名與 stem 對應），容許同一 `(file, hash)` 在不同檔案版本間並存多個基準原文變體（如 `global.gxt2` 的 `update2` 與 `x64b` 變體 `0x00F129C3`），並串接 `overrides_full_corpus.json` 雙重覆寫機制（`override_mismatches_count = 0`）。
  - `tools/verify.py` 支援基於目標遊戲基準語料的動態 Tier A 官方字庫聯集核對，並於 Gate 5 新增 `咁/乜` 及 `怪咖/機歪/胡扯/鬼扯/瞎扯/扯淡` 檢測與 `扶手電梯` 排除守衛。
- **Enhanced 專用詞彙與精修擴充**：
  - `config/glossary_terms.json` 新增 `影格率→幀率`、`影格數→幀數`、`影格→幀`、`視訊記憶體→顯示記憶體`、帶英文錨點之 `請造訪→請瀏覽`、`摩托騎士→電單車騎士` 及 `哭么→見鬼`（消除 `lowfiau.gxt2` 台式俚語殘留）。
  - `config/overrides_manual.json` 新增 6 條 Enhanced `global.gxt2` 條目：補充 `x64b` 版 `0x00F129C3` 支援網址變體，並重整 5 條次世代顯示／光追／縮放與 HDR 設定文案（`0x086F7743`、`0x272E3692`、`0xE9645CFE`、`0x34117672`、`0xAA29A58E`，全面統一使用 `全螢幕`／`螢幕`），保留全部 `µ` 微空格。
- **Gen 9 Enhanced 封裝、還原與發佈工具**：
  - 以 CodeWalker Core CLI 對本地 Enhanced Core 3 RPF（`update\update2.rpf`、`update\update.rpf`、`x64b.rpf`，涵蓋 `1,215` 個核心 `.gxt2`）採非遞迴 `Defragment` 封裝至獨立 `mods\` 資料夾，確保原版 `NG` 加密子檔及原版遊戲主檔隻字未改。
  - 新增 `tools/uninstall_enhanced_mods.ps1` 一鍵安全還原腳本（僅移除 `RageOpenV.asi`、`RageOpenV.ini`、`RageOpenV.log` 及 `mods\`），以及 `tools/build_enhanced_pack.py` 無侵權／零原版 `.rpf` 與零第三方執行檔的便攜壓縮包建置腳本。

### 驗證結果（v2 Core 3 審讀 ＋ 離線 QA ＋ `mods\` RPF 回讀）
- 全量 53 個 Enhanced 中文 `.gxt2` 容器、1,547 檔、706,980 條紀錄（CJK `376,867`、非 CJK 鎖定 `330,113`）：`changed=235,701`（內容改寫 `173,937`、僅標點調整 `61,764`、無需更動 `471,279`），`full_corpus_override=139,676`、`trailing_period_removed=79,532`、`orthography=13,764`、`terms=11,249`、`names=10,990`、`particles=2,952`、`manual_override=88`、`override_mismatches=0`，句中及換行前句號共保留 `39,450` 條（含 `3,571` 條換行前句號）。
- 全部 7 項自動化 QA 檢查（Gate 1–7）`[PASS]`（全數 0 錯誤）；Enhanced 原生官方字庫達 `4,191` 字（與 `v0.1.0` 基準聯集 `4,192` 字），`掣`、`茨`、`幀` 均屬原生官方字元，新增引入 Tier B Big5 一級字為 `0`、`unsafe` 字元為 `0`。
- `CwRpfCli verify-rpf` 回讀檢核新版 Core 3 `mods\` RPF 共 `1,215` 個 `.gxt2` 檔案，`scan_errors=0`、`mismatches=0`；原版 Core 3 RPF 封包前／後 SHA-256 100% 吻合。
- `tests/test_gxt2.py` 及 `tests/test_pipeline.py`（含 `全螢幕` 統一、語氣詞保護、衝突防呆及全庫 SHA-256 覆寫測試）全數通過。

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
