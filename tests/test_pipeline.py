#!/usr/bin/env python3
"""Unit and regression tests for GTA V zh-HK localization pipeline and OIV packaging."""

from __future__ import annotations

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
        ("~s~等待~b~崔佛~s~上車。~s~", "~s~等待~b~杜利華~s~上車~s~"),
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
    expected = "這名著名作者的著作非常顯著，他正執著地看着手裏的原著"
    assert got == expected, f"Zhe protection failed:\n  got: {got}\n  exp: {expected}"

    # Verify 穿著名 -> 穿着名
    got2, _, _ = loc.localize_entry("test.oxt", 2, "穿著名貴衣服。", "wearing")
    assert got2 == "穿着名貴衣服", f"穿著名 failed: {got2}"
    print("PASS: 著 -> 着 conversion & protected literary compounds")


def test_en_anchored_names_and_slang() -> None:
    loc = Localizer()
    # Nicknames unconditional
    g1, _, _ = loc.localize_entry("proaud.oxt", 0x11111111, "~z~老崔，小布去哪裡了？", "~z~he left.")
    assert g1 == "~z~老杜，阿畢去哪裏了？", g1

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
    assert oiv_path.is_file(), f"OIV file missing: {oiv_path}"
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


def test_external_directory_mode() -> None:
    loc = Localizer()
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        in_dir = tmp_path / "in"
        en_dir = tmp_path / "en"
        out_dir = tmp_path / "out"
        in_dir.mkdir()
        en_dir.mkdir()

        sample_h = joaat("TEST_LABEL")
        write_gxt2_file(in_dir / "sample.gxt2", {sample_h: "麥可坐在計程車裡。"})
        write_gxt2_file(en_dir / "sample.gxt2", {sample_h: "Michael sits in the taxi."})

        write_oxt(in_dir / "sample.oxt", [("0x12345678", "前往好麥塢看品質。")])
        write_oxt(en_dir / "sample.oxt", [("0x12345678", "Go to Vinewood for quality.")])

        localize_directory(loc, in_dir, out_dir, en_dir)

        gxt_out = read_gxt2_file(out_dir / "sample.gxt2")
        assert gxt_out[sample_h] == "米高坐在的士裏", gxt_out
        _, oxt_out = read_oxt(out_dir / "sample.oxt")
        assert oxt_out[0x12345678] == "前往維恩活看質素", oxt_out
    print("PASS: --input-dir external GXT2/OXT batch mode")


def main() -> int:
    test_protected_spans_preserved()
    test_trailing_period_rules()
    test_zhe_protection()
    test_en_anchored_names_and_slang()
    test_oiv_package_integrity()
    test_external_directory_mode()
    print("ALL PHASE 4 PIPELINE TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
