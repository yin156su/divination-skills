#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
拆补法真算法（残上→中→下→补上）+ 三奇入墓/六仪击刑断语测试
（2026-12-19 审计 F7/F8）

据源：
- 拆补法：《神奇之门》（张代祥）——三元排在一个节气内，节气交刻为绝对
  边界（不置闰），但三元界限仍循甲/己符头日：交节后上元不满5天曰「拆」
  （残上），符头日起中元、下元，下元用尽后至次节气前的余日「补」回上元
  （补上）。交节日即甲/己日（正授）时残上为空，上中下各5天依次。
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
from sanzhi import get_yuan
from sanzhi.lunar import DefaultLunarProvider
from qimen_zhiyun import _day_gz

PROVIDER = DefaultLunarProvider()


# ============================================================
# 拆补法：手算锚点（2026 年实际交节日期，日干经独立 oracle 核定）
# ============================================================

def test_chaibu_zhengshou_xiaohan():
    """正授锚点：小寒 2026-01-05 交节，交节日即日干为己（甲/己符头）。
    残上为空 → 符头日起上元5天、中元5天、下元5天，无补上
    （大寒 2026-01-20 交节，区间恰15天）。
    手算：上元 01-05~01-09，中元 01-10~01-14，下元 01-15~01-19。"""
    D, Dn = date(2026, 1, 5), date(2026, 1, 20)
    assert _day_gz(D)[0] == "己"  # oracle 前提核定
    d = D
    while d < Dn:
        got = get_yuan(d.year, d.month, d.day, "小寒", PROVIDER,
                       jieqi_date=D, next_jieqi_date=Dn)
        expect = 0 if d < D + timedelta(days=5) else \
                 1 if d < D + timedelta(days=10) else 2
        assert got == expect, f"{d} 应属{['上','中','下'][expect]}元，实际{got}"
        d += timedelta(days=1)


def test_chaibu_canshang_bushang_guyu():
    """残上+补上锚点：谷雨 2026-05-21 交节（日干乙，非符头），跨16天。
    手算（F1=首个甲/己日=05-25 己）：
      残上 05-21~05-24（4天，上元）→ 中元 05-25~05-29 →
      下元 05-30~06-03 → 补上 06-04~06-05（2天，回上元；芒种 06-05 交节）。"""
    D, Dn = date(2026, 5, 21), date(2026, 6, 5)
    assert _day_gz(D)[0] == "乙"
    F1 = date(2026, 5, 25)
    assert _day_gz(F1)[0] == "己"
    d = D
    while d < Dn:
        got = get_yuan(d.year, d.month, d.day, "谷雨", PROVIDER,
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


def test_chaibu_old_bug_diff15_regression():
    """旧实现回归（审计 F7a）：纯天数 (target−交节日)//5 % 3 在 diff=14/15 时
    把补上日错判为下元/上元折回。谷雨 06-04 = D+14（补上）：
    旧 → 14//5%3 = 2（下元，错）；新 → 0（补上上元，对）。"""
    got = get_yuan(2026, 6, 4, "谷雨", PROVIDER,
                   jieqi_date=date(2026, 5, 21), next_jieqi_date=date(2026, 6, 5))
    assert got == 0, f"谷雨补上日 06-04 应为上元，实际{got}（旧bug: //5%3 折回）"


def test_chaibu_property_2026_all_jieqi():
    """属性测试：2026 年全部节气，逐日核验「残上→中→下→补上」结构。
    期望值由独立复算产生（日干 oracle = qimen_zhiyun._day_gz，
    与 provider.getDayGan 已交叉验证 365/365 一致），不依赖引擎实现。"""
    # 收集节气交节日：含上一年末（覆盖 2026-01-01 起点的节气）与 2026 全年。
    # 节气表按键存名会撞跨年同名（如两个冬至），故用 (日期,名) 列表排序。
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
        # 独立复算 F1 与各段
        F1 = D
        while _day_gz(F1)[0] not in ("甲", "己"):
            F1 += timedelta(days=1)
        k = (F1 - D).days
        assert 0 <= k <= 4
        d = start
        while d < min(Dn, year_end + timedelta(days=1)):
            got = get_yuan(d.year, d.month, d.day, name, PROVIDER,
                           jieqi_date=D, next_jieqi_date=Dn)
            if d < F1:
                expect = 0                       # 残上
            elif k == 0:
                e = (d - F1).days
                expect = e // 5 if e < 15 else 0  # 正授：上中下→补上
            else:
                e = (d - F1).days
                expect = 1 if e < 5 else 2 if e < 10 else 0  # 中→下→补上
            assert got == expect, \
                f"{name} {d}（D={D},F1={F1},残上{k}天）应属{['上','中','下'][expect]}元，实际{got}"
            checked_days += 1
            d += timedelta(days=1)
    assert checked_days == 365, f"应覆盖2026全年365天，实际{checked_days}"


def test_chaibu_requires_consistent_jieqi():
    """查询日早于交节日 → 调用方节气与日期不一致，显式报错而非静默错判。"""
    with pytest.raises(ValueError):
        get_yuan(2026, 1, 4, "小寒", PROVIDER,
                 jieqi_date=date(2026, 1, 5), next_jieqi_date=date(2026, 1, 20))


def test_chaibu_chart_end_to_end():
    """端到端：拆补法定局的盘应使用残上/补上结构。
    2026-06-21 12时：芒种交节时刻在12时后（provider prev=芒种），
    芒种 D=06-05（庚）、F1=06-09，06-21 = F1+12 → 补上（上元）→ 阳遁6局。"""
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