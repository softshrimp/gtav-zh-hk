#!/usr/bin/env python3
"""Unit and regression tests for GTA V zh-HK localization pipeline and OIV packaging."""

from __future__ import annotations

import hashlib
import json
import shutil
import struct
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from gxt2 import joaat, read_gxt2_file, read_oxt, write_gxt2_file, write_oxt  # noqa: E402
from localize import Localizer, localize_directory  # noqa: E402


def test_protected_spans_preserved() -> None:
    loc = Localizer()
    cases = [
        (
            "~s~按µ~INPUT_CONTEXT~µ使用控制器瀏覽 www.rockstargames.com/support。",
            "~s~按µ~INPUT_CONTEXT~µ使用手掣瀏覽 www.rockstargames.com/support",
        ),
        (
            "<img src='img://Epsilon_Cars/Eps3Vacca' vspace='0' height='128' width='244'/>裡面什麼都沒有。",
            "<img src='img://Epsilon_Cars/Eps3Vacca' vspace='0' height='128' width='244'/>裏面甚麼都沒有",
        ),
        (
            "*Michael_fan @麥可粉絲 他在說什麼？",
            "*Michael_fan @米高粉絲 他在說甚麼？",
        ),
    ]
    for src, expected in cases:
        got, _, _ = loc.localize_entry("test.oxt", 1, src, "Controller support")
        assert got == expected, f"Protected span failed:\n  src: {src}\n  got: {got}\n  exp: {expected}"
    print("PASS: protected spans (~tags~, <img...>, URLs, µ, *Handle)")


def test_trailing_period_rules() -> None:
    loc = Localizer()
    cases = [
        ("去那裡。", "去那裏"),
        ("「去那裡。」", "「去那裏」"),
        ("~s~等待~b~崔佛~s~上車。~s~", "~s~等待~b~崔利華~s~上車~s~"),
        ("第一句。第二句。", "第一句。第二句"),
        ("第一行。~n~第二行。", "第一行。~n~第二行"),
        ("第一行。~n~", "第一行~n~"),
        ("~a~結束了。~a~。", "~a~結束了。~a~"),
        ("這是甚麼？", "這是甚麼？"),
        ("快走！", "快走！"),
        ("真的嗎......", "真的嗎......"),
    ]
    for src, expected in cases:
        got, _, _ = loc.localize_entry("test.oxt", 1, src, "Trevor")
        assert got == expected, f"Trailing period failed:\n  src: {src}\n  got: {got}\n  exp: {expected}"
    print("PASS: trailing period removal & internal/newline period retention")


def test_zhe_protection() -> None:
    loc = Localizer()
    src = "這名著名作者的著作非常顯著，他正執著地看著手裡的原著。"
    got, _, _ = loc.localize_entry("test.oxt", 1, src, "author")
    expected = "這名著名作者的著作非常顯著，他正執著地看著手裏的原著"
    assert got == expected, f"Zhe protection failed:\n  got: {got}\n  exp: {expected}"

    # Verify 穿著名 -> 穿着名
    got2, _, _ = loc.localize_entry("test.oxt", 2, "穿著名貴衣服。", "wearing")
    assert got2 == "穿著名貴衣服", f"穿著名 failed: {got2}"
    print("PASS: 著 preserved (着 absent from MHeiHK-Bold font)")


