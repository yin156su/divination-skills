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

# ============================================================
# 2026-12-19 后续修复：首课按日干判克（F13 根因）/ 乙日伏吟 / 杜传取冲
# 据源：《六壬大全》卷一、卷七课经，《六壬粹言》，《大六壬探原》伏吟门
# ============================================================

def test_first_course_ke_uses_day_stem():
    """[F13根因] 第一课克关系按日干五行（非寄宫支）：乙丑日返吟
    一课戌加乙，乙木克戌土为下贼上 → 回落贼克，三传戌辰戌
    （《六壬粹言》「乙丑日三传戌辰戌」；旧版寄宫辰土与戌比和漏克 → 误入井栏亥未戌）。"""
    c = LiuRenCalculator(2026, 2, 20, 10)   # 乙丑日 亥将 巳时 返吟
    assert c.ri_gan + c.ri_zhi == "乙丑" and c.yue_jiang == "亥" and c.shi_zhi == "巳"
    assert c.jiu_zong_men.startswith("返吟法"), f"应返吟有克，实际 {c.jiu_zong_men}"
    assert c.san_chuan == {"chu": "戌", "zhong": "辰", "mo": "戌"}, c.san_chuan


def test_fan_yin_gui_chou_has_ke():
    """[F13] 癸丑日返吟：一课未土克癸水（上克下）→ 三传未丑未（旧版误井栏亥未未）。"""
    c = LiuRenCalculator(2026, 2, 8, 12)    # 癸丑日 子将 午时 返吟
    assert c.ri_gan + c.ri_zhi == "癸丑" and c.yue_jiang == "子" and c.shi_zhi == "午"
    assert c.jiu_zong_men.startswith("返吟法"), c.jiu_zong_men
    assert c.san_chuan == {"chu": "未", "zhong": "丑", "mo": "未"}, c.san_chuan


def test_fan_yin_wu_ke_only_liu_day():
    """[F13] 返吟无克井栏射：丁未日（寅?不，子将午时）取驿马巳、中支上丑、末干上丑。
    丁未虽干支同宫，仍先归井栏射（不入八专）。"""
    c = LiuRenCalculator(2026, 2, 2, 12)    # 丁未日 子将 午时 返吟
    assert c.ri_gan + c.ri_zhi == "丁未" and c.yue_jiang == "子" and c.shi_zhi == "午"
    assert c.jiu_zong_men == "返吟法", c.jiu_zong_men
    assert c.san_chuan == {"chu": "巳", "zhong": "丑", "mo": "丑"}, c.san_chuan


def test_fu_yin_yi_day_you_ke():
    """[F4续] 乙日伏吟有克取克：乙寄辰，乙木克辰土 → 初辰（自刑），
    中取支上神，末依刑/冲。《六壬大全》例：乙亥辰亥巳、乙酉辰酉卯、乙丑辰丑戌。"""
    cases = [
        ((2026, 1, 1, 2), "乙亥", {"chu": "辰", "zhong": "亥", "mo": "巳"}),
        ((2026, 1, 11, 2), "乙酉", {"chu": "辰", "zhong": "酉", "mo": "卯"}),
        ((2026, 2, 20, 22), "乙丑", {"chu": "辰", "zhong": "丑", "mo": "戌"}),
    ]
    for args, day, expect in cases:
        c = LiuRenCalculator(*args)
        assert c.ri_gan + c.ri_zhi == day and c.jiu_zong_men == "伏吟法"
        assert c.san_chuan == expect, f"{day} 伏吟应 {expect}，实际 {c.san_chuan}"


def test_fu_yin_zhong_self_xing_take_chong():
    """[F15] 伏吟中传自刑→末传取冲：壬辰日伏吟 亥(初自刑)→辰(支上，又自刑)→戌(冲)
    （《六壬大全》「壬辰日三传亥辰戌」）。"""
    c = LiuRenCalculator(2026, 1, 18, 2)    # 壬辰日 丑将 丑时 伏吟
    assert c.ri_gan + c.ri_zhi == "壬辰" and c.jiu_zong_men == "伏吟法"
    assert c.san_chuan == {"chu": "亥", "zhong": "辰", "mo": "戌"}, c.san_chuan


