# GTA V 繁體中文（香港書面語）語言包 (`zh-Hant-HK`)

作者：**柔軟的蝦** · 目前版本：**`v0.1.0`**

以官方繁體中文文本為基底，對照官方英文及簡體中文全面校訂，為《Grand Theft Auto V》單機故事模式提供符合香港習慣的繁體中文書面語介面、任務提示、網站電郵與劇情對白。

> [!WARNING]
> **僅限單機故事模式（Story Mode）使用**
>
> 安裝任何 `.oiv`、`.rpf` 修改檔或開啟 `mods` 資料夾及 ASI Loader 後，**切勿啟動 GTA Online**，否則可能觸發 BattlEye 反作弊機制或導致帳戶受罰。進入線上模式前，請先透過 OpenIV／遊戲目錄移除或停用所有模組。

## 核心本地化規範

1. **地道香港書面語**：清除台灣及內地用詞（如「解析度→解像度」、「控制器→手掣」、「計程車→的士」、「廂型車→客貨車」、「古柯鹼→可卡因」、「品質→質素」），統一香港標準繁體字形（如「裡→裏」、「什麼→甚麼」、「計畫→計劃」、「砲→炮」、「汙→污」、「身分→身份」，並設保護詞避免誤改「著名／著作／顯著／執著／著色器」）。全程採用書面語，不夾雜廣東話口語字。
2. **人名、綽號、地方名與組織香港粵語譯音**：配合英中對照消歧，將主要角色、配角、綽號、街區、地標、幫派與虛構機構全面轉為香港慣用粵語音譯（如 `Michael`→米高、`Trevor`→杜利華、`De Santa`→迪聖達、`Vinewood`→維恩活、`Blaine County`→布連郡、`Ballas`→巴拉斯幫）。
3. **句段最尾句號規則**：刪除整個句段最尾的句號 `。`（包括位於結尾引號、括號及 `~s~`、`~n~` 等尾隨格式標籤之前的句末句號），**保留句段中間及換行前的句中句號**；問號、感嘆號、省略號及末尾內容佔位符（如 `~a~結束了。~a~`）中的句號則依句法保留。
4. **控制碼與原生結構無損保留**：所有 GTA V 色彩、按鍵、換行標籤（`~a~`、`~1~`、`~s~`、`~z~`、`~n~`、`~INPUT_*~`、`~HUD_COLOUR_*~`、`<BR>`、`<img ...>`）、Scaleform CJK 微空格 `µ`（`U+00B5`）及 115,860 條純 ASCII／音頻時序 metadata 逐位元組鎖定不變。

## `v0.1.0` 收錄規模與統計

資料來源為上游 MIT 專案 `lollolong/gxt2`（較新版 `chinese_rel/global.gxt2`，63,383 條）合併 `Katock-Cricket/GTAV-CNDub-Agent`（補回 `global.oxt` 獨有 82 條舊版鍵，合共 63,465 條，連同其餘 608 個故事模式檔案），共處理 **609 個檔案、264,065 條紀錄**。

| 項目 | 數量 | 說明 |
| --- | ---: | --- |
| 處理檔案總數 | **609** | `global.gxt2` 及 608 個任務／對白／新聞／電郵／選單檔 |
| 總紀錄條數 | **264,065** | 二進制 `.gxt2` 與 `.oxt` 逐條完全對應 |
| CJK 待本地化句段 | **148,205** | 涵蓋全部介面、提示、網頁、對白與電郵 |
| 非文字 metadata 鎖定 | **115,860** | 純 ASCII、數值及音頻 ID，100% 保持原貌 |
| 實際修訂句段 | **79,028** | 內容修訂 **25,103** 條；僅調整句末句號 **53,925** 條 |
| 完全保留原樣 | **185,037** | 含 115,860 條非文字紀錄及無須改動之 CJK 句段 |

各項規則累積命中次數：去句末句號 **68,459** 次、香港正字（含 `著→着`）**12,751** 次、人名／綽號／地名／組織譯名 **9,740** 次、港式詞彙 **6,974** 次、英中語義及官方錯字人工精修 **47** 條。

## 修訂對照舉例

以下例子均直接摘自 `v0.1.0` 實際輸出檔案及比對台帳（[`data/ledger/sample_diffs.json`](data/ledger/sample_diffs.json)）。

### 1. 英中語義、官方錯字與本地化精修