def test_en_anchored_names_and_slang() -> None:
    loc = Localizer()
    loc.full_corpus_overrides = {}
    # Nicknames unconditional
    g1, _, _ = loc.localize_entry("proaud.oxt", 0x11111111, "~z~老崔，小布去哪裡了？", "~z~he left.")
    assert g1 == "~z~老崔，阿畢去哪裏了？", g1

    g2, _, _ = loc.localize_entry("global.gxt2", 0x11111112, "焦慮小羅", "Nervous Ron")
    assert g2 == "焦慮阿朗", g2

    # Molly vs Jasmine
    g3, _, _ = loc.localize_entry("global.gxt2", 0x11111113, "茉莉", "Jasmine")
    assert g3 == "茉莉", g3
    g4, _, _ = loc.localize_entry("global.gxt2", 0x11111114, "茉莉", "Molly")
    assert g4 == "莫莉", g4

    # Rental car vs Taxi
    g5, _, _ = loc.localize_entry("global.gxt2", 0x11111115, "把出租車開走。", "Drive the rental car.")
    assert g5 == "把租車開走", g5
    g6, _, _ = loc.localize_entry("global.gxt2", 0x11111116, "呼叫計程車。", "Call a taxi.")
    assert g6 == "呼叫的士", g6

    # LJT micro-space preservation
    g7, _, _ = loc.localize_entry("global.gxt2", 0x11111117, "我µLPµ大大啦。", "LJT here.")
    assert g7 == "我µLJTµ啦", g7
    g8, _, _ = loc.localize_entry("global.gxt2", 0x11111118, "好朋友µLPµ大大。", "Your friend, LJT.")
    assert g8 == "好朋友µLJT", g8

    # Gamepad controller vs hardware/world controllers
    ctrl_cases = [
        ("global.gxt2", 0x11111119, "控制器調校", "Gamepad Calibration", "手掣調校"),
        ("global.gxt2", 0x1111111A, "接近正確位置時控制器會震動。", "Vibrations will occur.", "接近正確位置時手掣會震動"),
        ("global.gxt2", 0x1111111B, "前置：魚雷控制器", "PREP: TORPEDO ECU", "前置：魚雷控制器"),
        ("jhs1aud.oxt", 0x1111111C, "~z~幫我拍警報控制器。", "~z~Get me a shot of the alarm console.", "~z~幫我拍警報控制器"),
        ("fmmc.oxt", 0x1111111D, "右碼頭控制器", None, "右碼頭控制器"),
        ("fmmc.oxt", 0x1111111E, "控制器實驗室", None, "控制器實驗室"),
        ("bsprep.oxt", 0x1111111F, "~s~前往~y~號誌控制器 ~s~。", None, "~s~前往~y~號誌控制器 ~s~"),
    ]
    for fn, h, src, en, exp in ctrl_cases:
        got, _, _ = loc.localize_entry(fn, h, src, en)
        assert got == exp, f"Controller disambiguation failed ({fn} {src!r}): got {got!r}, expected {exp!r}"
    print("PASS: EN-anchored names, nicknames, rental car vs taxi, LJT micro-space, gamepad vs hardware controller")


def test_oiv_package_integrity() -> None:
    oiv_path = ROOT / "dist" / "GTAV-zhHK-v0.1.0.oiv"
    if not oiv_path.is_file():
        print(f"SKIP: OIV file absent on fresh clone ({oiv_path})")
        return
    with zipfile.ZipFile(oiv_path, "r") as zf:
        assert zf.testzip() is None
        names = set(zf.namelist())
        assert "assembly.xml" in names
        assert "icon.png" in names
        png = zf.read("icon.png")
        w, h = struct.unpack(">II", png[16:24])
        assert (w, h) == (128, 128)
        root = ET.fromstring(zf.read("assembly.xml"))
        assert root.attrib["version"] == "2.2"
        assert root.attrib["target"] == "Five"
        adds = root.findall(".//add")
        assert len(adds) == 609 * 2
        for node in adds:
            assert ("content/" + node.attrib["source"].replace("\\", "/")) in names
    print("PASS: OIV 2.2 archive, 128x128 icon.png, XML & 1218 file mappings")


def test_enhanced_override_stem_and_fallback() -> None:
    loc = Localizer()
    # arm1aud.oxt 0x2DAB8969 should match when invoked as arm1aud.gxt2
    got, st, cat = loc.localize_entry(
        "arm1aud.gxt2",
        0x2DAB8969,
        "~z~媽的，我不知道。兩邊都不是啊。",
        "~z~Shit, I dunno. They both look hard.",
        strict_override=False,
    )
    assert got == "~z~該死，我不知道，兩部車都很有型", got
    assert st["manual_override"] == 1 and cat == "semantic_mistranslation"

    # Mismatched orig_tw with strict_override=False should log and fall back to general rules
    mismatches: list[dict] = []
    got_fb, st_fb, cat_fb = loc.localize_entry(
        "arm1aud.gxt2",
        0x2DAB8969,
        "~z~麥可開計程車。",
        "~z~Michael drives a taxi.",
        strict_override=False,
        mismatch_log=mismatches,
    )
    assert got_fb == "~z~米高開的士", got_fb
    assert st_fb["override_mismatch_skipped"] == 1 and cat_fb is None
    assert len(mismatches) == 1 and mismatches[0]["hash"] == "0x2DAB8969"

    # strict_override=True must still raise ValueError
    try:
        loc.localize_entry("arm1aud.gxt2", 0x2DAB8969, "~z~變動測試", strict_override=True)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError for strict_override=True mismatch")
    print("PASS: stem override match & non-strict mismatch fallback")


