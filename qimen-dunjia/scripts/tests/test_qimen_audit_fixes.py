#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2026-12-18 文献对照审计修复的回归测试（奇门遁甲 F1-F4，转盘）。

每条测试对应一项审计发现；期望值均为独立推演
（推导过程见 /root/workspace/audit-reports/final-audit-report.md 与 qimen-audit.md）。
金案已核对：2026-12-18 21时（阴遁4局·己亥时·旬首甲午/辛@宫1）、
2026-02-04 16时（阳遁8局·壬申时·旬首甲子/戊@宫8）、
2026-01-05 00时（己卯日甲子时·阳遁1局·伏吟）。
"""
import os
import sys

_d = os.path.dirname(os.path.abspath(__file__))
while (not os.path.isdir(os.path.join(_d, "shared_assets", "sanzhi"))
       and not os.path.isdir(os.path.join(_d, "_shared"))
       and os.path.dirname(_d) != _d):
    _d = os.path.dirname(_d)
sys.path.insert(0, os.path.join(_d, "shared_assets", "sanzhi") if os.path.isdir(os.path.join(_d, "shared_assets", "sanzhi"))
                else os.path.join(_d, "_shared"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from qimen import QimenChart, DOOR_HOME, STAR_HOME, DIRECTION_RING  # noqa: E402

PAL8 = [1, 2, 3, 4, 6, 7, 8, 9]
DOOR_CYCLE = ["开门", "休门", "生门", "伤门", "杜门", "景门", "死门", "惊门"]


def test_f1_zhifu_star_follows_xunshou_palace():
    """[F1 金案] 值符星 = 旬首仪地盘所在宫之本位星（随局数变）。
    2026-02-04 16时壬申（阳遁8局立春上元，旬首甲子/戊）：戊@宫8 → 值符星天任；
    2026-12-18 21时己亥（阴遁4局，旬首甲午/辛）：辛@宫1 → 值符星天蓬。
    旧版缺陷：固定映射（戊→蓬/辛→辅），两案分别误给天蓬/天辅。"""
    c1 = QimenChart(2026, 2, 4, 16)
    assert c1.xun_yi == "戊" and c1._find_zhifu_palace() == 8, "金案1前提：戊@宫8"
    zbf1 = c1._zhifu_palace()
    assert c1.chart[zbf1]["star"] == "天任", f"应天任（宫8本位星），实得{c1.chart[zbf1]['star']}"
    c2 = QimenChart(2026, 12, 18, 21)
    assert c2.xun_yi == "辛" and c2._find_zhifu_palace() == 1, "金案2前提：辛@宫1"
    zbf2 = c2._zhifu_palace()
    assert c2.chart[zbf2]["star"] == "天蓬", f"应天蓬（宫1本位星），实得{c2.chart[zbf2]['star']}"


def test_f2_zhishi_door_and_palace():
    """[F2 金案] 值使门 = 旬首仪本宫之本位门；落宫自旬首宫起数、数穿九宫
    含中五、落中五寄坤二。
    2026-12-18 21时己亥（阴遁4局，旬首甲午/辛@宫1）：值使门=休门（宫1本位门）；
    阴遁逆数 午@1未@9申@8酉@7戌@6亥@5 → 落中五 → 寄坤二 → 休门@宫2。
    旧版缺陷：自时干宫起数得 zhimen_palace=7，且把值使门识别为惊门。"""
    c = QimenChart(2026, 12, 18, 21)
    assert c.zhishi_door == "休门", f"值使门应休门（旬首仪宫1本位门），实际{c.zhishi_door}"
    assert c.zhimen_palace == 2, f"值使落宫应经中五寄坤二，实际{c.zhimen_palace}"
    assert c.chart[2]["men"] == "休门", f"宫2应为休门，实际{c.chart[2].get('men')}"


def test_f3_f4_fuyin_all_return_home():
    """[F3/F4 决定性内证] 伏吟盘（甲时）星、门、天地盘俱回本位。
    2026-01-05 00时己卯日甲子时（阳遁1局）：天盘=地盘，八门=DOOR_HOME，
    九星=STAR_HOME。旧版缺陷：八门仅 1/8 回本位（门环走数序环），违
    《烟波钓叟歌》句解"生门在八宫门不离宫谓之伏吟"、《奇门旨归》"伏吟格
    天地盘奇仪星门皆同"。"""
    c = QimenChart(2026, 1, 5, 0)
    assert c.shi_gan == "甲", "金案前提：甲时"
    for p in PAL8 + [5]:
        assert c.chart[p]["tianpan"] == c.chart[p]["dipan"], f"宫{p}应伏吟（天盘=地盘）"
    for p in PAL8:
        assert c.chart[p]["men"] == DOOR_HOME[p], (
            f"伏吟八门应回本位：宫{p}应{DOOR_HOME[p]}，实际{c.chart[p].get('men')}")
        assert c.chart[p]["star"] == STAR_HOME[p], (
            f"伏吟九星应回本位：宫{p}应{STAR_HOME[p]}，实际{c.chart[p].get('star')}")


def test_directional_ring_invariants():
    """[F3 结构不变量] 采样转盘盘面：
    (a) 八门沿方位环的环序恒为 [开休生伤杜景死惊] 之顺时针旋转（本位环一致）；
    (b) 星随干转：star(p) = 天盘干 p 来源宫的本位星；
    (c) 值符宫见值符星（=旬首宫本位星）。"""
    for y, m, d, h in [(2026, 1, 15, 10), (2026, 2, 4, 16), (2026, 8, 31, 16),
                       (2026, 12, 18, 21), (2025, 3, 8, 0)]:
        c = QimenChart(y, m, d, h)
        # (a) 门环 = DOOR_CYCLE 的顺时针旋转
        actual = [c.chart[p]["men"] for p in DIRECTION_RING]
        assert any(all(actual[j] == DOOR_CYCLE[(k + j) % 8] for j in range(8))
                   for k in range(8)), (
            f"{y}-{m}-{d} {h}时 门环非本位环顺时针旋转: {actual}")
        # (b) 星随干转
        for p in PAL8:
            src = next(q for q in PAL8 if c.chart[q]["dipan"] == c.chart[p]["tianpan"])
            assert c.chart[p]["star"] == STAR_HOME[src], (
                f"{y}-{m}-{d} {h}时 宫{p} 星应{STAR_HOME[src]}（干来源宫{src}），"
                f"实际{c.chart[p].get('star')}")
        # (c) 值符宫见值符星
        zbf = c._zhifu_palace()
        assert c.chart[zbf]["star"] == STAR_HOME[c._find_zhifu_palace()], (
            f"{y}-{m}-{d} {h}时 值符宫{zbf}应见旬首仪本位星")


def test_zhimen_json_field():
    """值使门信息随 JSON 输出（审计发现旧版输出无值使字段）。"""
    c = QimenChart(2026, 12, 18, 21)
    d = c.to_dict()
    assert d["zhimen"]["door"] == "休门" and d["zhimen"]["palace"] == 2


def run_all():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print(f"✅ {t.__name__}")
    print(f"\n全部 {len(tests)} 项奇门审计修复回归测试通过")


if __name__ == "__main__":
    run_all()