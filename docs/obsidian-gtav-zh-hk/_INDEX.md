---
date: 2026-11-22
updated: 2026-12-01
tags:
  - moc
  - gtav
  - localization
  - zh-hk
  - game-mod
  - enhanced
project: gtav-zh-hk
author: 柔軟的蝦
version: 1.0
status: v1.0-local-deployed-and-packaged-pending-release
---

# GTA V 繁體中文（香港書面語）語言包 (`GTAV-zh-HK`) — MOC 與跨機進度總覽

> 為《Grand Theft Auto V》單機故事模式製作繁體中文（香港書面語）語言包。Mac 端已完成初版 `v0.1.0`（Legacy Gen 8）；Windows 端已完成 `v0.10`（公開純詞彙初版）、`v0.20`（公開詞彙級本地化表述檢查點）及 **`v1.0`（全面重譯正式版，已完成全庫整合、本機 `mods\` 部署與 EXE／BAT 封裝，待實機複檢與授權發布）**。

## 最新進度（2026-12-01）— `v1.0` 全面重譯完成、本機已部署及 EXE（含 ICO＋TOS）／BAT 封裝就緒（未推 GitHub）

- **定位**：全面繁中香港化重譯正式版（Core 3 故事對白＋Core 3 UI／系統＋全數 DLC 獨有文本），將句構全面轉為香港版、文化梗與粗口地道港式化（如 `爛貨→臭四`、`收聲`、`出術`、`痴線`、`仆街`、`頂`，嚴禁「屌」及 `撚／柒／鳩`），同時嚴格鎖定專名／詞彙零漂移與 `MHeiHK-Bold` `0` 缺字。
- **三階段覆蓋與全庫整合（`config/overrides_v100.json`、`tools/localize.py`）**：
  - **Phase 1（Core 3 故事對白）**：`1,695 / 1,695` 批（`61,310` 對：`59,274` 重譯＋`2,036` 保留）。
  - **Phase 2（Core 3 UI／系統）**：`1,615 / 1,615` 批（`494` 張 UI 表、`86,301` 對：`52,548` 重譯＋`33,753` 保留）。
  - **Phase 3（DLC 獨有文本）**：`1,394 / 1,394` 批（`332` 檔、`75,087` 對：`60,223` 重譯＋`14,864` 保留）。
  - 合併共 **`171,107` 條覆寫**＋`19` 處手動覆寫，覆蓋全遊戲 **`277,199` 處實際位置**；`tools/localize.py` 重建 `1,547` 檔（`706,980` 條，異動 `300,427` 條）與隔離預覽 `100%` 逐位元組吻合（`diffs=0`），`test_gxt2.py`＋`test_pipeline.py` 與 `tools/verify.py` **7-Gate QA 全數 PASS**（`0` 缺字）。
- **安裝程式 `1.0` 升級（ICO＋TOS）與發布產物（未推 GitHub）**：
  - 新增原創多解像度圖示 [app.ico](D:/GameLocalization/gtav-zh-hk/installer/app.ico)（`256/128/64/48/32/16`）並內嵌至 EXE 視窗與檔案圖示；`installer/Setup.cs` 新增強制閱讀並勾選同意之**使用條款及免責聲明（TOS）**閘門（未勾選前停用「安裝 1.0」按鈕）。
  - `GTAV-Enhanced-zhHK-Setup-1.0.exe`（`10,078,208` bytes，SHA-256 `e21f34af5ff8d20de34f581f7e6dac045c8bb73622559bfde09b48da57783740`）
  - `GTAV-Enhanced-zhHK-1.0-portable.zip`（`9,999,490` bytes，SHA-256 `974693e5c679ed9781fdb87339d0d129f33dbb3c8076e28823e92d4e7c90d28`）
  - 經 `--verify-payload`、`FileVersionInfo` (`1.0.0.0`)、Win32 圖示提取及 `zipfile.testzip()` 驗證通過。
- **本機 `mods\` 部署與驗證**：已透過 `1.0` 官方 `InstallCore.ps1` 部署至本機 `mods\`（`mods\.gtav_zhhk_installed.json` = `1.0`），`CwRpfCli verify-rpf` `1,215` 檔 `scan_errors=0, mismatches=0`，原版 Core 3 RPF SHA-256 不變。**尚未 `git commit`／`push`、未發布 GitHub Release、未啟動遊戲實機複檢**。

## 歷史檢查點（2026-11-30）— 公開檢查點 `0.20`（詞彙級全面本地化表述，EXE + BAT + 本機已部署）

- **定位**：在 `0.10` 純詞彙轉換初版基礎上，完成**詞彙級全面香港本地化表述**與**全庫英中錯譯修正**（`5,315` 項實質錯譯修正＋編輯 `y.sunnylai` 251 項與 AI 24,994 項港式對白／用語追蹤修訂無損匯入）。
- **GitHub 公開倉庫**：`https://github.com/softshrimp/gtav-zh-hk`（**PUBLIC**，`main` 分支，tag `v0.20`）。
- **GitHub Release**：`https://github.com/softshrimp/gtav-zh-hk/releases/tag/v0.20`（Pre-release）：
  - `GTAV-Enhanced-zhHK-Setup-0.20.exe`（`10,496,512` bytes，SHA-256 `c312ee65ecedf2ca5c2bc9406e99c99c22f182057178975f6ace2a044f41d47f`）
  - `GTAV-Enhanced-zhHK-0.20-portable.zip`（`10,479,161` bytes，SHA-256 `0e875f77a327c472d1f2e43dee764c58377ca3f768641ec62eb7b9d4e7c90d28`）
  - `SHA256SUMS.txt` & `verification.json`