def test_external_directory_mode() -> None:
    loc = Localizer()
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        in_dir = tmp_path / "in"
        en_dir = tmp_path / "en"
        out_dir = tmp_path / "out"
        sub_in = in_dir / "update2__chinese_rel"
        sub_en = en_dir / "update2__chinese_rel"
        sub_in.mkdir(parents=True)
        sub_en.mkdir(parents=True)

        sample_h = joaat("TEST_LABEL")
        write_gxt2_file(sub_in / "sample.gxt2", {sample_h: "麥可坐在計程車裡。"})
        write_gxt2_file(sub_en / "sample.gxt2", {sample_h: "Michael sits in the taxi."})
        write_gxt2_file(sub_in / "arm1aud.gxt2", {0x2DAB8969: "~z~媽的，我不知道。兩邊都不是啊。"})

        write_oxt(in_dir / "sample.oxt", [("0x12345678", "前往好麥塢看品質。")])
        write_oxt(en_dir / "sample.oxt", [("0x12345678", "Go to Vinewood for quality.")])

        ledger_file = tmp_path / "ledger.json"
        localize_directory(loc, in_dir, out_dir, en_dir, ledger_path=ledger_file)

        gxt_out = read_gxt2_file(out_dir / "update2__chinese_rel" / "sample.gxt2")
        assert gxt_out[sample_h] == "米高坐在的士裏", gxt_out
        arm_out = read_gxt2_file(out_dir / "update2__chinese_rel" / "arm1aud.gxt2")
        assert arm_out[0x2DAB8969] == "~z~該死，我不知道，兩部車都很有型", arm_out
        _, oxt_out = read_oxt(out_dir / "sample.oxt")
        assert oxt_out[0x12345678] == "前往維恩活看質素", oxt_out
        assert ledger_file.is_file()
    print("PASS: --input-dir recursive GXT2/OXT batch mode")


def test_v020_enhanced_multivariant_and_glossary() -> None:
    loc = Localizer()
    # Both Legacy/update2 and Enhanced x64b variants of global.gxt2 0x00F129C3 must match cleanly
    tw_upd2 = (
        "「轉移角色」選項目前無法使用，請稍後重試。若想知道關於定期維修和已知問題的的相關消息，"
        "請訪問µ~HUD_COLOUR_SOCIAL_CLUB~www.rockstargames.com/support/tw~s~。"
    )
    tw_x64b = (
        "「轉移角色」選項目前無法使用，請稍後重試。若想知道關於定期維修和已知問題的的相關消息，"
        "請訪問µwww.rockstargames.com/support。"
    )
    for orig, expected_suffix in (
        (tw_upd2, "~HUD_COLOUR_SOCIAL_CLUB~www.rockstargames.com/support/tw~s~"),
        (tw_x64b, "www.rockstargames.com/support"),
    ):
        for fname in ("global.gxt2", "global.oxt"):
            got, st, cat = loc.localize_entry(fname, 0x00F129C3, orig, strict_override=True)
            assert st["manual_override"] == 1 and cat == "typo_and_term", (fname, st, cat)
            assert got.endswith("請瀏覽µ" + expected_suffix), got

    # Enhanced glossary terms & slang
    got_rate, _, _ = loc.localize_entry("sample.gxt2", 0x1, "提高影格率與視訊記憶體上限。", "Boost frame rate and video memory.")
    assert got_rate == "提高幀率與顯示記憶體上限", got_rate

    got_slang, _, _ = loc.localize_entry("lowfiau.gxt2", 0x4A77B254, "~z~哭么！更多人來了！", "~z~Shit, more coming!")
    assert got_slang == "~z~見鬼！更多人來了！", got_slang

    got_visit, _, _ = loc.localize_entry("sample.gxt2", 0x2, "請造訪µwww.rockstargames.com。", "Please visit www.rockstargames.com.")
    assert got_visit == "請瀏覽µwww.rockstargames.com", got_visit

    got_biker, _, _ = loc.localize_entry("sample.gxt2", 0x3, "摩托騎士正在追逐。")
    assert got_biker == "電單車騎士正在追逐", got_biker

    # Enhanced Gen 9 graphics & HDR overrides
    got_hdr, _, _ = loc.localize_entry("global.gxt2", 0x34117672, "HDRµ調校", "HDR Calibration", strict_override=True)
    assert got_hdr == "HDRµ校準", got_hdr
    print("PASS: v0.2.0 multi-variant overrides & Enhanced glossary/slang rules")


