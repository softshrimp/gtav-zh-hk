#!/usr/bin/env python3
"""Deep corpus, glyph, control-code, entity, and vocabulary audit for GTA V zh-HK."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from gxt2 import read_gxt2_file, read_oxt  # noqa: E402


UPSTREAM = ROOT / "data" / "upstream"
LOLLOLONG = UPSTREAM / "lollolong-gxt2"
CNDUB = UPSTREAM / "gtav-cndub"
LEDGER_DIR = ROOT / "data" / "ledger"


CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
TILDE_TAG_RE = re.compile(r"~[^~\r\n]+~")
ANGLE_TAG_RE = re.compile(r"<[^>\r\n]+>")
TRAILING_TAGS_RE = re.compile(r"(?:~[^~\r\n]+~|\s)+$")
EN_PROPER_RE = re.compile(r"\b([A-Z][a-z]{2,}(?:\s+[A-Z][a-z]{2,}){0,2})\b")

EN_STOPWORDS = {
    "The", "This", "That", "There", "Here", "What", "When", "Where", "Which", "Who",
    "Why", "How", "You", "Your", "They", "Their", "Them", "We", "Our", "She", "Her",
    "His", "Him", "And", "But", "For", "With", "From", "Into", "Out", "Over", "Under",
    "Just", "Only", "Now", "Then", "Well", "Yeah", "Yes", "Hey", "Man", "Dude", "Bro",
    "Come", "Look", "Wait", "Stop", "Hold", "Keep", "Take", "Make", "Give", "Tell",
    "Let", "Get", "Got", "Going", "Gonna", "Want", "Need", "Know", "Think", "See",
    "Say", "Said", "Don", "Didn", "Can", "Won", "Wouldn", "Should", "Could", "Have",
    "Has", "Had", "Are", "Were", "Was", "Will", "Would", "All", "Some", "Any", "Not",
    "One", "Two", "Three", "Four", "Five", "First", "Next", "Last", "Back", "Down",
    "Right", "Left", "Good", "Great", "Nice", "Okay", "Sure", "Please", "Thanks",
    "Sorry", "Hello", "Shit", "Fuck", "Damn", "Hell", "God", "Jesus", "Christ",
    "Press", "Use", "Move", "Drive", "Shoot", "Kill", "Find", "Follow", "Enter",
    "Exit", "Select", "Cancel", "Return", "Continue", "Start", "Play", "Mission",
    "Player", "Players", "Online", "Story", "Mode", "Menu", "Map", "Radar",
    "Vehicle", "Weapon", "Weapons", "Money", "Cash", "Time", "Area", "Location",
    "Target", "Targets", "Enemy", "Enemies", "Friend", "Friends", "Crew", "Team",
    "Police", "Cops", "Wanted", "Level", "Rank", "Job", "Jobs", "Heist", "Setup",
    "Race", "Races", "Deathmatch", "Survival", "Parachute", "Golf", "Tennis",
    "Health", "Armor", "Ammo", "Cash", "RP", "GTA", "Grand", "Theft", "Auto",
    "New", "Old", "Big", "Little", "High", "Low", "Full", "Free", "Open", "Close",
    "Check", "Watch", "Stay", "Leave", "Reach", "Destroy", "Steal", "Deliver",
    "Collect", "Protect", "Escape", "Lose", "Gain", "Buy", "Sell", "Equip",
    "Change", "Set", "Enable", "Disable", "Show", "Hide", "Toggle", "Switch",
    "Head", "Body", "Car", "Truck", "Bike", "Boat", "Plane", "Heli", "Helicopter",
    "Phone", "Text", "Email", "Camera", "Radio", "Music", "Sound", "Audio",
    "Display", "Graphics", "Controls", "Settings", "Save", "Load", "Quit",
}

WATCHLIST_GLYPHS = list(dict.fromkeys(
    "裏着掣炮甩滅臘杜華渣占翠絲馬田荷活甚繫託衛啟峰群卻溫真直值夠煙麵匯佔徵製範歷髮藉隻鬆"
    "柏嘉露蓮史葛尼祖畢特姬蒂雲遜謝拉維佐治弗洛伊德薩庫贊列迪聖達菲斯托蒙施朗博坦莫帕韋豪域波"
    "曹班咸懸崖邨署麥崔佛富蘭克林萊斯特拉瑪布戴史提溫西門馬丁派翠西亞所羅門韋德黛莫莉"
    "塔妮莎丹妮童雅巴瑞貝弗利奈傑爾茉德多姆雷茲羅費藍德法比恩克里斯佩琪帕維爾魯比奧"
    "阿嘉莎文森東尼傑拉德布魯斯洛聖都安地列斯布萊恩郡好麥塢佩羅威斯普奇佩立托桑庫多"
    "奇力耶德羅克福德葛羅夫張伯倫戴維斯草莓蘭喬霍伊克伯頓里奇曼丘馬什葡萄籽揚克頓佩里克"
    "自由城罪惡巴勒維戈斯梅利威瑟花園武裝國度改車王"
    "嘅咗唔係咁啲喺嘢佢哋冇畀嚟睇講諗搵問屋企車房差館佬條友"
    "錶咪檔掣泊軚盤波箱煞車油門尾箱車頭蓋倒後鏡安全帶頭盔電單車貨車客貨車私家車的士巴士港鐵升降機冬甩即食麵鎖匙疑犯滅聲器激光導彈解像度手掣紋理幀數碼智能軟件硬件網絡螢幕帳戶計劃甚麼"
))

CHARACTER_CHECKS = [
    ("Michael", ["Michael"], ["麥可", "邁克爾", "麦克"]),
    ("De Santa", ["De Santa", "Santa"], ["迪聖塔", "德桑塔"]),
    ("Trevor", ["Trevor"], ["崔佛", "老崔"]),
    ("Philips", ["Philips"], ["菲利普", "菲利普斯"]),
    ("Franklin", ["Franklin"], ["富蘭克林", "小富"]),
    ("Clinton", ["Clinton"], ["克林頓", "克林顿"]),
    ("Lester", ["Lester"], ["萊斯特", "莱斯特"]),
    ("Lamar", ["Lamar"], ["拉瑪", "拉马尔"]),
    ("Brad", ["Brad"], ["布萊德", "布莱德", "小布"]),
    ("Amanda", ["Amanda"], ["亞曼達", "阿曼达"]),
    ("Jimmy", ["Jimmy"], ["吉米"]),
    ("Tracey", ["Tracey"], ["崔西"]),
    ("Dave Norton / Dave", ["Dave", "Davey"], ["戴夫", "戴維"]),
    ("Steve Haines / Steve", ["Steve", "Haines"], ["史提夫", "史帝夫", "史蒂夫", "海因斯"]),
    ("Devin Weston / Devin", ["Devin", "Weston"], ["德溫", "德温", "韋斯頓", "韦斯顿"]),
    ("Simeon", ["Simeon", "Yetarian"], ["西門", "西蒙", "葉塔瑞安"]),
    ("Martin Madrazo / Martin", ["Martin", "Madrazo"], ["馬丁", "马丁", "瑪德拉索", "马德拉索"]),
    ("Patricia", ["Patricia"], ["派翠西亞", "帕特里夏"]),
    ("Solomon", ["Solomon", "Richards"], ["所羅門", "理查茲"]),
    ("Ron", ["Ron", "Jakowski"], ["小羅", "羅恩", "罗恩"]),
    ("Wade", ["Wade"], ["韋德", "韦德"]),
    ("Floyd", ["Floyd"], ["佛洛伊德", "弗洛伊德"]),
    ("Debra", ["Debra"], ["黛布拉"]),
    ("Molly", ["Molly"], ["莫莉"]),
    ("Stretch", ["Stretch"], ["史崔奇", "斯特里奇"]),
    ("Tanisha", ["Tanisha"], ["塔妮莎"]),
    ("Denise", ["Denise"], ["丹妮絲", "丹妮丝"]),
    ("Tonya", ["Tonya"], ["童雅", "托妮亞", "托尼亚"]),
    ("Barry", ["Barry"], ["巴瑞"]),
    ("Beverly", ["Beverly"], ["貝弗利", "贝弗利"]),
    ("Nigel", ["Nigel"], ["奈傑爾", "奈杰尔"]),
    ("Maude", ["Maude"], ["茉德", "莫德"]),
    ("Dom", ["Dom", "Beasley"], ["多姆"]),
    ("Lazlow", ["Lazlow"], ["雷茲羅", "拉茲洛", "拉兹洛"]),
    ("Friedlander", ["Friedlander"], ["費藍德", "弗里德蘭德"]),
    ("Fabien", ["Fabien"], ["法比恩"]),
    ("Cris Formage / Cris", ["Cris", "Formage"], ["克里斯", "弗馬奇"]),
    ("Paige", ["Paige"], ["佩琪", "佩奇"]),
    ("Pavel", ["Pavel"], ["帕維爾", "帕维尔"]),
    ("El Rubio", ["El Rubio", "Rubio"], ["魯比奧", "卢比奥"]),
    ("Agatha", ["Agatha"], ["阿嘉莎", "阿加莎"]),
    ("Vincent", ["Vincent"], ["文森", "文森特"]),
    ("Tony Prince / Gay Tony", ["Tony"], ["東尼", "托尼"]),
    ("Gerald", ["Gerald"], ["傑拉德", "杰拉德"]),
    ("Brucie", ["Brucie"], ["布魯斯", "布鲁斯"]),
    ("Chop", ["Chop"], ["小查", "查普"]),
    ("Wei Cheng / Tao Cheng", ["Cheng"], ["陳偉", "陳陶", "陳"]),
    ("Stretch / Harold", ["Harold"], ["哈羅德"]),
    ("Hao", ["Hao"], ["阿浩", "浩"]),
    ("Marnie", ["Marnie"], ["瑪妮"]),
    ("Mary-Ann", ["Mary-Ann", "Mary Ann"], ["瑪麗安", "瑪麗-安"]),
    ("Cletus", ["Cletus"], ["克萊圖斯", "克莱图斯"]),
    ("Josh", ["Josh"], ["喬許", "乔希"]),
    ("Mrs. Thornhill", ["Thornhill"], ["索恩希爾"]),
    ("Omega", ["Omega"], ["歐米茄", "奥米加"]),
    ("Dreyfuss", ["Dreyfuss"], ["德雷福斯"]),
    ("Abigail", ["Abigail"], ["艾比蓋爾", "阿比盖尔"]),
    ("Lester Crest", ["Crest"], ["克雷斯特"]),
    ("Andreas Sanchez", ["Sanchez"], ["桑切斯"]),
    ("Tao", ["Tao"], ["陳陶", "陶"]),
    ("Chef", ["Chef"], ["大廚"]),
    ("Packie", ["Packie", "McReary"], ["帕奇", "麥克雷里"]),
    ("Taliana", ["Taliana"], ["塔利亞納", "塔莉亞納"]),
    ("Karim", ["Karim"], ["卡里姆"]),
    ("Rickie", ["Rickie"], ["瑞奇", "里奇"]),
    ("Eddie Toh", ["Eddie"], ["艾迪"]),
    ("Norm Richards", ["Norm"], ["諾姆"]),
    ("Daryl Johns", ["Daryl"], ["達瑞爾"]),
    ("Hugh Welsh", ["Welsh"], ["韋爾什"]),
    ("Gustavo", ["Gustavo"], ["古斯塔沃"]),
    ("Impotent Rage", ["Impotent Rage"], ["無能狂怒超人"]),
    ("Republican Space Rangers", ["Republican Space Rangers"], ["共和黨太空遊騎兵"]),
    ("Kifflom", ["Kifflom"], ["基夫隆"]),
    ("Epsilon", ["Epsilon"], ["艾普西隆"]),
    ("Mors Mutual", ["Mors Mutual"], ["共濟保險", "摩斯互助"]),
    ("Agent 14", ["Agent 14"], ["14號探員", "14 號探員"]),
    ("Avon Hertz", ["Avon", "Hertz"], ["埃文", "赫茲"]),
    ("Cliffford", ["Cliffford"], ["克里福德"]),
    ("Bogdan", ["Bogdan"], ["波格丹"]),
    ("Ms. Baker", ["Baker"], ["貝克"]),
    ("Thornton Duggan", ["Duggan"], ["杜根"]),
    ("Georgina Cheng", ["Georgina"], ["陳喬治娜", "喬治娜"]),
    ("Mini Madrazo", ["Mini Madrazo"], ["小馬德拉索"]),
    ("Sessanta", ["Sessanta"], ["塞桑塔"]),
    ("KDJ / Moodymann", ["Moodymann", "KDJ"], ["穆迪曼"]),
    ("Imani", ["Imani"], ["伊瑪尼"]),
    ("Dax", ["Dax"], ["達克斯"]),
    ("Luchadora", ["Luchadora"], ["盧恰多拉"]),
    ("Yusuf Amir", ["Yusuf", "Amir"], ["優素福", "阿米爾"]),
    ("Jamal", ["Jamal"], ["賈馬爾"]),
]

PLACE_ORG_CHECKS = [
    ("Los Santos", ["Los Santos"], ["洛聖都", "洛圣都"]),
    ("San Andreas", ["San Andreas"], ["聖安地列斯", "圣安地列斯"]),
    ("Blaine County", ["Blaine County"], ["布萊恩郡", "布莱恩县"]),
    ("Vinewood", ["Vinewood"], ["好麥塢", "好麦坞"]),
    ("Del Perro", ["Del Perro"], ["佩羅", "佩罗"]),
    ("Vespucci", ["Vespucci"], ["威斯普奇"]),
    ("Paleto Bay", ["Paleto"], ["佩立托", "佩里托"]),
    ("Sandy Shores", ["Sandy Shores"], ["沙灘海岸", "沙滩海岸"]),
    ("Fort Zancudo", ["Zancudo"], ["桑庫多", "桑库多"]),
    ("Mount Chiliad", ["Chiliad"], ["奇力耶德", "乞力耶德"]),
    ("Rockford Hills", ["Rockford"], ["羅克福德", "罗克福德"]),
    ("Grove Street", ["Grove Street", "Grove St"], ["葛羅夫街", "格罗夫街"]),
    ("Chamberlain Hills", ["Chamberlain"], ["張伯倫", "张伯伦"]),
    ("Davis", ["Davis"], ["戴維斯", "戴维斯"]),
    ("Strawberry", ["Strawberry"], ["草莓", "草莓區"]),
    ("Rancho", ["Rancho"], ["蘭喬", "兰乔"]),
    ("Hawick", ["Hawick"], ["霍伊克"]),
    ("Burton", ["Burton"], ["伯頓", "伯顿"]),
    ("Richman", ["Richman"], ["里奇曼"]),
    ("Chumash", ["Chumash"], ["丘馬什", "丘马什"]),
    ("Grapeseed", ["Grapeseed"], ["葡萄籽"]),
    ("North Yankton", ["North Yankton", "Yankton"], ["北揚克頓", "北扬克顿", "揚克頓"]),
    ("Ludendorff", ["Ludendorff"], ["魯登道夫", "卢登道夫"]),
    ("Cayo Perico", ["Cayo Perico", "Perico"], ["佩里克", "佩里科"]),
    ("Liberty City", ["Liberty City"], ["自由城", "自由市"]),
    ("Vice City", ["Vice City"], ["罪惡城市", "罪惡都市", "罪恶都市"]),
    ("Mirror Park", ["Mirror Park"], ["鏡子公園", "密爾公園", "米罗公园"]),
    ("La Mesa", ["La Mesa"], ["拉梅薩", "拉梅萨"]),
    ("Cypress Flats", ["Cypress Flats"], ["柏樹坪", "柏树平地"]),
    ("El Burro", ["El Burro"], ["布羅高地", "埃尔布罗"]),
    ("Elysian Island", ["Elysian"], ["天堂島", "伊利西亞"]),
    ("Terminal", ["Terminal"], ["碼頭區", "航站區", "貨運站"]),
    ("Alamo Sea", ["Alamo Sea"], ["阿拉莫海"]),
    ("Tongva", ["Tongva"], ["通瓦"]),
    ("Tataviam", ["Tataviam"], ["塔塔維昂"]),
    ("Raton Canyon", ["Raton Canyon"], ["雷通峽谷"]),
    ("Zancudo River", ["Zancudo River"], ["桑庫多河"]),
    ("Pacific Bluffs", ["Pacific Bluffs"], ["太平洋懸崖", "太平洋峭壁"]),
    ("Morningwood", ["Morningwood"], ["晨塢", "早安塢"]),
    ("Little Seoul", ["Little Seoul"], ["小首爾", "小首尔"]),
    ("Kortz Center", ["Kortz"], ["科茨中心"]),
    ("Galileo Observatory", ["Galileo"], ["伽利略"]),
    ("Ballas", ["Ballas"], ["巴勒幫", "巴拉斯"]),
    ("Vagos", ["Vagos"], ["維戈斯", "瓦戈斯"]),
    ("Families", ["Families"], ["家族幫", "張伯倫幫"]),
    ("Lost MC", ["Lost MC", "The Lost"], ["失落摩托車", "失落幫"]),
    ("Merryweather", ["Merryweather"], ["梅利威瑟", "梅里威瑟"]),
    ("FIB", ["FIB"], ["FIB"]),
    ("IAA", ["IAA"], ["IAA"]),
    ("LSPD", ["LSPD"], ["洛聖都警局", "LSPD"]),
    ("Maze Bank", ["Maze Bank"], ["花園銀行", "花园银行"]),
    ("Ammu-Nation", ["Ammu-Nation"], ["武裝國度", "武装国度"]),
    ("Los Santos Customs", ["Los Santos Customs", "LS Customs"], ["洛聖都改車王", "改車王"]),
    ("Lifeinvader", ["Lifeinvader"], ["Lifeinvader", "生活入侵者"]),
    ("Bleeter", ["Bleeter"], ["Bleeter", "嘀嘀"]),
    ("Dynasty 8", ["Dynasty 8"], ["王朝 8", "王朝8"]),
    ("Ponsonbys", ["Ponsonbys"], ["龐森比", "庞森比"]),
    ("Suburban", ["Suburban"], ["郊區服飾", "沙班"]),
    ("Binco", ["Binco"], ["賓可", "宾可"]),
    ("Vanilla Unicorn", ["Vanilla Unicorn"], ["香草獨角獸"]),
    ("Diamond Casino", ["Diamond Casino", "The Diamond"], ["鑽石賭場", "钻石赌场"]),
    ("Weazel News", ["Weazel"], ["威索新聞", "威瑟爾"]),
    ("Sprunk", ["Sprunk"], ["斯普朗克", "思樂牌"]),
    ("eCola", ["eCola"], ["eCola", "易可樂"]),
    ("Pißwasser", ["Pißwasser", "Pisswasser"], ["Pißwasser", "尿啤"]),
    ("Redwood", ["Redwood"], ["紅木"]),
    ("Cluckin' Bell", ["Cluckin"], ["噹噹鐘", "喀嚓鐘"]),
    ("Burger Shot", ["Burger Shot"], ["吃得飽漢堡", "漢堡王"]),
    ("Up-n-Atom", ["Up-n-Atom"], ["原子堡"]),
    ("Bean Machine", ["Bean Machine"], ["咖啡豆機", "豆機"]),
    ("gruppe sechs", ["Gruppe Sechs"], ["古倍科技", "六人行"]),
    ("Union Depository", ["Union Depository"], ["聯合儲蓄"]),
    ("Humane Labs", ["Humane Labs"], ["人道研究實驗室", "人道實驗室"]),
    ("Bolingbroke", ["Bolingbroke"], ["博林布魯克"]),
    ("Lombank", ["Lombank"], ["隆班克", "花園銀行西", "倫邦克"]),
    ("Arcadius", ["Arcadius"], ["阿卡狄斯"]),
]

TW_SC_VOCAB_LIST = [
    # Modern-Warfare-HK & AC-BF pairs
    ("品質", "質素"),
    ("硬體", "硬件"),
    ("軟體", "軟件"),
    ("網路", "網絡"),
    ("螢幕", "屏幕"),
    ("解析度", "解像度"),
    ("材質", "紋理"),
    ("作業系統", "操作系統"),
    ("家庭劇院", "家庭影院"),
    ("標竿測試", "效能測試"),
    ("雷射", "激光"),
    ("飛彈", "導彈"),
    ("卡車", "貨車"),
    ("摩托車", "電單車"),
    ("機車", "電單車"),
    ("轎車", "私家車"),
    ("廂型車", "客貨車"),
    ("電梯", "升降機"),
    ("泡麵", "即食麵"),
    ("甜甜圈", "冬甩"),
    ("鑰匙", "鎖匙"),
    ("嫌犯", "疑犯"),
    ("消音器", "滅聲器"),
    ("鐵軌", "路軌"),
    ("菜鳥", "新仔"),
    ("公尺", "米"),
    ("帳號", "帳戶"),
    ("畫格", "幀"),
    ("數位", "數碼"),
    ("智慧", "智能"),
    ("控制器", "手掣"),
    ("菁英", "精英"),
    ("蒐集", "收集"),
    # Orthography
    ("什麼", "甚麼"),
    ("裡", "裏"),
    ("著", "着"),
    ("砲", "炮"),
    ("計畫", "計劃"),
    # GTA V & SCtoTCHK specific
    ("計程車", "的士"),
    ("出租車", "的士"),
    ("公車", "巴士"),
    ("公車站", "巴士站"),
    ("公車總站", "巴士總站"),
    ("地鐵", "港鐵/地鐵"),
    ("直升機", "直升機/直昇機"),
    ("直昇機", "直升機"),
    ("腳踏車", "單車"),
    ("自行車", "單車"),
    ("拖吊車", "拖車"),
    ("休旅車", "越野車/SUV"),
    ("跑車", "跑車"),
    ("警局", "警署/警局"),
    ("警察局", "警署"),
    ("手榴彈", "手榴彈"),
    ("散彈槍", "霰彈槍"),
    ("狙擊槍", "狙擊步槍/狙擊槍"),
    ("記憶體", "記憶體"),
    ("顯示卡", "顯示卡"),
    ("滑鼠", "滑鼠"),
    ("鍵盤", "鍵盤"),
    ("類比搖桿", "搖桿/冬菇"),
    ("搖桿", "手掣/搖桿"),
    ("反鋸齒", "抗鋸齒"),
    ("全螢幕", "全屏幕"),
    ("視窗", "視窗"),
    ("預設", "預設"),
    ("設定", "設定"),
    ("存檔", "儲存進度/存檔"),
    ("載入", "載入"),
    ("資訊", "資料/資訊"),
    ("訊息", "訊息"),
    ("簡訊", "短訊"),
    ("電子郵件", "電郵"),
    ("連絡人", "聯絡人"),
    ("聯絡人", "聯絡人"),
    ("影片", "影片"),
    ("照片", "相片"),
    ("照相機", "相機"),
    ("起司", "芝士"),
    ("馬鈴薯", "薯仔"),
    ("培根", "煙肉"),
    ("三明治", "三文治"),
    ("披薩", "薄餅"),
    ("漢堡", "漢堡包/漢堡"),
    ("冰淇淋", "雪糕"),
    ("咖啡廳", "咖啡店"),
    ("便利商店", "便利店"),
    ("加油站", "油站"),
    ("停車場", "停車場"),
    ("醫院", "醫院"),
    ("酒吧", "酒吧"),
    ("夜總會", "夜店"),
    ("舞廳", "夜店/舞廳"),
    ("脫衣舞俱樂部", "脫衣舞會所/夜店"),
    ("幫派", "幫派"),
    ("伙計", "夥計"),
    ("夥計", "夥計"),
    ("媽的", "該死/粗口檢查"),
    ("王八蛋", "混蛋"),
    ("老兄", "老兄/兄弟"),
    ("小弟", "手下/細佬檢查"),
    ("駕照", "駕駛執照/車牌"),
    ("車牌", "車牌"),
    ("垃圾車", "垃圾車"),
    ("救護車", "救護車"),
    ("消防車", "消防車"),
    ("大麻", "大麻"),
    ("古柯鹼", "可卡因"),
    ("海洛因", "海洛英"),
    ("保鑣", "保鑣"),
    ("警衛", "保安員/警衛"),
    ("保安", "保安"),
    ("台灣", "台灣/檢視"),
    ("臺灣", "臺灣/檢視"),
    ("部落格", "網誌"),
    ("網站", "網站"),
    ("瀏覽器", "瀏覽器"),
    ("伺服器", "伺服器"),
    ("線上", "線上"),
    ("離線", "離線"),
    ("連線", "連線"),
    ("斷線", "斷線"),
    ("透過", "透過"),
    ("通過", "經/透過/通過檢查"),
    ("聯絡", "聯絡"),
    ("聯繫", "聯繫"),
    ("联系", "聯繫(簡體殘留)"),
    ("范圍", "範圍(錯字)"),
    ("后", "後/后檢查"),
    ("台", "台/臺檢查"),
    ("臺", "臺/台檢查"),
    ("週", "周/週檢查"),
    ("線", "線"),
    ("夠", "夠"),
    ("麵", "麵"),
    ("為", "為"),
]


def is_cjk(text: str) -> bool:
    return bool(CJK_RE.search(text))


def strip_trailing_tags_and_spaces(text: str) -> str:
    return TRAILING_TAGS_RE.sub("", text)


def ends_with_period_candidate(text: str) -> tuple[bool, str]:
    core = strip_trailing_tags_and_spaces(text)
    if not core:
        return False, "empty"
    if core.endswith("。"):
        return True, "bare_period"
    for closer in ("」", "』", "）", "］", ")", "]", '"', "”", "’"):
        if core.endswith("。" + closer):
            return True, f"period_before_{closer}"
    return False, "no"


def main() -> None:
    LEDGER_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Compare global sources
    l_cn = read_gxt2_file(LOLLOLONG / "text" / "chinese_rel" / "global.gxt2")
    l_sc = read_gxt2_file(LOLLOLONG / "text" / "chinesesimp_rel" / "global.gxt2")
    l_en = read_gxt2_file(LOLLOLONG / "text" / "american_rel" / "global.gxt2")

    _, k_cn = read_oxt(CNDUB / "subtitles" / "cn" / "global.oxt")
    _, k_sc = read_oxt(CNDUB / "subtitles" / "cnsim" / "global.oxt")
    _, k_en = read_oxt(CNDUB / "subtitles" / "en" / "global.oxt")

    l_hashes = set(l_cn)
    k_hashes = set(k_cn)
    only_l = sorted(l_hashes - k_hashes)
    only_k = sorted(k_hashes - l_hashes)
    both = sorted(l_hashes & k_hashes)
    diff_text = [h for h in both if l_cn[h] != k_cn[h]]

    global_comparison = {
        "lollolong_chinese_rel_count": len(l_cn),
        "lollolong_chinesesimp_rel_count": len(l_sc),
        "lollolong_american_rel_count": len(l_en),
        "cndub_cn_global_count": len(k_cn),
        "cndub_cnsim_global_count": len(k_sc),
        "cndub_en_global_count": len(k_en),
        "intersection_count": len(both),
        "only_in_lollolong_count": len(only_l),
        "only_in_cndub_count": len(only_k),
        "same_hash_diff_text_count": len(diff_text),
        "only_in_lollolong_samples": [
            {
                "hash": f"0x{h:08X}",
                "tw": l_cn.get(h, ""),
                "en": l_en.get(h, ""),
                "sc": l_sc.get(h, ""),
            }
            for h in only_l[:10]
        ],
        "only_in_cndub_samples": [
            {
                "hash": f"0x{h:08X}",
                "tw": k_cn.get(h, ""),
                "en": k_en.get(h, ""),
                "sc": k_sc.get(h, ""),
            }
            for h in only_k[:10]
        ],
        "same_hash_diff_text_samples": [
            {
                "hash": f"0x{h:08X}",
                "lollolong_tw": l_cn.get(h, ""),
                "cndub_tw": k_cn.get(h, ""),
                "en": l_en.get(h, "") or k_en.get(h, ""),
            }
            for h in diff_text[:15]
        ],
    }

    # Build unified base corpus (609 files): use lollolong global + any cndub-only keys for global, and cndub for other 608 files
    oxt_files = sorted(p.name for p in (CNDUB / "subtitles" / "cn").glob("*.oxt"))

    total_entries = 0
    cjk_entries = 0
    non_cjk_entries = 0
    empty_entries = 0
    period_hits = 0
    period_kinds = Counter()
    period_samples = defaultdict(list)

    tilde_tags = Counter()
    angle_tags = Counter()
    mu_count = 0
    all_chars = Counter()
    global_chars = Counter()
    mission_chars = Counter()

    # Load all aligned records for entity/vocab audit
    aligned_records: list[tuple[str, int, str, str, str]] = []

    # First global merged
    global_merged_hashes = sorted(set(l_cn) | set(k_cn))
    for h in global_merged_hashes:
        tw = l_cn[h] if h in l_cn else k_cn[h]
        en = l_en.get(h) or k_en.get(h, "")
        sc = l_sc.get(h) or k_sc.get(h, "")
        aligned_records.append(("global.gxt2", h, tw, en, sc))

    # Other 608 files
    for fname in oxt_files:
        if fname == "global.oxt":
            continue
        _, cn_map = read_oxt(CNDUB / "subtitles" / "cn" / fname)
        _, en_map = read_oxt(CNDUB / "subtitles" / "en" / fname)
        _, sc_map = read_oxt(CNDUB / "subtitles" / "cnsim" / fname)
        for h, tw in cn_map.items():
            aligned_records.append((fname, h, tw, en_map.get(h, ""), sc_map.get(h, "")))

    multi_sentence_with_trailing_period_samples = []
    newline_with_trailing_period_samples = []
    ellipsis_samples = []
    quoted_period_samples = []

    en_proper_counter = Counter()
    en_proper_examples = defaultdict(list)

    for fname, h, tw, en, sc in aligned_records:
        total_entries += 1
        if not tw:
            empty_entries += 1

        is_global = fname == "global.gxt2"
        for ch in tw:
            all_chars[ch] += 1
            if is_global:
                global_chars[ch] += 1
            else:
                mission_chars[ch] += 1

        if is_cjk(tw):
            cjk_entries += 1
            has_p, p_kind = ends_with_period_candidate(tw)
            if has_p:
                period_hits += 1
                period_kinds[p_kind] += 1
                if len(period_samples[p_kind]) < 5:
                    period_samples[p_kind].append({"file": fname, "hash": f"0x{h:08X}", "tw": tw, "en": en})
                core = strip_trailing_tags_and_spaces(tw)
                if core.count("。") >= 2 and len(multi_sentence_with_trailing_period_samples) < 8:
                    multi_sentence_with_trailing_period_samples.append({"file": fname, "hash": f"0x{h:08X}", "tw": tw})
                if "~n~" in tw and len(newline_with_trailing_period_samples) < 8:
                    newline_with_trailing_period_samples.append({"file": fname, "hash": f"0x{h:08X}", "tw": tw})
                if p_kind != "bare_period" and len(quoted_period_samples) < 8:
                    quoted_period_samples.append({"file": fname, "hash": f"0x{h:08X}", "tw": tw})
            if ("……" in tw or "..." in tw) and len(ellipsis_samples) < 6:
                ellipsis_samples.append({"file": fname, "hash": f"0x{h:08X}", "tw": tw})
        else:
            non_cjk_entries += 1

        for tag in TILDE_TAG_RE.findall(tw):
            tilde_tags[tag] += 1
        for tag in ANGLE_TAG_RE.findall(tw):
            angle_tags[tag] += 1
        mu_count += tw.count("\u00b5")

        if is_cjk(tw) and en:
            for m in EN_PROPER_RE.finditer(en):
                phrase = m.group(1)
                words = phrase.split()
                if all(w in EN_STOPWORDS for w in words):
                    continue
                if words[0] in EN_STOPWORDS and len(words) == 1:
                    continue
                en_proper_counter[phrase] += 1
                if len(en_proper_examples[phrase]) < 2:
                    en_proper_examples[phrase].append({
                        "file": fname,
                        "hash": f"0x{h:08X}",
                        "en": en[:160],
                        "tw": tw[:160],
                        "sc": sc[:160],
                    })

    # Glyph inventory check
    official_char_set = set(all_chars.keys())
    watchlist_results = []
    present_watchlist = []
    missing_watchlist = []
    for ch in WATCHLIST_GLYPHS:
        cnt_all = all_chars.get(ch, 0)
        in_global = global_chars.get(ch, 0)
        in_mission = mission_chars.get(ch, 0)
        entry = {
            "char": ch,
            "codepoint": f"U+{ord(ch):04X}",
            "present": ch in official_char_set,
            "total_count": cnt_all,
            "global_count": in_global,
            "mission_count": in_mission,
        }
        watchlist_results.append(entry)
        if ch in official_char_set:
            present_watchlist.append(ch)
        else:
            missing_watchlist.append(ch)

    glyph_inventory = {
        "total_unique_chars_official_tw": len(official_char_set),
        "total_unique_cjk_chars_official_tw": sum(1 for ch in official_char_set if CJK_RE.match(ch)),
        "watchlist_checked_count": len(WATCHLIST_GLYPHS),
        "watchlist_present_count": len(present_watchlist),
        "watchlist_missing_count": len(missing_watchlist),
        "missing_watchlist_chars": missing_watchlist,
        "watchlist_details": watchlist_results,
        "all_official_chars_sorted": "".join(sorted(official_char_set)),
    }

    # Entity scan helper
    def scan_entity_group(spec_list):
        out = []
        for canonical, en_terms, zh_terms in spec_list:
            en_pats = [re.compile(r"\b" + re.escape(t) + r"\b", re.IGNORECASE) for t in en_terms]
            zh_pats = [re.compile(re.escape(t)) for t in zh_terms]
            en_hits = 0
            tw_hits = 0
            sc_hits = 0
            samples = []
            tw_variants = Counter()
            for fname, h, tw, en, sc in aligned_records:
                if not is_cjk(tw):
                    continue
                hit_en = any(p.search(en) for p in en_pats) if en else False
                hit_tw = any(p.search(tw) for p in zh_pats)
                hit_sc = any(p.search(sc) for p in zh_pats) if sc else False
                if hit_en:
                    en_hits += 1
                if hit_tw:
                    tw_hits += 1
                    for zt, zp in zip(zh_terms, zh_pats):
                        if zp.search(tw):
                            tw_variants[zt] += 1
                if hit_sc:
                    sc_hits += 1
                if (hit_en or hit_tw) and len(samples) < 2:
                    samples.append({
                        "file": fname,
                        "hash": f"0x{h:08X}",
                        "en": en[:180],
                        "tw": tw[:180],
                        "sc": sc[:180],
                    })
            out.append({
                "name": canonical,
                "en_terms": en_terms,
                "zh_terms": zh_terms,
                "en_hits": en_hits,
                "tw_hits": tw_hits,
                "sc_hits": sc_hits,
                "tw_variant_counts": dict(tw_variants),
                "samples": samples,
            })
        return out

    character_stats = scan_entity_group(CHARACTER_CHECKS)
    place_org_stats = scan_entity_group(PLACE_ORG_CHECKS)

    # TW/SC vocab hit frequency
    vocab_stats = []
    for source_term, hk_hint in TW_SC_VOCAB_LIST:
        cnt = 0
        global_cnt = 0
        mission_cnt = 0
        samples = []
        for fname, h, tw, en, sc in aligned_records:
            if not is_cjk(tw):
                continue
            occ = tw.count(source_term)
            if occ > 0:
                cnt += occ
                if fname == "global.gxt2":
                    global_cnt += occ
                else:
                    mission_cnt += occ
                if len(samples) < 2:
                    samples.append({
                        "file": fname,
                        "hash": f"0x{h:08X}",
                        "en": en[:150],
                        "tw": tw[:150],
                    })
        vocab_stats.append({
            "source_term": source_term,
            "hk_hint": hk_hint,
            "occurrences": cnt,
            "global_occurrences": global_cnt,
            "mission_occurrences": mission_cnt,
            "samples": samples,
        })
    vocab_stats.sort(key=lambda x: x["occurrences"], reverse=True)

    # Top 150 discovered EN proper nouns
    top_150_proper = [
        {
            "phrase": phrase,
            "count": count,
            "samples": en_proper_examples[phrase],
        }
        for phrase, count in en_proper_counter.most_common(150)
    ]

    audit_summary = {
        "global_comparison": global_comparison,
        "corpus_totals": {
            "total_files": len(oxt_files),
            "total_entries": total_entries,
            "cjk_entries": cjk_entries,
            "non_cjk_metadata_or_ascii_entries": non_cjk_entries,
            "empty_entries": empty_entries,
        },
        "trailing_period_audit": {
            "total_cjk_ending_with_period_candidate": period_hits,
            "breakdown": dict(period_kinds),
            "samples_by_kind": dict(period_samples),
            "multi_sentence_samples": multi_sentence_with_trailing_period_samples,
            "newline_samples": newline_with_trailing_period_samples,
            "quoted_or_bracketed_samples": quoted_period_samples,
            "ellipsis_samples": ellipsis_samples,
        },
        "control_codes_and_symbols": {
            "micro_sign_u00b5_count": mu_count,
            "unique_tilde_tags_count": len(tilde_tags),
            "top_60_tilde_tags": tilde_tags.most_common(60),
            "unique_angle_tags_count": len(angle_tags),
            "top_40_angle_tags": angle_tags.most_common(40),
        },
        "glyph_summary": {
            "total_unique_chars": glyph_inventory["total_unique_chars_official_tw"],
            "total_unique_cjk_chars": glyph_inventory["total_unique_cjk_chars_official_tw"],
            "watchlist_checked": glyph_inventory["watchlist_checked_count"],
            "watchlist_present": glyph_inventory["watchlist_present_count"],
            "watchlist_missing": glyph_inventory["watchlist_missing_count"],
            "missing_watchlist_chars": missing_watchlist,
        },
    }

    entity_candidates = {
        "characters": character_stats,
        "places_and_orgs": place_org_stats,
        "top_150_discovered_en_proper_nouns": top_150_proper,
        "tw_sc_vocab_frequency": vocab_stats,
    }

    (LEDGER_DIR / "audit_summary.json").write_text(
        json.dumps(audit_summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (LEDGER_DIR / "entity_candidates.json").write_text(
        json.dumps(entity_candidates, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (ROOT / "data" / "glyph_inventory.json").write_text(
        json.dumps(glyph_inventory, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print("=== AUDIT COMPLETE ===")
    print(f"Files: {len(oxt_files)}, Total entries: {total_entries}, CJK: {cjk_entries}, Non-CJK: {non_cjk_entries}")
    print(
        f"Global diff: lollolong={len(l_cn)}, cndub={len(k_cn)}, "
        f"only_l={len(only_l)}, only_k={len(only_k)}, diff_text={len(diff_text)}"
    )
    print(f"Trailing periods on CJK: {period_hits} ({dict(period_kinds)})")
    print(f"Unique chars: {len(official_char_set)} (CJK={glyph_inventory['total_unique_cjk_chars_official_tw']})")
    print(f"Watchlist missing ({len(missing_watchlist)}): {''.join(missing_watchlist)}")


if __name__ == "__main__":
    main()