- **驗證與本機部署**：
  - `1,547` 檔／`706,980` 條（異動 `214,058` 條；`register_override=40,152`、`semantic_override=7,717`）**Gate 1–7 全數 PASS**（`MHeiHK-Bold` 0 缺字，`枱燈` 自動維持 `檯燈`）。
  - 本機 `GTA V Enhanced` 已透過 `0.20` 官方 `InstallCore.ps1` 部署至 `mods\`（`mods\.gtav_zhhk_installed.json` = `0.20`），`CwRpfCli verify-rpf` `1,215` 檔 `scan_errors=0, mismatches=0`，原版 RPF SHA-256 不變，待自行啟動單機故事模式實機複檢。

## 下一階段（`v1.0` 全面重譯啟動 — ChatGPT Codex 對線）

- **版本定位**：從 `0.20` 的「詞彙級全面本地化表述」升級至 **`1.0` 全面重譯以尋求全面繁中香港化**，包括把句構全面轉成香港版、文化梗與粗口全面轉為港式（例如 `爛貨→臭四`、`收聲`、`出術`、`痴線佬`、`仆街`、`頂`，**避用「屌」及露骨性器官粗口字**），同時嚴格鎖定專名與詞彙表不漂移。
- **分工模式**：由 **ChatGPT（Codex）** 執行全面重譯，**Antigravity** 提供詞表、字庫紅線與對線規格（[[v1.0-full-retranslation-brief]]／`docs/v1.0-chatgpt-brief.md`）並負責 QA 與封裝；`2026-11-30` 已完成首輪 20 句對線校準（`20/20` PASS）及 **Phase 1（Core 3 故事對白 `1,695/1,695` 批、`59,274` 條重譯）**；`2026-12-01` 已完成 **Phase 2（Core 3 UI／系統 `1,615/1,615` 批、`86,301` 對：`52,548` 條重譯＋`33,753` 條保留）**，**Core 3 全部 `1,215` 檔（`147,611` 對）已 100% 完成**，合併 [overrides_v100.json](D:/GameLocalization/gtav-zh-hk/config/overrides_v100.json) 共 `111,822` 條覆寫，隔離預覽 `1,215` 檔（`509,412` 條）7-Gate QA 及獨立全庫審核全數 PASS（`MHeiHK-Bold` 缺字 `0`、禁字／詞表漂移 `0`）；現已透過 CUA 授權 ChatGPT 開跑 **Phase 3（DLC 獨有 `332` 檔）**，待全庫完成再統一整合封裝 `v1.0`。
- **字庫核實（`MHeiHK-Bold` 13,485 碼位）**：`頂`、`仆街`、`臭四`、`賤格`、`死八婆`、`廢柴`、`傻仔`、`白癡`、`痴線` 皆在字庫內且核准可用（`屌／撚／柒／鳩` 雖在字庫但按尺度避用）；`噏`、`冚`、`嘅`、`咗`、`啲`、`嘢`、`啱`、`嚟`、`枱`、`着` 缺字嚴禁使用。

## 最新進度（2026-11-28 後段）— 官方錯譯全量雙階段審核完成（待發布檢視）

- **審核範圍**：全庫 `219,374` 條唯一 `(原文, 英文)` 配對（Core 3 `147,611` 條／`821` 批 ＋ DLC `71,763` 條／`399` 批）。
- **雙階段把關**：Stage 1（`flash` 初篩 `5,477` 條）→ Stage 2（`pro` 反方辯護逐條核證＋程式閘門過濾），最終確立 **`5,315` 條出師有名的實質錯譯修正**（Core 3 `3,722` ＋ DLC `1,593`），實際命中全庫 **`8,887` 條紀錄**。
- **錯譯分類**：詞義誤譯 `3,181`、漏譯／無中生有 `948`、慣用語死譯 `434`、正反立場顛倒 `304`、主受詞錯置 `233`、介面／機制誤導 `215`。
- **輸出與複合鍵機制**：[localize.py](tools/localize.py) 已支援 `sha256(orig_tw + "\0" + en)` 複合鍵（[overrides_semantic.json](config/overrides_semantic.json)），徹底杜絕多義短句撞車；完整證據清冊存於 [semantic-corrections.json](docs/semantic-corrections.json)。
- **驗證與本機 `mods\`**：單元測試通過；`1,547` 檔／`706,980` 條 Gate 1–7 全數 **PASS**（0 缺字）；`CwRpfCli verify-rpf` `1,215` 檔零錯誤；原版 RPF SHA-256 不變。**未 `git push`、未覆蓋 `v0.10`、未啟動遊戲**，待實機抽查與確認下一版號後發布。

## 最新進度（2026-11-28）— 公開初版檢查點 `0.10`（EXE + BAT 安裝版）

- **定位**：將 `v0.2.2`（純詞彙／正字／譯名／粗口轉換、保留官方通用譯文如 `Namaste`＝`平安喜樂`）凍結為公開初版檢查點 **`0.10`**。
- **GitHub 公開倉庫**：`https://github.com/softshrimp/gtav-zh-hk`（已轉為 **PUBLIC**，`main` commit `c27c0e1→已更新為崔利華／老崔`，tag `v0.10`）。
- **GitHub Release**：`https://github.com/softshrimp/gtav-zh-hk/releases/tag/v0.10`（Pre-release）：
  - `GTAV-Enhanced-zhHK-Setup-0.10.exe`（`10,500,096` bytes，SHA-256 `320f4277911d20c41f84c34f7dd449b385528ee33d97084478308b3210b52e5e`）
  - `GTAV-Enhanced-zhHK-0.10-portable.zip`（`10,482,408` bytes，SHA-256 `c57efb8c7ab58e2c26635921ae4bf99017275bf62ce9094ec882c12417041b26`，內附 `Install.bat`／`Uninstall.bat`）
  - `SHA256SUMS.txt` & `verification.json`
