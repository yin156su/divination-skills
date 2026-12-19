#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
拆补法（符头地支定元）+ 三奇入墓/六仪击刑断语测试
（2026-12-19 真实案例复核定案；此前版本为审计 F7/F8 的残上→补上顺序法）

据源：
- 拆补法（现行口径）：取 ≤ 当日的最近甲/己符头，以符头地支定元——
  子午卯酉上元、寅申巳亥中元、辰戌丑未下元；不置闰、不判超神接气。
  2026-12-19 用 4 个公开排盘站 7 案例复测（Q2–Q8），本口径 7/7 一致；
  旧「残上→中→下→补上」顺序法仅 3/7（Q4–Q7 定局错误），已存档为
  sanzhi.jieqi.get_yuan_canshang_variant（其源引《神奇之门》作者署名
  经核验有误，该书作者为张志春，顺序口径是否出自该书待核）。
- 三奇入墓（通行口径）：乙→坤二（木墓于未）、丙→乾六（火墓于戌）、
  丁→艮八（火墓于丑），据《烟波钓叟歌句解》王璋注、《古今图书集成》。
  变体（丙丁同墓乾六 / 乙墓乾六）并存，见 references/sanqi-liuyi.md。
- 六仪击刑（通行表，三源一致）：戊→震三（子刑卯）、己→坤二（戌刑未）、
  庚→艮八（申刑寅）、辛→离九（午自刑）、壬→巽四（辰自刑）、
  癸→巽四（寅刑巳），据《烟波钓叟歌句解》葛洪注+王璋宫位。
- 日干支 oracle 用 qimen_zhiyun._day_gz（与排盘引擎独立的实现，
  黄金测试已验证 22/22），交叉核对 provider 接口（2026 全年 365/365 一致）。