def test_screen_and_collision_fixes() -> None:
    loc = Localizer()
    cases = [
        ("切換全屏幕顯示。", "切換全螢幕顯示"),
        ("全螢幕模式", "全螢幕模式"),
        ("螢幕保護程式", "螢幕保護程式"),
        ("~z~穿過地鐵軌道，左轉再上電扶梯。", "~z~穿過地鐵軌道，左轉再上扶手電梯"),
        ("~a~係屬萬聖節驚喜。", "~a~屬於萬聖節驚喜"),
        ("~z~就好象大香腸一樣。", "~z~就好像大香腸一樣"),
        ("搭乘電梯前往頂樓。", "搭乘升降機前往頂樓"),
    ]
    for src, exp in cases:
        got, _, _ = loc.localize_entry("test.gxt2", 0x1, src)
        assert got == exp, f"Collision/term fix failed ({src!r}): got {got!r}, exp {exp!r}"
    print("PASS: screen unification & 地鐵軌道/電扶梯/扶手電梯/係屬/好象 fixes")


def test_particle_rules_and_protections() -> None:
    loc = Localizer()
    loc.full_corpus_overrides = {}
    rewrite_cases = [
        ("~z~哎唷，你來了耶。", "~z~哎呀，你來了"),
        ("~z~唉唷，太棒了喔！", "~z~哎呀，太棒了！"),
        ("~z~哇哩咧，怎麼這樣咧？", "~z~天啊，怎麼這樣呢？"),
        ("~z~對喔，就是這樣囉。", "~z~對啊，就是這樣了"),
        ("~z~這樣還不錯喔。", "~z~這樣還不錯啊"),
        ("~z~好耶！我們走吧！", "~z~太好了！我們走吧！"),
        ("~z~我們玩三µPµ喔。", "~z~我們玩三µPµ"),
        ("~z~這樣好酷喔！", "~z~這樣好酷！"),
        ("~z~酷喔！", "~z~真酷！"),
        ("~z~欸，老兄，等一下哩。", "~z~喂，老兄，等一下"),
    ]
    for src, exp in rewrite_cases:
        got, st, _ = loc.localize_entry("sub.gxt2", 0x2, src)
        assert got == exp, f"Particle rewrite failed ({src!r}): got {got!r}, exp {exp!r} (stats={dict(st)})"

    protected_cases = [
        ("西門．耶塔利安正在等你。", "西門．耶塔利安正在等你"),
        ("我的天，耶穌基督！", "我的天，耶穌基督！"),
        ("梅耶思先生好。", "梅耶思先生好"),
        ("他咧嘴一笑。", "他咧嘴一笑"),
        ("不要再囉唆了。", "不要再囉唆了"),
        ("哈囉，大家好！", "哈囉，大家好！"),
        ("他只是一個小嘍囉。", "他只是一個小嘍囉"),
        ("還要開幾哩路。", "還要開幾哩路"),
        ("距離目的地還有~1~µ哩。", "距離目的地還有~1~µ哩"),
        ("野獸在怒吼！", "野獸在怒吼！"),
        ("耶！我們贏了！", "耶！我們贏了！"),
        ("噢耶！太好了！", "噢耶！太好了！"),
    ]
    for src, exp in protected_cases:
        got, _, _ = loc.localize_entry("sub.gxt2", 0x3, src)
        assert got == exp, f"Particle protection failed ({src!r}): got {got!r}, exp {exp!r}"
    print("PASS: particle normalization & proper-noun/verb/unit protections")


