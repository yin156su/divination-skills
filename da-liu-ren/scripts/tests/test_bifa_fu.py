# -*- coding: utf-8 -*-
"""毕法赋真文百法数据库与自动匹配回归测试（审计 F7 重建）。"""
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, "/root/workspace/divination-skills")

from bifa_fu import (  # noqa: E402
    BI_FA_FU_DB, list_bifa_fu_verses, match_bifa_fu, get_bifa_fu_text,
)
from liuren import LiuRenCalculator  # noqa: E402


def _chart(**kw):
    base = {
        "ri_gan_zhi": "甲子",
        "si_ke": [
            {"di": "寅", "shang": "子", "name": "第一课"},
            {"di": "子", "shang": "戌", "name": "第二课"},
            {"di": "子", "shang": "子", "name": "第三课"},
            {"di": "子", "shang": "戌", "name": "第四课"},
        ],
        "san_chuan": {"chu": "寅", "zhong": "卯", "mo": "辰"},
        "tian_jiang": [
            {"jiang": "贵人", "zhi": "丑"},
            {"jiang": "天空", "zhi": "寅"},
            {"jiang": "白虎", "zhi": "卯"},
            {"jiang": "天后", "zhi": "辰"},
            {"jiang": "六合", "zhi": "巳"},
        ],
        "kong_wang": ["戌", "亥"],
        "shen_sha": {"驿马": "寅", "华盖": "辰"},
        "yue_jiang": "亥",
        "jiu_zong_men": "贼克法",
        "ke_ti_type": "",
    }
    base.update(kw)
    return base


def _numbers(**kw):
    return {m["number"] for m in match_bifa_fu(_chart(**kw))}


def test_100_authentic_verses():
    verses = list_bifa_fu_verses()
    assert len(verses) == 100
    assert [v["number"] for v in verses] == list(range(1, 101))
    assert len({v["original"] for v in verses}) == 100
    assert verses[0]["original"] == "前后引从升迁吉"
    assert verses[1]["original"] == "首尾相见始终宜"
    assert verses[50]["original"] == "魁度天门关隔定"
    assert verses[51]["original"] == "罡塞鬼户任谋为"
    assert verses[52]["original"] == "两蛇夹墓凶难免"
    assert verses[99]["original"] == "已灾凶逃返无疑"
    assert "卷十一" in verses[0]["source"]
    assert "卷十二" in verses[51]["source"]
    auto = [v for v in verses if v["auto_match"]]
    assert len(auto) == 19
    assert all(v["original"] and v["source"] for v in verses)


def test_no_conditionless_entries_match():
    # 81 条原文备查条目不得凭空命中
    assert match_bifa_fu(_chart()) == []


def test_matching_representative_rules():
    assert 2 in _numbers(si_ke=[{"di": "寅", "shang": "酉"}, {}, {"di": "子", "shang": "子"}, {}])
    assert 7 in _numbers(si_ke=[{"di": "寅", "shang": "寅"}, {}, {}, {}])
    assert 8 in _numbers(si_ke=[{}, {}, {"di": "子", "shang": "寅"}, {}])
    assert 14 in _numbers(san_chuan={"chu": "丑", "zhong": "辰", "mo": "戌"})
    assert 15 in _numbers(
        si_ke=[{"di": "寅", "shang": "巳"}, {}, {}, {}],
        tian_jiang=[{"jiang": "贵人", "zhi": "巳"}],
    )
    assert 16 in _numbers(
        si_ke=[{"di": "寅", "shang": "亥"}, {}, {}, {}],
        tian_jiang=[{"jiang": "天空", "zhi": "亥"}],
    )
    assert 22 in _numbers(
        ri_gan_zhi="乙酉",
        si_ke=[{"di": "辰", "shang": "子"}, {}, {"di": "酉", "shang": "丑"}, {}],
    )
    assert 31 in _numbers(san_chuan={"chu": "辰", "zhong": "申", "mo": "亥"})
    assert 32 in _numbers(san_chuan={"chu": "子", "zhong": "午", "mo": "酉"})
    assert 40 in _numbers(
        san_chuan={"chu": "辰", "zhong": "巳", "mo": "午"},
        tian_jiang=[{"jiang": "天后", "zhi": "辰"}, {"jiang": "六合", "zhi": "巳"}],
    )
    assert 47 in _numbers(tian_jiang=[{"jiang": "贵人", "zhi": "子"}])
    assert 48 in _numbers(
        si_ke=[{"di": "寅", "shang": "申"}, {}, {}, {}],
        tian_jiang=[{"jiang": "贵人", "zhi": "申"}],
    )
    assert 59 in _numbers(
        si_ke=[{"di": "寅", "shang": "辰"}, {}, {}, {}],
        shen_sha={"华盖": "辰"},
    )
    assert 60 in _numbers(si_ke=[{}, {}, {"di": "子", "shang": "亥"}, {}], yue_jiang="亥")
    assert 63 in _numbers(si_ke=[{"di": "寅", "shang": "申"}, {}, {"di": "子", "shang": "辰"}, {}])
    assert 70 in _numbers(si_ke=[{}, {}, {"di": "子", "shang": "申"}, {}])
    assert 89 in _numbers(
        jiu_zong_men="伏吟法",
        san_chuan={"chu": "卯", "zhong": "午", "mo": "子"},
    )
    assert 90 in _numbers(
        jiu_zong_men="返吟法",
        kong_wang=["戌", "亥"],
        san_chuan={"chu": "戌", "zhong": "午", "mo": "亥"},
    )
    assert 91 in _numbers(
        si_ke=[{"di": "寅", "shang": "申"}, {}, {}, {}],
        tian_jiang=[{"jiang": "白虎", "zhi": "申"}],
    )


def test_end_to_end_chart_matches_are_authentic():
    calc = LiuRenCalculator(2026, 12, 18, 12)
    chart = calc.to_dict()
    matches = match_bifa_fu(chart)
    assert isinstance(matches, list)
    assert isinstance(get_bifa_fu_text(chart), str)
    for m in matches:
        fu = next(f for f in BI_FA_FU_DB if f["number"] == m["number"])
        assert m["original"] == fu["original"]
        assert m["source"] == fu["source"]
        assert 1 <= m["number"] <= 100