- **技術驗證**：512-byte 區塊差量格式 `GTAVHKP1`（`10.45 MB`）；`Setup.exe --verify-payload` 通過；沙盒實測 `InstallCore.ps1` 安裝／卸載，重建 Core 3 `mods\` RPF SHA-256 逐位元 100% 吻合，原版 RPF SHA-256 不變。

## 最新進度（2026-11-25 後段）— v0.2.2 回退越界改動

- **問題**：全庫覆寫曾依英文重譯官方固定譯法（如 Namaste「平安喜樂」被改作「那摩斯戴」等）。
- **處理**：審核 `71,182` 條覆寫，還原 `58,545` 條越界改動（另 `319` 條因還原後仍有台式用語而保留）；現剩 `16,966` 條覆寫。Namaste 全庫回復「平安喜樂」。
- **驗證**：七項 Gate 全過；`mods\\` Core 3 回讀 `1,215` 檔零錯誤；原版 RPF SHA-256 不變。便攜包 `dist/GTAV-Enhanced-zhHK-v0.2.2-portable.zip`（`15,101,616` bytes，SHA-256 `ed573f238c29bd5bcb714e99ed84cb16a311516a30db9cbcb9223b998fda9d6d`）。
- **待辦**：用戶實機複檢；未 `git commit`／`push`。

## 最新進度（2026-11-25）— v0.2.1 實機首輪回饋修正

- **已保存／Ready**：`v0.2.1` 已重新封裝 `mods\\` Core 3 RPF（`verify-rpf`：`1,215` 檔、`scan_errors=0`、`mismatches=0`，原版 RPF SHA-256 不變）及 `dist/GTAV-Enhanced-zhHK-v0.2.1-portable.zip`（`21,360,761` bytes，SHA-256 `41321ea3bbe512e64fc97dc9c86c5d695e6afdd100ad76168e2d5093cad4322e`）。
- **自動化 QA**：七項 Gate 全過（`1,547` 檔／`706,980` 條）。
- **字型方塊查證**：自 `font_lib_chinese_pc.gfx` 解析真實字型 `MHeiHK-Bold`（交集 `13,485` 碼位）。輸出唯一缺字為「着」（`6,463` 次），已停用 `著→着` 並還原為「著」；「裏」字形存在，故保留；Gate 6 改以真實字型表核對。
- **港式書面語**：`您→你`；`媽的／他媽的／去你的／去他的／去你媽／去他媽` 共 `4,012` 條改寫為港式字幕書面語。
- **譯名**：新增 `法蘭克林`、`積遜`、`福斯特`、`艾弗里`、`哈里斯`、`仙蒂亞`、`布里吉爾`、`特里克斯`、`朗`、`查特`、`歷克`、`會所` 等。
- **待辦**：用戶重開遊戲複檢（特別留意「裏」是否仍顯示方塊；如有，請指出介面位置）；DLC 獨有逐句審核（餘下批次）暫停；未 `git commit`／`push`。

## 快速資料（2026-11-24 基準）

| 項目 | 內容 |
| --- | --- |
| 作者署名 | **柔軟的蝦** |
| 目前版本 | **`v0.2.0`**（**v2 Core 3 已完成 `3,181 / 3,181` 批（`138,901 / 138,901 = 100.0%`）**、500 句盲測 `pro` 二審 `77.8%` 通過並套用 `110` 條精修、7-Gate QA 全過及重封 `mods\` Core 3 RPF `1,215` 檔；**Phase 2 DLC 獨有 `68,733` 條／`1,542` 批進行中**，暫未 `git commit` / `push`） |
| GitHub 私人儲存庫 | `https://github.com/softshrimp/gtav-zh-hk`（`main` 分支） |
| Windows 本機專案路徑 | `D:\GameLocalization\gtav-zh-hk`（工作區目前保留本機未提交改動，待實機驗收後整理提交） |
| Windows 目標遊戲 | **Steam `Grand Theft Auto V Enhanced` (`1.0.1158.16`, BuildID `25971420`)**<br>路徑：`C:\Program Files (x86)\Steam\steamapps\common\Grand Theft Auto V Enhanced` |
| Mac 來源專案路徑（`v0.1.0`） | `/Users/sunnyyylai/Documents/Agy/gtav-zh-hk`（Git `main` commit `a20284d`） |
| 參考前作與規範 | `softshrimp/Modern-Warfare-HK`、`softshrimp/ac-black-flag-resynced-zh-hk`、`[[GLOSSARY]]` |
| 上游語料 `lollolong/gxt2` (MIT) | Commit `450292f5a01a94926a32a1a911ef02429a26678b`（新版 `global.gxt2`：繁中 63,383／簡中 63,390／美式英文 63,382 ＋ `labels.txt`） |
| 上游語料 `Katock-Cricket/GTAV-CNDub-Agent` (MIT) | Commit `f7cc258f273e2400c8e592d67400f4f989cc0fbc`（全套 609 個故事模式 `.oxt`；為 `global` 補回 82 條獨有舊鍵，合計 63,465 條） |
| 格式規範 `OpenIV-Team/OpenIV-PackageFormat` | Commit `6f9d25aab8b2144446881ba2b2ea5fc41f79a95e`（OpenIV Package Format 2.2 與嵌套 `RPF7` 規格） |