def test_slang_and_false_positive_guards() -> None:
    loc = Localizer()
    loc.full_corpus_overrides = {}
    cases = [
        ("那個怪咖又在胡扯了。", "那個怪人又在胡說了"),
        ("不要一直機機歪歪。", "不要一直囉囉唆唆"),
        ("歡迎來到機歪天堂！", "歡迎來到暗面天堂！"),
        ("少在那邊鬼扯蛋。", "少在那邊廢話"),
        ("把到手的車開走。", "把到手的車開走"),
        ("你會介意下水啦嗎？", "你會介意下水啦嗎？"),
        ("希望您還滿意這次服務。", "希望你還滿意這次服務"),
        ("這傢伙真是沒品味。", "這傢伙真是沒品味"),
        ("今天實在太讚啦！", "今天實在太棒了！"),
        ("車庫已經有夠多車了。", "車庫已經有夠多車了"),
        ("讓我靠近一點看看。", "讓我靠近一點看看"),
        ("我操他們的計劃。", "我操他們的計劃"),
        ("鎖定空白目標位置。", "鎖定空白目標位置"),
        ("駕駛小蠻牛直升機。", "駕駛小蠻牛直升機"),
        ("前往瓜達拉哈拉酒吧。", "前往瓜達拉哈拉酒吧"),
        ("一輛銀色娘炮µ8。", "一輛銀色娘炮µ8"),
        ("快跟本大爺走！", "快跟本大爺走！"),
        ("這任務實在是有夠麻煩。", "這任務實在太麻煩"),
    ]
    for src, exp in cases:
        got, _, _ = loc.localize_entry("sub.gxt2", 0x4, src)
        assert got == exp, f"Slang/guard failed ({src!r}): got {got!r}, exp {exp!r}"
    print("PASS: TW slang rewrites & false-positive guards")


def test_full_corpus_overrides_sha256() -> None:
    real_loc = Localizer()
    assert len(real_loc.full_corpus_overrides) > 8000, len(real_loc.full_corpus_overrides)

    with tempfile.TemporaryDirectory() as tmp:
        cfg_dir = Path(tmp) / "cfg"
        shutil.copytree(ROOT / "config", cfg_dir)

        cjk_src = "這是一句測試怪咖對話。"
        manual_tw = "~z~媽的，我不知道。兩邊都不是啊。"
        non_cjk_src = "~INPUT_CONTEXT~"

        fc_entries = {
            hashlib.sha256(cjk_src.encode("utf-8")).hexdigest(): {
                "hk": "這是一句精修對話",
                "reason": "test_cjk",
            },
            hashlib.sha256(manual_tw.encode("utf-8")).hexdigest(): {
                "hk": "不應覆蓋手動覆寫",
                "reason": "test_precedence",
            },
            hashlib.sha256(non_cjk_src.encode("utf-8")).hexdigest(): {
                "hk": "不應改動非CJK",
                "reason": "test_non_cjk_lock",
            },
        }
        (cfg_dir / "overrides_full_corpus.json").write_text(
            json.dumps({"entries": fc_entries}, ensure_ascii=False),
            encoding="utf-8",
        )
        loc = Localizer(config_dir=cfg_dir)

        got_cjk, st_cjk, cat_cjk = loc.localize_entry("any.gxt2", 0x1, cjk_src)
        assert got_cjk == "這是一句精修對話" and st_cjk["full_corpus_override"] == 1 and cat_cjk == "full_corpus"

        got_man, st_man, cat_man = loc.localize_entry("arm1aud.gxt2", 0x2DAB8969, manual_tw, strict_override=True)
        assert got_man == "~z~該死，我不知道，兩部車都很有型" and st_man["manual_override"] == 1 and cat_man != "full_corpus"

        got_ncjk, st_ncjk, cat_ncjk = loc.localize_entry("any.gxt2", 0x2, non_cjk_src)
        assert got_ncjk == non_cjk_src and not st_ncjk and cat_ncjk is None
    print("PASS: overrides_full_corpus.json SHA-256 lookup, manual precedence, & non-CJK lock")


