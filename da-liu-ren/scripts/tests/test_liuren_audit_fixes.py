#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2026-12-18 文献对照审计修复的回归测试（大六壬 F1-F6、F8）。

每条测试对应一项审计发现；期望值均为独立推演（推导过程见
/root/workspace/audit-reports/final-audit-report.md 与 liuren-audit.md）。
基准日已用 lunar_python 核对：2026-01-02=丙子、2026-01-09=癸未、
2026-12-18=丙寅、2026-12-19=丁卯、2026夏至=6-21 16:24。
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

from liuren import (LiuRenCalculator, GUI_REN, EARTHLY_BRANCHES,  # noqa: E402
                    BRANCH_TO_IDX)

SHUN_SEQ = ["贵人", "腾蛇", "朱雀", "六合", "勾陈", "青龙",
            "天空", "白虎", "太常", "玄武", "太阴", "天后"]


def _expected_tian_jiang(c):
    """按第一性原理推导期望十二天将（独立于引擎的分配代码）：
    贵人安放在天盘贵支所临的地盘宫 gui_di；顺布：第 i 将（SHUN_SEQ 序）
    在地盘宫 gui_di+i，乘该宫天盘支；逆布：gui_di-i。
    天盘（tianpan）构造经审计独立重算验证（2190 盘 0 差），此处作为可信输入。
    返回 (期望{将: 乘支}, 是否顺布)。
    """
    is_day = c.shi_zhi in "卯辰巳午未申"
    gui_zhi = GUI_REN[c.ri_gan][0 if is_day else 1]
    gui_di = next(b for b in EARTHLY_BRANCHES if c.tianpan[b] == gui_zhi)
    shun = gui_di in "亥子丑寅卯辰"
    step = 1 if shun else -1
    gdi = BRANCH_TO_IDX[gui_di]
    return ({SHUN_SEQ[i]: c.tianpan[EARTHLY_BRANCHES[(gdi + i * step) % 12]]
             for i in range(12)}, shun)


def test_tianjiang_ni_golden():
    """[F1 金案] 2026-12-18 21时丙寅日亥时：夜占用夜贵酉，天盘酉临地盘午，
    午∈巳午未申酉戌 → 逆布。期望值手工推演并经审计代理独立确认。
    旧版缺陷：TIAN_JIANG_NI + step=-1 双重反转 → 恒顺布。"""
    c = LiuRenCalculator(2026, 12, 18, 21)
    assert c.ri_gan + c.ri_zhi == "丙寅" and c.shi_zhi == "亥", "金案前提：丙寅日亥时"
    expected = {"贵人": "酉", "腾蛇": "申", "朱雀": "未", "六合": "午",
                "勾陈": "巳", "青龙": "辰", "天空": "卯", "白虎": "寅",
                "太常": "丑", "玄武": "子", "太阴": "亥", "天后": "戌"}
    actual = {t["jiang"]: t["zhi"] for t in c.tian_jiang_list}
    assert actual == expected, (f"逆布天将错误（旧版缺陷：双重反转恒顺布）\n"
                                f"期望 {expected}\n实际 {actual}")


def test_tianjiang_shun_ni_both_directions():
    """[F1] 对第一性原理推导对拍：顺布、逆布盘面均相符。"""
    for y, m, d, h in [(2026, 1, 15, 10), (2026, 7, 15, 10),
                       (2026, 12, 18, 21), (2026, 6, 21, 17)]:
        c = LiuRenCalculator(y, m, d, h)
        expected, shun = _expected_tian_jiang(c)
        actual = {t["jiang"]: t["zhi"] for t in c.tian_jiang_list}
        assert actual == expected, (f"{y}-{m:02d}-{d:02d} {h}时（{'顺' if shun else '逆'}布）不符:\n"
                                    f"期望 {expected}\n实际 {actual}")


def test_fan_yin_with_ke_bi_yong():
    """[F2] 2026-01-02 14时丙子日未时，丑将加未时=返吟。四课两处下贼上
    （亥贼巳、子贼午），日干丙阳，比用取午（阳比阳）→ 三传午子午。
    旧版缺陷：直接取 candidates[0]=巳 → 巳亥巳（三传级错误）。"""
    c = LiuRenCalculator(2026, 1, 2, 14)
    assert c.ri_gan + c.ri_zhi == "丙子", "金案前提：丙子日"
    assert c.jiu_zong_men.startswith("返吟法"), f"应为返吟课体，实际 {c.jiu_zong_men}"
    assert c.san_chuan == {"chu": "午", "zhong": "子", "mo": "午"}, \
        f"返吟有克应回落比用取午（午子午），实际 {c.san_chuan}"