| 檔案與鍵值 | 英文原文 | 官方繁中 | 本語言包 (`v0.1.0`) | 修正重點 |
| --- | --- | --- | --- | --- |
| `global.gxt2` `0x006E1882` | Lester said u could get it done... | 萊斯特就說了你可以辨到的。我很感謝你。儘快來我的店... | 李斯特就說過你可以辦到的。我真的很感激你。盡快來我的店一趟，我有份金錢也買不到的禮物送給你 | 修正錯字「辨到」→「辦到」、「儘快」→「盡快」及人名譯音 |
| `global.gxt2` `0x005CAC81` | ...attracted intense public attention to the case... | 轟動的媒體報道吸引了大眾對此案件的的注意力... | 轟動的媒體報道引起公眾對此案的關注，有些糊塗蟲為搏見報，甚至自認是兇手 | 清除官方重複助詞「的的」並調整行文 |
| `global.gxt2` `0x82EC0CA9` | Jobs that have been created by Rockstar... | 由µRockstarµ製作并自動收藏至您的地圖上的差事。 | 由µRockstarµ製作並自動收藏至您地圖上的差事 | 修正官方繁中殘留簡體錯字「并」→「並」 |
| `global.gxt2` `0x02B8CF01` | Select your Dad's Mother. | 選擇您的奶奶。 | 選擇您的祖母 | 在香港語境中「奶奶」指丈夫之母，修正為「祖母」 |
| `global.gxt2` `0xF84B169F` | Distance Scaling | 視野調整 | 視距縮放 | 區分圖像距離縮放與 FOV 視野範圍 |
| `arm1aud.gxt2` `0x2DAB8969` | ~z~Shit, I dunno. They both look hard. | ~z~媽的，我不知道。兩邊都不是啊。 | ~z~該死，我不知道，兩部車都很有型 | 修正誤譯：look hard 指兩部跑車外觀有型 |
| `prolog.gxt2` `0x4E9A9C33` | ~s~Wait for the ~b~crew~s~ to get in the car.~s~ | ~s~等~b~幫會成員~s~上車。~s~ | ~s~等候~b~同夥~s~上車~s~ | 故事模式序幕指劫案同夥，非線上模式幫會 |
| `lfi_f.gxt2` `0xF710DD05` | ...normally it's his wife calling me ;) | ...因為通常會打給我的都是他太太。) | ...總算有點新鮮感，平時都是他太太打給我的 ;) | 還原被誤拆成「。)」的英文表情符號 `;)` |
| `lfi_f.gxt2` `0x07402057` | ...Blacked out windows - $700 | ...黑漆漆的車窗µ700µ搞定 | 確保你在車裏做過的好事，外人一律無從得知。全黑車窗僅售µ$700µ | 補回原譯漏掉的 `$` 符號並維持 `µ` 計數 |

### 2. 人名、綽號、地方名與組織香港譯音

| 英文 | 官方繁中 | 本語言包 (`v0.1.0`) |
| --- | --- | --- |
| Michael De Santa / Mike | 麥可．迪聖塔／老麥 | 米高．迪聖達／米高 |
| Trevor Philips / T | 崔佛．菲利普／老崔 | 杜利華．菲臘斯／老杜 |
| Lester Crest | 萊斯特．克瑞斯特 | 李斯特．克雷斯特 |
| Brad / B | 布萊德／小布 | 畢特／阿畢 |
| Amanda / Jimmy / Tracey | 亞曼達／吉米／崔西 | 阿曼達／占美／翠絲 |
| Steve Haines / Devin Weston | 史帝夫．海因斯／德凡．維斯頓 | 史提夫．海恩斯／迪雲．韋斯頓 |
| Vinewood / Blaine County | 好麥塢／布雷恩郡 | 維恩活／布連郡 |
| Vespucci / Paleto Bay | 威斯普奇／佩立托灣 | 韋斯普奇／帕萊托灣 |
| Grove St / Rockford Hills | 葛羅夫街／羅克福德山 | 格羅夫街／洛福德山 |
| Cayo Perico / Liberty City | 佩里克島／自由市 | 佩里科島／自由城 |
| Ballas / Merryweather | 巴勒幫／梅利威瑟 | 巴拉斯幫／梅里韋瑟 |

### 3. 港式用語與正字

| 原有寫法 | 香港書面語寫法 | 備註 |
| --- | --- | --- |
| 解析度／控制器／螢幕 | 解像度／手掣／屏幕 | 遊戲設定與操作提示介面 |
| 軟體／硬體／網路／專案 | 軟件／硬件／網絡／項目 | 系統與線上服務說明 |
| 計程車／廂型車／機車／卡車 | 的士／客貨車／電單車／貨車 | 已透過英文對照區分「出租車（rental car）→租車」 |
| 消音器／飛彈／雷射／嫌犯 | 滅聲器／導彈／激光／疑犯 | 武器及警務通話文本 |
| 裡／什麼／計畫／砲／著 | 裏／甚麼／計劃／炮／着 | 保護「著名／著作／顯著／執著／著色器」等詞不變 |

