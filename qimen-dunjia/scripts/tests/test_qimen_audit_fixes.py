#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2026-12-18 文献对照审计修复的回归测试（奇门遁甲 F1-F4，转盘）。

每条测试对应一项审计发现。⚠️ F6 联动（2026-12-19）后，置闰法局数取
「符头所管节气」（状态机 qimen_zhiyun），现代日期局数依赖置闰阈值口径
（排他≥8=统宗/刘广斌 vs ≥9=神奇之门/刘金喜，两口径在 1995 冬至边界相位
差 15 天并向后传递）。故 F1/F2/值使测试采用**关系断言**（断言规则而非
硬编码宫位），对局数/阈值鲁棒；局数正确性另由置闰黄金锚点测试
（test_qimen_zhiyun_golden.py）保证。伏吟与方位环不变量测试本身局数无关。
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
    """[F1] 值符星 = 旬首仪地盘所在宫之本位星（随局数变）。关系断言，
    对局数/阈值口径鲁棒。旧版缺陷：固定映射 YI_TO_STAR（戊蓬/己芮/庚冲/
    辛辅/壬芮/癸心），仅旬首仪恰坐本位宫的少数局偶然正确。"""
    for y, m, d, h in [(2026, 2, 4, 16), (2026, 12, 18, 21), (2026, 1, 15, 10),
                       (2025, 3, 8, 0), (2026, 8, 31, 16)]:
        c = QimenChart(y, m, d, h)
        pv = c._find_zhifu_palace()
        zbf = c._zhifu_palace()
        assert c.chart[zbf]["star"] == STAR_HOME[pv], (
            f"{y}-{m}-{d} {h}时 值符星应旬首宫{pv}本位星{STAR_HOME[pv]}，"
            f"实得{c.chart[zbf].get('star')}")


def test_f2_zhishi_door_and_palace():
    """[F2] 值使门 = 旬首仪本宫之本位门；落宫自旬首宫起数、数穿九宫含中五、
    落中五寄坤二。关系断言（按规则重算落宫），对局数/阈值鲁棒。
    旧版缺陷：门名取 DOOR_HOME[落宫]、自时干宫起数、跳中五。"""
    BR = "子丑寅卯辰巳午未申酉戌亥"
    for y, m, d, h in [(2026, 12, 18, 21), (2026, 2, 4, 16), (2026, 1, 15, 10), (2025, 3, 8, 0)]:
        c = QimenChart(y, m, d, h)
        pv = c._find_zhifu_palace()
        # 规则(a)：值使门 = 旬首仪本宫之本位门
        assert c.zhishi_door == DOOR_HOME[pv], (
            f"{y}-{m}-{d} {h}时 值使门应{DOOR_HOME[pv]}（旬首宫{pv}本位门），实际{c.zhishi_door}")
        # 规则(b)：落宫自旬首仪**实宫**起数（中五即自五宫起，2026-12-19 修正），
        # 数穿九宫含中五，阳顺阴逆，落中五寄坤二
        steps = (BR.index(c.shi_zhi) - BR.index(c.xun_shou[1])) % 12
        direction = 1 if c.is_yang_dun else -1
        pv_actual = next(p for p in range(1, 10)
                         if c.chart[p].get("dipan") == c.xun_yi)
        palace = ((pv_actual - 1 + steps * direction) % 9) + 1
        if palace == 5:
            palace = 2
        assert c.zhimen_palace == palace, (
            f"{y}-{m}-{d} {h}时 值使落宫应{palace}，实际{c.zhimen_palace}")
        assert c.chart[c.zhimen_palace]["men"] == c.zhishi_door, (
            f"{y}-{m}-{d} {h}时 宫{c.zhimen_palace}应为值使门{c.zhishi_door}")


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
    """值使门信息随 JSON 输出（审计发现旧版输出无值使字段）；关系断言。"""
    c = QimenChart(2026, 12, 18, 21)
    d = c.to_dict()
    pv = c._find_zhifu_palace()
    assert d["zhimen"]["door"] == c.zhishi_door == DOOR_HOME[pv]
    assert d["zhimen"]["palace"] == c.zhimen_palace


def test_to_text_ju_uses_governed_jieqi():
    """[F6 显示] to_text「局：」行应显示符头所管节气而非历法节气。
    2026-12-19 超神期实历大雪，符头甲子越级管冬至；2002-04-07 历法清明，
    符头甲辰所管春分。旧版误显示历法节气，标签与局数自相矛盾。"""
    for y, m, d, h, expect in [(2026, 12, 19, 12, "冬至"), (2002, 4, 7, 8, "春分")]:
        c = QimenChart(y, m, d, h)
        assert c.to_dict()["ju"]["jieqi_governed"] == expect
        line = next(x for x in c.to_text().splitlines() if x.startswith("局："))
        assert line.startswith(f"局：{expect} "), (
            f"{y}-{m}-{d} {h}时「局：」行应显示所管节气{expect}，实际：{line}")


def test_year_ganzhi_uses_lichun_boundary():
    """年柱以立春分界（2026-12-19 真实案例 N4 发现）：1998-01-29 在春节（01-28）
    后、立春（02-04）前，干支纪年仍属丁丑年。旧版 getYearInGanZhi 以春节为界，
    春节~立春间年柱错进一年（戊寅）。《神奇之门》海湾案例（丁丑年癸丑月丙子日）
    同证立春界。"""
    c = QimenChart(1998, 1, 29, 22)
    assert c.to_dict()["time_info"]["ganzhi_year"] == "丁丑", \
        f"1998-01-29 年柱应丁丑（立春界），实际 {c.ganzhi_year}"
    # 对照：立春后（1998-02-05）才是戊寅
    c2 = QimenChart(1998, 2, 5, 12)
    assert c2.ganzhi_year == "戊寅", f"1998-02-05 年柱应戊寅，实际 {c2.ganzhi_year}"


def test_f2b_zhishi_counts_from_center5_actual_palace():
    """[F2 补充，2026-12-19 真实案例 Q9] 旬首仪在中五时，值使落宫须自**实宫五**
    起数（数穿九宫含中五），而非自寄宫坤二起数。
    公开参考盘：2026-01-01 12时（阳遁4局，甲戌旬，旬首仪己在中五，午时）
    值使死门落巽四；旧版自坤二起数错得坎一，门环整体偏移。
    门名仍从寄宫取（坤二本位门=死门）。"""
    c = QimenChart(2026, 1, 1, 12, dunjia_method="chaibu")
    assert c.xun_shou == "甲戌" and c.xun_yi == "己"
    assert c.chart[5]["dipan"] == "己", "前提核定：旬首仪己确在中五"
    assert c.zhishi_door == "死门" and c.zhimen_palace == 4, (
        f"值使应死门落巽4，实际{c.zhishi_door}落宫{c.zhimen_palace}")
    assert c.chart[c.zhimen_palace]["men"] == c.zhishi_door


def run_all():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print(f"✅ {t.__name__}")
    print(f"\n全部 {len(tests)} 项奇门审计修复回归测试通过")


if __name__ == "__main__":
    run_all()