## 核心本地化硬規則

1. **翻譯基底**：以官方繁體中文 `chinese_rel` 為基底，逐條對照官方美式英文 `american_rel` 與簡體中文 `chinesesimp_rel` 消歧。
2. **純淨香港書面語**：嚴格統一香港標準繁體正字（`裏／甚麼／計劃／炮／污／身份／盡快`）與港式用詞（`解像度／軟件／硬件／網絡／螢幕／全螢幕／短訊／的士／電單車／客貨車／扶手電梯／滅聲器／導彈／激光／疑犯／油站／顯示記憶體／幀／幀率`），設 22 個 `著` 保護複合詞（`著名／著作／顯著／原著／名著／土著／執著／著色` 等）及 `穿著名 → 穿着名`。**嚴禁任何粵語口語字**（`係、唔、嘅、咗、咁、啲、喺、嘢、佢、哋、冇、畀、嚟、睇、諗、搵`）。
3. **人名、綽號、地方名與組織香港粵語譯音**：
   - 人物／綽號：`Michael`→米高、`De Santa`→迪聖達、`Trevor`→杜利華、`老崔`→老杜、`Lester`→李斯特、`Brad / 小布`→畢特／阿畢、`Amanda`→阿曼達、`Jimmy`→占美、`Tracey`→翠絲、`LJT`（官方錯寫 `LPµ大大`）→`LJT`、`Jasmine`（依 EN 保留 `茉莉`）vs `Molly`（`莫莉`）。
   - 地方／組織：`Vinewood`→維恩活、`Blaine County`→布連郡、`Vespucci`→韋斯普奇、`Paleto Bay`→帕萊托灣、`Grove St`→格羅夫街、`Rockford Hills`→洛福德山、`Cayo Perico`→佩里科島、`Liberty City`→自由城、`Ballas`→巴拉斯幫、`Merryweather`→梅里韋瑟。
