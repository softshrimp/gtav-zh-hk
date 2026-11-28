# GTA V Enhanced 繁體中文（香港書面語）語言包 (`zh-Hant-HK`)

- **作者署名**：柔軟的蝦
- **目前版本**：`0.10`（公開初版檢查點 — **純詞彙轉換版**，支援 **Steam `Grand Theft Auto V Enhanced` `1.0.1158.16`**, BuildID `25971420`；保留 `v0.1.0` Legacy Gen 8 管線）
- **定位與原則**：以官方繁體中文（`zh-Hant-TW`）為底本，**不對官方原譯作全面重譯或改寫**，僅執行香港書面語本地化轉換：
  - **人名、地名、組織名港式化**：例如 `米高`、`杜利華`、`法蘭克林`、`維恩活`、`布連郡`、`高爾夫球會` 等（見 [`config/glossary_names.json`](config/glossary_names.json)）。
  - **港式詞彙與正字**：`全螢幕／螢幕`、`的士`、`電單車`、`解像度`、`您→你`、`裡→裏`、`什麼→甚麼`、`計畫→計劃`、`砲→炮`、`汙→污`、`身分→身份`（註：遊戲字型 `MHeiHK-Bold` 缺「着」字形，故保留「著」以免出現方塊）。
  - **台式粗口與語氣詞清理**：將 `媽的／他媽的／去你的` 等轉為香港電影字幕書面語（`該死／見鬼／混帳／滾開` 等），清理句尾台式語氣詞，並刪除句末句號 `。`（保留句中及換行前句號）。
  - **嚴格保留原意**：港台通用且通順的官方譯法（例如 `Namaste` 譯作 `平安喜樂`）一概原樣保留；嚴禁廣東話口語字及簡體字；保護全部 `~...~`、`<img>` 與微空格 `µ`。

> **安全警示**：任何時候**僅限單機故事模式**搭配 `mods\` 資料夾使用。安裝程式會自動為 `args.txt` 加上 `-nobattleye -noBE`；絕對不可在載入 `mods\` 或 ASI 模組的狀態下進入 GTA Online。

---

## 安裝方式（EXE / BAT 兩種版本擇一即可）

請先從 [GitHub Releases (`v0.10`)](https://github.com/softshrimp/gtav-zh-hk/releases/tag/v0.10) 下載，並確認已完全退出遊戲：

1. **前置需求（本語言包不含第三方載入器，須自行放置於遊戲根目錄 `GTA5_Enhanced.exe` 同層）**：
   - 支援 GTA V Enhanced 的 ASI Loader（例如 `xinput1_4.dll`）。
   - 開源 [`RageOpenV.asi`](https://github.com/Chiheb-Bacha/RageOpenV)（建議選用 `RageOpenV_MoreLogs\RageOpenV.asi`）。
2. **選擇安裝檔（二選一）**：
   - **EXE 圖形安裝版（推薦）**：下載並執行 `GTAV-Enhanced-zhHK-Setup-0.10.exe`，確認遊戲資料夾後按「**安裝 0.10**」（隨時可按「**還原原版／移除補丁**」一鍵還原）。
   - **BAT 腳本便攜版**：下載並解壓 `GTAV-Enhanced-zhHK-0.10-portable.zip`，以系統管理員或一般權限執行 `Install.bat`（還原請執行 `Uninstall.bat`）。
3. **運作原理與原版保護**：
   - 內附之 `.hkp`（`GTAVHKP1`）為 512-byte 區塊差量補丁（合計約 `10.45 MB`），安裝時會以**唯讀模式**核對本機原版 Core 3 RPF（`update\update2.rpf`、`x64b.rpf`、`update\update.rpf`）的 SHA-256，只將成品寫入 `mods\` 資料夾並自動設定 `args.txt` 與 `RageOpenV.ini`；**絕不修改任何原版 RPF，亦不會自動啟動遊戲**。

---

## `0.10` 檢查點品質與實測規格

| 項目 | 實測數值 / 規格 |
| :--- | :--- |
| 目標遊戲版本 | Grand Theft Auto V Enhanced (`1.0.1158.16`, Steam BuildID `25971420`) |
| Core 3 覆蓋範圍 | `mods\update\update2.rpf`（`610` 檔）、`mods\x64b.rpf`（`604` 檔）、`mods\update\update.rpf`（`1` 檔），合計 **`1,215` 個核心 `.gxt2`**（含主介面 `global.gxt2`、圖像設定與全部 609 個故事模式檔） |
| 全庫 QA 驗證（`tools/verify.py`） | `1,547` 檔、`706,980` 條（CJK `376,867`、非 CJK 原樣鎖定 `330,113`），**Gate 1–7 全數 `PASS`** |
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