运行：pytest tests/test_qimen_duanyu_chaibu.py
"""
import os
import sys
from datetime import date, timedelta

import pytest

# 定位共享历法库 sanzhi：兼容部署布局(shared_assets/sanzhi)与仓库布局(_shared)
_d = os.path.dirname(os.path.abspath(__file__))
while (not os.path.isdir(os.path.join(_d, "shared_assets", "sanzhi"))
       and not os.path.isdir(os.path.join(_d, "_shared"))
       and os.path.dirname(_d) != _d):
    _d = os.path.dirname(_d)
sys.path.insert(0, os.path.join(_d, "shared_assets", "sanzhi") if os.path.isdir(os.path.join(_d, "shared_assets", "sanzhi"))
                else os.path.join(_d, "_shared"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from qimen import QimenChart, SANQI_RUMU, LIUYI_JIXING
from sanzhi import get_yuan, find_fu_tou, YUAN_BY_FUTOU_ZHI
from sanzhi.jieqi import get_yuan_canshang_variant
from sanzhi.lunar import DefaultLunarProvider
from qimen_zhiyun import _day_gz

PROVIDER = DefaultLunarProvider()


# ============================================================
# 拆补法（符头地支定元）：手算锚点 + 独立 oracle 属性测试
# ============================================================

def test_chaibu_futou_dizhi_yuan_table():
    """符头地支定元表：子午卯酉上、寅申巳亥中、辰戌丑未下，十二支齐备。"""
    assert len(YUAN_BY_FUTOU_ZHI) == 12
    for zhi in "子午卯酉":
        assert YUAN_BY_FUTOU_ZHI[zhi] == 0
    for zhi in "寅申巳亥":
        assert YUAN_BY_FUTOU_ZHI[zhi] == 1
    for zhi in "辰戌丑未":
        assert YUAN_BY_FUTOU_ZHI[zhi] == 2


def test_chaibu_zhengshou_xiaohan():
    """正授锚点：小寒 2026-01-05 交节，交节日即日干为己（符头己卯）。
    符头地支卯→上元，管 01-05~01-09；01-10 甲申（申→中元）、
    01-15 己丑（丑→下元）。此段恰与旧「正授」锚点上→中→下同，
    新口径下同样成立（大寒 2026-01-20 交节）。"""
    D = date(2026, 1, 5)
    assert _day_gz(D)[0] == "己"  # oracle 前提核定
    assert _day_gz(D)[1] == "卯"  # 符头己卯 → 卯 → 上元
    d = D
    while d < date(2026, 1, 20):
        got = get_yuan(d.year, d.month, d.day, PROVIDER)
        expect = 0 if d < D + timedelta(days=5) else \
                 1 if d < D + timedelta(days=10) else 2
        assert got == expect, f"{d} 应属{['上','中','下'][expect]}元，实际{got}"
        d += timedelta(days=1)


def test_chaibu_canshang_bushang_guyu():
    """谷雨锚点（新旧口径在此段恰好一致，保留作交叉验证）：
    谷雨 2026-05-21 交节（日干乙，非符头），管理符头为 05-20 甲午（午→上元）。
    符头地支：05-20 甲午(上)→05-25 己亥(亥→中)→05-30 甲辰(辰→下)→
    06-04 己酉(酉→上)。旧「残上→中→下→补上」在此段给出相同序列
    （残上05-21~24=上、中05-25~29、下05-30~06-03、补上06-04~05=上）。"""
    D = date(2026, 5, 21)
    assert _day_gz(D)[0] == "乙"
    segments = [
        (date(2026, 5, 20), 0),   # 甲午 符头（管 05-20~05-24）
        (date(2026, 5, 25), 1),   # 己亥 符头
        (date(2026, 5, 30), 2),   # 甲辰 符头
        (date(2026, 6, 4), 0),    # 己酉 符头
    ]
    for i, (ft_start, expect) in enumerate(segments):
        ft_end = segments[i + 1][0] if i + 1 < len(segments) else ft_start + timedelta(days=5)
        d = ft_start
        while d < ft_end:
            if d >= D:  # 仅核验交节之后
                got = get_yuan(d.year, d.month, d.day, PROVIDER)
                assert got == expect, f"{d} 应属{['上','中','下'][expect]}元，实际{got}"
            d += timedelta(days=1)


def test_chaibu_property_2026_all_jieqi():
    """属性测试：2026 年全部节气，逐日核验「符头地支定元」。
    期望值由独立复算产生（日干支 oracle = qimen_zhiyun._day_gz，
    与 provider 接口已交叉验证 365/365 一致），不依赖引擎实现。"""
    items = []
    probe = PROVIDER.get_solar(2026, 6, 1, 12).getLunar()
    table = probe.getJieQiTable()
    for name, jq in table.items():
        s = jq.getSolar() if not hasattr(jq, "getYear") else jq
        d = date(s.getYear(), s.getMonth(), s.getDay())
        if date(2025, 12, 1) <= d <= date(2026, 12, 31):
            items.append((d, name))
    items.sort()
    assert len(items) >= 25, f"节气表（2025-12~2026-12）应至少25个，实际{len(items)}"

    checked_days = 0
    year_start, year_end = date(2026, 1, 1), date(2026, 12, 31)
    for i, (D, name) in enumerate(items):
        Dn = items[i + 1][0] if i + 1 < len(items) else year_end + timedelta(days=1)
        start = max(D, year_start)
        if start >= Dn:
            continue
        d = start
        while d < min(Dn, year_end + timedelta(days=1)):
            got = get_yuan(d.year, d.month, d.day, PROVIDER)
            # 独立复算：管理符头 = ≤d 的最近甲/己日，按其地支定元
            ft = d
            while _day_gz(ft)[0] not in "甲己":
                ft -= timedelta(days=1)
            expect = YUAN_BY_FUTOU_ZHI[_day_gz(ft)[1]]
            assert got == expect, \
                f"{name} {d}（符头{_day_gz(ft)}）应属{['上','中','下'][expect]}元，实际{got}"
            checked_days += 1
            d += timedelta(days=1)
    assert checked_days == 365, f"应覆盖2026全年365天，实际{checked_days}"


def test_chaibu_requires_consistent_jieqi():
    """查询日早于交节日 → 调用方节气与日期不一致，显式报错而非静默错判。
    （此防护属残上/补上顺序变体 get_yuan_canshang_variant；
    现行符头定元法不依赖节气日期，无此约束。）"""
    with pytest.raises(ValueError):
        get_yuan_canshang_variant(2026, 1, 4, "小寒", PROVIDER,
                                  jieqi_date=date(2026, 1, 5), next_jieqi_date=date(2026, 1, 20))


# ============================================================
# 符头所管节气（C3 口径，存档变体工具；引擎默认不采用）
# ============================================================

def test_governed_jieqi_c3_variant():
    """get_governed_jieqi = 《神奇之门》C3 口径的工具实现（引擎默认 C1，见
    references/chaoshen-jieqi.md 流派注）：符头段 [ft, ft+4] 内有交节时刻则管
    新节气（超神），否则管符头当日所在节气。
    书载实例：N3 符头甲申(1995-10-20)段覆霜降交节(10-24)→管霜降；
    N5 符头己酉(1995-05-18)段覆小满交节(05-21)→管小满；
    N1 符头甲辰(1996-05-07)段无交节→管符头所在立夏（与 C1 同）。"""
    from sanzhi import get_governed_jieqi
    assert get_governed_jieqi(date(1995, 10, 20), PROVIDER) == "霜降"
    assert get_governed_jieqi(date(1995, 5, 18), PROVIDER) == "小满"
    assert get_governed_jieqi(date(1996, 5, 7), PROVIDER) == "立夏"
    # Q8 冲突点：2001 惊蛰交节 03-05 在符头甲子(03-02)段 [03-02,03-06] 内，
    # C3 管惊蛰（上元阳1）；yi958 参考盘按 C1 占时节气答雨水上元阳9。
    assert get_governed_jieqi(date(2001, 3, 2), PROVIDER) == "惊蛰"
    # 2026-06-21 端到端案例同型：符头甲子(06-19)段覆夏至交节(06-21)，C3 管夏至
    assert get_governed_jieqi(date(2026, 6, 19), PROVIDER) == "夏至"


# ============================================================
# 残上/补上顺序变体（存档口径）：回归与结构测试
# ============================================================

def test_canshang_variant_old_bug_diff15_regression():
    """变体旧实现回归（审计 F7a）：纯天数 (target−交节日)//5 % 3 在
    diff=14/15 时把补上日错判为下元/上元折回。谷雨 06-04 = D+14（补上）：
    旧 → 14//5%3 = 2（下元，错）；顺序法正确实现 → 0（补上上元）。"""
    got = get_yuan_canshang_variant(2026, 6, 4, "谷雨", PROVIDER,
                                    jieqi_date=date(2026, 5, 21), next_jieqi_date=date(2026, 6, 5))
    assert got == 0, f"谷雨补上日 06-04 应为上元，实际{got}（旧bug: //5%3 折回）"