4. **句段最尾句號規則**：刪除整個句段最尾的 `。`（包括位於結尾引號 `」』）］)"”’` 及尾隨格式標籤 `~s~`、`~n~`、`<br/>` 之前）。**保留**所有句段中間及換行前的 `。`（含 `~n~` 後接下一句的情況），並保留問號、感嘆號、省略號及末尾內容佔位符（如 `~a~結束了。~a~`）。
5. **技術結構保護**：非 CJK 紀錄逐位元組鎖定不變；隔離保護所有 GTA 控制碼（`~...~`、`<...>`）、URL、路徑、`*Handle` 及 Scaleform CJK 微空格 `µ`（`U+00B5`）。
6. **安全紅線**：**僅限單機故事模式（Story Mode，`mods\` 資料夾）**；啟動前確認 `args.txt` 含有 `-nobattleye -noBE`；啟動 GTA Online 前必須移除或停用所有 `.rpf`／`mods\`／ASI 模組（避免觸發 BattlEye 反作弊）。**Legacy (Gen 8)** 與 **Enhanced (Gen 9)** 的 `.rpf` 封裝結構互不相容，不可跨代直接套用；發布包與 Git 儲存庫嚴禁夾帶任何原版 `.rpf`、提取 `.gxt2` 或第三方 `.asi`/`.dll`。

## `v0.2.0`（GTA V Enhanced Gen 9 `1.0.1158.16`）已完成進度與實測證據

### 1. 本機 Enhanced 語料掃描與無損提取
- 以自建 `CodeWalker.Core` CLI 工具（`CwRpfCli`，啟用 `IsGen9 = true` 並自本機 `GTA5_Enhanced.exe` 記憶體擴展金鑰）掃描全遊戲 `125` 個頂層 `.rpf`（排除 `mods\` 與 `x64\audio\sfx\`），**`ScanErrorCount = 0`**（[data/ledger/enhanced_1158_16_inventory.json](D:/GameLocalization/gtav-zh-hk/data/ledger/enhanced_1158_16_inventory.json)）。
- 提取全遊戲 **`53` 個 `chinese` 容器、共 `1,547` 個 `.gxt2` 檔案（`706,980` 條紀錄）**，同時完整提取對應 **`53` 個 `american` 英文容器（`1,548` 檔）**供英文錨點規則對照，無任何遺漏鍵值。

### 2. 工具鏈、`v0.2.0` 規則升級與全庫 `207,638` 條逐條精修
- **`tools/localize.py`**：新增 `--input-dir` / `--en-dir` / `--output-dir` / `--ledger-out` 遞迴批次 `.gxt2`/`.oxt` 模式與 `chinese → american` 自動對照映射；將 `overrides_manual.json` 升級為多變體清單（`dict[tuple[str, int], list]`），並串接 `particle_rules.json` 及全庫 SHA-256 精修表 `overrides_full_corpus.json`。
- **`tools/verify.py`**：新增遞迴目錄核對模式與動態官方字庫 Tier A 聯集稽核（納入本機 Enhanced 原生字元），於 Gate 5 納入 `咁/乜` 與 `怪咖/機歪/胡扯/鬼扯/瞎扯/扯淡` 檢測及 `扶手電梯` 排除守衛。
- **`config/particle_rules.json`（新增）**：於隔離說話標籤與微空格後系統性清理台式語氣助詞與感嘆詞（`耶/喔/咧/唷/囉/哩/欸/吼/齁/哎唷/唉唷/嘎/掰`），同時嚴格保護 `耶！/噢耶/西門．耶塔利安/耶穌/梅耶思/咧嘴/囉唆/哈囉/嘍囉/幾哩路/~1~µ哩/怒吼` 等合法字詞。
- **`config/glossary_terms.json`（Enhanced 擴充＋全庫清理）**：新增 `影格率→幀率`、`影格數→幀數`、`影格→幀`、`視訊記憶體→顯示記憶體`、`請造訪→請瀏覽`、`摩托騎士→電單車騎士`、`哭么→見鬼`；全面統一 `全屏幕→全螢幕`／`屏幕→螢幕`；補強百餘項台式俚語／用詞清理（`怪咖→怪人`、`機機歪歪→囉囉唆唆`、`機歪天堂→暗面天堂`、`胡扯→胡說`、`鬼扯→廢話`、`電扶梯→扶手電梯`、`係屬→屬於`、`好象→好像`）與語境防誤傷守衛（`鐵軌` 排除 `地鐵軌道`、`電梯` 排除 `扶手電梯`、`我靠/我操/把到/水啦/還滿/有夠/白目/娘炮/哈拉/沒品/跟本`）。
- **`config/overrides_manual.json`（+6 條）**：補齊 `x64b` 變體 `global.gxt2` `0x00F129C3`（無顏色標籤版本），並重整 5 條 Gen 9 次世代顯示／光追／縮放與 HDR 設定文案（`0x086F7743`、`0x272E3692`、`0xE9645CFE`、`0x34117672`、`0xAA29A58E`，統一 `全螢幕`／`螢幕`），嚴格保留全數 `µ` 微空格。
- **`config/overrides_full_corpus.json`（全庫 100% 逐條精修）**：由全庫自底向上掃描 `295,892` 組詞組及 `590` 類語氣停頓後，將去重後全部 **`207,638` 條唯一中文字串（`244 / 244` 區塊）100% 逐條讀審**並經複檢腳本清至 **`flagged=0`**，產出 **`8,508`** 條無原版文本之 SHA-256 精修覆寫（實機全庫命中 `13,911` 條次）。

### 2.5 v2「零詞表、100% 逐句獨立判定」全面覆檢（進行中）
- **改造原因**：v1 全庫工作流採 `450` 句大批量稀疏輸出（僅回傳約 `4.1%` 改動）且提示詞夾帶例詞與豁免清單，導致對白與 UI 仍有不少漏網台式表達（如 `謝啦`、`電話中`、`掛電話`、`逮到`、`條子`、`懸吊系統`）。
- **新管線設計（`work/enhanced_1158_16/per_line_qa/`）**：
  - `prepare_batches.py`：將 `207,634` 條唯一 CJK 字串按語境切為 `≤ 45` 句／`≤ 4,500` 字元小批次（Core 3 `138,901` 條 → `3,181` 批；DLC 獨有 `68,733` 條 → `1,542` 批）；已備份 v1 覆寫至 `v1_overrides_backup.json`。
  - `run_per_line_review.py`：**零預設詞表、零豁免限制**，強制每批每一句都必須輸出獨立 `OK`／`FIX` 判定（缺漏即重試），後置僅做香港正字／`著→着` 與技術標籤／`µ`／Tier A 字庫驗證（並附單條自動微修與 `429` Quota 快速熔斷）。
  - **20 批盲測先導實證**：`894 / 894` 句 `100.0%` 覆蓋、`0` 失敗，`core3_global` 檢出率 `37.8%`、`core3_dialogue` 檢出率 `67.3%`，盲測 100% 檢出前述漏網詞句及多處 Rockstar 原文誤譯。
  - **Core 3 最新進度（`3,181 / 3,181` 批、`138,901 / 138,901 = 100.0%` 完成）**：
    - `core3_global`（`b_0001..b_1304`）：**`1,304 / 1,304`（100% 完成）**
    - `core3_dialogue`（`b_1305..b_2209`）：**`905 / 905`（100% 完成）**
    - `core3_other`（`b_2210..b_3181`）：**`972 / 972`（100% 完成）**
    - Core 3 統計：`ok=69,566`、`fix=69,294`、`repaired=724`、`fallback=41`；合併 `core3=70,758 + dlc_v1=3,113 = 73,871` 條至 `config/overrides_full_corpus.json`。
    - 500 句盲測 `pro` 二審（`20/20` 批）：`ok=389, fix=111`（**`77.8%`** 通過率），通過技術校驗後額外套用 **`110`** 條精修（`1` 條因 `tilde_tag_mismatch` 安全退回）。
  - **Phase 2 進行中**：DLC 獨有 `68,733` 條（`1,542` 批）正由協調員分片執行中。

### 3. 全量 7 項自動化 QA 驗證結果（`1,547` 檔／`706,980` 條，v2 Core 3 ＋ DLC v1）
- 數據來源：`data/ledger/enhanced_1158_16_localize_stats.json` 與 `data/ledger/enhanced_1158_16_qa.json`：
  - **條目分布**：CJK **`376,867`** 條（去重 `207,638` 條）、非 CJK 元數據原樣鎖定 **`330,113`** 條。
  - **改寫統計**：實際異動 **`235,701`** 條（內容改寫 `173,937`、僅標點調整 `61,764`、無需更動 `471,279`）。
  - **規則命中**：`full_corpus_override=139,676`、`trailing_period_removed=79,532`（保留 `39,450` 條句中句號，含 `3,571` 條換行前句號）、`orthography=13,764`、`terms=11,249`、`names=10,990`、`particles=2,952`、`manual_override=88`、**`override_mismatches=0`**。
  - **QA Gate 1–7**：全數 **`[PASS]`（全部 `error_count = 0`）**；全數 localized `.gxt2` 抽查 `屏幕=0`、`怪咖=0`、`機機歪歪=0`、`胡扯=0`、`到有剩=0`、`係屬=0`、`電扶梯=0`、`地路軌道=0`。
  - **字庫安全稽核**：Enhanced 原生官方字元共 **`4,191` 字**（與 `v0.1.0` 聯集 `4,192` 字）；本版 **`Tier B（Big5 一級字）新增引入數 = 0`**、**`unsafe` 字元 = `0`**；重點字 **「掣」、「茨」、「幀」皆已在 Enhanced 原生 Tier A 字庫中**。
- 單元測試 `tests/test_gxt2.py` 與 `tests/test_pipeline.py`（含 `全螢幕` 統一、衝突防呆、語氣詞保護、俚語守衛及 `overrides_full_corpus.json` SHA-256 覆寫斷言）全部執行通過。

### 4. `mods\` Core 3 RPF 封裝、還原防護與發布成品
- **Core 3 RPF 實體封裝與回讀**：
  - 已封裝至遊戲 `mods\` 資料夾：`mods\update\update2.rpf`（`610` 檔）、`mods\update\update.rpf`（`1` 檔）、`mods\x64b.rpf`（`604` 檔），合計 **`1,215` 個核心 `.gxt2` 檔**。
  - `CwRpfCli verify-rpf` 回讀校驗結果：**`checked 1215 file(s), scan_errors=0, mismatches=0`**。
  - **原版三檔封裝前後 SHA-256 100% 一致**：
    - `update\update2.rpf`（`656,195,584` bytes）：`5B6AAD29F659C82F7E2D821A4B82AB267274DC08A8E01CAB50FD4A6860DA2E63`
    - `update\update.rpf`（`3,122,239,488` bytes）：`C3A68386A7D067772D6D6038AC505040E7280640205B230FDC1F829567CEC913`
    - `x64b.rpf`（`205,651,968` bytes）：`D41040213EC06C7314A9EFE7F1010FC00547137502C20C4CF8FC08633DED27CD`
- **存檔備份與一鍵還原**：
  - 故事模式存檔 `4A7E2845`（`10` 檔）已備份至 `D:\GameLocalization\gtav-zh-hk\work\save_backup_20261122\4A7E2845`。
  - 遊戲目錄已配置既有 `xinput1_4.dll`、`args.txt`（`-nobattleye -noBE`）、`RageOpenV_MoreLogs\RageOpenV.asi`（`134,144` bytes，SHA-256 `679ABF3E96E04B2066474F8758151BD3CDFF16C654120AD8606889DAFA37C872`）及正確 `[config]` + `[log]` 格式之 `RageOpenV.ini`。
  - 一鍵安全還原腳本：`tools/uninstall_enhanced_mods.ps1`（只刪除 `RageOpenV.asi`、`RageOpenV.ini`、`RageOpenV.log` 與 `mods\`，絕不觸及原版檔案與其他既有模組）。
- **無侵權便攜壓縮包（`tools/build_enhanced_pack.py`）**：
  - `dist/GTAV-Enhanced-zhHK-v0.2.0-portable.zip`（`21,203,347` bytes、`1,568` 條目、含全量 `1,547` 個 `.gxt2`、去敏 `manifest_enhanced_1158_16.json`、完整設定〔含 `particle_rules.json` 及 `overrides_full_corpus.json`〕與工具文件；`0` 個 `.rpf`/`.asi`/`.dll`/`.exe`；`testzip=OK`）。
  - `dist/SHA256SUMS-enhanced-v0.2.0.txt`：`7c5e045369d9849529aaf8692097709a96b4e297e5990fc7d939d76f40886fcc`。

### 5. 實機啟動與 `RageOpenV.log` Hook 實證
- 用戶已成功於 Windows 啟動 `GTA5_Enhanced.exe`（`1.0.1158.16`），遊戲主目錄生成的 `RageOpenV.log`（`282,851` bytes）已實證：
  - `[06:49:58.842][info] RageOpenV Inited!`
  - 成功將 `/x64b.rpf`、`/update/update2.rpf`、`/update/update.rpf` 重導至 `/mods/...` 並以無加密 `OPEN` 標頭解析（`not encrypted RPF found`）。
  - 遊戲成功載入修改後的 `/update2:/x64/data/lang/chinese_rel.rpf` 及 `/update:/x64/patch/data/lang/chinese_rel.rpf`。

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

## 已踩過的關鍵坑與處理方案（交接與維護避坑清單）

1. **`git sparse-checkout` 混合檔案與目錄**：新版 Git 預設 `--cone` 會拒絕 `labels.txt`、`LICENSE` 等單檔路徑，須改用 `--no-cone` 並以 `/path/` 錨定。
2. **空白與含空格鍵名 `.oxt`**：`afterm.oxt`、`tmsg.oxt` 等 0 條目檔案僅得 `Version 2 30` 而沒有 `{}`；部分鍵名含空格（如 `BR BLACK_STEEL`），`read_oxt` 不可只用 `[^\s=]+`。
3. **`.gxt2` Hash 順序**：`lollolong/gxt2` 支援同字串共享 offset，但二進制匯出時 hash 必須嚴格按無符號 32-bit `uint32` 升冪排列。
4. **「出租車」≠「的士」**：官方繁中 22 處「出租車」中有 21 處英文是 `rental car`／`hire car`（1 處 `car service`），須以 `en_anchor` 分流為「租車」／「專車服務」，僅「計程車」轉「的士」。
5. **`LPµ大大` 還原為 `LJT`**：`µ`（`U+00B5`）緊貼 CJK 與英文字之間；替換時若後方仍接 CJK 字元須保留後置 `µ`，否則句末直接結束（`我µLJTµ啦`／`好朋友µLJT`）。
6. **`~a~` 並非尾隨格式標籤**：`~a~結束了。~a~。` 第一個 `。` 屬於句段中間句末而非整段結尾，只有 `~s~`、`~n~`、`~HUD_COLOUR_*~`、`<br/>` 等純格式／顏色標籤才列入 `trailing_tag_pattern`。
7. **字庫「厘米」改用「釐米」**：`厘`（`U+5398`）屬 Big5-L2，而 `釐` 本身已存在於官方 `Tier A` 原檔內，改用 `釐米` 即可零風險通過字庫檢查。
8. **`控制器 → 手掣` 誤傷遊戲世界物件**：GTA 內含 `魚雷控制器`（Torpedo ECU）、`警報控制器`（alarm console）、`號誌控制器`（signal box）、`右/左碼頭控制器`（Docks Control）、`控制器實驗室`（Keypad Biolab）。已在 `glossary_terms.json` 加設英文錨點 `\b(gamepad|controllers?|vibrat\w*)\b` 及前後複合詞保護（保留該 17 條為「控制器」，僅 26 條／29 處遊戲手掣轉「手掣」），並由 `verify.py` Gate 5／7 雙向監控。
9. **Gen 9 `CodeWalker.Core` 非遞迴 `Defragment` 限制**：`GTA5Keys.LoadFromPath(..., gen9: true)` 只會填充 `PC_NG_DECRYPT_TABLES` 而不會產生 `PC_NG_ENCRYPT_TABLES`。封裝 `mods\` 時只可對已透過 `EnsureValidEncryption(..., recursive: false)` 轉為 `OPEN` 的目標 `chinese_rel.rpf` 與所屬頂層封包各別執行 `Defragment(..., recursive: false)`；若傳入 `recursive: true`，將觸及未改動的 `NG` 加密子封包（如他國語系或 DLC `NG` 子檔）並引發 `GTACrypto.EncryptNG` 例外崩潰。
10. **`global.gxt2` 同鍵在不同 RPF 出現基準原文差異**：`x64b.rpf` 內的 `global.gxt2` `0x00F129C3` 缺乏 `~HUD_COLOUR_SOCIAL_CLUB~` 與 `/tw~s~` 標籤，與 `update2.rpf` 版本不同；`overrides_manual.json` 必須以 `(file, hash)` 列表形式並存多個 `orig_tw` 變體，避免單鍵字典後蓋前導致誤報失配。
11. **`RageOpenV.ini` 缺少 `[log]` 區段導致開機 `0xe06d7363` 閃退**：上游 `Chiheb-Bacha/RageOpenV` 的 `inicpp` 嚴格規定 `[config]`（僅 `console`）與 `[log]`（`info`、`mods`、`rpf`、`device`）必須分開區段且全為小寫布林值；若缺少 `[log]` 或對應鍵名，`config::get_log("info")` 會對空字串執行 `.as<bool>()` 並拋出 `std::invalid_argument("field is not a bool")`，令遊戲在建立視窗前即以 `0xe06d7363` 結束。
12. **詞彙字串局部誤撞與邊界正則守衛**：`鐵軌→路軌` 曾誤把 `地鐵軌道` 轉成 `地路軌道`（需 `exclude_next: ["道"]`），而 `電扶梯→扶手電梯` 須於 `電梯→升降機` 加設 `exclude_prev: ["扶手", "手扶"]` 並在 `verify.py` 排除 `扶手電梯` 免誤判；同時正則檢測 `點解` 會跨詞誤傷 `快點解決`（需 `點解(?!決)`）。

## 當前實機複檢與下一步（Pending Live Re-QA）

1. **新版故事模式畫面與對白複檢（第二輪 Live Re-QA）**：
   - **設定選單**：核對已統一為 **`全螢幕`**／`螢幕`（不再見 `全屏幕`）、`解像度`、`幀率`、`幀生成`、`顯示記憶體`、`HDR 校準`、`手掣`（「**掣**」字型正常無方框）。
   - **對白與字幕質感**：抽檢劇情對白、手機短訊及網頁文案，確認台式俚語／語氣詞（如 `怪咖`、`機機歪歪`、`胡扯`、`耶/喔/咧/唷/囉/哩/欸/吼` 等）已大幅清理為自然香港書面語，句段最尾無多餘 `。`、句中及換行前保留 `。`，且無粵語口語字或異常控制碼／UI 截斷。
   - **地圖、序幕與人名**：核對 `米高`、`杜利華`、`維恩活`、`布連郡`、`科茨中心`（「**茨**」字型與譯名無誤）。
2. **微調與版本交付**：
   - 收集實機畫面截圖與需微調條目，更新至 `config/overrides_manual.json`／`config/glossary_terms.json` 並視需要重編 `mods\`。
   - 若實機驗收完成且測試穩定，建議將 `RageOpenV.ini` 的日誌關回預設或替換為標準版 `RageOpenV.asi` 以免產生大型日誌。
   - 待確認最終版本後，於 `D:\GameLocalization\gtav-zh-hk` 執行 `git add`、`git commit` 與 `git push origin main`，視需要發布 Release 並附帶 `dist/GTAV-Enhanced-zhHK-v0.2.0-portable.zip` 及 `SHA256SUMS-enhanced-v0.2.0.txt`。