def test_semantic_overrides_composite_key() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        cfg_dir = Path(tmp) / "cfg"
        shutil.copytree(ROOT / "config", cfg_dir)

        # 1. Backward compatibility when overrides_semantic.json is absent
        sem_path = cfg_dir / "overrides_semantic.json"
        if sem_path.exists():
            sem_path.unlink()
        loc_absent = Localizer(config_dir=cfg_dir)
        assert loc_absent.semantic_overrides == {}

        # 2. Backward compatibility when overrides_semantic.json has empty entries
        sem_path.write_text(json.dumps({"entries": {}}, ensure_ascii=False), encoding="utf-8")
        loc_empty = Localizer(config_dir=cfg_dir)
        assert loc_empty.semantic_overrides == {}

        # 3. Composite (orig_tw, en) disambiguation & precedence
        shared_tw = "請選擇你的控制器。"
        en_gamepad = "  Please select your controller.  "
        en_npc = "Please select your air traffic controller."
        manual_tw = "~z~媽的，我不知道。兩邊都不是啊。"
        non_cjk_src = "~INPUT_CONTEXT~"

        sem_key_gamepad = hashlib.sha256((shared_tw + "\0" + en_gamepad.strip()).encode("utf-8")).hexdigest()
        sem_key_manual = hashlib.sha256((manual_tw + "\0" + "~z~Shit, I dunno. They both look hard.").encode("utf-8")).hexdigest()
        sem_key_non_cjk = hashlib.sha256((non_cjk_src + "\0" + "Context").encode("utf-8")).hexdigest()

        sem_entries = {
            sem_key_gamepad: {"hk": "請選擇你的手掣", "reason": "disambiguate gamepad"},
            sem_key_manual: {"hk": "不應覆蓋手動覆寫", "reason": "test manual precedence"},
            sem_key_non_cjk: {"hk": "不應改動非CJK", "reason": "test non-cjk lock"},
        }
        sem_path.write_text(json.dumps({"entries": sem_entries}, ensure_ascii=False), encoding="utf-8")

        fc_entries = {
            hashlib.sha256(shared_tw.encode("utf-8")).hexdigest(): {
                "hk": "全庫舊版控制器",
                "reason": "test semantic precedence over full_corpus",
            }
        }
        (cfg_dir / "overrides_full_corpus.json").write_text(
            json.dumps({"entries": fc_entries}, ensure_ascii=False),
            encoding="utf-8",
        )

        loc = Localizer(config_dir=cfg_dir)

        # Matching en_text receives semantic override (and wins over full_corpus_overrides)
        got_gp, st_gp, cat_gp = loc.localize_entry("sample.gxt2", 0x1, shared_tw, en_gamepad)
        assert got_gp == "請選擇你的手掣", got_gp
        assert st_gp["semantic_override"] == 1 and cat_gp == "semantic"

        # Identical orig_tw with different en_text does NOT receive semantic override
        got_npc, st_npc, cat_npc = loc.localize_entry("sample.gxt2", 0x2, shared_tw, en_npc)
        assert got_npc == "全庫舊版控制器", got_npc
        assert st_npc.get("semantic_override", 0) == 0 and cat_npc == "full_corpus"

        # Manual override still takes precedence over semantic override
        got_man, st_man, cat_man = loc.localize_entry(
            "arm1aud.gxt2",
            0x2DAB8969,
            manual_tw,
            "~z~Shit, I dunno. They both look hard.",
            strict_override=True,
        )
        assert got_man == "~z~該死，我不知道，兩部車都很有型"
        assert st_man["manual_override"] == 1 and cat_man != "semantic"

        # Non-CJK lock still holds
        got_ncjk, st_ncjk, cat_ncjk = loc.localize_entry("any.gxt2", 0x3, non_cjk_src, "Context")
        assert got_ncjk == non_cjk_src and not st_ncjk and cat_ncjk is None
    print("PASS: overrides_semantic.json composite (orig_tw, en) disambiguation & precedence")


def test_register_020_overrides_precedence() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        cfg_dir = Path(tmp) / "config"
        shutil.copytree(ROOT / "config", cfg_dir)
        tw = "前往夜店。"
        en = "Go to the Nightclub."
        key = hashlib.sha256((tw + "\0" + en).encode("utf-8")).hexdigest()
        (cfg_dir / "overrides_semantic.json").write_text(
            json.dumps({"entries": {key: {"hk": "前往夜店（語義）"}}}, ensure_ascii=False),
            encoding="utf-8",
        )
        (cfg_dir / "overrides_register_020.json").write_text(
            json.dumps({"entries": {key: {"hk": "前往夜總會", "src": "antigravity"}}}, ensure_ascii=False),
            encoding="utf-8",
        )
        loc = Localizer(config_dir=cfg_dir)
        got, st, cat = loc.localize_entry("sample.gxt2", 0x1, tw, en)
        assert got == "前往夜總會", got
        assert st["register_override"] == 1 and cat == "register_020"
    print("PASS: overrides_register_020.json precedence over semantic_overrides")