def test_zei_ke_dedup_chong_shen():
    """[F3] 2026-12-18 21时丙寅日亥时：第一课与第四课皆「巳上申」下贼上
    （重复课）。去重后仅一课 → 应判贼克法（重审课），初传申。
    旧版缺陷：不去重 → 误入比用 → 误入涉害，课名标错。"""
    c = LiuRenCalculator(2026, 12, 18, 21)
    assert c.jiu_zong_men == "贼克法", \
        f"重复课贼克应判贼克法（重审课），实际 {c.jiu_zong_men}"
    assert c.san_chuan == {"chu": "申", "zhong": "亥", "mo": "寅"}, \
        f"三传应为申亥寅，实际 {c.san_chuan}"


def test_fu_yin_gui_day_you_ke_qu_ke():
    """[F4] 癸日伏吟「有克取克」：癸寄丑，丑土克癸水 → 取克者为用，
    初传丑、中=丑刑=戌、末=戌刑=未（《大全课经集订讹》「六癸日初传丑中传戌末传未」）。
    案例：2026-01-09 01时癸未日丑时丑将伏吟。旧版输出未丑戌。"""
    c = LiuRenCalculator(2026, 1, 9, 1)
    assert c.ri_gan + c.ri_zhi == "癸未", f"金案前提：癸未日，实际 {c.ri_gan + c.ri_zhi}"
    assert c.jiu_zong_men == "伏吟法", f"丑将加丑时应伏吟，实际 {c.jiu_zong_men}"
    assert c.san_chuan == {"chu": "丑", "zhong": "戌", "mo": "未"}, \
        f"癸日伏吟有克取克（丑戌未），实际 {c.san_chuan}"


def test_yuejiang_moment_precision():
    """[F5] 月将按中气时刻精确生效。2026夏至=6-21 16:24（12:00 后交）：
    夏至日上午（H=10，时刻前）仍用旧将申（谷雨后台）；
    夏至日下午（H=17，时刻后）应换新将未。
    旧版缺陷：恒用每日 12:00 探测 → 夏至日全天用旧将。"""
    c_morning = LiuRenCalculator(2026, 6, 21, 10)
    c_evening = LiuRenCalculator(2026, 6, 21, 17)
    assert c_morning.yue_jiang == "申", f"夏至前应申将（谷雨后），实际 {c_morning.yue_jiang}"
    assert c_evening.yue_jiang == "未", f"夏至后应未将，实际 {c_evening.yue_jiang}"


def test_late_zi_hour_day_change():
    """[F6] 晚子时（23:00-23:59）日柱按次日（六壬传统「子时起课日干支按次日」）。
    2026-12-18 23时：日柱应为丁卯（次日），四课以丁日（寄未→第一课 di=未）为基础，
    并与次日（12-19）子时课完全一致。
    旧版缺陷：日柱丙寅（当日）+时柱庚子（次日）混用，四课用丙寅。"""
    c = LiuRenCalculator(2026, 12, 18, 23)
    assert c.ri_gan + c.ri_zhi == "丁卯", f"晚子时日柱应取次日丁卯，实际 {c.ri_gan + c.ri_zhi}"
    assert c.si_ke[0]["di"] == "未", f"四课应以丁日（寄未）为基础，实际 {c.si_ke[0]['di']}"
    c2 = LiuRenCalculator(2026, 12, 19, 0)
    assert c2.ri_gan + c2.ri_zhi == "丁卯"
    assert c.si_ke == c2.si_ke, "晚子时课应与次日子时课一致"


def test_jinkoujue_yue_jiang_and_day_night():
    """[F8] 金口诀：月将改中气时刻精确推算（2026-12-18 小雪后 → 寅将，旧版输出巳）；
    昼夜分界卯辰巳午未申为昼（旧版把酉戌亥判昼、卯判夜）。"""
    import jinkoujue
    assert jinkoujue.get_yue_jiang(2026, 12, 18) == "寅", "2026-12-18 小雪后应寅将"
    # 丙日酉时（17时）：酉时属夜 → 用夜贵（丙日夜贵酉）
    k = jinkoujue.JinKouJueCalculator(2026, 12, 18, 17, direction="子")
    assert k.shi_zhi == "酉", f"H=17 应为酉时，实际 {k.shi_zhi}"
    assert k.gui_shen == "酉", f"酉时属夜应丙日夜贵酉，实际 {k.gui_shen}"
    # 丙日卯时（5时）：卯时属昼 → 用昼贵（丙日昼贵亥）；旧版误判卯为夜
    k2 = jinkoujue.JinKouJueCalculator(2026, 12, 18, 5, direction="子")
    assert k2.shi_zhi == "卯", f"H=5 应为卯时，实际 {k2.shi_zhi}"
    assert k2.gui_shen == "亥", f"卯时属昼应丙日昼贵亥，实际 {k2.gui_shen}"


def run_all():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print(f"✅ {t.__name__}")
    print(f"\n全部 {len(tests)} 项审计修复回归测试通过")


if __name__ == "__main__":
    run_all()