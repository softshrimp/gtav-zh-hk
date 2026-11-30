# GTA V Enhanced 繁體中文（香港書面語）語言包 (`zh-Hant-HK`)

- **作者署名**：柔軟的蝦
- **目前版本**：`0.20`（**詞彙級全面本地化表述檢查點**，支援 **Steam `Grand Theft Auto V Enhanced` `1.0.1158.16`**, BuildID `25971420`；保留 `v0.10` 純詞彙初版及 `v0.1.0` Legacy Gen 8 管線）
- **定位與原則**：在 `0.10` 純詞彙轉換基礎上，完成**詞彙級全面香港本地化表述**與**全庫英中錯譯修正**：
  - **全庫英中錯譯修正（`5,315` 條唯一對照／實機命中 `7,717` 條次）**：雙階段審核全庫 `219,374` 對語料，修正詞義誤譯、漏譯、慣用語死譯、正反立場顛倒及介面誤導，並以 `sha256(orig_tw + "\0" + en)` 複合鍵防撞車。
  - **編輯尺度對齊與全庫港式語境潤色（`25,244` 條唯一覆寫／實機命中 `40,152` 條次）**：採納編輯 `y.sunnylai` 251 項追蹤修訂與 AI 全量 `24,994` 項港式對白／用語修訂（`夜店→夜總會`、`照片→相片`、`老兄→老友`、`幹掉→除掉`、`小富→小法`、`梅里韋瑟→梅利韋瑟`、`歐米茄→奧米茄`、`曼切茲→曼切斯`、`塞諾拉→賽諾拉`、`喬治→佐治`、`載具→車輛`（具體車輛）、自然港式對白語氣與精簡句式）。
  - **人名、地名、正字與字庫紅線**：延續 `崔利華／老崔`、`法蘭克林／小法`、`米高`、`李斯特`、`拉瑪`、`維恩活`、`布連郡`；嚴格遵守 `MHeiHK-Bold` `13,485` 碼位字庫白名單（`0` 缺字，禁 `着`／`枱`及缺字粵字），保護全部 `~...~`、`<img>` 與微空格 `µ`。

> **安全警示**：任何時候**僅限單機故事模式**搭配 `mods\` 資料夾使用。安裝程式會自動為 `args.txt` 加上 `-nobattleye -noBE`；絕對不可在載入 `mods\` 或 ASI 模組的狀態下進入 GTA Online。

---

## 安裝方式（EXE / BAT 兩種版本擇一即可）

請先從 [GitHub Releases (`v0.20`)](https://github.com/softshrimp/gtav-zh-hk/releases/tag/v0.20) 下載，並確認已完全退出遊戲：

1. **前置需求（本語言包不含第三方載入器，須自行放置於遊戲根目錄 `GTA5_Enhanced.exe` 同層）**：
   - 支援 GTA V Enhanced 的 ASI Loader（例如 `xinput1_4.dll`）。
   - 開源 [`RageOpenV.asi`](https://github.com/Chiheb-Bacha/RageOpenV)（建議選用 `RageOpenV_MoreLogs\RageOpenV.asi`）。
2. **選擇安裝檔（二選一）**：
   - **EXE 圖形安裝版（推薦）**：下載並執行 `GTAV-Enhanced-zhHK-Setup-0.20.exe`，確認遊戲資料夾後按「**安裝 0.20**」（隨時可按「**還原原版／移除補丁**」一鍵還原）。
   - **BAT 腳本便攜版**：下載並解壓 `GTAV-Enhanced-zhHK-0.20-portable.zip`，以系統管理員或一般權限執行 `Install.bat`（還原請執行 `Uninstall.bat`）。
3. **運作原理與原版保護**：
   - 內附之 `.hkp`（`GTAVHKP1`）為 512-byte 區塊差量補丁（合計約 `10.45 MB`），安裝時會以**唯讀模式**核對本機原版 Core 3 RPF（`update\update2.rpf`、`x64b.rpf`、`update\update.rpf`）的 SHA-256，只將成品寫入 `mods\` 資料夾並自動設定 `args.txt` 與 `RageOpenV.ini`；**絕不修改任何原版 RPF，亦不會自動啟動遊戲**。

---

## `0.20` 檢查點品質與實測規格

| 項目 | 實測數值 / 規格 |
| :--- | :--- |
| 目標遊戲版本 | Grand Theft Auto V Enhanced (`1.0.1158.16`, Steam BuildID `25971420`) |
| Core 3 覆蓋範圍 | `mods\update\update2.rpf`（`610` 檔）、`mods\x64b.rpf`（`604` 檔）、`mods\update\update.rpf`（`1` 檔），合計 **`1,215` 個核心 `.gxt2`**（含主介面 `global.gxt2`、圖像設定與全部 609 個故事模式檔） |
| 全庫 QA 驗證（`tools/verify.py`） | `1,547` 檔、`706,980` 條（CJK `376,867`、非 CJK 原樣鎖定 `330,113`；異動 `214,058` 條），**Gate 1–7 全數 `PASS`** |
| 覆寫規模（實機命中） | `register_020`（編輯 250＋AI 24,994）：`40,152` 次、`semantic`（5,315 錯譯修正）：`7,717` 次、`full_corpus`：`28,478` 次、`manual`：`88` 次（`override_mismatches=0`） |
| 字型安全稽核（Gate 6） | 直接解析遊戲 `font_lib_chinese_pc.gfx`（`MHeiHK-Bold`，`13,485` 碼位交集），**新引入缺字數為 `0`** |
| RPF 回讀與安裝驗證 | `CwRpfCli verify-rpf` 回讀 `1,215` 檔 `scan_errors=0, mismatches=0`；沙盒實測 `Install.bat` / `InstallCore.ps1` 安裝成品與 `mods\` RPF SHA-256 **100% 吻合**，卸載可完整還原 |

---

## 儲存庫主要目錄結構

- `config/`：本地化規則與覆寫表（`glossary_names.json`、`glossary_terms.json`、`particle_rules.json`、`punctuation_rules.json`、`overrides_manual.json`、`overrides_full_corpus.json`）。
- `installer/` & `build.ps1`：`0.10` 安裝程式原始碼（`InstallCore.ps1`、`Setup.cs`、`app.manifest` 與一鍵建置腳本）。
- `tools/`：`.gxt2`/`.oxt` 編解碼（`gxt2.py`）、本地化管線（`localize.py`）、7-Gate QA（`verify.py`）、字型碼位解析（`parse_gfx_fonts.py`）、512-byte 差量補丁產生器（`build_hkp_patch.py`）及還原腳本（`uninstall_enhanced_mods.ps1`）。
- `tests/`：`test_gxt2.py` 與 `test_pipeline.py` 單元測試。
- `data/`：`real_font_glyphs.json`、`glyph_inventory.json` 及各階段 QA 帳冊（不含原版遊戲文本或金鑰）。
- 詳見 [`COMPATIBILITY.md`](COMPATIBILITY.md)、[`VALIDATION.md`](VALIDATION.md)、[`CHANGELOG.md`](CHANGELOG.md) 與 [`RIGHTS.md`](RIGHTS.md)。
