![GTA V Enhanced 繁體中文・香港 — 柔軟的蝦](assets/readme-cover-zh-hk.png)

# GTA V Enhanced 繁體中文（香港化）語言包（v1.0 全面重譯版）

作者：**柔軟的蝦** · 語言：香港繁體中文（`zh-Hant-HK`） · 版本：**1.0 正式版** · 支援：**Steam `Grand Theft Auto V Enhanced` (`1.0.1158.16`, BuildID `25971420`)**

從 `0.10`（純詞彙初版）與 `0.20`（詞彙級本地化檢查點）全面升級為 **`1.0` 全面繁中香港化重譯正式版**：涵蓋 **Core 3 故事對白、Core 3 UI／系統及全數 DLC 獨有文本**，徹底改寫台灣官譯腔調與英文直譯長句，轉為地道香港電影字幕／遊戲對白句構、港式文化梗與市井語氣（嚴格鎖定專名／詞彙零漂移、`MHeiHK-Bold` `0` 缺字，並避用「屌」及露骨性器官字眼）。

## 下載正式版（v1.0）

[前往 v1.0 正式版發佈頁](https://github.com/softshrimp/gtav-zh-hk/releases/tag/v1.0) · [下載 EXE 圖形安裝版（推薦）](https://github.com/softshrimp/gtav-zh-hk/releases/download/v1.0/GTAV-Enhanced-zhHK-Setup-1.0.exe) · [下載 BAT 便攜版 ZIP](https://github.com/softshrimp/gtav-zh-hk/releases/download/v1.0/GTAV-Enhanced-zhHK-1.0-portable.zip) · [SHA256 校驗碼](https://github.com/softshrimp/gtav-zh-hk/releases/download/v1.0/SHA256SUMS.txt)

> **安全警示**：本語言包**僅限單機故事模式（Story Mode）**搭配 `mods\` 資料夾使用。安裝程式會自動為 `args.txt` 加上 `-nobattleye -noBE`；絕對不可在載入 `mods\` 或 ASI 模組的狀態下進入 GTA Online，進入線上模式前請先還原原版並移除第三方載入器。

---

## 修訂與驗證統計

| 項目 | 實測結果 | 說明 |
| :--- | :--- | :--- |
| 目標遊戲版本 | `1.0.1158.16` (BuildID `25971420`) | Steam `Grand Theft Auto V Enhanced` (Gen 9) |
| 全庫驗證規模（`tools/verify.py`） | **`1,547` 檔 · `706,980` 條** | CJK `376,867` 條（53.3%）＋非 CJK 原樣鎖定 `330,113` 條（46.7%） |
| 實機異動條目 | **`300,427` 條** | `tools/localize.py` 全庫重建，與隔離預覽逐位元組 `diffs=0` |
| 三階段覆寫總量（`config/overrides_v100.json`） | **`171,107` 條＋`19` 手動覆寫** | 覆蓋全遊戲 **`277,199` 處實際位置**（Phase 1 故事 `59,274`＋Phase 2 UI `52,548`＋Phase 3 DLC `60,223`） |
| 英中實質錯譯修正 | **`5,315` 項**（見 [錯譯證據清冊](docs/semantic-corrections.json)） | 雙階段審核全庫 `219,374` 對語料，修正誤譯、立場顛倒、漏譯與主受詞錯置 |
| 7-Gate QA 與字型安全 | **Gate 1–7 全數 `PASS`** | 直接核對 `font_lib_chinese_pc.gfx`（`MHeiHK-Bold` `13,485` 碼位），**`0` 缺字** |
| Core 3 RPF 封裝與回讀 | **`1,215` 檔零錯誤** | `mods\update\update2.rpf` (`610`)、`mods\x64b.rpf` (`604`)、`mods\update\update.rpf` (`1`)，`scan_errors=0, mismatches=0` |

![GTA V Enhanced v1.0 全庫重譯與質檢統計](assets/statistics-v1.0-overview.png)

---

## 重點錯誤修正（英中實質錯譯對比：24 例精選）

以下精選 **24 項已納入 `v1.0` 實際輸出**的官方錯譯修正（完整 5,315 項證據載於 [`docs/semantic-corrections.json`](docs/semantic-corrections.json)），涵蓋詞義誤譯、慣用語死譯、立場顛倒、遊戲機制誤導、漏譯／無中生有與主受詞錯置。

<details open>
<summary><strong>展開：24 個英中實質錯譯修正對比（按問題分類）</strong></summary>

#### 1. 詞義誤譯（望文生義 / 形近詞混淆）

| # | 英文原文 | 官方原繁中 | `v1.0` 香港化修正 | 修正重點 |
| ---: | :--- | :--- | :--- | :--- |
| 1 | `Max Renda sponsoring child pageant.` | 密斯蘭達支持未成年人懷孕。 | 密斯蘭達贊助兒童選美 | `pageant` 是選美比賽，原譯錯看成 `pregnant`（懷孕）。 |
| 2 | `What dwelling is worthy of Kraff? He is humble, yet we exalt him.` | 什麼樣的居所才配得上克萊夫？祂是如此謙遜，但我們因祂感到喜樂。 | 怎樣的居所才配得上克萊夫？祂謙卑，我們卻要奉祂為至高 | `exalt`（尊崇）被誤作形近詞 `exult`（喜樂），破壞轉折邏輯。 |
| 3 | `Select the aqua interior. A clean and refreshing look for your apartment.` | 選擇水彩風格的內裝。賦予您的公寓乾淨又清新的新面貌。 | 選擇水藍風格裝潢，給公寓換個清爽面貌 | `aqua` 指水藍色調，不是 `watercolor`（水彩）。 |
| 4 | `This is a Weed Farm - you can raid it and steal their takings.` | 這是一座大麻製造廠，您可以發動突襲並且偷走他們的收成。 | 這是大麻種植場。你可以突襲種植場，搶走對方的收入 | `takings` 指現金收益（任務實為搶現金），並非農作物收成。 |
| 5 | `LONGEST JUMP CHALLENGE START` | 最遠跳車挑戰開始 | 最遠飛車挑戰開始 | 指載具飛躍最遠距離（別於跳離移動載具），「跳車」會誤導操作。 |

#### 2. 慣用語死譯

| # | 英文原文 | 官方原繁中 | `v1.0` 香港化修正 | 修正重點 |
| ---: | :--- | :--- | :--- | :--- |
| 6 | `HAL stick to their guns and see shares rise.` | 霍克與立德堅持槍枝生意，股價看漲。 | 霍克與立德咬住原來的立場，這回股價開了好頭 | `stick to their guns` 意指堅持立場，不是賣槍生意。 |
| 7 | `GruppeSechs not all it's cracked up to be.` | 雙保科技並不如大家所想那樣完全淪陷。 | 雙保科技吹得天花龍鳳，做起來不過如此 | `not all it's cracked up to be` 指名過其實，原譯變相反為其辯護。 |
| 8 | `YOU AIN'T SEEN THE LAST OF ME!!!` | 你還沒看過我的真本事！！！ | 我一定會回來找你算帳！！！ | 慣用語指「這還沒完／後會有期算帳」，非展示真本事。 |
| 9 | `Things are getting real in Grain of Truth parking lot.` | 真理種籽停車場發生的事似乎是真的。 | 真理種籽停車場那邊打真了 | `getting real` 指事態升級動真格，並非「似乎是真的」。 |

#### 3. 方向、位置與正反立場顛倒

| # | 英文原文 | 官方原繁中 | `v1.0` 香港化修正 | 修正重點 |
| ---: | :--- | :--- | :--- | :--- |
| 10 | `Are you sure you want to quit to the Creator Menu?` | 您確定要退出製作器選單嗎？ | 確定退出並返回製作器選單？ | `quit to` 是「退出並前往／返回」，原譯把方向完全寫反。 |
| 11 | `Player exits to Custom Auto Shop.` | 玩家離開載具改裝鋪。 | 玩家離開後前往改裝店 | `exits to` 是離開現處前往改裝店，並非離開改裝店。 |
| 12 | `They're moving! And the next shipment is ready to collect, so come on back.` | 他們來了！下一批貨物已等待取得，所以快去吧。 | 他們出發了！下一批貨也準備好了，回來取貨吧 | `come on back` 是「回來」，原譯寫成「快去吧」。 |
| 13 | `Thinking the guns will be safe under the dumpster behind the precinct.` | 我想把槍械放在警局後面的垃圾箱裡面應該是安全的。 | 槍放在警署後面，垃圾箱底下，應該沒人發現 | `under the dumpster` 在垃圾箱底下，不是垃圾箱裏面。 |

#### 4. 介面提示與遊戲機制誤導

| # | 英文原文 | 官方原繁中 | `v1.0` 香港化修正 | 修正重點 |
| ---: | :--- | :--- | :--- | :--- |
| 14 | `This Challenge cannot run while your boss is test driving.` | 您的老大在賭博時，無法進行這項挑戰。 | 你的老大正在試駕，無法開始挑戰 | `test driving`（試駕）誤譯為「賭博」，條件完全錯置。 |
| 15 | `Now outside the Epsilonism pilgrimage zone.` | 現在離開埃普西隆朝聖區。 | 已離開艾普西隆朝聖區 | 狀態回報「目前已走出區外」，原譯讀起來像指令玩家離開。 |
| 16 | `Get in with other players to share the reward.` | 與其他玩家一起遊戲即可分享獎勵。 | 與其他玩家一起上車，即可分享獎勵 | `Get in` 要求坐上目標載具，並非一般「一起遊戲」。 |
| 17 | `You cannot move to another seat or enter the turret camera while moving to another seat.` | 您不能移動到另一個座位，或在更換座位時切換武器塔攝影機。 | 換位期間無法再次換位，亦無法切換至炮塔鏡頭 | 原譯斷句錯置，讀成完全不能換位，誤導載具換位機制。 |

#### 5. 漏譯與無中生有

| # | 英文原文 | 官方原繁中 | `v1.0` 香港化修正 | 修正重點 |
| ---: | :--- | :--- | :--- | :--- |
| 18 | `Awesome job, cowboy. That was some solid gold shooting.` | 做得好，牛仔。不愧是你，真金不怕火煉。 | 靚！牛仔，這手槍法夠晒準 | `solid gold shooting` 讚賞槍法一流，原譯套錯成語並漏掉槍法。 |
| 19 | `HVY: investor confidence rattled after combine accident kills supermodel.` | HVY：投資人的信心因為超模遇害事件而動搖。 | 聯合收割機意外釀成超模死亡，HVY 投資者信心動搖 | 補回 `combine accident` 因果關係，並修正他殺含義的「遇害」。 |
| 20 | `Go nomad and abandon your Motorcycle Club. Leaving the MC may automatically mark you for death.` | 恢復自由身並拋棄您的摩托幫。離開摩托幫會自動被發出絕殺令。 | 退出電單車幫，回復自由身。離幫後，可能會自動收到絕殺令 | 補回條件詞 `may`（可能），避免寫成必定觸發。 |
| 21 | `Meet a member of The Epsilon Program` | 埃普西隆計劃的成員 | 與艾普西隆計劃成員見面 | 補回核心動作動詞 `Meet`（見面）。 |

#### 6. 主受詞與指代錯置

| # | 英文原文 | 官方原繁中 | `v1.0` 香港化修正 | 修正重點 |
| ---: | :--- | :--- | :--- | :--- |
| 22 | `You can't trade in this Hangar as it is larger than the one you have selected.` | 您無法換購此機庫，因為此機庫比您所選擇的還要大。 | 此機庫比你選的新機庫大，無法折價換購 | `trade in` 是以現有機庫折價換購新機庫，原譯把買入／折抵對象寫反。 |
| 23 | `Convenience stores are not available while a key player in a Freemode Event.` | 當有關鍵玩家在一個自由模式活動時，商店將無法使用。 | 自由模式活動的關鍵玩家無法使用便利店 | 受限對象是身為關鍵玩家的你本人，非場上存在任何關鍵玩家。 |
| 24 | `i guess us someone elses bitch now homie. hope he treats u right.` | 我猜現在我們之間有人已經變成其他人的婊子了，兄弟。希望他會對你好。 | 看來你現在是別人的臭四了，老友。希望他對你好吧 | 美式俚語 `us`（`u's / you're`）指「你」，原譯誤作「我們之間有人」。 |

</details>

---

## 全面香港化優化對比（對白、文化梗與系統詞彙）

以下為 `v1.0` 實際打包輸出字串（對白欄已略去前置說話者標籤 `~z~` 以便閱讀）。

### 1. 劇情對白、市井粗口與文化梗重譯（12 例，含劇情與粗口）

| 英文原文 | 官方原繁中 | `v1.0` 全面香港化重譯 | 優化重點 |
| :--- | :--- | :--- | :--- |
| `Corrupt-ass bitch!` | 王八的腐敗婊子！ | **貪到出汁，臭四！** | 「貪到出汁」＋「臭四」地道港式對罵，字庫零缺字 |
| `What the fuck you talking about? You a psychotic motherfucker.` | 你他媽的在說些什麼屁話？操你媽的你瘋啦？ | **仆街，你講甚麼鬼？你這個痴線佬！** | 掃除「他媽的／操你媽」，轉為自然港片火氣語氣（避用「屌」） |
| `What the fuck ever happened to burying the past, huh?` | 如果把過去一筆勾銷會怎麼樣呢？ | **頂，不是說好舊事一筆勾銷嗎？** | 還原質問與憤懣語氣，修正官方漏譯的強語氣 |
| `Keep your mouth shut! I fucking saw him!` | 你給我閉嘴！我他媽的看到他了！ | **收聲！我親眼見到他的！** | 「收聲！」短促俐落，省去冗長主語與台式「閉嘴」 |
| `Trust you to cheat, Dad. Great example.` | 就知道你會作弊，老爸。好個以身作則啊。 | **就知你會出術，爸。真是好榜樣** | `cheat` →「出術」，節奏貼近香港家庭互串對白 |
| `You come into my house, take my money, and nail my wife? Are you fucking kiddin' me?` | 誰叫你進我的家、拿我的錢、上我的老婆？你他媽的在玩我嗎？ | **入我屋，收我錢，還搞我老婆？你玩我啊？** | 三段短句重排，忠實保留爆發力與反問節奏 |
| `Man, ain't nobody controlling Lamar. Not me, not you. Man, you know what, fuck the Ballas.` | 沒人管得了拉瑪，兄弟。我管不了，你也管不了。兄弟，我跟你講......去他的巴勒幫。 | **拉瑪誰也管不了。我管不了，你也管不了。巴拉斯幫？叫他們收皮吧** | 鎖定「巴拉斯幫」，以「叫他們收皮吧」代替死譯「去他的」 |
| `My brother from another mother.` | 你是我異父異母的哥哥。 | **老母不同，一樣是兄弟** | 把歐化長句收短成貼近街頭口吻的兄弟梗 |
| `What's cracking, homie?` | 怎樣，兄弟？ | **喂，老友，最近怎樣？** | 「老友」＋自然港式招呼語 |
| `Tracey, I love you, but you don't know what the fuck you're talking about.` | 我愛妳，崔西，但妳完全不知道妳自己他媽的在說什麼。 | **翠絲，我愛你，但你連自己在講甚麼鬼都不知道** | 統一「翠絲」與「你」，掃除歐化重複主語 |
| `The search engine that knows everything about you, mostly because it drives around in cars collecting all your private data.` | 這支搜尋引擎知道你的一切，因為他們開著工作車，四處收集你的私人秘密。 | **天下事未必全知，你的事它就樣樣知。畢竟它有車隊周街收集你的私隱** | 文化梗重寫：「天下事未必全知……」＋「周街收集你的私隱」 |
| `Fuck you!` | 去你的！ | **去死啦，仆街！** | 高火氣對罵轉化，嚴格避用「屌」及露骨性器官字眼 |

### 2. 系統介面、港式詞彙與專名統一（14 例）

| 類別 | 英文 | 官方原繁中 | `v1.0` 香港化 |
| :--- | :--- | :--- | :--- |
| 圖像設定 | `Sets the output resolution of the game.` | 設定遊戲的解析度。 | **設定遊戲的輸出解像度** |
| 幀率設定 | `Synchronizes rendering frame rate...` | 讓畫面播放速率與顯示器更新頻率同步…… | **讓渲染幀率與顯示器的更新頻率同步，減少畫面撕裂** |
| 操作裝置 | `Controller` | 控制器 | **手掣**（保留魚雷／號誌／警報控制器等世界物件不誤傷） |
| 場所詞彙 | `Nightclub` | 夜店 | **夜總會** |
| 物件／動作 | `photo` / `take out` | 照片 / 幹掉 | **相片** / **除掉** |
| 主角譯名 | `Trevor` / `Franklin` / `Michael` | 崔佛 / 富蘭克林 / 麥可 | **崔利華（老崔）** / **法蘭克林（小法）** / **米高** |
| 配角／組織 | `Lamar` / `Merryweather` | 拉瑪 / 梅利威瑟 | **拉瑪** / **梅利韋瑟** |
| 地標地名 | `Vinewood Hills` / `Blaine County` / `Vespucci Beach` | 好麥塢山 / 布雷恩郡 / 威斯普奇海灘 | **維恩活山** / **布連郡** / **威斯普奇海灘** |

---

## 安裝與還原（EXE / BAT 兩種版本擇一即可）

請先從 [GitHub Releases (`v1.0`)](https://github.com/softshrimp/gtav-zh-hk/releases/tag/v1.0) 下載，並確認已完全退出遊戲：

1. **前置需求（本語言包不含第三方載入器，須自行放置於遊戲根目錄 `GTA5_Enhanced.exe` 同層）**：
   - 支援 GTA V Enhanced 的 ASI Loader（例如 `xinput1_4.dll`）。
   - 開源 [`RageOpenV.asi`](https://github.com/Chiheb-Bacha/RageOpenV)（建議選用 `RageOpenV_MoreLogs\RageOpenV.asi`）。
2. **選擇安裝檔（二選一）**：
   - **EXE 圖形安裝版（推薦）**：執行 `GTAV-Enhanced-zhHK-Setup-1.0.exe`（內建原創港式圖示與使用條款確認介面），確認遊戲目錄、**閱讀並勾選同意使用條款及免責聲明（TOS）**後按「**安裝 1.0**」（隨時可按「**還原原版／移除補丁**」一鍵還原）。
   - **BAT 腳本便攜版**：解壓 `GTAV-Enhanced-zhHK-1.0-portable.zip` 後執行 `Install.bat`（還原請執行 `Uninstall.bat`）。
3. **運作原理與原版保護**：
   - 內附 `GTAVHKP1` 512-byte 區塊差量補丁（合計約 `9.97 MB`），安裝時以**唯讀模式**驗證本機原版 Core 3 RPF（`update\update2.rpf`、`x64b.rpf`、`update\update.rpf`）SHA-256，僅將成品寫入 `mods\` 並設定 `args.txt` 與 `RageOpenV.ini`；**絕不修改原版 RPF，亦不會自動啟動遊戲**。

---

## 儲存庫主要目錄結構

- `assets/`：`README` 封面圖（`readme-cover-zh-hk.png`）與統計圖表（`statistics-v1.0-overview.png`）。
- `config/`：本地化規則與覆寫表（`overrides_v100.json`、`overrides_register_020.json`、`overrides_semantic.json`、`overrides_full_corpus.json`、`overrides_manual.json`、`glossary_names.json`、`glossary_terms.json`、`particle_rules.json`、`punctuation_rules.json`）。
- `installer/` & `build.ps1`：安裝程式原始碼（`Setup.cs`、`InstallCore.ps1`、`app.ico`、`app.manifest` 與一鍵建置腳本）。
- `tools/`：`.gxt2`/`.oxt` 編解碼（`gxt2.py`）、本地化引擎（`localize.py`）、7-Gate QA（`verify.py`）、字型碼位解析（`parse_gfx_fonts.py`）、差量補丁建置（`build_hkp_patch.py`）、圖示／封面產生器（`make_installer_icon.py`、`make_readme_assets.py`）及還原腳本（`uninstall_enhanced_mods.ps1`）。
- `tests/`：`test_gxt2.py` 與 `test_pipeline.py` 單元測試。
- `data/`：`real_font_glyphs.json`、`glyph_inventory.json` 與各階段 QA 帳冊（不含原版遊戲文本或金鑰）。
- 詳見 [`COMPATIBILITY.md`](COMPATIBILITY.md)、[`VALIDATION.md`](VALIDATION.md)、[`CHANGELOG.md`](CHANGELOG.md) 與 [`RIGHTS.md`](RIGHTS.md)。