def test_canshang_variant_guyu_structure():
    """变体结构锚点：谷雨 2026-05-21~06-04 残上→中→下→补上序列
    （F1=05-25 己）：残上05-21~24=上、中05-25~29、下05-30~06-03、补上06-04=上。
    注意：此段与现行符头定元法结果一致（见 test_chaibu_canshang_bushang_guyu），
    两口径的分歧在其他符头地支段（如 2026-12-19 甲子符头段）。"""
    D, Dn = date(2026, 5, 21), date(2026, 6, 5)
    F1 = date(2026, 5, 25)
    d = D
    while d < Dn:
        got = get_yuan_canshang_variant(d.year, d.month, d.day, "谷雨", PROVIDER,
                                        jieqi_date=D, next_jieqi_date=Dn)
        if d < F1:
            expect = 0
        elif d < F1 + timedelta(days=5):
            expect = 1
        elif d < F1 + timedelta(days=10):
            expect = 2
        else:
            expect = 0  # 补上
        assert got == expect, f"{d} 应属{['上','中','下'][expect]}元，实际{got}"
        d += timedelta(days=1)


# ============================================================
# 真实案例端到端回归（2026-12-19 复测：公开排盘 4 站 7 案例）
# ============================================================

PUBLIC_CHAIBU_CASES = [
    # (编号, 年, 月, 日, 时, 期望节气, 期望元, 期望局数, 阳遁?)
    ("Q2", 1995, 6, 11, 10, "芒种", "中元", 3, True),
    ("Q3", 2001, 4, 10, 16, "清明", "中元", 1, True),
    ("Q4", 2002, 4, 6, 20, "清明", "下元", 7, True),    # 符头甲辰；旧口径错得阳1中元
    ("Q5", 1995, 8, 13, 20, "立秋", "下元", 8, False),   # 符头甲戌；旧口径错得阴5中元
    ("Q6", 2026, 12, 19, 15, "大雪", "上元", 4, False),  # 符头甲子；旧口径错得阴1下元
    ("Q7", 2001, 10, 22, 12, "寒露", "中元", 9, False),  # 符头甲寅；旧口径错得阴3下元
    ("Q8", 2001, 3, 3, 14, "雨水", "上元", 9, True),
]


@pytest.mark.parametrize("cid,y,m,d,H,jq,yuan,ju,yang", PUBLIC_CHAIBU_CASES)
def test_chaibu_public_cases(cid, y, m, d, H, jq, yuan, ju, yang):
    """公开排盘案例端到端：节气+符头地支定元 → 局数/阴阳遁 全部吻合。
    来源见 audit-reports/web-case-validation-2026-12-19.md。"""
    c = QimenChart(y, m, d, H, dunjia_method="chaibu")
    assert c.current_jieqi == jq, f"{cid} 节气应{jq}，实{c.current_jieqi}"
    assert c.yuan == yuan, f"{cid} 元应{yuan}，实{c.yuan}"
    assert c.ju_number == ju, f"{cid} 局数应{ju}，实{c.ju_number}"
    assert c.is_yang_dun == yang, f"{cid} 阴阳遁应{'阳' if yang else '阴'}"
    assert c.yuan_method == "拆补法" and c.zhi_run is False