def test_fu_yin_mao_zi_mo_chong():
    """[F15] 丁/己/辛卯日伏吟：初卯、中子、末午（子卯互刑不复再传，取子冲午）。
    《大六壬探原》「丁己辛三卯日，初传卯、中传子、末传午」。"""
    for args, day in [((2026, 2, 22, 22), "丁卯"),
                      ((2026, 1, 5, 2), "己卯"),
                      ((2026, 1, 17, 2), "辛卯")]:
        c = LiuRenCalculator(*args)
        assert c.ri_gan + c.ri_zhi == day and c.jiu_zong_men == "伏吟法"
        assert c.san_chuan == {"chu": "卯", "zhong": "子", "mo": "午"}, \
            f"{day} 伏吟应卯子午，实际 {c.san_chuan}"


# ============================================================
# 2026-12-19 后续修复：遥克先于别责（《六壬大全》"无遥无克别责例"）
# 公开案例：L4 蔡光德课、Z6 正心道人（见 audit-reports/web-case-validation）
# ============================================================

def test_yao_ke_before_bie_ze_degenerate():
    """[遥克/别责顺序] 课程退化（四课去重=3）且无内克、有遥克 → 遥克，非别责。
    旧版别责先判，遥克课被截（审计 L4/Z6 根因）。
    L4：2001-06-15 20时 己酉日，遥克 卯/丑/亥；Z6：2014-06-01 12时 癸卯日，遥克 未/酉/亥。"""
    cases = [
        ((2001, 6, 15, 20), "己酉", ("卯", "丑", "亥")),
        ((2014, 6, 1, 12), "癸卯", ("未", "酉", "亥")),
    ]
    for args, day, sc in cases:
        c = LiuRenCalculator(*args)
        assert c.ri_gan + c.ri_zhi == day
        assert len({(k["di"], k["shang"]) for k in c.si_ke}) == 3, \
            f"{day} 前提：课程应退化（去重=3）"
        assert c.jiu_zong_men == "遥克法", f"{day} 应遥克法，实际 {c.jiu_zong_men}"
        assert (c.san_chuan["chu"], c.san_chuan["zhong"], c.san_chuan["mo"]) == sc, \
            f"{day} 遥克三传应 {'/'.join(sc)}，实际 {c.san_chuan}"


def test_year_ganzhi_uses_lichun_boundary():
    """年柱以立春分界（2026-12-19 与奇门同步修正）：1998-01-29 春节后、立春前
    仍属丁丑年；旧版以春节为界错进一年。"""
    c = LiuRenCalculator(1998, 1, 29, 12)
    assert c.nian_gan_zhi == "丁丑", f"1998-01-29 年柱应丁丑（立春界），实际 {c.nian_gan_zhi}"


def test_bie_ze_without_yao_ke_still_bie_ze():
    """[遥克/别责顺序] 课程退化且无内克、**无遥克** → 仍别责（顺序调整不误伤）。
    L1 戊午日 寅/午/午；L6 丙辰日 亥/午/午；L7 辛酉日 丑/酉/酉。"""
    cases = [
        ((2000, 1, 1, 0), "戊午", ("寅", "午", "午")),
        ((2024, 8, 20, 10), "丙辰", ("亥", "午", "午")),
        ((2024, 2, 27, 0), "辛酉", ("丑", "酉", "酉")),
    ]
    for args, day, sc in cases:
        c = LiuRenCalculator(*args)
        assert c.ri_gan + c.ri_zhi == day
        assert c.jiu_zong_men == "别责法", f"{day} 应别责法，实际 {c.jiu_zong_men}"
        assert (c.san_chuan["chu"], c.san_chuan["zhong"], c.san_chuan["mo"]) == sc, \
            f"{day} 别责三传应 {'/'.join(sc)}，实际 {c.san_chuan}"