### 4. 句段標點與控制碼

| 原句段 | 輸出句段 | 規則說明 |
| --- | --- | --- |
| `對幽浮拍照並把照片傳送給歐米伽，即可獲得現金及聲望值。拍下所有的幽浮可解鎖額外獎勵。` | `對幽浮拍照並把照片傳送給歐米茄，即可獲得現金及聲望值。拍下所有的幽浮可解鎖額外獎勵` | 保留句中句號，只刪句段最尾句號 |
| `任務詳細資料：~n~協助一名可以將您送到島上的駕駛員。~n~~n~搶劫任務效益：~n~駕駛員可避開偵測、將您送到島嶼上空，讓您空降登島。` | `任務詳細資料：~n~協助一名可以將您送到島上的駕駛員。~n~~n~搶劫任務效益：~n~駕駛員可避開偵測、將您送到島嶼上空，讓您空降登島` | 保留 `~n~` 換行及前段句號，只刪最尾句號 |
| `若要購買此載具，您必須符合以下條件：~n~-µ擁有一間機庫。~n~` | `若要購買此載具，您必須符合以下條件：~n~-µ擁有一間機庫~n~` | 刪除尾隨 `~n~` 標籤前的句末句號 |
| `~a~結束了。~a~。` | `~a~結束了。~a~` | 視末段 `~a~` 為句子內容變數，保留前句句號 |

## 安裝與使用

### 方法 A：GTA V Legacy 版（OpenIV `.oiv` 一鍵安裝）

1. 完全退出 GTA V。
2. 啟動 **OpenIV**，切換至 **Edit Mode（編輯模式）**。
3. 如尚未啟用，開啟 **Tools → ASI Manager**，安裝 **ASI Loader** 與 **OpenIV.ASI**。
4. 將 `dist/GTAV-zhHK-v0.1.0.oiv` 拖曳至 OpenIV 視窗內按 **Install**，出現路徑選項時**務必選擇「mods」資料夾（Install to "mods" folder）**。
5. 將遊戲語言設為 **繁體中文** 後啟動故事模式。

> **還原方法**：備份原檔存於原遊戲目錄；在 OpenIV 停用 `OpenIV.ASI` 或還原／移除 `mods` 資料夾內的 `update\update2.rpf` 與 `x64b.rpf` 即可恢復官方繁體中文。

### 方法 B：GTA V Legacy 或 Enhanced（Gen 9）散裝 `.gxt2` 導入

1. 下載並解壓 `dist/GTAV-zhHK-v0.1.0-portable.zip`。
2. 使用支援目標版本的 **CodeWalker RPF Explorer**（或 Enhanced 版適用的 **OpenRPF** 工具），開啟 `mods` 資料夾下的目標語言封裝（如 `update\update2.rpf\x64\data\lang\chinese_rel.rpf` 及 `x64b.rpf\data\lang\chinese_rel.rpf`）。
3. 透過 Raw Import 導入 `gxt2/` 目錄下的對應 `.gxt2` 檔案（請先閱讀 [`COMPATIBILITY.md`](COMPATIBILITY.md)）。

### 方法 C：遊戲大更新後自行適配最新語言檔

若未來 Rockstar 更新遊戲並新增或改動 `.gxt2` 鍵值，可使用 `tools/extract_from_game.ps1` 與 `tools/localize.py` 直接套用同一套香港書面語規則：

```powershell
.\tools\extract_from_game.ps1 `
  -ExtractedDir "D:\GTAV_Lang\chinese_rel" `
  -OutputDir "D:\GTAV_Lang\zh_hk_out" `
  -EnglishDir "D:\GTAV_Lang\american_rel"
```

## 本機建置與驗證

專案內所有編解碼、本地化、7 項 QA 檢查及封裝腳本均以標準函式庫 Python 3 實作，無須額外套件：

```sh
python3 tools/fetch_corpus.py
python3 tools/localize.py
python3 tools/build_pack.py
python3 tools/verify.py
python3 tests/test_gxt2.py
python3 tests/test_pipeline.py
```

驗證與字庫覆蓋詳情見 [`VALIDATION.md`](VALIDATION.md)，授權及上游致謝見 [`RIGHTS.md`](RIGHTS.md)。