def test_v100_overrides_precedence() -> None:
    real_loc = Localizer()
    assert len(real_loc.v100_entries) == 171167, len(real_loc.v100_entries)
    assert len(real_loc.v100_manual_overrides) == 402, len(real_loc.v100_manual_overrides)

    with tempfile.TemporaryDirectory() as tmp:
        cfg_dir = Path(tmp) / "config"
        shutil.copytree(ROOT / "config", cfg_dir)

        man_tw = "~z~媽的，我不知道。兩邊都不是啊。"
        man_en = "~z~Shit, I dunno. They both look hard."
        man_key = hashlib.sha256((man_tw + "\0" + man_en).encode("utf-8")).hexdigest()
        man_loc_rel = "arm1aud.gxt2"
        man_loc = f"{man_loc_rel}:2DAB8969"

        ent_tw = "前往夜店。"
        ent_en = "Go to the Nightclub."
        ent_key = hashlib.sha256((ent_tw + "\0" + ent_en).encode("utf-8")).hexdigest()
        ent_loc_rel = "sample.gxt2"
        ent_loc = f"{ent_loc_rel}:00000001"

        ncjk_tw = "~INPUT_CONTEXT~"
        ncjk_en = "Context"
        ncjk_key = hashlib.sha256((ncjk_tw + "\0" + ncjk_en).encode("utf-8")).hexdigest()
        ncjk_loc_rel = "any.gxt2"
        ncjk_loc = f"{ncjk_loc_rel}:00000002"

        (cfg_dir / "overrides_register_020.json").write_text(
            json.dumps({"entries": {ent_key: {"hk": "前往夜總會（0.20）"}}}, ensure_ascii=False),
            encoding="utf-8",
        )
        (cfg_dir / "overrides_semantic.json").write_text(
            json.dumps({"entries": {ent_key: {"hk": "前往夜店（語義）"}}}, ensure_ascii=False),
            encoding="utf-8",
        )
        (cfg_dir / "overrides_full_corpus.json").write_text(
            json.dumps({
                "entries": {hashlib.sha256(ent_tw.encode("utf-8")).hexdigest(): {"hk": "前往夜店（全庫）"}}
            }, ensure_ascii=False),
            encoding="utf-8",
        )
        (cfg_dir / "overrides_v100.json").write_text(
            json.dumps({
                "schema": 1,
                "manual_overrides": {man_loc: {"key": man_key, "hk": "~z~頂，我點知，兩部都好型"}},
                "entries": {
                    man_key: {"hk": "不應覆蓋 v100 manual", "positions": [man_loc]},
                    ent_key: {"hk": "過夜總會睇下", "positions": [ent_loc]},
                    ncjk_key: {"hk": "不應改動非CJK", "positions": [ncjk_loc]},
                },
            }, ensure_ascii=False),
            encoding="utf-8",
        )

        loc = Localizer(config_dir=cfg_dir)

        got_man, st_man, cat_man = loc.localize_entry(
            "arm1aud.gxt2", 0x2DAB8969, man_tw, man_en, strict_override=True, loc_rel=man_loc_rel
        )
        assert got_man == "~z~頂，我點知，兩部都好型", got_man
        assert st_man["v100_manual_override"] == 1 and cat_man == "v100_manual"

        got_ent, st_ent, cat_ent = loc.localize_entry(
            "sample.gxt2", 0x1, ent_tw, ent_en, loc_rel=ent_loc_rel
        )
        assert got_ent == "過夜總會睇下", got_ent
        assert st_ent["v100_override"] == 1 and cat_ent == "v100"

        got_ncjk, st_ncjk, cat_ncjk = loc.localize_entry(
            "any.gxt2", 0x2, ncjk_tw, ncjk_en, loc_rel=ncjk_loc_rel
        )
        assert got_ncjk == ncjk_tw and not st_ncjk and cat_ncjk is None
    print("PASS: overrides_v100.json manual & entry precedence over legacy layers and non-CJK lock")


def main() -> int:
    test_protected_spans_preserved()
    test_trailing_period_rules()
    test_zhe_protection()
    test_en_anchored_names_and_slang()
    test_oiv_package_integrity()
    test_enhanced_override_stem_and_fallback()
    test_v020_enhanced_multivariant_and_glossary()
    test_external_directory_mode()
    test_screen_and_collision_fixes()
    test_particle_rules_and_protections()
    test_slang_and_false_positive_guards()
    test_full_corpus_overrides_sha256()
    test_semantic_overrides_composite_key()
    test_register_020_overrides_precedence()
    test_v100_overrides_precedence()
    print("ALL PHASE 4 PIPELINE TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