def test_chaibu_chart_end_to_end():
    """端到端：拆补法（符头地支定元）定局的盘。
    2026-06-21 12时：芒种交节时刻在12时后（provider prev=芒种）；
    管理符头=≤当日的最近甲/己日=06-19 甲子 → 子 → 上元 → 芒种上元阳遁6局。
    （此段旧「残上/补上」口径亦得上元，两口径在此巧合一致。）"""
    c = QimenChart(2026, 6, 21, 12, dunjia_method="chaibu")
    assert c.current_jieqi == "芒种"
    assert c.yuan == "上元" and c.yuan_idx == 0
    assert c.zhi_run is False and c.fu_tou == "" and c.yuan_method == "拆补法"
    assert c.ju_number == 6, f"芒种上元应阳遁6局，实际{c.ju_number}"
    # 对照：同日置闰法（芒种末超神，可能不同元/局——仅验证两法各自自洽）
    cz = QimenChart(2026, 6, 21, 12, dunjia_method="zhiyun")
    assert cz.yuan_method == "置闰法"


# ============================================================
# 断语：三奇入墓 / 六仪击刑
# ============================================================

def test_duanyu_tables_match_literature():
    """断语表必须与文献核定的通行表一致（测试内手写字面量，独立于引擎常量）。"""
    assert {g: p for g, (p, _) in SANQI_RUMU.items()} == {"乙": 2, "丙": 6, "丁": 8}
    assert {g: p for g, (p, _) in LIUYI_JIXING.items()} == \
        {"戊": 3, "己": 2, "庚": 8, "辛": 9, "壬": 4, "癸": 4}


def test_duanyu_end_to_end_jixing():
    """击刑端到端锚点：2026-06-01 00时 阳遁8局，天盘刚性旋转（方位环+1位）
    使己落坤二、戊落震三、壬落巽四、庚落艮八——四仪同时击刑。
    独立扫描天盘层核验（不复用引擎判定函数）。"""
    c = QimenChart(2026, 6, 1, 0)
    dy = c.to_dict()["duanyu"]
    jx = {(x["gan"], x["palace"]) for x in dy["liuyi_jixing"]}
    # 独立扫描：按文献表直接查天盘
    table = {"戊": 3, "己": 2, "庚": 8, "辛": 9, "壬": 4, "癸": 4}
    expect = set()
    for p in range(1, 10):
        gan = c.chart.get(p, {}).get("tianpan")
        if gan in table and table[gan] == p:
            expect.add((gan, p))
    assert jx == expect, f"击刑输出与独立扫描不一致：{jx} vs {expect}"
    assert ("戊", 3) in jx and ("己", 2) in jx, "锚点盘应含戊@3、己@2"
    # 刚性旋转一致性：四仪位移量在方位环上应相同（+1位）
    ring = [1, 8, 3, 4, 9, 2, 7, 6]
    pos = {p: i for i, p in enumerate(ring)}
    shifts = set()
    for gan, p in jx:
        # 天盘干来源宫 = 地盘上该干所在宫
        src = next(q for q in range(1, 10) if c.chart[q].get("dipan") == gan)
        shifts.add((pos[p] - pos[src]) % 8)
    assert len(shifts) == 1, f"天盘应刚性旋转，位移集合{shifts}"


def test_duanyu_end_to_end_rumu():
    """入墓端到端锚点：2026-06-01 12时 阳遁8局 天盘丙落乾六（火墓于戌）。"""
    c = QimenChart(2026, 6, 1, 12)
    dy = c.to_dict()["duanyu"]
    rumu = {(x["gan"], x["palace"]) for x in dy["sanqi_rumu"]}
    table = {"乙": 2, "丙": 6, "丁": 8}
    expect = set()
    for p in range(1, 10):
        gan = c.chart.get(p, {}).get("tianpan")
        if gan in table and table[gan] == p:
            expect.add((gan, p))
    assert rumu == expect
    assert ("丙", 6) in rumu, "锚点盘应含丙@6（月奇入墓）"


def test_duanyu_feipan_has_key():
    """飞盘式同样输出断语键（天盘干写入 chart[p]['tianpan']，判定通用）。"""
    c = QimenChart(2026, 6, 1, 12, pan_style="feipan")
    dy = c.to_dict()["duanyu"]
    assert "sanqi_rumu" in dy and "liuyi_jixing" in dy


def test_duanyu_text_output():
    """to_text 应渲染断语段（锚点盘 2026-06-01 12时 含三奇入墓段）。"""
    c = QimenChart(2026, 6, 1, 12)
    t = c.to_text()
    assert "断语" in t and "三奇入墓" in t and "天盘丙落宫6" in t


if __name__ == "__main__":
    pytest.main([__file__, "-v"])