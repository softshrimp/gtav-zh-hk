import json
from pathlib import Path

IN_DIR = Path(r"D:\GameLocalization\gtav-zh-hk\work\sdlxliff_rev_020\in")
OUT_DIR = Path(r"D:\GameLocalization\gtav-zh-hk\work\sdlxliff_rev_020\out")
OUT_DIR.mkdir(parents=True, exist_ok=True)

SCHEMA = {
    "type": "object",
    "properties": {
        "edits": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "t": {"type": "string"},
                },
                "required": ["id", "t"],
            },
        }
    },
    "required": ["edits"],
}

PROMPT_HDR = """你是 GTA V 繁中香港（zh-HK）資深本地化編輯。請嚴格按照以下尺度，逐條覆核這批條目的 `zh`（對照英文 `en`），只輸出真正需要改進的條目。

【香港用詞與對白尺度】
1. 預設語體：自然精簡的香港標準書面語（用「你」，不用「您」）。
2. 須視語境調整的詞彙：
   - 招呼語：「嘿，／嗨，」在街頭／熟人／急迫語境改「喂，」，禮貌／純打招呼改「你好，」。
   - 「載具」：指具體汽車／任務目標車時改「車輛」（如「載具毀壞了→車輛毀壞了」「丟下載具→丟下車輛」）；泛指系統全類交通工具（如載具展示台）則保留「載具」。
   - 「薄餅」：英文是 pizza 且單獨出現易混淆時改「意大利薄餅」。
   - 「靠」：僅獨立粗口感歎詞改「頂」，切勿誤改「靠近／依靠／靠邊」。
   - 「喬治」→「佐治」、「亞莉珊卓」→「雅莉珊卓」、「高階」→「進階」（裝備／等級，勿盲改高層／高級）。
   - 「霸凌」→「欺負／欺凌」、「搞砸」→「搞禍」（對白）、「炒飯」（性暗示台俚）→ 自然港式表達。
   - 精簡台式冗贅句：「有點晚→遲了點」「怎麼可以→怎能」「講甚麼鬼話→講甚麼鬼」「人們→大眾」（視語境）「這個運動→這項運動」「照照鏡子→照鏡」、刪去不必要「們」（如「我的孩子們→我的孩子」）、長條件句或「按µ⟦0⟧µ將...」補適當逗號、補自然動詞（「上火車→登上火車」）。
3. 節制型港詞（必須字庫安全且自然）：僅在實際省字或語氣更傳神時才用（如「慳」「掟」「搞掂」「影下」「褪後」「老餅」「豬頭丙」「妹豬」）。
4. Obsidian 字幕分行規則：同一句跨 `~n~` 換行（以 ⟦k⟧ 代表標籤）時，若屬同一句延續，移除行尾多餘逗號。
5. 語義忠實：若發現殘餘明顯英譯中錯譯，對照 `en` 修正。若原句已經自然流暢且符合港繁尺度，切勿無故改寫！

【絕對紅線（違反即判無效）】
- 100% 原樣保留所有 `⟦0⟧`、`⟦1⟧` 等佔位符及 `µ`（U+00B5），不可增刪改動順序！
- 嚴禁使用不在 GTA V 字庫或禁用的字詞：`枱`（必須用 `檯`）、`着`（用 `著`）、`嘅`、`唔`、`咗`、`啲`、`喺`、`嘢`、`佢`、`哋`、`冇`、`畀`、`嚟`、`睇`、`諗`、`搵`、`咁`、`乜`、`㗎`、`啫`、`吖`、`您`、`他媽的`、`媽的`、`去你的`、`杜利華`、`老杜`、`<u>`。
- 句尾不可加 `。`，不可輸出簡體字。

只回傳有修改的條目（若全部無須修改，edits 回傳空陣列 []），並務必呼叫 finish 工具回傳結果。

條目如下：
"""


async def process_batch(idx: int) -> str:
    out_fp = OUT_DIR / f"b_{idx:04d}.json"
    if out_fp.exists():
        return f"skip:{idx}"
    in_fp = IN_DIR / f"b_{idx:04d}.json"
    if not in_fp.exists():
        return f"missing:{idx}"
    items = json.loads(in_fp.read_text(encoding="utf-8"))
    prompt = PROMPT_HDR + json.dumps(items, ensure_ascii=False)
    try:
        res = await agent(
            prompt=prompt,
            schema=SCHEMA,
            role=f"HK Editor b_{idx:04d}",
            model="flash",
        )
        edits = res.get("edits", []) if isinstance(res, dict) else []
        cleaned = [
            {"id": int(e["id"]), "t": str(e["t"])}
            for e in edits
            if isinstance(e, dict) and "id" in e and "t" in e
        ]
        out_fp.write_text(json.dumps({"edits": cleaned}, ensure_ascii=False), encoding="utf-8")
        return f"ok:{idx}:{len(cleaned)}"
    except Exception as ex:
        return f"err:{idx}:{ex}"


async def main() -> dict:
    start_idx = int(args["start_idx"])
    end_idx = int(args["end_idx"])
    wave_size = int(args.get("wave_size", 22))
    indices = list(range(start_idx, end_idx))
    ok_cnt = 0
    failed = []
    for i in range(0, len(indices), wave_size):
        wave = indices[i : i + wave_size]
        res_list = await parallel(wave, process_batch)
        for r in res_list:
            if str(r).startswith(("ok:", "skip:")):
                ok_cnt += 1
            else:
                failed.append(r)
        log(f"Wave {i // wave_size + 1}: total_ok={ok_cnt}/{len(indices)} failed={len(failed)}")
    return {"total": len(indices), "ok": ok_cnt, "failed": failed[:30]}


await main()
